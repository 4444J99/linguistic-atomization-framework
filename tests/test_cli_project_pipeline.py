"""Tests for project-based CLI stages (atomize, analyze, visualize) and PipelineConfig."""

from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import shutil
from pathlib import Path

import yaml

import pytest

from framework.analysis.semantic import SemanticAnalysis
from framework.core.atomizer import Atomizer
from framework.core.ontology import AtomLevel
from framework.core.pipeline import Pipeline, PipelineConfig

cli_main = importlib.import_module("cli.main")


def _write_project(project_dir: Path, config: dict, docs: dict[str, str]) -> Path:
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    for rel_name, content in docs.items():
        (docs_dir / rel_name).write_text(content, encoding="utf-8")
    with open(project_dir / "project.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False)
    return project_dir


def test_cmd_atomize_preserves_all_documents_in_multidoc_project(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "multi-doc",
        {
            "project": {"name": "MultiDoc", "version": "1.0.0"},
            "naming": {"strategy": "hybrid"},
            "corpus": {
                "documents": [
                    {"id": "DOC_A", "source": "docs/a.txt", "title": "First Cycle"},
                    {"id": "DOC_B", "source": "docs/b.txt", "title": "Second Cycle"},
                    {"id": "DOC_C", "source": "docs/c.txt", "title": "Third Cycle"},
                ]
            },
        },
        {
            "a.txt": "# Opening\n\nFirst sentence here.\n",
            "b.txt": "# Middle\n\nSecond sentence here.\n",
            "c.txt": "# Closing\n\nThird sentence here.\n",
        },
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_atomize(argparse.Namespace(project="multi-doc"))

    assert rc == 0
    atomized_path = project_dir / "data" / "raw" / "multi-doc_atomized.json"
    assert atomized_path.exists()
    corpus = Atomizer.load_json(atomized_path)
    assert corpus.name == "MultiDoc"
    assert [doc.id for doc in corpus.documents] == ["DOC_A", "DOC_B", "DOC_C"]
    assert [doc.title for doc in corpus.documents] == [
        "First Cycle",
        "Second Cycle",
        "Third Cycle",
    ]


def test_cmd_atomize_empty_documents_returns_error(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "empty-proj",
        {"project": {"name": "Empty"}, "corpus": {"documents": []}},
        {},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_atomize(argparse.Namespace(project="empty-proj"))

    assert rc == 1
    assert not (project_dir / "data" / "raw" / "empty-proj_atomized.json").exists()


def test_cmd_visualize_reads_shipped_ontological_sample_outputs(tmp_path, monkeypatch):
    repo_projects = Path(__file__).resolve().parent.parent / "projects"
    projects_root = tmp_path / "projects"
    shutil.copytree(repo_projects, projects_root)

    viz_dir = projects_root / "literary-analysis" / "MET4MORFOSES" / "visualizations"
    for existing in viz_dir.glob("*.html"):
        existing.unlink()

    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_visualize(
        argparse.Namespace(project="literary-analysis/MET4MORFOSES")
    )

    assert rc == 0
    expected_pages = [
        "semantic_force_graph.html",
        "temporal_sankey.html",
        "sentiment_sentiment_chart.html",
        "entity_entity_browser.html",
    ]
    written = sorted(p.name for p in viz_dir.glob("*.html"))
    assert written == sorted(expected_pages)
    for page_name in expected_pages:
        html = (viz_dir / page_name).read_text(encoding="utf-8")
        hrefs = re.findall(r'href="\./([^"]+\.html)"', html)
        assert hrefs == expected_pages


def test_cmd_visualize_prefers_newest_ontological_file(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "sample-proj",
        {
            "project": {"name": "sample-proj", "version": "1.0.0"},
            "naming": {"strategy": "hybrid"},
            "visualization": {
                "adapters": [{"type": "force_graph", "analysis": "semantic"}]
            },
        },
        {},
    )
    processed_dir = project_dir / "data" / "processed"
    processed_dir.mkdir(parents=True)

    older = processed_dir / "sample-proj_semantic_theme-network_1.0.0_20260120.json"
    newer = processed_dir / "sample-proj_semantic_theme-network_1.0.0_20261228.json"
    older.write_text(
        json.dumps({"module": "semantic", "nodes": [{"id": "T1", "label": "OLD_MARKER"}], "edges": []}),
        encoding="utf-8",
    )
    newer.write_text(
        json.dumps({"module": "semantic", "nodes": [{"id": "T1", "label": "NEW_MARKER"}], "edges": []}),
        encoding="utf-8",
    )
    os.utime(older, (1_700_000_000, 1_700_000_000))
    os.utime(newer, (1_700_000_100, 1_700_000_100))

    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_visualize(argparse.Namespace(project="sample-proj"))

    assert rc == 0
    html = (project_dir / "visualizations" / "semantic_force_graph.html").read_text(
        encoding="utf-8"
    )
    assert "NEW_MARKER" in html
    assert "OLD_MARKER" not in html


def test_cmd_visualize_supports_legacy_data_json(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "legacy-proj",
        {
            "project": {"name": "legacy-proj"},
            "naming": {"strategy": "legacy"},
            "visualization": {
                "adapters": [{"type": "force_graph", "analysis": "semantic"}]
            },
        },
        {},
    )
    processed_dir = project_dir / "data" / "processed"
    processed_dir.mkdir(parents=True)
    (processed_dir / "semantic_data.json").write_text(
        json.dumps({"module": "semantic", "nodes": [{"id": "T1", "label": "LEGACY_OK"}], "edges": []}),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_visualize(argparse.Namespace(project="legacy-proj"))

    assert rc == 0
    html = (project_dir / "visualizations" / "semantic_force_graph.html").read_text(
        encoding="utf-8"
    )
    assert "LEGACY_OK" in html


@pytest.mark.parametrize(
    ("extra", "real_name"),
    [
        ({"naming": {"strategy": "hybrid"}}, "demo_semantic_theme-network_1.0.0_20260120.json"),
        ({"naming": {"strategy": "legacy"}}, "semantic_data.json"),
        ({"naming": {"strategy": "legacy"}}, "demo_semantic_20260120.json"),
        (
            {"output_naming": {"timestamp_format": "%Y%m%d_%H%M%S"}},
            "demo_semantic_theme-network_1.0.0_20260120_101500.json",
        ),
    ],
)
def test_resolve_analysis_data_path_ignores_undated_loose_matches(tmp_path, extra, real_name):
    cfg = PipelineConfig.from_dict(
        {"project": {"name": "demo", "version": "1.0.0"}, **extra}, base_dir=tmp_path
    )
    real = tmp_path / real_name
    notes = tmp_path / "demo_semantic_notes.json"
    for mtime, path in enumerate((real, notes), start=1_700_000_000):
        path.write_text("{}", encoding="utf-8")
        os.utime(path, (mtime, mtime))

    assert cli_main._resolve_analysis_data_path(tmp_path, "semantic", cfg) == real


@pytest.mark.parametrize("nested", [False, True])
def test_staged_cli_roundtrip_hybrid_multidoc_and_module_config(tmp_path, monkeypatch, nested):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "hybrid-roundtrip",
        {
            "project": {"name": "HybridRoundtrip", "version": "1.0.0"},
            **({"output_naming": {"pattern": "{module}/{project}-{timestamp}.{ext}"}} if nested else {}),
            "naming": {"strategy": "hybrid"},
            "corpus": {
                "documents": [
                    {"id": "H1", "source": "docs/one.txt", "title": "Part One"},
                    {"id": "H2", "source": "docs/two.txt", "title": "Part Two"},
                ]
            },
            "domain": {"profile": "base"},
            "analysis": {
                "pipelines": [
                    {
                        "module": "semantic",
                        "config": {"similarity_threshold": 0.42, "max_features": 250},
                    }
                ]
            },
            "visualization": {
                "adapters": [
                    {"type": "force_graph", "analysis": "semantic"},
                    {"type": "nonexistent_adapter", "analysis": "semantic"},
                ]
            },
        },
        {
            "one.txt": "# Dawn\n\nEvidence shows clear rhetorical structure in every paragraph.\n",
            "two.txt": "# Dusk\n\nRhetorical structure returns with calm, clear evidence.\n",
        },
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    assert cli_main.cmd_atomize(argparse.Namespace(project="hybrid-roundtrip")) == 0
    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="hybrid-roundtrip", module="semantic")
        )
        == 0
    )

    processed_files = list((project_dir / "data" / "processed").rglob("*.json"))
    assert len(processed_files) == 1
    if nested:
        assert processed_files[0].parent.name == "semantic"
        processed_files[0] = processed_files[0].rename(
            processed_files[0].with_name("hybridroundtrip-20200101.json")
        )
    else:
        assert processed_files[0].name.startswith("hybridroundtrip_semantic_theme-network_1.0.0_")
    payload = json.loads(processed_files[0].read_text(encoding="utf-8"))
    assert payload["metadata"]["config"]["similarity_threshold"] == 0.42
    assert payload["metadata"]["config"]["max_features"] == 250

    assert cli_main.cmd_visualize(argparse.Namespace(project="hybrid-roundtrip")) == 0
    out_html = project_dir / "visualizations" / "semantic_force_graph.html"
    assert out_html.exists()
    hrefs = re.findall(r'href="\./([^"]+\.html)"', out_html.read_text(encoding="utf-8"))
    assert hrefs == ["semantic_force_graph.html"]


def test_pipeline_config_from_dict_no_mutation_and_honors_custom_output_dirs(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "sample.txt").write_text(
        "# Section\n\nA clear sentence with evidence.\n", encoding="utf-8"
    )
    raw_config = {
        "project": {"name": "CustomDirs", "version": "1.0.0"},
        "naming": {"strategy": "hybrid"},
        "corpus": {
            "documents": [{"id": "C1", "source": "docs/sample.txt", "title": "Sample"}]
        },
        "domain": {"profile": "base"},
        "analysis": {"pipelines": [{"module": "semantic"}]},
        "visualization": {
            "adapters": [{"type": "force_graph", "analysis": "semantic"}]
        },
        "output": {
            "data_dir": "out/data",
            "raw_dir": "out/custom_raw",
            "processed_dir": "out/custom_processed",
            "visualizations_dir": "out/custom_viz",
        },
    }

    cfg = PipelineConfig.from_dict(raw_config, base_dir=tmp_path)

    # Caller dictionary must not be mutated in place
    assert raw_config["corpus"]["documents"][0]["source"] == "docs/sample.txt"

    reg = cli_main.setup_framework()
    result = Pipeline(config=cfg, registry=reg).run(export=True, visualize=True)

    assert Path(result.metadata["corpus_file"]).parent == tmp_path / "out" / "custom_raw"
    assert Path(result.metadata["exported_files"]["semantic"]).parent == (
        tmp_path / "out" / "custom_processed"
    )
    assert result.visualizations["semantic_force_graph"].parent == (
        tmp_path / "out" / "custom_viz"
    )


def test_atomize_corpus_preserves_per_document_language(tmp_path):
    doc_path = tmp_path / "fr.txt"
    doc_path.write_text("# Titre\n\nBonjour le monde.\n", encoding="utf-8")

    corpus = Atomizer().atomize_corpus(
        name="LangTest",
        document_configs=[
            {"id": "FR1", "source": str(doc_path), "title": "French", "language": "fr"}
        ],
    )

    assert corpus.documents[0].language == "fr"


def _assert_unique_ids_and_valid_links(corpus):
    """Assert every atom across all documents has a unique ID and valid parent/back-refs."""
    seen_ids: dict[str, str] = {}
    doc_atom_ids: dict[str, set[str]] = {}

    def _walk(doc_id: str, atom, expected_parent, ancestors):
        assert atom.id, f"Empty atom ID in {doc_id}"
        assert atom.id not in seen_ids, (
            f"Duplicate atom ID {atom.id!r} in {doc_id} (already in {seen_ids[atom.id]})"
        )
        seen_ids[atom.id] = doc_id
        doc_atom_ids[doc_id].add(atom.id)

        assert atom.parent_id == expected_parent
        for ref_level, ref_attr in (
            (AtomLevel.THEME, "theme_id"),
            (AtomLevel.PARAGRAPH, "paragraph_id"),
            (AtomLevel.SENTENCE, "sentence_id"),
            (AtomLevel.WORD, "word_id"),
        ):
            if atom.level == ref_level:
                continue
            if ref_level in ancestors:
                assert getattr(atom, ref_attr) == ancestors[ref_level]

        child_ancestors = {**ancestors, atom.level: atom.id}
        for child in atom.children:
            _walk(doc_id, child, atom.id, child_ancestors)

    for doc in corpus.documents:
        doc_atom_ids[doc.id] = set()
        for root in doc.root_atoms:
            _walk(doc.id, root, None, {})

    return doc_atom_ids


def test_multidoc_default_naming_preserves_distinct_ids_and_parent_links_cli_and_pipeline(
    tmp_path, monkeypatch
):
    """Reproduces R288: two docs A and B with identical text under default naming."""
    projects_root = tmp_path / "projects"
    config = {
        "project": {"name": "demo"},
        "corpus": {
            "documents": [
                {"id": "A", "source": "docs/A.txt", "title": "Doc A"},
                {"id": "B", "source": "docs/B.txt", "title": "Doc B"},
            ]
        },
        "domain": {"profile": "base"},
        "analysis": {"pipelines": [{"module": "semantic"}]},
    }
    docs = {
        "A.txt": "First sentence here.\n",
        "B.txt": "First sentence here.\n",
    }

    # 1. Staged CLI path (atomize -> JSON roundtrip -> semantic analysis)
    cli_dir = _write_project(projects_root / "demo-cli", config, docs)
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    assert cli_main.cmd_atomize(argparse.Namespace(project="demo-cli")) == 0
    cli_atomized = cli_dir / "data" / "raw" / "demo-cli_atomized.json"
    cli_corpus = Atomizer.load_json(cli_atomized)
    cli_ids = _assert_unique_ids_and_valid_links(cli_corpus)
    assert cli_ids["A"].isdisjoint(cli_ids["B"])
    assert len(cli_ids["A"]) >= 5 and len(cli_ids["B"]) >= 5

    sem = SemanticAnalysis()
    cli_themes = sem.get_theme_texts(cli_corpus)
    assert len(cli_themes) == 2
    cli_net = sem.analyze(cli_corpus)
    theme_nodes = [n for n in cli_net.data["nodes"] if n["type"] == "theme"]
    assert len(theme_nodes) == 2
    assert len({n["id"] for n in theme_nodes}) == 2

    # 2. Full Pipeline path (run -> JSON roundtrip -> semantic analysis)
    pipe_dir = _write_project(projects_root / "demo-pipe", config, docs)
    pipeline_cfg = PipelineConfig.from_dict(config, base_dir=pipe_dir)
    reg = cli_main.setup_framework()
    result = Pipeline(config=pipeline_cfg, registry=reg).run(export=True, visualize=False)

    pipe_reloaded = Atomizer.load_json(Path(result.metadata["corpus_file"]))
    pipe_ids = _assert_unique_ids_and_valid_links(pipe_reloaded)
    assert pipe_ids["A"].isdisjoint(pipe_ids["B"])
    assert len(sem.get_theme_texts(pipe_reloaded)) == 2
    pipe_theme_nodes = [
        n for n in result.analyses["semantic"].data["nodes"] if n["type"] == "theme"
    ]
    assert len(pipe_theme_nodes) == 2
    assert len({n["id"] for n in pipe_theme_nodes}) == 2


@pytest.mark.parametrize("strategy", ["legacy", "hierarchical", "hybrid", "semantic"])
def test_multidoc_naming_strategies_preserve_distinct_ids_through_json_roundtrip(
    tmp_path, strategy
):
    doc_a = tmp_path / "a.txt"
    doc_b = tmp_path / "b.txt"
    content = "## Shared Heading\n\nFirst sentence here.\n"
    doc_a.write_text(content, encoding="utf-8")
    doc_b.write_text(content, encoding="utf-8")

    cfg = PipelineConfig.from_dict(
        {
            "project": {"name": f"strat-{strategy}"},
            "naming": {"strategy": strategy},
            "corpus": {
                "documents": [
                    {"id": "A", "source": "a.txt", "title": "A"},
                    {"id": "B", "source": "b.txt", "title": "B"},
                ]
            },
        },
        base_dir=tmp_path,
    )
    reg = cli_main.setup_framework()
    result = Pipeline(config=cfg, registry=reg).run(export=True, visualize=False)
    reloaded = Atomizer.load_json(Path(result.metadata["corpus_file"]))

    doc_ids = _assert_unique_ids_and_valid_links(reloaded)
    assert doc_ids["A"].isdisjoint(doc_ids["B"])
    assert len(SemanticAnalysis().get_theme_texts(reloaded)) == 2


@pytest.mark.parametrize(
    ("pattern", "historical_name", "newer_name", "fmt"),
    [
        (
            "report_{module}_{timestamp:.4}.{ext}",
            "report_semantic_2024.json",
            "report_semantic_2025.json", "%Y%m%d",
        ),
        (
            "report_{module}_{timestamp:>20}.{ext}",
            "report_semantic_     20240229T130705.json",
            "report_semantic_     20240301T130705.json", "%Y%m%dT%H%M%S%z",
        ),
        (
            "report_{module}_{timestamp}.{ext}",
            "report_semantic_20260120.json",
            "report_semantic_20260125.json", "%Y%m%d",
        ),
        (
            "{module}-{project}-{timestamp}.{ext}",
            "semantic-demo-2020-01-02.json",
            "semantic-demo-2020-01-05.json", "%Y-%m-%d",
        ),
    ],
)
def test_cmd_visualize_resolves_historical_custom_output_naming_pattern(
    tmp_path, monkeypatch, pattern, historical_name, newer_name, fmt
):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "demo",
        {
            "project": {"name": "demo", "version": "1.0.0"},
            "output_naming": {"pattern": pattern, "timestamp_format": fmt},
            "visualization": {
                "adapters": [{"type": "force_graph", "analysis": "semantic"}]
            },
        },
        {},
    )
    processed_dir = project_dir / "data" / "processed"
    processed_dir.mkdir(parents=True)

    older = processed_dir / historical_name
    older.write_text(
        json.dumps(
            {
                "module": "semantic",
                "nodes": [{"id": "T1", "label": "HISTORICAL_OLDER"}],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    os.utime(older, (1_700_000_000, 1_700_000_000))

    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    for invalid in ("notes", "20260230", "2026-02-30", "20260101", "2026-01-01"):
        if ".4}" in pattern and invalid.startswith("2026"):
            continue
        if (fmt == "%Y%m%d" and invalid == "20260101") or (fmt == "%Y-%m-%d" and invalid == "2026-01-01"):
            continue
        decoy = processed_dir / pattern.format(module="semantic", project="demo", timestamp=invalid, ext="json")
        decoy.write_text("{}")
        os.utime(decoy, (1_800_000_000, 1_800_000_000))

    (processed_dir / "semantic_data.json").write_text("{}")
    # Single historical export from an earlier date resolves and renders
    assert cli_main.cmd_visualize(argparse.Namespace(project="demo")) == 0
    out_html = project_dir / "visualizations" / "semantic_force_graph.html"
    assert "HISTORICAL_OLDER" in out_html.read_text(encoding="utf-8")

    # Adding a newer historical export selects the newer file
    newer = processed_dir / newer_name
    newer.write_text(
        json.dumps(
            {
                "module": "semantic",
                "nodes": [{"id": "T1", "label": "HISTORICAL_NEWER"}],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    os.utime(newer, (1_700_000_100, 1_700_000_100))

    assert cli_main.cmd_visualize(argparse.Namespace(project="demo")) == 0
    rendered = out_html.read_text(encoding="utf-8")
    assert "HISTORICAL_NEWER" in rendered
    assert "HISTORICAL_OLDER" not in rendered


def test_output_data_dir_consistent_across_staged_cli_and_pipeline_run(
    tmp_path, monkeypatch
):
    projects_root = tmp_path / "projects"
    config = {
        "project": {"name": "DataDirProj", "version": "1.0.0"},
        "naming": {"strategy": "hybrid"},
        "corpus": {
            "documents": [
                {"id": "A", "source": "docs/a.txt", "title": "Alpha"},
                {"id": "B", "source": "docs/b.txt", "title": "Beta"},
            ]
        },
        "domain": {"profile": "base"},
        "analysis": {"pipelines": [{"module": "semantic"}]},
        "visualization": {
            "adapters": [{"type": "force_graph", "analysis": "semantic"}]
        },
        "output": {"data_dir": "custom/data"},
    }
    docs = {
        "a.txt": "# Opening\n\nClear rhetoric builds shared understanding.\n",
        "b.txt": "# Closing\n\nShared understanding strengthens clear rhetoric.\n",
    }

    # Staged CLI: atomize -> analyze -> visualize
    staged_dir = _write_project(projects_root / "staged-data-dir", config, docs)
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    assert cli_main.cmd_atomize(argparse.Namespace(project="staged-data-dir")) == 0
    expected_raw = staged_dir / "custom" / "data" / "raw" / "staged-data-dir_atomized.json"
    assert expected_raw.exists()
    assert not (staged_dir / "data").exists()

    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="staged-data-dir", module="semantic")
        )
        == 0
    )
    expected_processed_dir = staged_dir / "custom" / "data" / "processed"
    assert len(list(expected_processed_dir.glob("*.json"))) == 1

    assert cli_main.cmd_visualize(argparse.Namespace(project="staged-data-dir")) == 0
    expected_viz = staged_dir / "custom" / "visualizations" / "semantic_force_graph.html"
    assert expected_viz.exists()
    assert not (staged_dir / "visualizations").exists()

    # Pipeline.run uses the exact same resolved raw, processed, and visualization directories
    run_dir = _write_project(projects_root / "run-data-dir", config, docs)
    cfg = PipelineConfig.from_dict(config, base_dir=run_dir)
    reg = cli_main.setup_framework()
    result = Pipeline(config=cfg, registry=reg).run(export=True, visualize=True)

    assert Path(result.metadata["corpus_file"]).parent == run_dir / "custom" / "data" / "raw"
    assert Path(result.metadata["exported_files"]["semantic"]).parent == (
        run_dir / "custom" / "data" / "processed"
    )
    assert result.visualizations["semantic_force_graph"].parent == (
        run_dir / "custom" / "visualizations"
    )

    # Interop: standalone analyze -p and visualize -p work directly on Pipeline.run outputs
    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="run-data-dir", module="semantic")
        )
        == 0
    )
    assert cli_main.cmd_visualize(argparse.Namespace(project="run-data-dir")) == 0
    assert (run_dir / "custom" / "visualizations" / "semantic_force_graph.html").exists()


