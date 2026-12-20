import base64,json,os,urllib.error,urllib.request
from pathlib import Path
API="https://api.pinterest.com/v5/pins"
class PinterestPublishError(RuntimeError):pass
def publish_image_pin(draft,image_path,config):
 p=config.get("pinterest",{})
 if not p.get("enabled",False):raise PinterestPublishError("Pinterest publishing disabled.")
 token=os.environ.get("PINTEREST_ACCESS_TOKEN","").strip()
 board=os.environ.get("PINTEREST_BOARD_ID","").strip() or str(p.get("board_id","")).strip()
 if not token:raise PinterestPublishError("Missing PINTEREST_ACCESS_TOKEN.")
 if not board:raise PinterestPublishError("Missing PINTEREST_BOARD_ID.")
 path=Path(image_path)
 payload={"board_id":board,"title":draft["pin_title"][:100],"description":draft["pin_description"][:800],"link":draft.get("destination_url",""),"media_source":{"source_type":"image_base64","content_type":"image/png","data":base64.b64encode(path.read_bytes()).decode("ascii")}}
 req=urllib.request.Request(API,data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json","Accept":"application/json"},method="POST")
 try:
  with urllib.request.urlopen(req,timeout=60) as res: result=json.loads(res.read().decode())
 except urllib.error.HTTPError as e:raise PinterestPublishError("Pinterest API HTTP "+str(e.code)+": "+e.read().decode(errors="replace")[:1200]) from None
 except urllib.error.URLError as e:raise PinterestPublishError("Pinterest connection failed: "+str(e.reason)) from None
 if not result.get("id"):raise PinterestPublishError("Pinterest response did not include a Pin ID.")
 return {"pin_id":result["id"],"created_at":result.get("created_at"),"board_id":result.get("board_id",board),"url":"https://www.pinterest.com/pin/"+result["id"]+"/"}
