"""The corpus index must account for every text file that ships in corpus/."""

import hashlib
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
NON_TRADITION_KEYS = {"version", "description", "license", "statistics"}


def _load(name):
    return yaml.safe_load((CORPUS / name).read_text(encoding="utf-8"))


def _works():
    index = _load("corpus_index.yaml")
    for tradition, works in index.items():
        if tradition not in NON_TRADITION_KEYS:
            for work_id, work in works.items():
                yield f"{tradition}.{work_id}", work


def _versions(work):
    """Whole-text versions, plus the per-part translations of multi-part works."""
    yield from work.get("versions", [])
    for part in work.get("parts", {}).values():
        yield from part.get("translations", [])


def _listed():
    return [
        f"{work['directory']}/{version['file']}"
        for _, work in _works()
        for version in _versions(work)
    ]


def _excluded():
    return _load("excluded.yaml")["excluded"]


def test_every_work_has_a_directory_and_every_version_a_file():
    incomplete = [
        name
        for name, work in _works()
        if not work.get("directory") or not all(v.get("file") for v in _versions(work))
    ]
    assert incomplete == []


def test_every_listed_file_exists_once():
    listed = _listed()
    assert [path for path in listed if not (CORPUS / path).is_file()] == []
    assert sorted({path for path in listed if listed.count(path) > 1}) == []


def test_every_text_file_is_listed_or_excluded():
    on_disk = {p.relative_to(CORPUS).as_posix() for p in CORPUS.rglob("*.txt")}
    listed = set(_listed())
    excluded = {entry["path"] for entry in _excluded()}

    assert sorted(on_disk - listed - excluded) == []
    assert sorted(listed & excluded) == []
    assert sorted(excluded - on_disk) == []


def test_every_exclusion_gives_a_reason():
    def has_reason(entry):
        reason = entry.get("reason")
        return isinstance(reason, str) and bool(reason.strip())

    assert [e["path"] for e in _excluded() if not has_reason(e)] == []


def _gutenberg_identity(path):
    """Read only the Project Gutenberg preamble, before the text of the work."""
    with path.open(encoding="utf-8-sig") as text:
        prefix = text.read(16_384)
    start = re.search(r"^\*\*\* START OF .*PROJECT GUTENBERG", prefix, re.I | re.M)
    if start is None:
        return None

    header = prefix[:start.start()]
    title = re.search(r"^Title:[ \t]*(.+)$", header, re.M)
    translator = re.search(r"^Translator:[ \t]*(.+(?:\n[ \t]+[^\n]+)*)", header, re.M)
    ebook = re.search(r"\[eBook #(\d+)\]", header, re.I)
    return (
        title[1].strip() if title else None,
        ", ".join(line.strip() for line in translator[1].splitlines()) if translator else None,
        f"Project Gutenberg {ebook[1]}" if ebook else None,
    )


def test_project_gutenberg_headers_match_the_index():
    mismatches = []
    for _, work in _works():
        for version in _versions(work):
            path = CORPUS / work["directory"] / version["file"]
            actual = _gutenberg_identity(path)
            if actual is None and "gutenberg_title" not in version:
                continue
            expected = (
                version.get("gutenberg_title"),
                version.get("gutenberg_translator", version.get("translator")),
                version.get("source"),
            )
            if actual != expected or not expected[0] or not expected[2]:
                mismatches.append((str(path.relative_to(CORPUS)), expected, actual))
    assert mismatches == []


def test_recorded_checksums_and_verse_counts_match_the_files():
    """A file with no publisher header is identified by the digest taken when it was checked."""
    checked, mismatches = 0, []
    for _, work in _works():
        for version in _versions(work):
            if "sha256" not in version:
                continue
            checked += 1
            data = (CORPUS / work["directory"] / version["file"]).read_bytes()
            lines = data.decode("utf-8").splitlines()
            if "verses" in version:
                # One "book line text" row per verse, so the first column names the book.
                actual = (
                    hashlib.sha256(data).hexdigest(),
                    len(lines),
                    len({line.split(" ", 1)[0] for line in lines}),
                )
                expected = (version["sha256"], version["verses"], version["books"])
            else:
                actual = (hashlib.sha256(data).hexdigest(), len(lines))
                expected = (version["sha256"], version["lines"])
            if actual != expected:
                mismatches.append((version["file"], expected, actual))
    assert checked >= 3
    assert mismatches == []


def test_indexed_files_are_not_terminal_pager_captures():
    captures = []
    for name in _listed():
        with (CORPUS / name).open(encoding="utf-8-sig") as text:
            first_lines = text.read(2_048)
        if len(re.findall(r"^ *\d+ │", first_lines, re.M)) >= 3:
            captures.append(name)
    assert captures == []


VALID_COVERAGE = {"complete", "partial"}


