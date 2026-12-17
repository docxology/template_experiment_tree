# An interface companion to the frozen experiment tree

The numbered sections form the standalone technical companion. The original exemplar under top-level `manuscript/` remains the source for the living-record manuscript.

## Render and validate

Use a frozen project commit and a separate,
prepared checkout of [Template at ce983dbf5f0b](https://github.com/docxology/template/tree/ce983dbf5f0bb7cca7cd0f012ccb6be9e36a2775).
Prepare its locked Python environment and PDF tools using the
[Template setup guide](https://github.com/docxology/template/blob/ce983dbf5f0bb7cca7cd0f012ccb6be9e36a2775/docs/guides/startup-and-setup.md).

From the project checkout, stage just the technical companion in a physical
directory named `template_experiment_tree`. Template otherwise gives the
canonical top-level `manuscript/` precedence.

```sh
projection="$(mktemp -d)"
SOURCE="$projection/template_experiment_tree"
mkdir -p "$SOURCE"
revision="$(git rev-parse HEAD)"
epoch="$(git show -s --format=%ct "$revision")"
git archive "$revision" docs/manuscript | tar -xf - -C "$SOURCE"
git -C "$SOURCE" init -q
git -C "$SOURCE" add docs/manuscript
GIT_AUTHOR_DATE="$epoch +0000" GIT_COMMITTER_DATE="$epoch +0000" \
  git -C "$SOURCE" -c core.hooksPath=/dev/null \
  -c user.name='Manuscript projection' -c user.email='projection@example.invalid' \
  commit -qm 'Stage frozen manuscript source'
test "$(git -C "$SOURCE" rev-parse HEAD:docs/manuscript)" = \
  "$(git rev-parse "$revision:docs/manuscript")"
export SOURCE_DATE_EPOCH="$epoch"
```

Run these commands from the prepared Template checkout using a fresh
registration path.

```sh
mkdir -p projects/working
ln -s "$SOURCE" "projects/working/template_experiment_tree"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "working/template_experiment_tree"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "working/template_experiment_tree"
```

Open the combined PDF in `output/pdf/` under the technical companion projection. Read
`output/reports/validation_report.md` and `output/reports/rendered_provenance.json`
alongside it.
