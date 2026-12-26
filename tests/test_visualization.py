"""Every adapter renders, and the navigation bar points at files that exist."""

import json
import re

import pytest

from framework import visualization  # noqa: F401  (registers the adapters)
from framework.core.ontology import AnalysisOutput
from framework.core.registry import registry
from framework.visualization.base import script_json
from framework.visualization.cross_linking import CrossVizLinker

# (analysis, adapter), in the order of the navigation bar
VIEWS = [
    ("semantic", "force_graph"),
    ("temporal", "sankey"),
    ("sentiment", "sentiment_chart"),
    ("entity", "entity_browser"),
    ("evaluation", "evaluation_dashboard"),
]


@pytest.mark.parametrize("analysis, adapter", VIEWS)
def test_adapter_renders_with_navigation(tmp_path, analysis, adapter):
    output = AnalysisOutput(module_name=analysis, data={}, metadata={})
    path = tmp_path / f"{analysis}_{adapter}.html"

    registry.create_adapter(adapter).generate(output, path, {})

    page = path.read_text(encoding="utf-8")
    hrefs = re.findall(r'href="\./([^"]+\.html)"', page)
    assert hrefs == [f"{a}_{v}.html" for a, v in VIEWS]
    active = re.findall(r'class="nav-item nav-item-active"\s+data-viz="(\w+)"', page)
    assert active == [analysis]


def test_linking_script_uses_the_same_file_names():
    script = CrossVizLinker.get_linking_js()

    match = re.search(r"const vizFiles = (\{.*?\});", script)
    assert json.loads(match.group(1)) == CrossVizLinker.VIZ_TYPES


def test_navigation_lists_only_the_pages_being_written(tmp_path):
    adapter = registry.create_adapter("force_graph")
    adapter.available_pages = {"semantic_force_graph.html", "temporal_sankey.html"}
    path = tmp_path / "semantic_force_graph.html"

    adapter.generate(AnalysisOutput(module_name="semantic", data={}), path, {})

    hrefs = re.findall(r'href="\./([^"]+\.html)"', path.read_text(encoding="utf-8"))
    assert hrefs == ["semantic_force_graph.html", "temporal_sankey.html"]


def test_script_data_cannot_close_its_script_block():
    data = {"text": "</script><script>alert(1)</script><!--"}

    embedded = script_json(data)

    assert "<" not in embedded
    assert json.loads(embedded) == data


def test_adapter_page_escapes_analysed_text(tmp_path):
    text = "</script><script>alert(1)</script>"
    data = {"nodes": [{"id": "T1", "name": text}], "links": []}
    path = tmp_path / "semantic_force_graph.html"

    registry.create_adapter("force_graph").generate(
        AnalysisOutput(module_name="semantic", data=data), path, {}
    )

    assert text not in path.read_text(encoding="utf-8")
