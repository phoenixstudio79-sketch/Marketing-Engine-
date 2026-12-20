import argparse,json
from pathlib import Path
from engine.draft_generator import build_drafts
from engine.image_generator import render_pin
from engine.pinterest_publisher import publish_image_pin,PinterestPublishError
ROOT=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description="School Tools Pinterest Engine")
 p.add_argument("--mode",choices=["dry-run","publish"],default="dry-run")
 p.add_argument("--count",type=int,default=5)
 a=p.parse_args()
 if not 1<=a.count<=20: raise SystemExit("--count must be 1..20")
 c=json.loads((ROOT/"config.json").read_text())
 content=json.loads((ROOT/"content.json").read_text())
 kw=json.loads((ROOT/"keywords.json").read_text())
 if a.mode=="publish":
  if not c.get("pinterest",{}).get("enabled"): raise SystemExit("Publishing is disabled in config.json.")
  if not c.get("destination_url","").strip(): raise SystemExit("Set the live School Tools destination URL first.")
 drafts=build_drafts(c,content,kw,a.count)
 if not drafts: raise SystemExit("No campaigns available.")
 out=ROOT/"output"/"schooltools"; out.mkdir(parents=True,exist_ok=True)
 history_file=out/"published.json"
 history=json.loads(history_file.read_text()) if history_file.exists() else []
 seen={x.get("draft_id") for x in history}
 for d in drafts:
  image=render_pin(c,d); print("Generated:",image)
  if a.mode=="publish":
   if d["status"]!="ready": raise SystemExit("Campaign "+d["campaign_id"]+" is still draft; verify its live tool/page first.")
   if d["id"] in seen: continue
   try: result=publish_image_pin(d,image,c)
   except PinterestPublishError as e: raise SystemExit("Publishing stopped: "+str(e))
   result["draft_id"]=d["id"]; history.append(result); seen.add(d["id"])
   history_file.write_text(json.dumps(history,indent=2))
 (out/"drafts.json").write_text(json.dumps(drafts,ensure_ascii=False,indent=2))
 print("Generated",len(drafts),"Pins. Mode:",a.mode)
 if a.mode=="dry-run": print("Dry run only; nothing was published.")
if __name__=="__main__": main()
