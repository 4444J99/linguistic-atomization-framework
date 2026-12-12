"""Tests for TranslationAnalysis. No model is downloaded: the encoder is stubbed."""

from pathlib import Path

import pytest

from framework.analysis import translation as translation_module
from framework.core.atomizer import Atomizer
from framework.core.ontology import AtomizationSchema, AtomLevel, Corpus
from framework.core.registry import registry

LATIN = "Gallia est omnis divisa in partes tres. Quarum unam incolunt Belgae."
ENGLISH = "All Gaul is divided into three parts. The Belgae inhabit one. That is all."
FRENCH = "Il pleuvait sur la ville. La nuit tombait."


class StubEncoder:
    """Stands in for the SentenceTransformer: maps known sentences to vectors."""

    def __init__(self, vectors=None, fail=False):
        self.vectors = vectors or {}
        self.fail = fail

    def encode(self, text):
        if self.fail:
            raise RuntimeError("encoder unavailable")
        return self.vectors.get(text, [1.0, 0.0])


@pytest.fixture
def module(monkeypatch):
    """A module with embeddings switched off, whatever is installed."""
    monkeypatch.setattr(translation_module, "EMBEDDINGS_AVAILABLE", False)
    return translation_module.TranslationAnalysis()


def with_encoder(module, encoder):
    module._model = encoder
    module._embeddings_available = True
    return module


def make_corpus(tmp_path: Path, *docs) -> Corpus:
    schema = AtomizationSchema(
        name="test",
        levels=[AtomLevel.THEME, AtomLevel.PARAGRAPH, AtomLevel.SENTENCE],
    )
    atomizer = Atomizer(schema)
    corpus = Corpus(name="pairs", schema=schema)
    for doc_id, language, text, translation_of in docs:
        path = tmp_path / f"{doc_id}.txt"
        path.write_text(text, encoding="utf-8")
        doc = atomizer.atomize_document(path, document_id=doc_id, language=language)
        doc.translation_of = translation_of
        corpus.documents.append(doc)
    return corpus


@pytest.fixture
def latin_english(tmp_path):
    return make_corpus(
        tmp_path,
        ("la", "la", LATIN, None),
        ("en", "en", ENGLISH, "la"),
    )


def test_module_is_registered_with_the_package():
    assert registry.get_analysis("translation") is not None


def test_sentences_align_by_position_and_report_the_remainder(module, latin_english):
    result = module.analyze(latin_english).data["translation_pairs"][0]

    assert result["alignment"] == {
        "aligned_pairs": 2,
        "unaligned_original": 0,
        "unaligned_translation": 1,
    }
    assert result["aggregate_metrics"]["sentence_count_ratio"] == 1.5
    first = result["pair_analyses"][0]
    assert first["original_text"].startswith("Gallia")
    assert first["translation_text"].startswith("All Gaul")


def test_length_ratios(module):
    pair = module.align_sentences(["one two"], ["un deux trois quatre"], "en", "fr")[0]
    metrics = module.compute_divergence(pair)

    assert metrics.word_count_ratio == 2.0
    assert metrics.length_ratio == len("un deux trois quatre") / len("one two")


def test_unmeasured_metrics_are_none_not_zero(module, latin_english):
    output = module.analyze(latin_english)
    result = output.data["translation_pairs"][0]
    divergence = result["pair_analyses"][0]["divergence"]

    assert divergence["semantic_distance"] is None
    assert divergence["sentiment_delta"] is None
    assert divergence["formality_delta"] is None
    assert result["aggregate_metrics"]["avg_semantic_distance"] is None
    assert output.data["corpus_summary"]["avg_semantic_distance"] is None
    assert output.metadata["embeddings_available"] is False


def test_semantic_distance_uses_the_encoder(module, latin_english):
    # First pair orthogonal (distance 1), second identical (distance 0).
    with_encoder(module, StubEncoder({"All Gaul is divided into three parts.": [0.0, 1.0]}))

    output = module.analyze(latin_english)
    pairs = output.data["translation_pairs"][0]["pair_analyses"]

    assert [p["divergence"]["semantic_distance"] for p in pairs] == pytest.approx([1.0, 0.0])
    assert output.data["corpus_summary"]["avg_semantic_distance"] == pytest.approx(0.5)


def test_encoder_failure_is_not_reported_as_a_distance(module, latin_english):
    with_encoder(module, StubEncoder(fail=True))

    output = module.analyze(latin_english)

    assert output.data["corpus_summary"]["avg_semantic_distance"] is None


def test_several_languages_and_pair_options(module, tmp_path):
    corpus = make_corpus(
        tmp_path,
        ("fr", "fr", FRENCH, None),
        ("fr-en", "en", "It was raining on the town. Night was falling.", "fr"),
        ("la", "la", LATIN, None),
        ("la-en", "en", ENGLISH, "la"),
    )

    output = module.analyze(corpus, config={"max_pairs": 1, "include_pair_details": False})

    summary = output.data["corpus_summary"]
    assert (summary["total_pairs"], summary["analyzed_pairs"]) == (2, 1)
    assert summary["languages"] == ["en", "fr", "la"]
    assert "pair_analyses" not in output.data["translation_pairs"][0]
    assert output.data["translation_pairs"][0]["alignment"]["aligned_pairs"] == 2


def test_no_translation_pairs(module, tmp_path):
    output = module.analyze(make_corpus(tmp_path, ("fr", "fr", FRENCH, None)))

    assert output.metadata["pairs_found"] == 0
