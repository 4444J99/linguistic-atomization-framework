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

from framework.core.atomizer import Atomizer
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


def test_staged_cli_roundtrip_hybrid_multidoc_and_module_config(tmp_path, monkeypatch):
    projects_root = tmp_path / "projects"
    project_dir = _write_project(
        projects_root / "hybrid-roundtrip",
        {
            "project": {"name": "HybridRoundtrip", "version": "1.0.0"},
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

    processed_files = list((project_dir / "data" / "processed").glob("*.json"))
    assert len(processed_files) == 1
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
