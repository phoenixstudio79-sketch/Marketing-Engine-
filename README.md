# Marketing Engine

Reusable Pinterest marketing engine. DailyCulture is the first configured project; future projects can be added using the reusable project template.

## Current status

- Project foundation committed.
- DailyCulture source banks copied into this repository: 750 quiz questions and 1,000 Word Builder puzzles.
- Their accompanying attribution/license files are retained in `projects/dailyculture/sources/`.
- The original DailyCulture repository remains unchanged.
- The engine can publish image Pins directly with Pinterest API `image_base64`; no external image host (R2/ImageKit) is required.
- Pinterest publishing remains disabled until the developer app is approved and OAuth credentials plus a board ID are configured.

## DailyCulture source data

The engine reads:

- `projects/dailyculture/sources/questions.json`
- `projects/dailyculture/sources/puzzles.json`

The current daily mix is three quiz concepts and two Word Builder concepts. Content rotates by date from `content_rotation_start` in the project config. Published draft IDs are recorded in `output/<project>/published.json` so a repeated workflow run skips the same drafts.

## Run locally

```bash
python -m pip install -r requirements.txt
python main.py --project dailyculture --mode dry-run --count 5
```

## GitHub Actions

Open **Actions → Marketing Engine - Generate and Publish Pins → Run workflow**. Select `dailyculture`, `5`, and `dry-run` to generate only. Choose `publish` only after the Pinterest app is approved, GitHub secrets are set, and `pinterest.enabled` is true.

## Add another project

1. Copy `projects/_template/` to a new project folder.
2. Edit its `config.json`, `keywords.json`, and `content.json`.
3. Add the project to `projects/registry.json`.
4. Run a dry-run and inspect all generated images and text.

## Before enabling Pinterest publishing

- Set the actual DailyCulture website URL as the project destination.
- Configure a Pinterest developer app and OAuth access securely.
- Confirm the correct Pinterest board ID and required API permissions.
- Add GitHub Actions secrets `PINTEREST_ACCESS_TOKEN` and `PINTEREST_BOARD_ID` after Pinterest app approval.
- Set `pinterest.enabled` to `true` in the project's config only after credentials and board selection are ready.
- The publisher sends the generated PNG as Base64 in `POST /v5/pins`; no public image URL or third-party image host is used.
- Publication history is stored in `output/<project>/published.json` and committed by the publish workflow to avoid re-publishing the same generated draft.
- Run a one-Pin publish test first, then use the workflow's `publish` mode for the planned five-Pin batch.

Never commit access tokens, client secrets, or private credentials.
