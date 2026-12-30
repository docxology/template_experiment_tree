# Versioning and releases

The standalone package uses calendar versions in `YYYY.MM.DD` format, with
an optional numeric revision for another version on the same day.
`2026.12.30` is an unpublished development draft. The previous `0.2.0`
entry in the [changelog](../../CHANGELOG.md) documents earlier work.

Keep the package version, lockfile, citation metadata, both manuscript
configurations and the newest planned or released changelog heading aligned.
An unpublished draft has no release date or assigned DOI. Retain the export’s
original source revision when refreshing standalone file inventories.

Before release, regenerate derived documentation, run
[the verification checks](../verification.md) and add the release notes
under `docs/releases/`. Only tag with maintainer authorization. Never move
or delete an existing tag or DOI.