def test_cmd_analyze_project_prefers_newer_corpus_export(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "dir-name",
        {
            "project": {"name": "ConfiguredName", "version": "1.0.0"},
            "corpus": {
                "documents": [{"id": "D1", "source": "docs/a.txt", "title": "One"}]
            },
            "domain": {"profile": "base"},
            "analysis": {"pipelines": [{"module": "semantic"}]},
            "output": {"data_dir": "custom"},
        },
        {"a.txt": "# One\n\nAlpha sentence.\n"},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    # First write directory-named corpus via atomize -p
    assert cli_main.cmd_atomize(argparse.Namespace(project="dir-name")) == 0
    dir_corpus = project_dir / "custom" / "raw" / "dir-name_atomized.json"
    os.utime(dir_corpus, (1_700_000_000, 1_700_000_000))

    # Then write a newer project-named corpus (as Pipeline.run does) with two themes
    two_theme_src = project_dir / "docs" / "b.txt"
    two_theme_src.write_text("# First\n\nAlpha.\n\n## Second\n\nBeta.\n", encoding="utf-8")
    newer_corpus = Atomizer().atomize_corpus(
        name="ConfiguredName",
        document_configs=[{"id": "D2", "source": str(two_theme_src), "title": "Two"}],
    )
    proj_corpus = project_dir / "custom" / "raw" / "ConfiguredName_atomized.json"
    Atomizer().export_json(newer_corpus, proj_corpus)
    os.utime(proj_corpus, (1_700_000_100, 1_700_000_100))

    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="dir-name", module="semantic")
        )
        == 0
    )
    payload = json.loads(
        (project_dir / "custom" / "processed" / "semantic_data.json").read_text(
            encoding="utf-8"
        )
    )
    theme_nodes = [n for n in payload["nodes"] if n["type"] == "theme"]
    assert len(theme_nodes) == 2


