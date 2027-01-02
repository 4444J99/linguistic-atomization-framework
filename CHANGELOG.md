# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- `lingframe atomize -p` and `Atomizer.atomize_corpus()` now combine every document in a multi-document project into one corpus JSON with corpus-wide unique atom IDs and consistent parent/back-reference links across all naming strategies instead of overwriting earlier documents or colliding IDs
- `lingframe atomize -p`, `lingframe analyze -p`, `lingframe visualize -p`, and `lingframe run -p` now resolve `output.data_dir` and subdirectory overrides consistently via `PipelineConfig`, align on configured `output_naming.pattern` (including historical exports) and legacy analysis filenames, and preserve module config on `analyze --module`
- `scripts/verify_installed_artifact.sh` resolves its `/tmp` work folder so the installed-artifact check matches the report path on macOS
- `lingframe visualize` and `lingframe run --visualize` crashed with `TypeError` in every visualization adapter; pages now render with the cross-view navigation bar, and its links match the generated file names

### Added

- Platinum Sprint: CI/CD workflow, standardized badge row, ADR documentation
- Initial CHANGELOG following Keep a Changelog format
- Header-verified Project Gutenberg texts: Pope's Odyssey (#3160), Conington's prose Aeneid (#73488), Longfellow's Purgatorio and Paradiso (#1002, #1003) and Kafka's Der Prozess in German (#69327) (#58)

## [1.0.1] - 2026-10-06

Housekeeping release. No code behaviour changes.

### Changed

- Repository cleaned: third-party and personal material removed from the
  repository and its history (a third-party manuscript and its derived
  analysis outputs, third-party PDFs, and chat-log dumps).
- Provenance notices added: per-corpus provenance in the README and a new
  `corpus/NOTICE.md` recording the licence terms of the bundled corpus texts.
- Packaging scoped to an explicit allow-list of project data, so the wheel
  and sdist ship only framework code, domain/schema files, notebook
  templates and the MET4MORFOSES sample project.
- The v1.0.0 release and tag were withdrawn and are superseded by this
  release.

## [0.1.0] - 2026-02-11

### Added

- Initial public release as part of the organvm eight-organ system
- Core project structure and documentation
- README with portfolio-quality documentation

[Unreleased]: https://github.com/organvm-i-theoria/linguistic-atomization-framework/compare/v0.1.0...HEAD
[1.0.1]: https://github.com/4444J99/linguistic-atomization-framework/releases/tag/v1.0.1
[0.1.0]: https://github.com/organvm-i-theoria/linguistic-atomization-framework/releases/tag/v0.1.0
