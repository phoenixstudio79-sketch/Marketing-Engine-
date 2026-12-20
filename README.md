# Marketing Engine

Reusable, project-based Pinterest marketing engine. Each project owns its brand, destination, keywords and content data while sharing the publishing and image-generation core.

## Current projects

- **DailyCulture** — existing quiz and Word Builder campaign. Its 750 quiz questions, 1,000 Word Builder puzzles and accompanying attribution/license files remain in projects/dailyculture/sources/.
- **School Tools** — initial education campaign scaffold using tool-spotlight Pins. The five entries in its content file are campaign concepts, not confirmation that the corresponding tools are already live.

The original DailyCulture website/repository is not changed by this marketing repository.

## Generate drafts locally

Install requirements and run either project in dry-run mode:

    python -m pip install -r requirements.txt
    python main.py --project schooltools --mode dry-run --count 5
    python main.py --project dailyculture --mode dry-run --count 5

Generated PNGs and metadata are saved under output/<project-id>/.

## GitHub Actions

Open Actions → Marketing Engine - Generate and Publish Pins → Run workflow. Select the project ID, number of Pins and dry-run mode to generate only. Inspect the downloaded artifact before publishing.

## Add another project

1. Copy projects/_template/ to a new project folder.
2. Add its config, content and keyword files.
3. Register it in projects/registry.json.
4. Add a content type/renderer only if the project needs a format not already supported.
5. Run a dry-run and inspect every generated image and description.

## School Tools publishing checklist

Publishing is intentionally disabled for School Tools. Before enabling it:
- Set the actual School Tools website URL and valid destination links.
- Verify every promoted tool exists and that the Pin copy accurately describes it.
- Select the correct Pinterest board and confirm API permissions.
- Add GitHub Actions secrets PINTEREST_ACCESS_TOKEN and PINTEREST_BOARD_ID.
- Set pinterest.enabled to true only after a one-Pin test is ready.

## Pinterest publishing

The publisher sends PNG bytes through Pinterest API image_base64; no external image host is required. Publication history is stored in output/<project-id>/published.json so repeated workflow runs skip previously published drafts.

Never commit access tokens, client secrets or private credentials.