def test_default_output_naming_pattern_unchanged_and_roundtrips(tmp_path, monkeypatch):
    from datetime import datetime as real_datetime
    import framework.core.naming as naming_mod
    from framework.core.naming import OutputNamingConfig

    cfg_obj = OutputNamingConfig()
    assert cfg_obj.pattern == "{project}_{module}_{descriptor}_{version}_{timestamp}.{ext}"
    assert cfg_obj.timestamp_format == "%Y%m%d"

    def _freeze(year, month, day, hour=1, minute=2, second=3):
        class FrozenDatetime(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return real_datetime(year, month, day, hour, minute, second, 45, tzinfo=tz)

        return FrozenDatetime

    cfg = PipelineConfig.from_dict(
        {"project": {"name": "demo"}, "naming": {"strategy": "hybrid"}},
        base_dir=tmp_path,
    )
    monkeypatch.setattr(naming_mod, "datetime", _freeze(2026, 3, 5))
    written = cfg.resolved_processed_dir / cfg.get_output_filename("semantic")
    written.parent.mkdir(parents=True, exist_ok=True)
    written.write_text("{}", encoding="utf-8")

    monkeypatch.setattr(naming_mod, "datetime", _freeze(2026, 3, 17, 11, 12, 13))
    found = cli_main._resolve_analysis_data_path(
        cfg.resolved_processed_dir, "semantic", cfg, tmp_path
    )
    assert found == written


_R433_CUSTOM = "{module}-{project}-{timestamp}.{ext}"
_R433_FORMATS = [
    ("default", None, "%Y%m%d"),
    ("custom_date", _R433_CUSTOM, "%Y%m%d"),
    ("empty_zone", _R433_CUSTOM, "%Y%m%dT%H%M%S%z"),
    ("nested_by_module", "{module}/{project}-{timestamp}.{ext}", "%Y%m%d"),
    ("nested_by_date", "{timestamp}/{module}-{project}.{ext}", "%Y%m%d"),
    ("slash_in_date", "{module}/{timestamp}/{project}.{ext}", "%Y/%m/%d"),
    ("no_pad_day", _R433_CUSTOM, "%Y-%-m-%-d"),
    ("epoch_seconds", _R433_CUSTOM, "%s"),
    ("day_of_year", _R433_CUSTOM, "%Y%j"),
    ("iso_week", _R433_CUSTOM, "%G-W%V"),
    ("iso_week_and_day", _R433_CUSTOM, "%G-W%V-%u"),
    ("weekday_name", _R433_CUSTOM, "%a-%Y%m%d"),
    ("microseconds", _R433_CUSTOM, "%Y%m%d%H%M%S%f"),
    ("date_alias", _R433_CUSTOM, "%F"),
    ("time_only", _R433_CUSTOM, "%H%M%S"),
]

_PROBE_PATTERN = "{project}_{module}_{descriptor}_{version}_%s.{ext}"
_PROBE_FORMATS = [
    (f"{fmt}_{spec or 'plain'}", _PROBE_PATTERN % (f"{{timestamp{spec}}}"), fmt)
    for fmt in ("%Y%m%d", "%Y%m%d_%H%M%S", "%d%m%Y")
    for spec in ("", ":>20", ":<20", ":^20", ":.4", ":.8", ":>10.4", ":*>20", ":.3")
]


@pytest.mark.parametrize(
    ("label", "pattern", "fmt"),
    _R433_FORMATS + _PROBE_FORMATS,
    ids=[case[0] for case in (_R433_FORMATS + _PROBE_FORMATS)],
)
def test_output_naming_config_either_reads_back_or_refuses_on_load(
    tmp_path, monkeypatch, label, pattern, fmt
):
    from datetime import datetime as real_datetime
    import framework.core.naming as naming_mod

    naming_dict = {"timestamp_format": fmt}
    if pattern is not None:
        naming_dict["pattern"] = pattern
    raw_cfg = {
        "project": {"name": "demo"},
        "output_naming": naming_dict,
        "naming": {"strategy": "hybrid"},
    }

    try:
        PipelineConfig.from_dict(raw_cfg, base_dir=tmp_path)
    except ValueError as exc:
        msg = str(exc)
        assert "pattern" in msg and "timestamp_format" in msg
        return

    def _freeze(year, month, day, hour=1, minute=2, second=3):
        class FrozenDatetime(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return real_datetime(year, month, day, hour, minute, second, 45, tzinfo=tz)

        return FrozenDatetime

    for write_date in ((2026, 3, 5, 1, 2, 3), (2024, 2, 29, 13, 14, 15)):
        run_dir = tmp_path / f"{write_date[0]}-{write_date[1]}-{write_date[2]}"
        run_cfg = PipelineConfig.from_dict(raw_cfg, base_dir=run_dir)
        monkeypatch.setattr(naming_mod, "datetime", _freeze(*write_date))
        rel_name = run_cfg.get_output_filename("semantic")
        assert run_cfg.output_naming.matches_export(
            rel_name, run_cfg.project_name, "semantic", run_cfg.version
        )
        written = run_cfg.resolved_processed_dir / rel_name
        written.parent.mkdir(parents=True, exist_ok=True)
        written.write_text("{}", encoding="utf-8")

        monkeypatch.setattr(naming_mod, "datetime", _freeze(2026, 3, 17, 11, 12, 13))
        found = cli_main._resolve_analysis_data_path(
            run_cfg.resolved_processed_dir, "semantic", run_cfg, run_dir
        )
        assert found == written, f"{label}: failed to resolve {rel_name}"


@pytest.mark.parametrize(
    ("pattern", "fmt"),
    [
        ("{module}/{timestamp}/{project}.{ext}", "%Y/%m/%d"),
        ("{module}-{project}-{timestamp}.{ext}", "%G-W%V"),
        ("{project}_{module}_{descriptor}_{version}_{timestamp:*>20}.{ext}", "%Y%m%d"),
        ("{project}_{module}_{descriptor}_{version}_{timestamp:.3}.{ext}", "%Y%m%d"),
        ("{project}_{module}_{descriptor}_{version}_{timestamp:.4}.{ext}", "%d%m%Y"),
        ("{project}_{module}_{descriptor}_{version}_{timestamp:>10.4}.{ext}", "%d%m%Y"),
    ],
)
def test_unreadable_output_naming_config_refused_with_field_names(tmp_path, pattern, fmt):
    from framework.core.naming import OutputNaming, OutputNamingConfig

    with pytest.raises(ValueError) as exc_cfg:
        OutputNamingConfig(pattern=pattern, timestamp_format=fmt)
    assert "pattern" in str(exc_cfg.value) and "timestamp_format" in str(exc_cfg.value)

    with pytest.raises(ValueError) as exc_dict:
        OutputNamingConfig.from_dict({"pattern": pattern, "timestamp_format": fmt})
    assert "pattern" in str(exc_dict.value) and "timestamp_format" in str(exc_dict.value)

    with pytest.raises(ValueError) as exc_pipe:
        PipelineConfig.from_dict(
            {
                "project": {"name": "demo"},
                "output_naming": {"pattern": pattern, "timestamp_format": fmt},
            },
            base_dir=tmp_path,
        )
    assert "pattern" in str(exc_pipe.value) and "timestamp_format" in str(exc_pipe.value)

    yaml_path = tmp_path / "project.yaml"
    yaml_path.write_text(
        yaml.safe_dump(
            {
                "project": {"name": "demo"},
                "output_naming": {"pattern": pattern, "timestamp_format": fmt},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as exc_yaml:
        PipelineConfig.from_yaml(yaml_path)
    assert "pattern" in str(exc_yaml.value) and "timestamp_format" in str(exc_yaml.value)

    # Direct mutation followed by OutputNaming() is also refused
    mutated = OutputNamingConfig()
    mutated.pattern = pattern
    mutated.timestamp_format = fmt
    with pytest.raises(ValueError) as exc_mut:
        OutputNaming(mutated)
    assert "pattern" in str(exc_mut.value) and "timestamp_format" in str(exc_mut.value)


def test_resolve_analysis_data_path_selects_v1_despite_newer_v2_and_wrong_descriptor(
    tmp_path,
):
    """Regression for thread 5121857493: default ontological pattern must match descriptor & version."""
    cfg = PipelineConfig.from_dict(
        {
            "project": {"name": "demo", "version": "v1"},
            "naming": {"strategy": "hybrid"},
        },
        base_dir=tmp_path,
    )
    v1_file = tmp_path / "demo_semantic_theme-network_v1_20260120.json"
    v2_file = tmp_path / "demo_semantic_theme-network_v2_20260120.json"
    wrong_desc_file = tmp_path / "demo_semantic_term-clusters_v1_20260120.json"
    for mtime, path in (
        (1_700_000_000, v1_file),
        (1_700_000_001, v2_file),
        (1_700_000_002, wrong_desc_file),
    ):
        path.write_text("{}", encoding="utf-8")
        os.utime(path, (mtime, mtime))

    assert cli_main._resolve_analysis_data_path(tmp_path, "semantic", cfg) == v1_file

    # Without a matching v1 export, newer v2 and wrong-descriptor exports are never selected
    v1_file.unlink()
    assert cli_main._resolve_analysis_data_path(tmp_path, "semantic", cfg) is None


def test_resolve_analysis_data_path_skips_corrupt_newest_export(tmp_path, monkeypatch):
    """Regression for Sourcery 5121857508: corrupt newest JSON falls back to older valid export."""
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "corrupt-proj",
        {
            "project": {"name": "corrupt-proj", "version": "v1"},
            "naming": {"strategy": "hybrid"},
            "visualization": {
                "adapters": [{"type": "force_graph", "analysis": "semantic"}]
            },
        },
        {},
    )
    processed_dir = project_dir / "data" / "processed"
    processed_dir.mkdir(parents=True)

    older_valid = processed_dir / "corrupt-proj_semantic_theme-network_v1_20260120.json"
    newer_corrupt = processed_dir / "corrupt-proj_semantic_theme-network_v1_20260125.json"
    older_valid.write_text(
        json.dumps(
            {
                "module": "semantic",
                "nodes": [{"id": "T1", "label": "OLDER_VALID_MARKER"}],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    newer_corrupt.write_text('{"module": "semantic", "nodes": [', encoding="utf-8")
    os.utime(older_valid, (1_700_000_000, 1_700_000_000))
    os.utime(newer_corrupt, (1_700_000_100, 1_700_000_100))

    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)
    assert cli_main.cmd_visualize(argparse.Namespace(project="corrupt-proj")) == 0
    html = (project_dir / "visualizations" / "semantic_force_graph.html").read_text(
        encoding="utf-8"
    )
    assert "OLDER_VALID_MARKER" in html

    # When only the corrupt export exists, visualize skips cleanly without crashing
    older_valid.unlink()
    (project_dir / "visualizations" / "semantic_force_graph.html").unlink()
    assert cli_main.cmd_visualize(argparse.Namespace(project="corrupt-proj")) == 0
    assert not (project_dir / "visualizations" / "semantic_force_graph.html").exists()


@pytest.mark.parametrize(
    "bad_pattern",
    [
        "/tmp/escape_{module}_{timestamp}.{ext}",
        "../../escape_{module}_{timestamp}.{ext}",
        "{module}/../../escape_{timestamp}.{ext}",
        r"sub\escape_{timestamp}.{ext}",
        "{project}_{module}_{timestamp:>10000000}.{ext}",
        "{project:>99999999}_{module}_{timestamp}.{ext}",
        "{project:.99999999}_{module}_{timestamp}.{ext}",
        "{project.__class__}_{module}_{timestamp}.{ext}",
    ],
)
def test_output_naming_rejects_path_escape_and_excessive_format_widths(
    tmp_path, bad_pattern
):
    """Regressions for Sourcery 5121857485 (output containment) & 5121857489 (format width bounds)."""
    from framework.core.naming import OutputNamingConfig

    with pytest.raises(ValueError) as exc:
        OutputNamingConfig(pattern=bad_pattern)
    assert "pattern" in str(exc.value) and "timestamp_format" in str(exc.value)

    with pytest.raises(ValueError):
        PipelineConfig.from_dict(
            {
                "project": {"name": "demo"},
                "output_naming": {"pattern": bad_pattern},
            },
            base_dir=tmp_path,
        )


def test_cmd_analyze_project_rejects_traversal_project_name_for_raw_corpus(
    tmp_path, monkeypatch
):
    """Regression for Sourcery 5121857488: project.name cannot read outside raw_dir."""
    outside_corpus = tmp_path / "outside_atomized.json"
    outside_corpus.write_text(
        json.dumps({"metadata": {"title": "Secret"}, "themes": []}),
        encoding="utf-8",
    )
    projects_root = tmp_path / "projects"
    _write_project(
        projects_root / "escape-proj",
        {
            "project": {"name": "../../../outside", "version": "1.0.0"},
            "corpus": {
                "documents": [{"id": "D1", "source": "docs/a.txt", "title": "A"}]
            },
            "analysis": {"pipelines": [{"module": "semantic"}]},
        },
        {"a.txt": "# One\n\nSafe sentence.\n"},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_analyze_project(
        argparse.Namespace(project="escape-proj", module="semantic")
    )
    assert rc == 1


def test_cmd_analyze_project_rejects_symlink_escape_in_processed_dir(
    tmp_path, monkeypatch
):
    """Regression for Sourcery 5121857485: symlink inside processed_dir cannot write outside."""
    outside_dir = tmp_path / "outside_target"
    outside_dir.mkdir()
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "symlink-proj",
        {
            "project": {"name": "symlink-proj", "version": "1.0.0"},
            "output_naming": {"pattern": "{module}/{project}-{timestamp}.{ext}"},
            "corpus": {
                "documents": [{"id": "D1", "source": "docs/a.txt", "title": "A"}]
            },
            "analysis": {"pipelines": [{"module": "semantic"}]},
        },
        {"a.txt": "# One\n\nClear rhetorical structure.\n"},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)
    assert cli_main.cmd_atomize(argparse.Namespace(project="symlink-proj")) == 0

    processed_dir = project_dir / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    (processed_dir / "semantic").symlink_to(outside_dir)

    rc = cli_main.cmd_analyze_project(
        argparse.Namespace(project="symlink-proj", module="semantic")
    )
    assert rc == 1
    assert list(outside_dir.iterdir()) == []


def test_atomic_json_export_preserves_prior_file_on_interrupted_write(
    tmp_path, monkeypatch
):
    """Regression for Sourcery 5121857498: interrupted JSON write leaves prior export intact."""
    import framework.core.atomizer as atomizer_mod

    target = tmp_path / "existing.json"
    original_payload = {"status": "prior-good-data"}
    target.write_text(json.dumps(original_payload), encoding="utf-8")

    def _boom(obj, fp, **kwargs):
        fp.write('{"partial": ')
        raise RuntimeError("simulated interruption")

    monkeypatch.setattr(atomizer_mod.json, "dump", _boom)

    with pytest.raises(RuntimeError, match="simulated interruption"):
        atomizer_mod.write_json_atomic(target, {"status": "new-data"})

    assert json.loads(target.read_text(encoding="utf-8")) == original_payload
    assert list(tmp_path.glob("*.tmp")) == []


def test_concurrent_atomize_corpus_preserves_unique_ids(tmp_path):
    """Regression for Sourcery 5121857502: concurrent atomize_corpus on shared Atomizer."""
    from concurrent.futures import ThreadPoolExecutor

    doc_a = tmp_path / "a.txt"
    doc_b = tmp_path / "b.txt"
    text = "## Alpha\n\nFirst sentence here. Second sentence here.\n\n## Beta\n\nThird sentence here.\n"
    doc_a.write_text(text, encoding="utf-8")
    doc_b.write_text(text, encoding="utf-8")

    atomizer = Atomizer()
    configs = [
        {"id": "A", "source": str(doc_a), "title": "A"},
        {"id": "B", "source": str(doc_b), "title": "B"},
    ]

    def _run(_idx: int):
        return atomizer.atomize_corpus(name=f"run-{_idx}", document_configs=configs)

    with ThreadPoolExecutor(max_workers=2) as pool:
        corpora = list(pool.map(_run, range(6)))

    for corpus in corpora:
        doc_ids = _assert_unique_ids_and_valid_links(corpus)
        assert doc_ids["A"].isdisjoint(doc_ids["B"])


def test_duplicate_document_ids_rejected_in_atomize_and_cli(tmp_path, monkeypatch):
    """Regression for Sourcery 5121857505: duplicate document IDs must be rejected."""
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "dup-doc-proj",
        {
            "project": {"name": "DupDoc", "version": "1.0.0"},
            "corpus": {
                "documents": [
                    {"id": "SAME_ID", "source": "docs/a.txt", "title": "First"},
                    {"id": "SAME_ID", "source": "docs/b.txt", "title": "Second"},
                ]
            },
        },
        {
            "a.txt": "# First\n\nSentence one.\n",
            "b.txt": "# Second\n\nSentence two.\n",
        },
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    rc = cli_main.cmd_atomize(argparse.Namespace(project="dup-doc-proj"))
    assert rc == 1
    assert not (project_dir / "data" / "raw" / "dup-doc-proj_atomized.json").exists()

    with pytest.raises(ValueError, match="Duplicate document ID"):
        Atomizer().atomize_corpus(
            name="DupDoc",
            document_configs=[
                {"id": "DOC002", "source": str(project_dir / "docs" / "a.txt")},
                {"source": str(project_dir / "docs" / "b.txt")},
            ],
        )


def test_duplicate_module_entries_rejected_in_analyze_and_pipeline(
    tmp_path, monkeypatch
):
    """Regression for Sourcery 5121857507: duplicate analysis.pipelines modules must be rejected."""
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "dup-mod-proj",
        {
            "project": {"name": "DupMod", "version": "1.0.0"},
            "corpus": {
                "documents": [{"id": "D1", "source": "docs/a.txt", "title": "A"}]
            },
            "domain": {"profile": "base"},
            "analysis": {
                "pipelines": [
                    {"module": "semantic", "config": {"similarity_threshold": 0.2}},
                    {"module": "semantic", "config": {"similarity_threshold": 0.5}},
                ]
            },
        },
        {"a.txt": "# One\n\nClear rhetorical structure.\n"},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    assert cli_main.cmd_atomize(argparse.Namespace(project="dup-mod-proj")) == 0
    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="dup-mod-proj", module="semantic")
        )
        == 1
    )
    assert (
        cli_main.cmd_analyze_project(
            argparse.Namespace(project="dup-mod-proj", module=None)
        )
        == 1
    )
    assert list((project_dir / "data" / "processed").glob("*.json")) == []

    cfg = PipelineConfig.from_yaml(project_dir / "project.yaml")
    reg = cli_main.setup_framework()
    with pytest.raises(ValueError, match="Duplicate analysis module"):
        Pipeline(config=cfg, registry=reg).run(export=False, visualize=False)


def test_single_document_language_override_preserved_across_json_roundtrip(
    tmp_path, monkeypatch
):
    """Regression for Sourcery 5121857510: single-doc language & metadata survive export/load."""
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "single-lang",
        {
            "project": {"name": "SingleLang", "version": "1.0.0"},
            "corpus": {
                "documents": [
                    {
                        "id": "FR_DOC",
                        "source": "docs/fr.txt",
                        "title": "French Essay",
                        "language": "fr",
                    }
                ]
            },
        },
        {"fr.txt": "# Titre\n\nBonjour le monde.\n"},
    )
    monkeypatch.setattr(cli_main, "get_projects_dir", lambda: projects_root)

    assert cli_main.cmd_atomize(argparse.Namespace(project="single-lang")) == 0
    atomized_path = project_dir / "data" / "raw" / "single-lang_atomized.json"
    raw_json = json.loads(atomized_path.read_text(encoding="utf-8"))
    assert "metadata" in raw_json and "themes" in raw_json
    assert raw_json["metadata"]["language"] == "fr"
    assert raw_json["metadata"]["document_id"] == "FR_DOC"

    reloaded = Atomizer.load_json(atomized_path)
    assert len(reloaded.documents) == 1
    assert reloaded.documents[0].id == "FR_DOC"
    assert reloaded.documents[0].language == "fr"
    assert reloaded.documents[0].script is not None
