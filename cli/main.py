#!/usr/bin/env python3
"""
CLI Main Entry Point - Command-line interface for the framework.

Usage:
    lingframe quick tests/fixtures/sample_rhetoric.txt
    lingframe analyze tests/fixtures/sample_rhetoric.txt -o report.html
    lingframe run --project literary-analysis/MET4MORFOSES
    lingframe atomize --project literary-analysis/MET4MORFOSES
    lingframe analyze --project literary-analysis/MET4MORFOSES --module semantic
    lingframe visualize --project literary-analysis/MET4MORFOSES
    lingframe list-modules
    lingframe list-projects
    lingframe migrate --project my-essay-collection --category literary-analysis --naming hybrid
"""

from __future__ import annotations

import argparse
import copy
import glob
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

try:
    from framework import __version__ as FRAMEWORK_VERSION
except ImportError:
    FRAMEWORK_VERSION = "1.0.1"


def get_framework_root() -> Path:
    """Get the framework root directory."""
    return Path(__file__).resolve().parent.parent


def get_projects_dir() -> Path:
    """Get the projects directory (installed package or source checkout).

    Prefer the installed ``projects`` package location so wheel installs work.
    Fall back to the repository-root ``projects/`` directory for source checkouts.
    """
    try:
        import projects as projects_pkg

        pkg_dir = Path(projects_pkg.__file__).resolve().parent
        if pkg_dir.is_dir():
            return pkg_dir
    except ImportError:
        pass
    return get_framework_root() / "projects"


