"""Kitchen scene (Pillow). A scene module provides:

  STAGE_H            height in pixels of the stage layer at the bottom of the frame
  backdrop(w, h)     static background image
  draw_props(stage, t, state)   animated props on the stage layer (state: {"bowl": 0..1})
  draw_emote(stage, cx, cy, glyph, since, font_path)   pop-up reaction above a character
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STAGE_H = 980


def _vgrad(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    return img


def backdrop(w, h):
    counter_top, floor_y = int(h * .615), int(h * .745)
    img = _vgrad(w, counter_top + 30, (27, 43, 58), (64, 99, 112))  # night-time teal wall
    full = Image.new("RGB", (w, h), (107, 74, 51))
    full.paste(img, (0, 0))
    d = ImageDraw.Draw(full)
    # window with night sky, moon and curtains
    wx0, wy0, wx1, wy1 = int(w * .07), int(h * .09), int(w * .40), int(h * .29)
    d.rounded_rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], radius=10, fill=(236, 224, 200))
    sky = _vgrad(wx1 - wx0, wy1 - wy0, (14, 20, 48), (40, 52, 96))
    full.paste(sky, (wx0, wy0))
    rnd = random.Random(5)
    for _ in range(26):
        x, y = rnd.randint(wx0 + 6, wx1 - 6), rnd.randint(wy0 + 6, wy1 - 6)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 250, 220))
    mx, my = wx0 + int((wx1 - wx0) * .72), wy0 + int((wy1 - wy0) * .35)
    d.ellipse([mx - 46, my - 46, mx + 46, my + 46], fill=(250, 244, 214))
    d.ellipse([mx - 30, my - 52, mx + 62, my + 40], fill=(14, 20, 48))  # crescent bite
    d.ellipse([mx - 40, my - 40, mx + 40, my + 40], outline=None)
    mid = (wx0 + wx1) // 2
    d.line([(mid, wy0), (mid, wy1)], fill=(236, 224, 200), width=12)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(236, 224, 200), width=12)
    for side, x in ((-1, wx0 - 14), (1, wx1 + 14)):  # curtains
        pts = [(x, wy0 - 30), (x + side * 90, wy0 - 30), (x + side * 70, wy1 + 60), (x, wy1 + 60)]
        d.polygon(pts, fill=(196, 84, 98))
        for k in range(1, 4):
            d.line([(x + side * 22 * k, wy0 - 30), (x + side * (18 * k), wy1 + 60)], fill=(160, 62, 76), width=4)
    # wall clock
    cx, cy, r = int(w * .78), int(h * .17), 78
    d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(236, 224, 200))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 248, 240))
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(cx + math.sin(a) * (r - 16), cy - math.cos(a) * (r - 16)), (cx + math.sin(a) * (r - 6), cy - math.cos(a) * (r - 6))], fill=(60, 50, 40), width=4)
    d.line([(cx, cy), (cx + 6, cy - 44)], fill=(40, 30, 30), width=7)
    d.line([(cx, cy), (cx - 36, cy + 14)], fill=(40, 30, 30), width=9)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(40, 30, 30))
    # framed fish picture
    fx0, fy0, fx1, fy1 = int(w * .60), int(h * .30), int(w * .86), int(h * .40)
    d.rectangle([fx0 - 12, fy0 - 12, fx1 + 12, fy1 + 12], fill=(150, 104, 63))
    d.rectangle([fx0, fy0, fx1, fy1], fill=(110, 170, 200))
    fxm, fym = (fx0 + fx1) // 2, (fy0 + fy1) // 2
    d.ellipse([fxm - 50, fym - 24, fxm + 40, fym + 24], fill=(240, 150, 70))
    d.polygon([(fxm + 36, fym), (fxm + 78, fym - 28), (fxm + 78, fym + 28)], fill=(240, 150, 70))
    d.ellipse([fxm - 34, fym - 8, fxm - 24, fym + 2], fill=(30, 30, 30))
    # lower cabinets and counter top
    d.rectangle([0, counter_top, w, floor_y], fill=(150, 104, 63))
    for i in range(3):
        x0 = int(w * (.04 + i * .32))
        d.rounded_rectangle([x0, counter_top + 40, x0 + int(w * .28), floor_y - 30], radius=14, fill=(133, 91, 54), outline=(112, 76, 44), width=5)
        d.ellipse([x0 + int(w * .13), counter_top + 70, x0 + int(w * .15), counter_top + 92], fill=(236, 200, 120))
    d.rectangle([0, counter_top - 26, w, counter_top + 8], fill=(196, 150, 98))
    d.rectangle([0, counter_top + 8, w, counter_top + 20], fill=(112, 76, 44))
    # floor planks
    d.rectangle([0, floor_y, w, h], fill=(120, 84, 56))
    y, row = floor_y, 0
    while y < h:
        d.line([(0, y), (w, y)], fill=(92, 62, 40), width=4)
        step = 120
        for x in range(-(row % 2) * 160, w, 320):
            d.line([(x, y), (x, y + step)], fill=(98, 66, 42), width=3)
        y += step
        row += 1
    d.rectangle([0, floor_y - 6, w, floor_y + 10], fill=(236, 224, 200))  # baseboard
    # warm pendant light glow and vignette
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * .15, -h * .08, w * .85, h * .34], fill=(255, 190, 110, 42))
    full = Image.alpha_composite(full.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(70))).convert("RGB")
    d = ImageDraw.Draw(full)
    d.line([(w // 2, 0), (w // 2, int(h * .075))], fill=(30, 24, 20), width=5)
    d.polygon([(w // 2 - 70, int(h * .12)), (w // 2 + 70, int(h * .12)), (w // 2 + 26, int(h * .075)), (w // 2 - 26, int(h * .075))], fill=(232, 160, 60))
    d.ellipse([w // 2 - 34, int(h * .115), w // 2 + 34, int(h * .13)], fill=(255, 236, 170))
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).ellipse([-w * .25, -h * .15, w * 1.25, h * 1.15], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(full, Image.new("RGB", (w, h), (10, 8, 8)), vig)


def draw_props(stage, t, state):
    """Food bowl on the counter. state['bowl'] is the food level 0..1."""
    w = stage.size[0]
    level = max(0.0, min(1.0, state.get("bowl", 1.0)))
    d = ImageDraw.Draw(stage)
    cx, base = w // 2, int((.615 * 1920) - 26) - (1920 - STAGE_H)  # sits on the counter top
    wob = math.sin(t * 40) * 4 * state.get("bowl_shake", 0.0)
    cx += int(wob)
    d.ellipse([cx - 150, base - 14, cx + 150, base + 10], fill=(40, 28, 20, 120))  # shadow
    d.polygon([(cx - 165, base - 112), (cx + 165, base - 112), (cx + 118, base), (cx - 118, base)], fill=(206, 72, 72, 255))
    d.polygon([(cx - 150, base - 70), (cx + 150, base - 70), (cx + 140, base - 56), (cx - 140, base - 56)], fill=(238, 238, 232, 255))
    d.ellipse([cx - 172, base - 132, cx + 172, base - 92], fill=(226, 92, 92, 255))
    d.ellipse([cx - 148, base - 124, cx + 148, base - 100], fill=(70, 42, 36, 255))
    rnd = random.Random(11)
    n = int(70 * level)
    for i in range(70):
        ang, rad = rnd.uniform(0, math.tau), math.sqrt(rnd.random())
        if i >= n:
            continue
        x, y = cx + math.cos(ang) * 138 * rad, base - 112 + math.sin(ang) * 10 * rad - level * 34 * (1 - rad * .6)
        d.ellipse([x - 10, y - 8, x + 10, y + 8], fill=(166, 104, 54, 255) if i % 3 else (130, 80, 42, 255))
    if level < .02:  # empty bowl shine
        d.arc([cx - 120, base - 126, cx - 40, base - 100], 180, 270, fill=(255, 190, 190, 255), width=5)


def draw_emote(stage, cx, cy, glyph, since, font_path):
    """Pop-up reaction bubble above a character: pops in over 0.12s, fades out after ~0.9s."""
    if since < 0 or since > 1.1:
        return
    k = min(1.0, since / .12)
    scale = (1.15 - .15 * k) * k if k < 1 else 1.0
    if scale < .08:
        return
    alpha = 255 if since < .8 else int(255 * (1.1 - since) / .3)
    r = int(52 * scale)
    layer = Image.new("RGBA", stage.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, alpha), outline=(40, 30, 30, alpha), width=5)
    d.polygon([(cx - 12, cy + r - 6), (cx + 14, cy + r - 6), (cx, cy + r + 22)], fill=(255, 255, 255, alpha))
    font = ImageFont.truetype(font_path, int(66 * scale)) if font_path else ImageFont.load_default()
    d.text((cx, cy - 4), glyph, font=font, fill=(200, 40, 40, alpha) if glyph in ("!", "!?") else (40, 30, 30, alpha), anchor="mm")
    stage.alpha_composite(layer)
