from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import hashlib

ROOT = Path(__file__).resolve().parents[1]


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _gradient(size, top, bottom):
    w, h = size
    image = Image.new("RGB", size)
    px = image.load()
    a = tuple(int(top[i:i+2], 16) for i in (1, 3, 5))
    b = tuple(int(bottom[i:i+2], 16) for i in (1, 3, 5))
    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(int(a[c] * (1-t) + b[c] * t) for c in range(3))
        for x in range(w):
            px[x, y] = color
    return image


def _fit_lines(draw, text, fnt, max_width, max_lines=5):
    words = str(text).replace("\\n", " ").split()
    lines, line = [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and draw.textbbox((0, 0), lines[-1] + "…", font=fnt)[2] > max_width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def _center_text(draw, xy, text, fnt, fill, anchor="mm"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def _base(config, variant, accent):
    palettes = [("#080D1C", "#17113B"), ("#10152A", "#092D3A"), ("#160D2C", "#31143E")]
    top, bottom = palettes[variant % len(palettes)]
    image = _gradient((1000, 1500), top, bottom).convert("RGBA")
    glow = Image.new("RGBA", (1000, 1500), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((590, -190, 1200, 420), fill=(*ImageColor(accent), 85))
    gd.ellipse((-260, 930, 420, 1600), fill=(37, 99, 235, 55))
    return Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(100)))


def ImageColor(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def _brand(draw, config, accent):
    brand = config.get("brand", {})
    name = brand.get("name", "Your Brand")
    tagline = brand.get("tagline", "")
    draw.rounded_rectangle((76, 76, 520, 142), radius=30, fill=(255,255,255,22), outline=(255,255,255,45), width=2)
    draw.ellipse((96, 96, 126, 126), fill=(*ImageColor(accent), 255))
    draw.text((146, 91), name[:22], font=font(30, True), fill="#FFFFFF")
    if tagline:
        draw.text((922, 103), tagline[:32].upper(), font=font(15, True), fill=(255,255,255,175), anchor="ra")


def _quiz(image, config, draft, variant, accent):
    d = ImageDraw.Draw(image)
    _brand(d, config, accent)
    d.text((82, 222), "THE DAILY QUIZ", font=font(27, True), fill=accent)
    d.rounded_rectangle((82, 274, 260, 282), radius=4, fill=accent)
    d.text((82, 330), "CAN YOU", font=font(76, True), fill="#FFFFFF")
    d.text((82, 420), "GET IT RIGHT?", font=font(76, True), fill=accent)
    d.rounded_rectangle((70, 555, 930, 1115), radius=38, fill=(255,255,255,245), outline=(255,255,255,255), width=2)
    d.ellipse((790, 505, 950, 665), fill=(*ImageColor(accent), 255))
    _center_text(d, (870, 585), "?", font(112, True), "#FFFFFF")
    question = draft.get("title", "Test your general knowledge")
    qfont = font(48 if len(question) < 75 else 41, True)
    y = 650
    for line in _fit_lines(d, question, qfont, 730, 4):
        d.text((118, y), line, font=qfont, fill="#10152A")
        y += 66
    options = draft.get("options", [])[:4]
    if options:
        d.text((118, 920), "PICK YOUR ANSWER", font=font(19, True), fill="#65708A")
        for i, option in enumerate(options):
            col, row = i % 2, i // 2
            x, y0 = 118 + col * 390, 960 + row * 66
            d.rounded_rectangle((x, y0, x+360, y0+52), radius=16, fill="#EEF0F8")
            d.ellipse((x+12, y0+11, x+42, y0+41), fill=(*ImageColor(accent), 255))
            d.text((x+27, y0+26), chr(65+i), font=font(16, True), fill="#FFFFFF", anchor="mm")
            label = str(option)
            while d.textbbox((0,0), label, font=font(20, True))[2] > 295 and len(label) > 3:
                label = label[:-2] + "…"
            d.text((x+58, y0+14), label, font=font(20, True), fill="#182038")
    else:
        d.text((118, 955), "ONE QUESTION. FOUR OPTIONS. ONE CHANCE.", font=font(24, True), fill="#182038")
    d.rounded_rectangle((82, 1200, 918, 1338), radius=30, fill=accent)
    d.text((500, 1268), "TAKE TODAY’S CHALLENGE  →", font=font(31, True), fill="#FFFFFF", anchor="mm")
    site = config.get("website_url", "").replace("https://", "").replace("http://", "").rstrip("/")
    if site:
        d.text((500, 1390), f"A fresh question every day • {site}", font=font(21), fill=(255,255,255,190), anchor="mm")


def _word_builder(image, config, draft, variant, accent):
    d = ImageDraw.Draw(image)
    _brand(d, config, accent)
    d.text((82, 225), "WORD BUILDER", font=font(30, True), fill=accent)
    d.text((82, 310), "7 LETTERS.", font=font(82, True), fill="#FFFFFF")
    d.text((82, 405), "ENDLESS WORDS.", font=font(66, True), fill=accent)
    d.text((84, 510), "How many can you find in 60 seconds?", font=font(27), fill=(255,255,255,215))
    letters = [str(x).upper()[:1] for x in draft.get("letters", [])[:7]]
    if len(letters) < 7:
        letters = list("PUZZLES")
    positions = [(150,690),(385,650),(620,700),(255,925),(500,910),(735,925),(490,1140)]
    rotations = [-7,5,-4,4,-5,7,1]
    for i, (letter, (cx, cy)) in enumerate(zip(letters, positions)):
        tile = Image.new("RGBA", (190, 210), (0,0,0,0))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle((12,18,178,196), radius=28, fill=(0,0,0,100))
        td.rounded_rectangle((4,4,170,182), radius=26, fill=(248,249,255,255), outline=(255,255,255,255), width=3)
        td.rounded_rectangle((18,18,156,34), radius=8, fill=(*ImageColor(accent), 255))
        td.text((87,100), letter, font=font(100, True), fill="#11182B", anchor="mm")
        td.text((148,157), str(i+1), font=font(18, True), fill="#6C748A", anchor="mm")
        tile = tile.rotate(rotations[i], resample=Image.Resampling.BICUBIC, expand=True)
        image.alpha_composite(tile, (cx-tile.width//2, cy-tile.height//2))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((82, 1275, 918, 1380), radius=28, fill=accent)
    d.text((500, 1328), "BUILD WORDS. BEAT THE CLOCK.  →", font=font(27, True), fill="#FFFFFF", anchor="mm")
    site = config.get("website_url", "").replace("https://", "").replace("http://", "").rstrip("/")
    if site:
        d.text((500, 1420), f"Play free at {site}", font=font(21), fill=(255,255,255,190), anchor="mm")


def _tool_spotlight(image, config, draft, variant, accent):
    d = ImageDraw.Draw(image)
    _brand(d, config, accent)
    d.text((82, 245), str(draft.get("category", "SCHOOL TOOLS")).upper()[:28], font=font(27, True), fill=accent)
    d.rounded_rectangle((82, 298, 270, 306), radius=4, fill=accent)
    title_font = font(62, True)
    y = 390
    for line in _fit_lines(d, draft.get("title", "A smarter way to learn"), title_font, 820, 4):
        d.text((82, y), line, font=title_font, fill="#FFFFFF")
        y += 82
    d.rounded_rectangle((70, 760, 930, 1110), radius=38, fill=(255,255,255,245))
    benefit_font = font(38, True)
    y = 835
    for line in _fit_lines(d, draft.get("benefit", "Make learning and teaching easier."), benefit_font, 730, 5):
        d.text((125, y), line, font=benefit_font, fill="#172033")
        y += 65
    cta = str(draft.get("cta", "Explore free tools")).upper()
    d.rounded_rectangle((82, 1200, 918, 1338), radius=30, fill=accent)
    d.text((500, 1268), cta[:38] + "  →", font=font(30, True), fill="#FFFFFF", anchor="mm")
    site = config.get("website_url", "").replace("https://", "").replace("http://", "").rstrip("/")
    if site:
        d.text((500, 1390), site, font=font(22, True), fill=(255,255,255,190))


def render_pin(config, draft):
    accent = config.get("brand", {}).get("accent_color", "#8B5CF6")
    seed = str(draft.get("source_id", draft.get("id", "0")))
    variant = int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16) % 3
    image = _base(config, variant, accent)
    if draft.get("kind") == "word_builder":
        _word_builder(image, config, draft, variant, accent)
    elif draft.get("kind") == "tool_spotlight":
        _tool_spotlight(image, config, draft, variant, accent)
    else:
        _quiz(image, config, draft, variant, accent)
    path = ROOT / draft["image_path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(path, format="PNG", optimize=True)
    return path
