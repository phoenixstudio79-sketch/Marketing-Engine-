import hashlib
from datetime import date
def build_drafts(config,content,keywords,count=5):
 campaigns=content.get("campaigns",[])
 if not campaigns:return []
 start=date.fromisoformat(config.get("content_rotation_start","2026-12-20"))
 day=max(0,(date.today()-start).days)
 result=[]
 for offset in range(min(count,len(campaigns))):
  item=campaigns[(day*5+offset)%len(campaigns)]
  title=item["headline"]
  desc=item["benefit"]+" "+" ".join(item.get("keywords",[])[:3])+" "+" ".join(keywords.get("primary",[])[:2])
  ident=hashlib.sha256((item["id"]+"|"+title+"|"+str(day)).encode()).hexdigest()[:16]
  base=config.get("destination_url","").rstrip("/")
  result.append({"id":ident,"campaign_id":item["id"],"status":item.get("status","draft"),"kind":"tool_spotlight","category":item["category"],"title":title,"subtitle":item["subheadline"],"benefit":item["benefit"],"pin_title":(title+" | School Tools")[:100],"pin_description":desc[:800],"destination_url":base+item.get("destination_path",""),"keywords":item.get("keywords",[]),"image_path":"output/schooltools/"+ident+".png"})
 return result
