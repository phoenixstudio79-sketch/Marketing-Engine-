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

    published = []
    for draft in drafts:
        image_path = render_pin(config,draft)
        if args.mode == "publish":
            try:
                result = publish_image_pin(draft,image_path,config)
                published.append(result)
                print(f"Published: {result['pin_id']} — {result['url']}")
            except PinterestPublishError as exc:
                raise SystemExit(f"Publishing stopped: {exc}") from None

    saved=save_drafts(args.project,drafts)
    print(f"Created {len(drafts)} image(s).")
    print(f"Metadata: {saved}")
    if args.mode == "dry-run":
        print("Dry-run only. Nothing was published.")
    else:
        folder = Path("output") / args.project
        folder.mkdir(parents=True,exist_ok=True)
        history = folder / "published.json"
        previous = json.loads(history.read_text(encoding="utf-8")) if history.exists() else []
        previous.extend(published)
        history.write_text(json.dumps(previous,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"Published {len(published)} Pin(s). History: {history}")

if __name__=="__main__": main()
