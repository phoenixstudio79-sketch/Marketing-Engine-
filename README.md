# Marketing Engine

Reusable Pinterest marketing engine. DailyCulture is the first configured project; future projects can be added using the reusable project template.

## Current status

- Project foundation committed.
- DailyCulture source banks copied into this repository: 750 quiz questions and 1,000 Word Builder puzzles.
- Their accompanying attribution/license files are retained in `projects/dailyculture/sources/`.
- The original DailyCulture repository remains unchanged.
- Current workflow creates draft images and metadata only.
- Pinterest publishing is disabled until account/API configuration and a reviewed end-to-end test are complete.

## DailyCulture source data

The engine reads:

- `projects/dailyculture/sources/questions.json`
- `projects/dailyculture/sources/puzzles.json`

The current daily mix is three quiz concepts and two Word Builder concepts. Content rotates by date from `content_rotation_start` in the project config. This is a deterministic rotation; it does not yet record Pinterest publication history.

## Run locally

```bash
python -m pip install -r requirements.txt
python main.py --project dailyculture --mode dry-run --count 5
```

## GitHub Actions

Open **Actions → Marketing Engine - Draft Generator → Run workflow**. Select `dailyculture` and `5`. The workflow uploads the generated drafts as an artifact. It does not publish to Pinterest.

## Add another project

1. Copy `projects/_template/` to a new project folder.
2. Edit its `config.json`, `keywords.json`, and `content.json`.
3. Add the project to `projects/registry.json`.
4. Run a dry-run and inspect all generated images and text.

## Before enabling Pinterest publishing

- Set the actual DailyCulture website URL as the project destination.
- Configure a Pinterest developer app and OAuth access securely.
- Confirm the correct Pinterest board ID and required API permissions.
- Choose a stable public image host; this repository's source files are not a public image host.
- Implement and test publication scheduling, duplicate prevention, and failure handling.
- Keep publication disabled until a one-Pin manual approval test succeeds.

Never commit access tokens, client secrets, or private credentials.
