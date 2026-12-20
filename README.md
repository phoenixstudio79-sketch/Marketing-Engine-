# Marketing Engine

Reusable, project-based Pinterest marketing engine. Each project owns its brand, destination, keywords and content data while sharing the publishing and image-generation core.

## Projects

- **DailyCulture** — existing quiz and Word Builder campaign. Its source banks and attribution/license files remain in projects/dailyculture/sources/.
- **School Tools** — initial education campaign scaffold using tool-spotlight Pins. The five entries in its content file are campaign concepts, not confirmation that the corresponding tools are already live.

## Generate School Tools drafts

    python -m pip install -r requirements.txt
    python main.py --project schooltools --mode dry-run --count 5

Generated PNGs and metadata are saved under output/schooltools/.

## GitHub Actions

Open Actions → Marketing Engine - Generate and Publish Pins → Run workflow and select the project ID. Use dry-run first. Publishing is intentionally disabled for School Tools until its website URL, real destination links, Pinterest board and credentials are configured and the promoted tools have been verified.

## Add another project

1. Copy projects/_template/ to a new project folder.
2. Add its config, content and keyword files.
3. Register it in projects/registry.json.
4. Add a content type/renderer only if the project needs a format not already supported.
5. Run a dry-run and inspect every generated image and description.

## Pinterest publishing

The publisher sends PNG bytes through Pinterest API image_base64; no external image host is required. Publishing needs GitHub Actions secrets PINTEREST_ACCESS_TOKEN and PINTEREST_BOARD_ID, a valid board ID, required API permissions and pinterest.enabled: true in the selected project's config.

Never commit access tokens, client secrets or private credentials.
