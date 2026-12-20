"""README counts and badges must match live repository metadata and never hardcode test counts."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
CORPUS_INDEX = ROOT / "corpus" / "corpus_index.yaml"
NON_TRADITION_KEYS = {"version", "description", "license", "statistics"}

HAND_TYPED_TEST_COUNT_RE = re.compile(
    r"img\.shields\.io/badge/tests-\d+|\[!\[Tests:\s*\d+|\b\d+\s+tests\b",
    re.IGNORECASE,
)
WORKS_COUNT_RE = re.compile(
    r"corpus-(\d+)%20works"
    r"|Corpus:\s*(\d+)\s+Works"
    r"|\b(\d+)\s+(?:canonical\s+)?works\b"
    r"|\b(\d+)-work\b"
    r"|compare\s+(\d+)\s+texts\b",
    re.IGNORECASE,
)
FILES_COUNT_RE = re.compile(r"\b(\d+)\s+indexed\s+(?:text\s+)?files\b", re.IGNORECASE)
TRADITIONS_COUNT_RE = re.compile(r"\b(\d+)\s+(?:literary\s+)?traditions\b", re.IGNORECASE)
LANGUAGES_FLOOR_RE = re.compile(
    r"languages-(\d+)%2B|Languages:\s*(\d+)\+|\b(\d+)\+\s+languages\b",
    re.IGNORECASE,
)


def _corpus_figures():
    index = yaml.safe_load(CORPUS_INDEX.read_text(encoding="utf-8"))
    traditions = [key for key in index if key not in NON_TRADITION_KEYS]
    works = 0
    files = 0
    indexed_languages = set()
    for tradition in traditions:
        for work in index[tradition].values():
            works += 1
            versions = list(work.get("versions", []))
            for part in work.get("parts", {}).values():
                versions.extend(part.get("translations", []))
            files += len(versions)
            for version in versions:
                lang = version.get("language")
                if lang:
                    indexed_languages.add(lang)
    return {
        "works": works,
        "files": files,
        "traditions": len(traditions),
        "indexed_languages": len(indexed_languages),
    }


def _matched_ints(pattern, text):
    values = []
    for match in pattern.finditer(text):
        number = next(group for group in match.groups() if group is not None)
        values.append((int(number), match.group(0)))
    return values


def _readme_count_mismatches(text, figures):
    mismatches = []
    for match in HAND_TYPED_TEST_COUNT_RE.finditer(text):
        mismatches.append(("hand_typed_test_count", match.group(0)))

    for count, snippet in _matched_ints(WORKS_COUNT_RE, text):
        if count != figures["works"]:
            mismatches.append(("works", snippet, count, figures["works"]))

    for count, snippet in _matched_ints(FILES_COUNT_RE, text):
        if count != figures["files"]:
            mismatches.append(("files", snippet, count, figures["files"]))

    for count, snippet in _matched_ints(TRADITIONS_COUNT_RE, text):
        if count != figures["traditions"]:
            mismatches.append(("traditions", snippet, count, figures["traditions"]))

    for floor, snippet in _matched_ints(LANGUAGES_FLOOR_RE, text):
        if floor <= 0 or floor > figures["indexed_languages"]:
            mismatches.append(
                ("languages_floor", snippet, floor, figures["indexed_languages"])
            )

    return mismatches


def test_readme_has_no_hand_typed_test_counts():
    readme = README.read_text(encoding="utf-8")
    assert HAND_TYPED_TEST_COUNT_RE.findall(readme) == []


def test_readme_corpus_badges_and_counts_match_index():
    figures = _corpus_figures()
    readme = README.read_text(encoding="utf-8")
    works = figures["works"]
    files = figures["files"]
    traditions = figures["traditions"]

    expected_snippets = [
        f"[![Corpus: {works} Works](https://img.shields.io/badge/corpus-{works}%20works-green?style=flat-square)]()",
        f"spanning {works} canonical works in ",
        f"across {traditions} literary traditions.",
        f"**{works} canonical works** across **{files} indexed text files** spanning **{traditions} literary traditions**",
        f"compare {works} texts",
        f"# {works} works, {files} indexed files, {traditions} traditions",
        f"{works}-work canonical corpus",
        f"Global Canonical Corpus: {works} works, {files} indexed files, {traditions} traditions,",
    ]
    for snippet in expected_snippets:
        assert snippet in readme

    assert _matched_ints(WORKS_COUNT_RE, readme)
    assert _matched_ints(FILES_COUNT_RE, readme)
    assert _matched_ints(TRADITIONS_COUNT_RE, readme)
    assert _matched_ints(LANGUAGES_FLOOR_RE, readme)
    assert _readme_count_mismatches(readme, figures) == []


def test_readme_drift_detectors_catch_stale_figures():
    figures = {"works": 46, "files": 97, "traditions": 12, "indexed_languages": 16}

    stale_samples = [
        "[![Tests: 142](https://img.shields.io/badge/tests-142-brightgreen)]()",
        "├── tests/ # 142 tests across all modules",
        "[![Corpus: 45 Works](https://img.shields.io/badge/corpus-45%20works-green)]()",
        "spanning 47 canonical works in 15+ languages",
        "45-work canonical corpus",
        "compare 44 texts",
        "96 indexed text files",
        "11 literary traditions",
        "20+ languages",
    ]
    for sample in stale_samples:
        assert _readme_count_mismatches(sample, figures), f"expected mismatch for {sample!r}"
