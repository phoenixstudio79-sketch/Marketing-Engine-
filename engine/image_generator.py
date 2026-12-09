from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

def font(size, bold=False):
    names = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for name in names:
        try: return ImageFont.truetype(name,size)
        except OSError: pass
    return ImageFont.load_default()

def render_pin(config,draft):
    spec=config.get("image",{})
    w,h=int(spec.get("width",1000)),int(spec.get("height",1500))
    brand=config.get("brand",{})
    image=Image.new("RGB",(w,h),brand.get("background_color","#0B1020"))
    draw=ImageDraw.Draw(image)
    pad=int(w*.08)
    accent=brand.get("accent_color","#8B5CF6")
    draw.rounded_rectangle((pad,pad,w-pad,h-pad),radius=40,outline=accent,width=8)
    draw.text((pad+40,pad+65),brand.get("name",config["name"]),font=font(42,True),fill=accent)
    draw.text((pad+40,int(h*.29)),draft.get("overlay","DAILY CHALLENGE"),font=font(52,True),fill=accent)
    title=draft.get("title","")
    words=title.split()
    lines=[]; line=""
    for word in words:
        candidate=(line+" "+word).strip()
        if draw.textbbox((0,0),candidate,font=font(64,True))[2] < w-2*pad-80: line=candidate
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    y=int(h*.40)
    for part in lines[:6]:
        draw.text((pad+40,y),part,font=font(64,True),fill=brand.get("text_color","#FFFFFF")); y+=88
    draw.text((pad+40,h-pad-120),brand.get("tagline",""),font=font(34),fill=brand.get("text_color","#FFFFFF"))
    path=ROOT/draft["image_path"]; path.parent.mkdir(parents=True,exist_ok=True)
    image.save(path,format="PNG")
    return path
