import argparse, json, os
from pathlib import Path
from engine.project_loader import load_project
from engine.draft_generator import build_drafts, save_drafts
from engine.image_generator import render_pin
from engine.pinterest_publisher import publish_image_pin, PinterestPublishError

def main():
    parser=argparse.ArgumentParser(description="Pinterest Marketing Engine")
    parser.add_argument("--project",required=True)
    parser.add_argument("--mode",choices=["dry-run","publish"],default="dry-run")
    parser.add_argument("--count",type=int,default=5)
    args=parser.parse_args()
    if not 1 <= args.count <= 20: raise SystemExit("--count must be between 1 and 20")
    config,content,keywords=load_project(args.project)
    drafts=build_drafts(config,content,keywords,args.count)
    if not drafts: raise SystemExit("No usable content found. Check content.json.")

    folder = Path("output") / args.project
    folder.mkdir(parents=True,exist_ok=True)
    history = folder / "published.json"
    published = json.loads(history.read_text(encoding="utf-8")) if history.exists() else []
    published_ids = {item.get("draft_id") for item in published if item.get("draft_id")}

    for draft in drafts:
        image_path = render_pin(config,draft)
        if args.mode == "publish":
            if draft["id"] in published_ids:
                print(f"Already published; skipping draft {draft['id']}.")
                continue
            try:
                result = publish_image_pin(draft,image_path,config)
            except PinterestPublishError as exc:
                # Keep any Pins already published in this run available for the
                # workflow's always-run persistence step.
                history.write_text(json.dumps(published,ensure_ascii=False,indent=2),encoding="utf-8")
                raise SystemExit(f"Publishing stopped: {exc}") from None
            result["draft_id"] = draft["id"]
            published.append(result)
            published_ids.add(draft["id"])
            history.write_text(json.dumps(published,ensure_ascii=False,indent=2),encoding="utf-8")
            print(f"Published: {result['pin_id']} — {result['url']}")

    saved=save_drafts(args.project,drafts)
    print(f"Created {len(drafts)} image(s).")
    print(f"Metadata: {saved}")
    if args.mode == "dry-run":
        print("Dry-run only. Nothing was published.")
    else:
        print(f"Published {len(published)} Pin(s) in total. History: {history}")

if __name__=="__main__": main()
