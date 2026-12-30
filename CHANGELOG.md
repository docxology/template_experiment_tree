# Changelog

All notable changes to `template_experiment_tree` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). New development
versions use calendar dates.

## [Unreleased]

## [2026.12.30] (planned)

### Changed

- Use a calendar version for the standalone development draft. The experiment
  records and the original export revision remain unchanged.
- Enable PDF and HTML for the technical companion and document how to
  reproduce both formats from the same source tree.

### Fixed

- Record the manuscript validator’s executable bit in the standalone publication
  inventory and check tracked file modes alongside content hashes.
- `./run.sh` selects the locked development dependencies so the coverage gate runs on a fresh checkout.
- Contributor and backlog links now point to the shared Template guides.

## [0.2.0] - 2026-12-26

### Added

- Adopted the docxology public-repository standard documentation surfaces: guides, API reference index, verification record, compliance profile, and manuscript metadata.
- Aligned package, citation, changelog, and manuscript metadata at version `0.2.0`.
