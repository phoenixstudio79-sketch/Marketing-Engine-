from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

def _font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def _wrap(draw, text, font, max_width):
    words = str(text).replace("\n", " ").split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def _fit_font(draw, text, max_width, max_size=42, min_size=24):
    for size in range(max_size, min_size - 1, -1):
        f = _font(size)
        if draw.textbbox((0, 0), text, font=f)[2] <= max_width:
            return f
    return _font(min_size)

def render_template_pin(template_path, draft, output_path):
    """Render dynamic quiz text over a prepared 2:3 background template."""
    background = Image.open(template_path).convert("RGB").resize((1000, 1500), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(background)

    # Coordinates are mapped from the supplied 1024x1536 Geography template.
    # Question panel: approximately x=150..873, y=364..556.
    question = str(draft.get("title", "")).strip()
    qfont = _font(40)
    lines = _wrap(draw, question, qfont, 650)
    while len(lines) > 3 and qfont.size > 27:
        qfont = _font(qfont.size - 2)
        lines = _wrap(draw, question, qfont, 650)
    line_heights = [draw.textbbox((0, 0), line, font=qfont)[3] - draw.textbbox((0, 0), line, font=qfont)[1] for line in lines]
    gap = 8
    total_height = sum(line_heights) + gap * max(0, len(lines) - 1)
    y = 460 - total_height / 2
    for line, height in zip(lines, line_heights):
        box = draw.textbbox((0, 0), line, font=qfont)
        x = (1000 - (box[2] - box[0])) / 2
        draw.text((x, y - box[1]), line, font=qfont, fill=(25, 39, 48))
        y += height + gap

    # Four blank option bars; letter labels are already part of the template.
    options = draft.get("options", [])[:4]
    if len(options) != 4:
        raise ValueError("A quiz template requires exactly four answer options.")
    option_tops = [750, 895, 1042, 1188]
    for option, top in zip(options, option_tops):
        label = str(option).strip()
        f = _fit_font(draw, label, 650, max_size=43, min_size=27)
        box = draw.textbbox((0, 0), label, font=f)
        text_height = box[3] - box[1]
        draw.text((240, top + (105 - text_height) / 2 - box[1]), label, font=f, fill=(31, 43, 48))

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    background.save(output_path, format="PNG", optimize=True)
    return output_path
