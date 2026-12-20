from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parents[1]; SIZE=(1000,1500)
def font(n,b=False):
 paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if b else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
 for p in paths:
  try:return ImageFont.truetype(p,n)
  except OSError:pass
 return ImageFont.load_default()
def rgb(h):return tuple(int(h.lstrip("#")[i:i+2],16) for i in (0,2,4))
def wrap(d,t,f,w):
 words=str(t).split(); lines=[]; line=""
 for word in words:
  x=(line+" "+word).strip()
  if d.textbbox((0,0),x,font=f)[2]<=w:line=x
  else:
   if line:lines.append(line)
   line=word
 if line:lines.append(line)
 return lines[:3]
def render_pin(config,draft):
 b=config["brand"]; accent=b.get("accent_color","#2563EB"); secondary=b.get("secondary_color","#38BDF8")
 palettes=[("#081426","#132B4C"),("#10182D","#182B46"),("#0A1C24","#143D4B"),("#15152D","#252B58")]
 top,bot=palettes[int(draft["id"][:2],16)%4]; a=rgb(top); z=rgb(bot)
 im=Image.new("RGB",SIZE); px=im.load()
 for y in range(SIZE[1]):
  t=y/(SIZE[1]-1); c=tuple(int(a[i]*(1-t)+z[i]*t) for i in range(3))
  for x in range(SIZE[0]):px[x,y]=c
 im=im.convert("RGBA"); glow=Image.new("RGBA",SIZE,(0,0,0,0)); gd=ImageDraw.Draw(glow)
 gd.ellipse((620,-160,1190,430),fill=(*rgb(accent),90)); gd.ellipse((-220,970,420,1620),fill=(*rgb(secondary),65))
 im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(105))); d=ImageDraw.Draw(im)
 d.rounded_rectangle((70,70,390,145),radius=30,fill=(255,255,255,24),outline=(255,255,255,55),width=2)
 d.ellipse((92,91,128,127),fill=(*rgb(accent),255)); d.text((150,91),b.get("name","School Tools"),font=font(31,True),fill="white")
 d.text((925,108),"LEARN • TEACH • GROW",font=font(16,True),fill=(255,255,255,190),anchor="ra")
 d.rounded_rectangle((78,230,360,292),radius=24,fill=(*rgb(accent),255)); d.text((219,261),draft["category"].upper(),font=font(22,True),fill="white",anchor="mm")
 hf=font(77 if len(draft["title"])<22 else 65,True)
 for i,line in enumerate(wrap(d,draft["title"],hf,830)):d.text((82,365+i*92),line,font=hf,fill="white")
 sf=font(30)
 for i,line in enumerate(wrap(d,draft["subtitle"],sf,810)):d.text((86,650+i*44),line,font=sf,fill=(226,238,250,235))
 specs=[(90,850,365,1085,"01","LEARN"),(405,905,680,1140,"02","PRACTISE"),(720,850,910,1085,"03","GROW")]
 for x1,y1,x2,y2,num,label in specs:
  d.rounded_rectangle((x1,y1,x2,y2),radius=28,fill=(255,255,255,238))
  d.rounded_rectangle((x1+20,y1+20,x1+82,y1+64),radius=14,fill=(*rgb(accent),255))
  d.text((x1+51,y1+42),num,font=font(17,True),fill="white",anchor="mm")
  for j,factor in enumerate((.82,.56,.72)):
   yy=y1+95+j*25; d.rounded_rectangle((x1+28,yy,x1+28+(x2-x1-65)*factor,yy+9),radius=5,fill=(65,91,125,90))
  d.text(((x1+x2)//2,y2-30),label,font=font(19,True),fill="#14243B",anchor="mm")
 d.rounded_rectangle((78,1240,922,1360),radius=30,fill=(*rgb(accent),255))
 d.text((500,1300),b.get("cta","EXPLORE SCHOOL TOOLS"),font=font(31,True),fill="white",anchor="mm")
 d.text((500,1420),b.get("tagline","Learn • Teach • Grow"),font=font(23),fill=(255,255,255,205),anchor="mm")
 path=ROOT/draft["image_path"]; path.parent.mkdir(parents=True,exist_ok=True); im.convert("RGB").save(path,"PNG",optimize=True); return path