def load_categories() -> Dict[str, Any]:
    """Load project categories configuration."""
    categories_path = get_projects_dir() / ".categories.yaml"
    if not categories_path.exists():
        return {"categories": {}, "aliases": {}, "default_category": "literary-analysis"}

    try:
        import yaml
        with open(categories_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except ImportError:
        return {"categories": {}, "aliases": {}, "default_category": "literary-analysis"}


def resolve_category(category: str) -> str:
    """Resolve category alias to full category name."""
    cats = load_categories()
    aliases = cats.get("aliases", {})
    return aliases.get(category, category)


def find_project_path(project_name: str) -> Optional[Path]:
    """
    Find project directory, checking both flat and category-based structures.

    Args:
        project_name: Project name or category/project path

    Returns:
        Path to project directory or None if not found
    """
    projects_dir = get_projects_dir()

    # Check if it's a category/project path
    if "/" in project_name:
        parts = project_name.split("/", 1)
        category = resolve_category(parts[0])
        proj_name = parts[1]
        project_path = projects_dir / category / proj_name
        if project_path.exists() and (project_path / "project.yaml").exists():
            return project_path

    # Check flat structure first
    flat_path = projects_dir / project_name
    if flat_path.exists() and (flat_path / "project.yaml").exists():
        return flat_path

    # Search in category directories
    for category_dir in projects_dir.iterdir():
        if category_dir.is_dir() and not category_dir.name.startswith("."):
            project_path = category_dir / project_name
            if project_path.exists() and (project_path / "project.yaml").exists():
                return project_path

    return None


def load_project_config(project_name: str) -> Tuple[dict, Path]:
    """
    Load project configuration from YAML.

    Args:
        project_name: Project name or category/project path

    Returns:
        Tuple of (config dict, project directory path)
    """
    try:
        import yaml
    except ImportError:
        print("Error: PyYAML is required. Run: pip install pyyaml")
        sys.exit(1)

    project_dir = find_project_path(project_name)
    if project_dir is None:
        print(f"Error: Project not found: {project_name}")
        print("Use 'lingframe list-projects' to see available projects.")
        sys.exit(1)

    config_path = project_dir / "project.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f), project_dir


def get_project_dir(project_name: str) -> Path:
    """Get project directory path (for backward compatibility)."""
    project_dir = find_project_path(project_name)
    if project_dir is None:
        # Fall back to legacy flat structure
        return get_projects_dir() / project_name
    return project_dir


def setup_framework():
    """Initialize framework and register components."""
    # Add framework to path
    framework_root = get_framework_root()
    sys.path.insert(0, str(framework_root))

    # Import and setup
    from framework.core import registry
    from framework.domains import DOMAINS_DIR

    # Discover domains
    registry.discover_domains(DOMAINS_DIR)

    # Importing these packages registers the analysis modules and adapters.
    from framework import analysis, visualization  # noqa: F401

    return registry


def cmd_run(args: argparse.Namespace) -> int:
    """Run complete pipeline for a project."""
    print(f"Running pipeline for project: {args.project}")
    print("=" * 60)

    config, project_dir = load_project_config(args.project)
    reg = setup_framework()

    from framework.core import Pipeline, PipelineConfig

    # Create pipeline config
    pipeline_config = PipelineConfig.from_dict(config, base_dir=project_dir)

    # Run pipeline
    pipeline = Pipeline(config=pipeline_config, registry=reg)
    result = pipeline.run(
        export=True,
        visualize=args.visualize,
        verbose=args.verbose,
    )

    print("\nPipeline completed!")
    print(f"  Duration: {result.duration_seconds:.2f}s")
    print(f"  Analyses: {list(result.analyses.keys())}")

    if result.visualizations:
        print(f"  Visualizations: {list(result.visualizations.keys())}")

    return 0


def _is_valid_json_export(path: Path) -> bool:
    """Return True when path is a readable JSON object export."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return isinstance(data, dict)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False


def _select_newest_valid_export(candidates: list[Path]) -> Optional[Path]:
    """Select the newest candidate containing valid JSON, skipping corrupt exports."""
    ordered = sorted(
        candidates,
        key=lambda p: (p.stat().st_mtime_ns, p.name),
        reverse=True,
    )
    for path in ordered:
        if _is_valid_json_export(path):
            return path
    return None


def _resolve_analysis_data_path(
    processed_dir: Path,
    analysis_name: str,
    pipeline_config: Any,
    project_dir: Optional[Path] = None,
) -> Optional[Path]:
    """Locate the most recent valid exported JSON file for an analysis module."""
    from framework.core.naming import OntologicalNaming, resolve_contained_path

    processed_resolved = processed_dir.resolve()
    candidates: list[Path] = []
    seen: set[Path] = set()

    def _add(path: Path) -> None:
        try:
            resolved = path.resolve()
        except OSError:
            return
        if not resolved.is_relative_to(processed_resolved):
            return
        if path.is_file() and resolved not in seen:
            seen.add(resolved)
            candidates.append(path)

    try:
        expected_path = resolve_contained_path(
            processed_dir,
            pipeline_config.get_output_filename(analysis_name),
            allow_subdirs=True,
        )
    except ValueError:
        expected_path = None
    if expected_path is not None:
        _add(expected_path)

    uses_configured_naming = bool(
        pipeline_config.uses_ontological_naming or pipeline_config.output_naming_config
    )

    if uses_configured_naming:
        project_names = [pipeline_config.project_name]
        if project_dir is not None and project_dir.name not in project_names:
            project_names.append(project_dir.name)
        for name in project_names:
            pattern = pipeline_config.get_output_glob_pattern(
                analysis_name, project_name=name
            )
            for match in processed_dir.glob(pattern):
                try:
                    rel = match.relative_to(processed_dir).as_posix()
                except ValueError:
                    continue
                if pipeline_config.output_naming.matches_export(
                    rel, name, analysis_name, pipeline_config.version
                ):
                    _add(match)

        best = _select_newest_valid_export(candidates)
        if best is not None:
            return best

        # Fall back to the flat legacy export only when no valid configured export exists.
        legacy_candidates: list[Path] = []
        legacy_path = processed_dir / f"{analysis_name}_data.json"
        if legacy_path.is_file():
            try:
                if legacy_path.resolve().is_relative_to(processed_resolved):
                    legacy_candidates.append(legacy_path)
            except OSError:
                pass
        return _select_newest_valid_export(legacy_candidates)

    # Legacy naming mode: prefer {analysis_name}_data.json, then dated legacy suffix exports.
    best = _select_newest_valid_export(candidates)
    if best is not None:
        return best

    slugs = {OntologicalNaming.slug_from_text(pipeline_config.project_name, 20)}
    if project_dir is not None:
        slugs.add(OntologicalNaming.slug_from_text(project_dir.name, 20))
    for slug in slugs:
        prefix = f"{slug}_{analysis_name}_"
        for match in processed_dir.glob(f"{glob.escape(prefix)}*.json"):
            if pipeline_config.output_naming.ends_with_timestamp(match.stem[len(prefix):]):
                _add(match)

    return _select_newest_valid_export(candidates)


def cmd_atomize(args: argparse.Namespace) -> int:
    """Atomize documents for a project."""
    print(f"Atomizing documents for project: {args.project}")
    print("=" * 60)

    config, project_dir = load_project_config(args.project)
    reg = setup_framework()

    from framework.core import Atomizer, AtomizationSchema, PipelineConfig
    from framework.core.naming import resolve_contained_path
    from framework.core.ontology import AtomLevel

    pipeline_config = PipelineConfig.from_dict(config, base_dir=project_dir)
    docs_config = pipeline_config.corpus_config.get("documents", [])
    if not docs_config:
        print("Error: No documents configured under corpus.documents in project.yaml.")
        return 1

    # Resolve configured schema (copy registered instance before mutating naming)
    schema_name = pipeline_config.atomization_schema
    registered_schema = reg.get_schema(schema_name)
    schema = (
        copy.deepcopy(registered_schema)
        if registered_schema is not None
        else AtomizationSchema.default()
    )

    if pipeline_config.naming_strategy != "legacy":
        schema.naming_strategy = pipeline_config.naming_strategy
        if pipeline_config.naming_config:
            schema.naming_config = pipeline_config.naming_config
        print(f"  Using naming strategy: {pipeline_config.naming_strategy}")

    atomizer = Atomizer(schema)

    for doc_config in docs_config:
        print(f"\nAtomizing: {doc_config['source']}")

    try:
        corpus = atomizer.atomize_corpus(
            name=pipeline_config.project_name,
            document_configs=docs_config,
        )
    except ValueError as e:
        print(f"Error: {e}")
        return 1

    output_dir = pipeline_config.resolved_raw_dir
    # Use project directory name (not full path) for output filename
    project_name = project_dir.name
    try:
        output_path = resolve_contained_path(
            output_dir, f"{project_name}_atomized.json", allow_subdirs=False
        )
    except ValueError as e:
        print(f"Error: Invalid corpus output path: {e}")
        return 1

    atomizer.export_json(corpus, output_path)
    print(f"\nExported: {output_path}")
    print(f"  Documents: {corpus.total_documents}")
    print(f"  Themes: {corpus.count_atoms(AtomLevel.THEME)}")
    print(f"  Paragraphs: {corpus.count_atoms(AtomLevel.PARAGRAPH)}")
    print(f"  Sentences: {corpus.count_atoms(AtomLevel.SENTENCE)}")
    print(f"  Words: {corpus.count_atoms(AtomLevel.WORD)}")

    return 0


def cmd_analyze_router(args: argparse.Namespace) -> int:
    """
    Route analyze command to simple or advanced mode based on arguments.

    Simple mode: lingframe analyze essay.pdf
    Advanced mode: lingframe analyze --project my-project
    """
    # If a file is provided (positional argument), use simple mode
    if args.file:
        from .simple import cmd_analyze as simple_analyze
        return simple_analyze(args)

    # If --project is provided, use advanced mode
    if args.project:
        return cmd_analyze_project(args)

    # Neither provided - show help
    print("Error: Provide either a file to analyze or use --project for advanced mode.")
    print()
    print("Examples:")
    print("  lingframe analyze essay.pdf        # Simple mode: analyze a file")
    print("  lingframe analyze -p my-project    # Advanced mode: use project config")
    return 1


def cmd_analyze_project(args: argparse.Namespace) -> int:
    """Run analysis modules for a project (advanced mode)."""
    print(f"Running analysis for project: {args.project}")
    print("=" * 60)

    config, project_dir = load_project_config(args.project)
    reg = setup_framework()

    from framework.core import Atomizer, PipelineConfig
    from framework.core.atomizer import write_json_atomic
    from framework.core.naming import resolve_contained_path

    pipeline_config = PipelineConfig.from_dict(config, base_dir=project_dir)

    # Load newest available atomized corpus (directory-named or configured project name)
    raw_dir = pipeline_config.resolved_raw_dir
    project_name = project_dir.name
    try:
        default_corpus_path = resolve_contained_path(
            raw_dir, f"{project_name}_atomized.json", allow_subdirs=False
        )
    except ValueError as e:
        print(f"Error: Invalid project directory name for corpus lookup: {e}")
        return 1
    candidate_corpus_paths = [default_corpus_path]
    try:
        alt_corpus_path = resolve_contained_path(
            raw_dir, f"{pipeline_config.project_name}_atomized.json", allow_subdirs=False
        )
    except ValueError as e:
        print(f"Error: Invalid configured project.name for corpus lookup: {e}")
        return 1
    if alt_corpus_path != default_corpus_path:
        candidate_corpus_paths.append(alt_corpus_path)

    existing_corpus_paths = [p for p in candidate_corpus_paths if p.is_file()]
    if not existing_corpus_paths:
        print(f"Error: Atomized corpus not found: {default_corpus_path}")
        print("Run 'lingframe atomize' first.")
        return 1

    corpus_path = max(existing_corpus_paths, key=lambda p: (p.stat().st_mtime_ns, p.name))

    corpus = Atomizer.load_json(corpus_path)
    print(f"Loaded corpus: {corpus.name}")

    # Load domain profile
    domain_name = config.get("domain", {}).get("profile")
    domain = reg.get_domain(domain_name) if domain_name else None
    if domain:
        print(f"Using domain: {domain.name}")

    # Get modules to run, preserving project.yaml module config when --module is set
    configured_pipelines = config.get("analysis", {}).get("pipelines", [])
    if args.module:
        matched = [p for p in configured_pipelines if p.get("module") == args.module]
        modules_to_run = matched if matched else [{"module": args.module, "config": {}}]
    else:
        modules_to_run = configured_pipelines

    seen_modules: set[str] = set()
    duplicate_modules: list[str] = []
    for module_entry in modules_to_run:
        mod_name = module_entry.get("module")
        if not mod_name:
            continue
        if mod_name in seen_modules and mod_name not in duplicate_modules:
            duplicate_modules.append(mod_name)
        seen_modules.add(mod_name)
    if duplicate_modules:
        print(
            "Error: Duplicate analysis module entries in analysis.pipelines: "
            f"{', '.join(duplicate_modules)}"
        )
        return 1

    # Run analyses
    processed_dir = pipeline_config.resolved_processed_dir
    processed_dir.mkdir(parents=True, exist_ok=True)

    for module_entry in modules_to_run:
        module_name = module_entry.get("module")
        if not module_name:
            continue
        module_config = module_entry.get("config", {})

        print(f"\nRunning: {module_name}")

        try:
            output_filename = pipeline_config.get_output_filename(module_name)
            output_path = resolve_contained_path(
                processed_dir, output_filename, allow_subdirs=True
            )
            module = reg.create_analysis(module_name)
            output = module.analyze(corpus, domain, module_config)

            # Export using the project's configured naming convention atomically
            write_json_atomic(output_path, output.to_dict(), indent=2)

            print(f"  Exported: {output_path}")

        except (KeyError, ValueError) as e:
            print(f"  Error: {e}")
            if isinstance(e, ValueError):
                return 1

    return 0


def cmd_visualize(args: argparse.Namespace) -> int:
    """Generate visualizations for a project."""
    print(f"Generating visualizations for project: {args.project}")
    print("=" * 60)

    config, project_dir = load_project_config(args.project)
    reg = setup_framework()

    from framework.core import PipelineConfig
    from framework.core.ontology import AnalysisOutput

    pipeline_config = PipelineConfig.from_dict(config, base_dir=project_dir)

    processed_dir = pipeline_config.resolved_processed_dir
    viz_dir = pipeline_config.resolved_visualizations_dir
    viz_dir.mkdir(parents=True, exist_ok=True)

    # Get adapters to run
    adapters_config = config.get("visualization", {}).get("adapters", [])
    registered_adapters = set(reg.list_adapters())

    resolved_paths: Dict[str, Optional[Path]] = {}
    for adapter_config in adapters_config:
        analysis_name = adapter_config.get("analysis")
        if analysis_name and analysis_name not in resolved_paths:
            resolved_paths[analysis_name] = _resolve_analysis_data_path(
                processed_dir, analysis_name, pipeline_config, project_dir=project_dir
            )

    pages = {
        f"{c.get('analysis')}_{c.get('type')}.html"
        for c in adapters_config
        if c.get("type") in registered_adapters
        and c.get("analysis")
        and resolved_paths.get(c["analysis"]) is not None
    }

    for adapter_config in adapters_config:
        adapter_type = adapter_config.get("type")
        analysis_name = adapter_config.get("analysis")
        viz_config = adapter_config.get("config", {})

        if not adapter_type or not analysis_name:
            continue

        # Load analysis data (supports both ontological and legacy filenames)
        analysis_path = resolved_paths.get(analysis_name)
        if analysis_path is None:
            expected = processed_dir / pipeline_config.get_output_filename(analysis_name)
            print(f"Skipping {adapter_type}: analysis data not found ({expected})")
            continue

        try:
            with open(analysis_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("Analysis export must be a JSON object")
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as e:
            print(f"Skipping {adapter_type}: unreadable analysis data ({analysis_path}: {e})")
            continue

        analysis = AnalysisOutput(
            module_name=data.get("module", analysis_name),
            data=data,
            metadata=data.get("metadata", {}),
        )

        print(f"\nGenerating: {adapter_type} for {analysis_name}")

        try:
            adapter = reg.create_adapter(adapter_type)
            adapter.available_pages = pages
            output_path = viz_dir / f"{analysis_name}_{adapter_type}.html"
            adapter.generate(analysis, output_path, viz_config)
            print(f"  Created: {output_path}")

        except KeyError as e:
            print(f"  Error: {e}")

    return 0


def cmd_list_modules(args: argparse.Namespace) -> int:
    """List available modules and adapters."""
    reg = setup_framework()

    summary = reg.summary()

    print("Available Analysis Modules:")
    for name in summary["analysis_modules"]:
        print(f"  - {name}")

    print("\nAvailable Visualization Adapters:")
    for name in summary["visualization_adapters"]:
        print(f"  - {name}")

    print("\nAvailable Domain Profiles:")
    for name in summary["domain_profiles"]:
        print(f"  - {name}")

    print("\nAvailable Schemas:")
    for name in summary["schemas"]:
        print(f"  - {name}")

    return 0


def cmd_list_projects(args: argparse.Namespace) -> int:
    """List available projects."""
    projects_dir = get_projects_dir()
    categories = load_categories().get("categories", {})

    print("Available Projects:")
    print()

    # First, list flat projects (not in categories)
    flat_projects = []
    for project_path in projects_dir.iterdir():
        if project_path.is_dir() and (project_path / "project.yaml").exists():
            flat_projects.append(project_path.name)

    if flat_projects:
        print("  [Uncategorized]")
        for name in sorted(flat_projects):
            print(f"    - {name}")
        print()

    # Then list category-based projects
    for category_name in sorted(categories.keys()):
        category_dir = projects_dir / category_name
        if not category_dir.exists():
            continue

        category_projects = []
        for project_path in category_dir.iterdir():
            if project_path.is_dir() and (project_path / "project.yaml").exists():
                category_projects.append(project_path.name)

        if category_projects:
            desc = categories.get(category_name, {}).get("description", "")
            print(f"  [{category_name}] {desc}")
            for name in sorted(category_projects):
                print(f"    - {category_name}/{name}")
            print()

    return 0


def cmd_list_categories(args: argparse.Namespace) -> int:
    """List available project categories."""
    categories_data = load_categories()
    categories = categories_data.get("categories", {})
    aliases = categories_data.get("aliases", {})

    print("Available Categories:")
    print()

    for name, info in sorted(categories.items()):
        desc = info.get("description", "")
        domains = info.get("domains", [])
        print(f"  {name}")
        if desc:
            print(f"    Description: {desc}")
        if domains:
            print(f"    Domains: {', '.join(domains[:5])}{'...' if len(domains) > 5 else ''}")
        print()

    if aliases:
        print("Aliases:")
        for alias, full_name in sorted(aliases.items()):
            print(f"  {alias} -> {full_name}")

    return 0


def cmd_migrate(args: argparse.Namespace) -> int:
    """Migrate existing project to ontological naming."""
    print(f"Migrating project: {args.project}")
    print("=" * 60)

    try:
        import yaml
    except ImportError:
        print("Error: PyYAML is required. Run: pip install pyyaml")
        return 1

    projects_dir = get_projects_dir()
    source_dir = find_project_path(args.project)

    if source_dir is None:
        print(f"Error: Project not found: {args.project}")
        return 1

    # Determine target category and name
    category = resolve_category(args.category) if args.category else None
    new_name = args.new_name or source_dir.name

    # Shorten name if requested
    if args.shorten:
        # Remove common suffixes and convert to shorter form
        new_name = re.sub(r'-of-the-|-of-|-the-', '-', new_name)
        new_name = re.sub(r'^the-', '', new_name)
        new_name = new_name.strip('-')

    # Determine target directory
    if category:
        target_dir = projects_dir / category / new_name
    else:
        target_dir = projects_dir / new_name

    print(f"  Source: {source_dir}")
    print(f"  Target: {target_dir}")
    print(f"  Naming strategy: {args.naming}")

    if target_dir.exists() and target_dir != source_dir:
        print(f"Error: Target directory already exists: {target_dir}")
        return 1

    # Load and update project config
    config_path = source_dir / "project.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Update naming configuration
    if "naming" not in config:
        config["naming"] = {}
    config["naming"]["strategy"] = args.naming

    # Update project name if changed
    if new_name != source_dir.name:
        if "project" not in config:
            config["project"] = {}
        config["project"]["name"] = new_name

    # Add migration metadata
    if "metadata" not in config:
        config["metadata"] = {}
    config["metadata"]["migrated_from"] = str(source_dir.name)
    config["metadata"]["migrated_at"] = datetime.now().isoformat()
    config["metadata"]["naming_strategy"] = args.naming

    if args.dry_run:
        print("\n[DRY RUN] Would perform the following changes:")
        print(f"  - Move {source_dir} -> {target_dir}")
        print(f"  - Update project.yaml with naming.strategy = {args.naming}")
        if args.re_atomize:
            print("  - Re-atomize documents with new naming")
        return 0

    # Create category directory if needed
    if category:
        (projects_dir / category).mkdir(parents=True, exist_ok=True)

    # Move or copy project
    if target_dir != source_dir:
        print(f"\nMoving project to {target_dir}...")
        shutil.move(str(source_dir), str(target_dir))
    else:
        print("\nUpdating project in place...")

    # Write updated config
    config_path = target_dir / "project.yaml"
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    print(f"  Updated: {config_path}")

    # Re-atomize if requested
    if args.re_atomize:
        print("\nRe-atomizing with new naming strategy...")
        # Use the project name that lingframe commands expect
        if category:
            project_ref = f"{category}/{new_name}"
        else:
            project_ref = new_name

        # Call atomize command
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "cli.main", "atomize", "-p", project_ref],
            cwd=get_framework_root(),
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"  Warning: Re-atomization failed: {result.stderr}")
        else:
            print("  Re-atomization complete")

    print("\nMigration complete!")
    if category:
        print(f"  New project path: {category}/{new_name}")
    else:
        print(f"  New project path: {new_name}")

    return 0


def cmd_init_notebooks(args: argparse.Namespace) -> int:
    """Initialize Jupyter notebooks for a project or target directory."""
    target = getattr(args, "dir", None)
    if target:
        notebooks_dir = Path(target).expanduser().resolve()
        print(f"Initializing notebooks in: {notebooks_dir}")
    elif args.project:
        print(f"Initializing notebooks for project: {args.project}")
        project_dir = find_project_path(args.project)
        if project_dir is None:
            print(f"Error: Project not found: {args.project}")
            return 1
        notebooks_dir = project_dir / "notebooks"
    else:
        print("Error: provide --project or --dir")
        return 1

    print("=" * 60)

    # Import notebook templates
    from framework.notebooks import TEMPLATES_DIR, AVAILABLE_TEMPLATES

    # Create notebooks directory
    notebooks_dir.mkdir(parents=True, exist_ok=True)

    # Copy templates
    copied = []
    skipped = []

    for template_name in AVAILABLE_TEMPLATES:
        source = TEMPLATES_DIR / template_name
        dest = notebooks_dir / template_name

        if dest.exists() and not args.force:
            skipped.append(template_name)
            continue

        if source.exists():
            shutil.copy2(source, dest)
            copied.append(template_name)
            print(f"  Created: {dest}")

    if skipped:
        print(f"\nSkipped (already exist): {', '.join(skipped)}")
        print("  Use --force to overwrite")

    print(f"\n✅ Notebooks initialized: {notebooks_dir}")
    print("\nAvailable notebooks:")
    for name in AVAILABLE_TEMPLATES:
        print(f"  - {name}")

    print("\nTo use:")
    print(f"  cd {notebooks_dir}")
    print("  jupyter notebook")

    return 0


def cmd_simple_analyze(args: argparse.Namespace) -> int:
    """Simple analyze command - analyze a file directly without project setup."""
    from .simple import cmd_analyze as simple_analyze
    return simple_analyze(args)


def cmd_quick_analyze(args: argparse.Namespace) -> int:
    """Quick analyze command - console summary without full report."""
    from .simple import cmd_quick
    return cmd_quick(args)


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="lingframe",
        description="Linguistic Analysis Framework CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Quick Start (no setup required):
  lingframe analyze essay.pdf           Analyze document and open report
  lingframe quick essay.pdf             Quick console summary

Project-based Analysis (advanced):
  lingframe run -p my-project           Run full pipeline
  lingframe list-projects               Show available projects

For more info: lingframe <command> --help
        """,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {FRAMEWORK_VERSION}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ==========================================================================
    # SIMPLE COMMANDS (for non-technical users)
    # ==========================================================================

    # analyze command (simple mode - file input)
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a document (simple mode: file, advanced mode: --project)",
        description="""
Analyze a document's rhetorical structure and generate a report.

SIMPLE MODE (file input):
  lingframe analyze essay.pdf
  lingframe analyze essay.pdf -o report.html

ADVANCED MODE (project-based):
  lingframe analyze --project my-project
  lingframe analyze --project my-project --module semantic
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    analyze_parser.add_argument(
        "file",
        nargs="?",
        help="Document to analyze (PDF, TXT, MD, DOCX) - simple mode"
    )
    analyze_parser.add_argument(
        "--project", "-p",
        help="Project name (advanced mode)"
    )
    analyze_parser.add_argument(
        "--module", "-m",
        help="Specific analysis module to run (advanced mode)"
    )
    analyze_parser.add_argument(
        "-o", "--output",
        help="Output file path (simple mode)"
    )
    analyze_parser.add_argument(
        "-t", "--title",
        help="Document title (simple mode)"
    )
    analyze_parser.add_argument(
        "--json",
        action="store_true",
        help="Export raw analysis data as JSON (simple mode)"
    )
    analyze_parser.add_argument(
        "--no-open",
        action="store_true",
        help="Don't open report in browser (simple mode)"
    )
    analyze_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed progress"
    )
    analyze_parser.set_defaults(func=cmd_analyze_router)

    # quick command (console-only summary)
    quick_parser = subparsers.add_parser(
        "quick",
        help="Quick analysis - console summary only, no report file",
        description="Get a quick console summary of your document's rhetorical "
                    "strengths and weaknesses without generating a full report.",
    )
    quick_parser.add_argument(
        "file",
        help="Document to analyze"
    )
    quick_parser.add_argument(
        "-t", "--title",
        help="Document title"
    )
    quick_parser.set_defaults(func=cmd_quick_analyze)

    # ==========================================================================
    # PROJECT-BASED COMMANDS (for advanced users)
    # ==========================================================================

    # run command
    run_parser = subparsers.add_parser("run", help="Run complete pipeline for a project")
    run_parser.add_argument("--project", "-p", required=True, help="Project name")
    run_parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    run_parser.add_argument("--visualize", action="store_true", help="Generate visualizations")
    run_parser.set_defaults(func=cmd_run)

    # atomize command
    atomize_parser = subparsers.add_parser("atomize", help="Atomize documents for a project")
    atomize_parser.add_argument("--project", "-p", required=True, help="Project name")
    atomize_parser.set_defaults(func=cmd_atomize)

    # visualize command
    viz_parser = subparsers.add_parser("visualize", help="Generate visualizations")
    viz_parser.add_argument("--project", "-p", required=True, help="Project name")
    viz_parser.set_defaults(func=cmd_visualize)

    # list-modules command
    list_parser = subparsers.add_parser("list-modules", help="List available modules")
    list_parser.set_defaults(func=cmd_list_modules)

    # list-projects command
    projects_parser = subparsers.add_parser("list-projects", help="List available projects")
    projects_parser.set_defaults(func=cmd_list_projects)

    # list-categories command
    categories_parser = subparsers.add_parser("list-categories", help="List project categories")
    categories_parser.set_defaults(func=cmd_list_categories)

    # migrate command
    migrate_parser = subparsers.add_parser(
        "migrate",
        help="Migrate project to ontological naming",
        description="Migrate an existing project to use ontological naming and/or move to a category."
    )
    migrate_parser.add_argument(
        "--project", "-p",
        required=True,
        help="Project name to migrate"
    )
    migrate_parser.add_argument(
        "--category", "-c",
        help="Target category (e.g., literary-analysis)"
    )
    migrate_parser.add_argument(
        "--naming", "-n",
        choices=["legacy", "hierarchical", "semantic", "uuid", "hybrid"],
        default="hybrid",
        help="Naming strategy (default: hybrid)"
    )
    migrate_parser.add_argument(
        "--new-name",
        help="New project name (optional)"
    )
    migrate_parser.add_argument(
        "--shorten",
        action="store_true",
        help="Automatically shorten project name (e.g., the-letters-of-the-war -> letters-war)"
    )
    migrate_parser.add_argument(
        "--re-atomize",
        action="store_true",
        help="Re-atomize documents with new naming strategy"
    )
    migrate_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making changes"
    )
    migrate_parser.set_defaults(func=cmd_migrate)

    # init-notebooks command
    notebooks_parser = subparsers.add_parser(
        "init-notebooks",
        help="Initialize Jupyter notebooks for a project",
        description="Copy notebook templates to a project's notebooks/ directory."
    )
    notebooks_parser.add_argument(
        "--project", "-p",
        help="Project name (copies templates into the project's notebooks/ directory)"
    )
    notebooks_parser.add_argument(
        "--dir", "-d",
        help="Target directory for notebook templates (alternative to --project)"
    )
    notebooks_parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Overwrite existing notebooks"
    )
    notebooks_parser.set_defaults(func=cmd_init_notebooks)

    return parser


def main() -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
