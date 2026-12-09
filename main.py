import argparse, json
from engine.project_loader import load_project
from engine.draft_generator import build_drafts, save_drafts
from engine.image_generator import render_pin

def main():
    parser=argparse.ArgumentParser(description="Pinterest Marketing Engine")
    parser.add_argument("--project",required=True)
    parser.add_argument("--mode",choices=["dry-run"],default="dry-run")
    parser.add_argument("--count",type=int,default=5)
    args=parser.parse_args()
    if not 1 <= args.count <= 20: raise SystemExit("--count must be between 1 and 20")
    config,content,keywords=load_project(args.project)
    drafts=build_drafts(config,content,keywords,args.count)
    if not drafts: raise SystemExit("No usable content found. Check content.json.")
    for draft in drafts: render_pin(config,draft)
    saved=save_drafts(args.project,drafts)
    print(f"Created {len(drafts)} draft(s). Nothing was published.")
    print(f"Metadata: {saved}")
    print(json.dumps([{"title":d["pin_title"],"image":d["image_path"]} for d in drafts],indent=2))
if __name__=="__main__": main()
