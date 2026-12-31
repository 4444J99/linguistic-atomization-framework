# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**LingFrame** - A linguistic atomization framework that transforms text into hierarchical structures (theme → paragraph → sentence → word → letter) and runs specialized analysis pipelines generating interactive visualizations.

The framework supports:
- Multiple naming strategies (legacy, hierarchical, semantic, UUID, hybrid)
- Semantic project categorization
- Domain-specific analysis (military, literary, technical, etc.)
- Pluggable analysis modules and visualization adapters

## Build & Run Commands

```bash
# Setup environment and install package
python3 -m venv new_venv
source new_venv/bin/activate
pip install -e .
python -m spacy download en_core_web_sm  # or en_core_web_trf for better accuracy
```

### Quick Start (No Technical Knowledge Required)

```bash
# Simple CLI - analyze any document instantly
lingframe analyze essay.pdf           # Opens HTML report in browser
lingframe analyze essay.pdf -o out.html  # Save to specific location
lingframe quick essay.pdf             # Quick console summary

# Web Interface - upload and analyze in browser
python run_web.py
# Then open http://localhost:8501
```

### Project-Based Analysis (Advanced)

```bash
# CLI Commands
./new_venv/bin/python lingframe.py list-projects
./new_venv/bin/python lingframe.py list-categories
./new_venv/bin/python lingframe.py list-modules

# Run full pipeline for a project
./new_venv/bin/python lingframe.py run -p literary-analysis/MET4MORFOSES --visualize --verbose

# Individual pipeline stages
./new_venv/bin/python lingframe.py atomize -p literary-analysis/MET4MORFOSES
./new_venv/bin/python lingframe.py analyze -p literary-analysis/MET4MORFOSES
./new_venv/bin/python lingframe.py visualize -p literary-analysis/MET4MORFOSES

# Migrate project to ontological naming
./new_venv/bin/python lingframe.py migrate --project <name> --category <category> --naming hybrid

# View visualizations (requires local server for CORS)
python3 -m http.server 8000
# Then open http://localhost:8000/projects/literary-analysis/MET4MORFOSES/visualizations/
```

## Architecture

### Directory Structure
```
linguistic-atomization-framework/
├── framework/
│   ├── core/           # Core components
│   │   ├── naming.py   # Ontological naming system
│   │   ├── ontology.py # Data structures (Atom, Corpus, etc.)
│   │   ├── atomizer.py # Text atomization engine
│   │   ├── pipeline.py # Analysis orchestration
│   │   └── registry.py # Component registry
│   ├── analysis/       # Analysis modules
│   ├── visualization/  # Visualization adapters
│   ├── output/         # Output formatters (narrative reports)
│   ├── domains/        # Domain profiles (military, base)
│   └── schemas/        # Atomization schemas (default.yaml)
├── app/                # Streamlit web interface
│   ├── streamlit_app.py     # Main web entry point
│   └── components/          # UI components
├── cli/                # CLI entry point
│   ├── main.py         # Full CLI with all commands
│   └── simple.py       # Simple one-command interface
├── templates/          # HTML report templates
├── projects/
│   ├── .categories.yaml
│   └── literary-analysis/
│       └── MET4MORFOSES/
├── lingframe.py        # Main CLI script
└── run_web.py          # Web app launcher
```

### Naming Strategies
- **legacy**: Flat IDs (T001, P0001, S00001) - backward compatible
- **hierarchical**: Parent-child paths (T001.P001.S001)
- **semantic**: Content-derived slugs (military-town.para-1)
- **uuid**: Globally unique identifiers (T_abc12345)
- **hybrid**: Counter + semantic (T001:military-town.P001.S001)

### Analysis Modules
- `semantic`: TF-IDF based theme network analysis
- `temporal`: Verb tense flow and timeline analysis
- `sentiment`: VADER + domain lexicon sentiment analysis
- `entity`: Named entity recognition (spaCy + regex fallback)

### Visualization Adapters
- `force_graph`: D3.js force-directed semantic network
- `sankey`: Plotly.js Sankey diagram for temporal flow
- `sentiment_chart`: Chart.js sentiment visualization
- `entity_browser`: Interactive entity browser

## Important Patterns

**Ontological Naming**: Configured in `project.yaml`:
```yaml
naming:
  strategy: hybrid  # or legacy, hierarchical, semantic, uuid
```

**Domain Profiles**: Located in `framework/domains/<domain>/`:
- `lexicon.yaml`: Sentiment scoring terms
- `patterns.yaml`: Entity recognition patterns

**Output File Naming**: Pattern `{project}_{module}_{descriptor}_{version}_{timestamp}.json`
- Example: `met4morfoses_semantic_theme-network_1.0.0_20260120.json`

**CORS Issue**: Opening HTML files directly (`file://`) causes fetch failures. Always serve via HTTP server.

## Data Schema

### Atomized JSON (Hybrid Naming)
```json
{
  "metadata": {"total_themes": 178, "total_sentences": 2804, ...},
  "themes": [
    {
      "id": "T001:section-title",
      "paragraphs": [
        {
          "id": "T001:section-title.P001",
          "sentences": [
            {
              "id": "T001:section-title.P001.S001",
              "words": [{"id": "T001:section-title.P001.S001.W001", ...}]
            }
          ]
        }
      ]
    }
  ]
}
```

### Project Configuration (project.yaml)
```yaml
project:
  name: "my-project"
  version: "1.0.0"

naming:
  strategy: hybrid

corpus:
  documents:
    - source: "docs/document.pdf"
      title: "Document Title"

domain:
  profile: military

analysis:
  pipelines:
    - module: semantic
    - module: temporal
    - module: sentiment
    - module: entity

visualization:
  adapters:
    - type: force_graph
      analysis: semantic
```

<!-- ORGANVM:AUTO:START -->
If `.conductor/active-handoff.md` exists, read it before any work.
Generated system context is in `docs/organvm-context.md`. Read it when you need it.
If it has a Session Review Protocol, follow that before ending a session that changed files.
It is refreshed by `organvm context sync --write`. *Last synced: 2026-04-14T21:31:47Z*
<!-- ORGANVM:AUTO:END -->











## ⚡ Conductor OS Integration
This repository is a managed component of the ORGANVM meta-workspace.
- **Orchestration:** Use `conductor patch` for system status and work queue.
- **Lifecycle:** Follow the `FRAME -> SHAPE -> BUILD -> PROVE` workflow.
- **Governance:** Promotions are managed via `conductor wip promote`.
- **Intelligence:** Conductor MCP tools are available for routing and mission synthesis.
## Content Policy

- Do not commit third-party manuscripts, books, theses or other documents still under copyright, or
  anything containing another person's contact details. A public-domain text is allowed as corpus only
  when its source and public-domain status have been checked and recorded in `corpus/NOTICE.md` and
  `corpus/corpus_index.yaml`. Do not commit chat transcripts, saved chat pages, or IDE/agent session
  logs (`.specstory/`, `.history/`).
- Corpus provenance and licences are recorded in `corpus/NOTICE.md`; do not describe the corpus as
  entirely public domain.
- Packaged project data under `projects/` is an explicit allow-list in `pyproject.toml`.
