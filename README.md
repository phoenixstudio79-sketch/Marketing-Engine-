# School Tools Pinterest Engine

Standalone School Tools-only Pinterest content engine. No DailyCulture content, project selector, or game templates are included.

## Dry run

`pip install -r requirements.txt`

`python main.py --mode dry-run --count 5`

Images and metadata are written to `output/schooltools/`.

## Current safeguards

- Five campaign pillars: Math, Writing, Teacher Resources, Study Skills, Worksheets.
- Five vertical 2:3 Pins per run by default.
- Pinterest publishing is disabled.
- Campaigns remain `draft` until the promoted pages/tools are live and verified.
- Publishing requires a real destination URL, verified campaign status, Pinterest credentials, and explicit config enablement.

GitHub Actions: Actions → School Tools - Generate Pinterest Pins → Run workflow → dry-run.
