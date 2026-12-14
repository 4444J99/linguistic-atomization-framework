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


def _incomplete_coverage(work, versions):
    """Indexed files that do not yet cover the work's full corpus goal."""
    for version in versions:
        file_name = version.get("file", "")
        if re.search(r"(sample|seed)", file_name, re.I):
            return True
        if version.get("note"):
            return True
        label = version.get("version", "")
        if re.search(r"\bvol\.?\s*i\b", label, re.I):
            return True
    orig = work.get("original_language")
    langs = {version.get("language") for version in versions}
    # The Trial ships the German original only; the English translation was removed.
    if orig == "de" and langs <= {"de"}:
        return True
    return False


def test_work_status_matches_coverage_rule():
    mismatches = []
    for name, work in _works():
        status = work["status"]
        if status == "planned":
            continue
        versions = list(_versions(work))
        expected = "partial" if _incomplete_coverage(work, versions) else "available"
        if status != expected:
            mismatches.append((name, status, expected))
    assert mismatches == []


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
