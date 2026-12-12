"""Text outside a "## " header must not be dropped when building themes."""

from pathlib import Path

from framework.core.atomizer import Atomizer
from framework.core.ontology import AtomLevel


def themes(text):
    atoms = Atomizer().atomize_text(text, AtomLevel.THEME)
    return [(a.metadata["title"], a.text) for a in atoms]


def test_plain_text_without_headers_is_one_theme():
    assert themes("One sentence. Another.\n\nA second paragraph.") == [
        ("Full Text", "One sentence. Another.\n\nA second paragraph.")
    ]


def test_preamble_before_the_first_header_is_kept():
    assert themes("Opening words.\n\n## First\nBody.") == [
        ("Preamble", "Opening words."),
        ("First", "Body."),
    ]


def test_a_document_title_alone_is_not_a_preamble():
    assert themes("# Title\n\n## First\nBody.") == [("First", "Body.")]


def test_other_headings_in_the_preamble_are_kept():
    assert themes("# Title\n\n### Background\nFacts.\n\n## First\nBody.") == [
        ("Preamble", "### Background\nFacts."),
        ("First", "Body."),
    ]


def test_only_the_leading_title_is_dropped():
    assert themes("Words.\n\n# Later heading\nMore.") == [
        ("Full Text", "Words.\n\n# Later heading\nMore.")
    ]


def test_empty_text_has_no_themes():
    assert themes("  \n\n") == []


def test_sample_fixture_yields_sentences():
    doc = Atomizer().atomize_document(Path(__file__).parent / "fixtures" / "sample_rhetoric.txt")

    assert doc.root_atoms
    assert any(p.children for theme in doc.root_atoms for p in theme.children)
