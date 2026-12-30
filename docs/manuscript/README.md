# An interface companion to the frozen experiment tree

The numbered sections form the standalone technical companion. The original exemplar under top-level `manuscript/` remains the source for the living-record manuscript.

## Render and validate

Use a frozen project commit and a separate,
prepared checkout of [Template at 5b3b6a1a2776](https://github.com/docxology/template/tree/5b3b6a1a2776081ba4a51c85a334b9bd4b985b96).
Prepare its locked Python environment and PDF tools using the
[Template setup guide](https://github.com/docxology/template/blob/5b3b6a1a2776081ba4a51c85a334b9bd4b985b96/docs/guides/startup-and-setup.md).

Run the following from a clean standalone checkout. Set `TEMPLATE_ROOT` to
the absolute path of the prepared Template checkout. The command stages
only the committed companion because Template would otherwise choose the
top-level `manuscript/` first. Use a fresh destination for each build.

```sh
set -eu
: "${TEMPLATE_ROOT:?Set TEMPLATE_ROOT to the pinned Template checkout}"
test "$(git -C "$TEMPLATE_ROOT" rev-parse HEAD)" = 5b3b6a1a2776081ba4a51c85a334b9bd4b985b96
project=working/template_experiment_tree
destination="$TEMPLATE_ROOT/projects/$project"
mkdir -p "$TEMPLATE_ROOT/projects/working"
mkdir "$destination"
revision="$(git rev-parse HEAD)"
export SOURCE_DATE_EPOCH="$(git show -s --format=%ct "$revision")"
git archive --output="$destination/companion.tar" "$revision" docs/manuscript
tar -xf "$destination/companion.tar" -C "$destination"
cd "$TEMPLATE_ROOT"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "$project" --skip-manuscript-hydration
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "$project"
```

The four companion sections are complete Markdown. Skipping hydration
keeps the separate experiment record out of this build. In the staged
project, open the combined PDF under `output/pdf/` and the HTML edition
at `output/web/index.html`. Check `output/reports/validation_report.md`
and `output/reports/rendered_provenance.json` alongside them.