def _expected_work_status(work, versions):
    """Derive available vs partial from explicit coverage signals, never filenames or notes."""
    partial_reason = work.get("partial_reason")
    if isinstance(partial_reason, str) and partial_reason.strip():
        return "partial"
    has_complete_version = any(
        version.get("coverage", "complete") == "complete" for version in versions
    )
    return "available" if has_complete_version else "partial"


def test_work_status_matches_coverage_rule():
    invalid_coverage = []
    invalid_reasons = []
    mismatches = []
    for name, work in _works():
        versions = list(_versions(work))
        for version in versions:
            if "coverage" in version and version["coverage"] not in VALID_COVERAGE:
                invalid_coverage.append((name, version.get("file"), version["coverage"]))
        if "partial_reason" in work:
            reason = work["partial_reason"]
            if not isinstance(reason, str) or not reason.strip():
                invalid_reasons.append((name, reason))
        status = work["status"]
        if status == "planned":
            continue
        expected = _expected_work_status(work, versions)
        if status != expected:
            mismatches.append((name, status, expected))
    assert invalid_coverage == []
    assert invalid_reasons == []
    assert mismatches == []


def test_the_trial_partial_status_is_explicit():
    works = dict(_works())
    trial = works["modern.the_trial"]
    assert trial["status"] == "partial"
    assert isinstance(trial.get("partial_reason"), str) and trial["partial_reason"].strip()
    trial_versions = list(_versions(trial))
    assert len(trial_versions) == 1
    assert trial_versions[0]["file"] == "german_original.txt"
    assert trial_versions[0].get("coverage", "complete") == "complete"


def test_coverage_rule_avoids_heuristic_false_positives():
    german_only = {
        "original_language": "de",
        "versions": [{"language": "de", "file": "german_original.txt"}],
    }
    french_only = {
        "original_language": "fr",
        "versions": [{"language": "fr", "file": "french_original.txt"}],
    }
    assert _expected_work_status(german_only, german_only["versions"]) == "available"
    assert _expected_work_status(french_only, french_only["versions"]) == "available"

    with_incidental_note = {
        "original_language": "ru",
        "versions": [
            {
                "language": "en",
                "file": "english_translator.txt",
                "note": "Revised second edition.",
            }
        ],
    }
    assert (
        _expected_work_status(with_incidental_note, with_incidental_note["versions"])
        == "available"
    )

    with_supplementary_sample = {
        "original_language": "sa",
        "versions": [
            {"language": "en", "file": "english_complete.txt"},
            {
                "language": "sa",
                "file": "sanskrit_sample.txt",
                "coverage": "partial",
            },
        ],
    }
    assert (
        _expected_work_status(
            with_supplementary_sample, with_supplementary_sample["versions"]
        )
        == "available"
    )

    partial_only = {
        "original_language": "fa",
        "versions": [
            {"language": "fa", "file": "persian_excerpt.txt", "coverage": "partial"}
        ],
    }
    assert _expected_work_status(partial_only, partial_only["versions"]) == "partial"

    explicit_work_partial = {
        "original_language": "de",
        "partial_reason": "German original only; English translation removed.",
        "versions": [{"language": "de", "file": "german_original.txt"}],
    }
    assert (
        _expected_work_status(
            explicit_work_partial, explicit_work_partial["versions"]
        )
        == "partial"
    )


def _counts():
    works = [work for _, work in _works()]
    versions = [v for work in works for v in _versions(work)]
    statuses = [work["status"] for work in works]
    return {
        "total_texts": len(works),
        "available_texts": statuses.count("available"),
        "planned_texts": statuses.count("planned"),
        "partial_texts": statuses.count("partial"),
        "total_files": len(versions),
        "total_translations": sum(1 for v in versions if v.get("translator")),
    }


def test_index_statistics_match_the_entries():
    assert _load("corpus_index.yaml")["statistics"] == _counts()


def test_readme_corpus_counts_match_the_index():
    counts = _counts()
    works, files = counts["total_texts"], counts["total_files"]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert f"corpus-{works}%20works-green" in readme
    assert f"**{works} canonical works**" in readme
    assert f"**{files} indexed text files**" in readme
    # The layout tree and the roadmap repeat the counts and had drifted.
    tree = f"# {works} works, {files} indexed files,"
    roadmap = f"Global Canonical Corpus: {works} works, {files} indexed files,"
    assert tree in readme
    assert roadmap in readme


def test_no_sacred_texts_pagination_labels():
    labelled = [
        path
        for path in _listed()
        if "[paragraph continues]" in (CORPUS / path).read_text(encoding="utf-8", errors="replace")
    ]
    assert labelled == []


def test_no_sacred_texts_page_markers_or_image_captions():
    """A line holding only page markers, or an image caption, is site furniture, not text."""
    furniture = re.compile(r"Click to enlarge|^(?:p\. (?:\d+|[ivxl]+|title|verso) ?)+$", re.M)
    found = [
        path
        for path in _listed()
        if furniture.search((CORPUS / path).read_text(encoding="utf-8", errors="replace"))
    ]
    assert found == []
