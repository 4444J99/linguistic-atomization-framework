"""The corpus index must account for every text file that ships in corpus/."""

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
