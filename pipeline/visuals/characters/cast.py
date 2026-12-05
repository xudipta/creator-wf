"""Parameter-driven character renderer (Pillow). Characters are data, not code:
a channel describes them in channels/<channel>/cast.json and this module draws them.

render_strip(specs, names, t, level, size, pulse) -> RGBA image (len(names)*size wide).
The first name speaks (mouth follows `level`, 0..1); the others react (`pulse`, 0..1,
spikes at each new line). See channels/philosophy/characters.md for the vocabulary.
"""
import math
import zlib
from PIL import Image, ImageDraw

SS = 2  # supersampling for smooth edges
HEADS = {"oval": (.21, .245), "round": (.245, .23)}
EYES, BROWS, MOUTHS = {"round", "big", "dot"}, {"flat", "skeptic", "soft", "worried"}, {"line", "smirk"}
HAIRS, ACCESSORIES = {"none", "tufts", "spiky", "bob"}, {"glasses", "mustache", "bowtie", "scarf", "hood", "freckles"}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def validate(name, spec):
    """Return a list of problems with one character spec."""
    bad = []
    for key, allowed in (("eyes", EYES), ("brows", BROWS), ("mouth", MOUTHS), ("hair", HAIRS)):
        if spec.get(key) not in allowed:
            bad.append(f"{name}: {key} must be one of {sorted(allowed)}")
    if spec.get("head") not in HEADS:
        bad.append(f"{name}: head must be one of {sorted(HEADS)}")
    for a in spec.get("accessories", []):
        if a not in ACCESSORIES:
            bad.append(f"{name}: unknown accessory {a!r}")
    for key in ("skin", "hair_color", "brow_color", "body_color", "collar", "accent", "rim"):
        v = spec.get(key, "")
        if len(v) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in v):
            bad.append(f"{name}: {key} must be a 6-digit hex colour")
    return bad


def draw_character(spec, name, t, level, size, speaking, pulse):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    skin, hair = _rgb(spec["skin"]), _rgb(spec["hair_color"])
    ink, body, collar = _rgb(spec["rim"]), _rgb(spec["body_color"]), _rgb(spec["collar"])
    accent, brow_c = _rgb(spec["accent"]), _rgb(spec["brow_color"])
    acc = set(spec.get("accessories", []))
    seed = zlib.crc32(name.encode())
    ph = (seed % 628) / 100
    bob = math.sin(t * 2.0 + ph) * .012 + pulse * .012
    hx = .5 + math.sin(t * .9 + ph) * .01
    hy = .38
    rx, ry = HEADS[spec["head"]]
    b = spec.get("body", .66)

    def P(x, y):
        return (x * S, (y + bob) * S)

    def ell(cx, cy, w, h, fill=None, outline=None, width=1):
        a, c = P(cx - w, cy - h), P(cx + w, cy + h)
        d.ellipse([a[0], a[1], c[0], c[1]], fill=fill, outline=outline, width=width)

    def line(p, q, color, w):
        d.line([P(*p), P(*q)], fill=color, width=max(1, int(S * w)))

    # torso
    a, c = P(.5 - b / 2, .66), P(.5 + b / 2, 1.3)
    d.rounded_rectangle([a[0], a[1], c[0], c[1]], radius=S * .14, fill=body)
    if "hood" in acc:  # hood worn down: a bunched ring behind the neck, plus drawstrings
        ell(.5, .66, .27, .09, fill=collar)
        line((.44, .72), (.43, .95), accent, .008)
        line((.56, .72), (.57, .95), accent, .008)
    # hair behind the head
    if spec["hair"] == "bob":
        a, c = P(hx - rx - .05, .22), P(hx + rx + .05, .66)
        d.rounded_rectangle([a[0], a[1], c[0], c[1]], radius=S * .13, fill=hair)
    if spec["hair"] == "spiky":
        pts = []
        for i in range(0, 15):
            ang = math.radians(195 + i * 10)
            k = 1.42 if i % 2 == 0 else 1.04
            pts.append(P(hx + rx * k * math.cos(ang), hy + ry * k * math.sin(ang)))
        d.polygon(pts, fill=hair)
    # ears, side tufts
    for s in (-1, 1):
        ell(hx + s * rx, .41, .03, .045, fill=_shade(skin, .94))
        if spec["hair"] == "tufts":
            ell(hx + s * (rx - .005), .33, .05, .075, fill=hair)
    # neck and neckwear
    a, c = P(.44, .55), P(.56, .70)
    d.rectangle([a[0], a[1], c[0], c[1]], fill=_shade(skin, .9))
    ell(.5, .69, b * .3, .045, fill=collar)
    if "scarf" in acc:
        a, c = P(.5 - .19, .60), P(.5 + .19, .71)
        d.rounded_rectangle([a[0], a[1], c[0], c[1]], radius=S * .05, fill=collar)
        a, c = P(.56, .68), P(.64, .90)
        d.rounded_rectangle([a[0], a[1], c[0], c[1]], radius=S * .03, fill=_shade(collar, .9))
    if "bowtie" in acc:
        for s in (-1, 1):
            d.polygon([P(.5, .70), P(.5 + s * .095, .655), P(.5 + s * .095, .745)], fill=accent)
        ell(.5, .70, .02, .02, fill=_shade(accent, .8))
    # head
    ell(hx + .008, hy + .008, rx, ry, fill=_shade(skin, .86))
    ell(hx, hy, rx, ry, fill=skin)
    if "freckles" in acc:
        for s in (-1, 1):
            for dx, dy in ((0, 0), (.022, .012), (-.02, .016)):
                ell(hx + s * .13 + dx, .45 + dy, .007, .007, fill=_shade(skin, .72))
    ell(hx, .44, .018, .013, fill=_shade(skin, .82))
    # eyes
    period = 3.0 + (seed % 10) / 7
    blink = ((t + ph) % period) < .15
    lx, ly = math.sin(t * .7 + ph) * .014, math.sin(t * .43 + ph) * .008
    widen = 1 + pulse * .2
    for s in (-1, 1):
        ex, ey = hx + s * .085, .375
        if spec["eyes"] == "dot":
            ell(ex, ey, .03, .038 * (.15 if blink else widen), fill=ink)
            if not blink:
                ell(ex - .008, ey - .012, .009, .009, fill=(255, 255, 255))
        else:
            big = spec["eyes"] == "big"
            w, h = (.072, .09) if big else (.06, .07)
            ell(ex, ey, w, h * (.12 if blink else widen), fill=(255, 255, 255))
            if not blink:
                pr = .042 if big else .026
                ell(ex + lx, ey + ly, pr, pr, fill=ink)
                if big:
                    ell(ex + lx - .014, ey + ly - .016, .014, .014, fill=(255, 255, 255))
                    ell(ex + lx + .012, ey + ly + .014, .007, .007, fill=(255, 255, 255))
    if "glasses" in acc:
        for s in (-1, 1):
            ell(hx + s * .085, .375, .078, .082, outline=ink, width=max(2, int(S * .009)))
        line((hx - .007, .37), (hx + .007, .37), ink, .009)
        for s in (-1, 1):
            line((hx + s * .163, .365), (hx + s * rx, .39), ink, .007)
    # brows
    lift = level * .01 + pulse * .025
    y0 = .285 - lift
    for s in (-1, 1):
        bx = hx + s * .085
        outer, inner = bx + s * .055, bx - s * .055
        kind = spec["brows"]
        if kind == "skeptic":
            if s == 1:
                p, q = (inner, y0 - .008), (outer, y0 - .042)
            else:
                p, q = (inner, y0 + .004), (outer, y0 + .012)
        else:
            slant = {"flat": 0, "soft": .014, "worried": -.02}[kind]
            p, q = (inner, y0 + slant), (outer, y0 - slant)
        line(p, q, brow_c, .015)
    # mouth, moustache
    my = .525 if "mustache" in acc else .505
    if speaking:
        ell(hx, my, .04, .006 + level * .05, fill=ink)
    elif spec["mouth"] == "smirk":
        line((hx - .035, my), (hx + .02, my), ink, .011)
        line((hx + .02, my), (hx + .05, my - .02), ink, .011)
    else:
        ell(hx, my, .035, .006, fill=ink)
    if "mustache" in acc:
        for s in (-1, 1):
            ell(hx + s * .034, .488, .05, .024, fill=hair)
    # front hair (cap over forehead)
    if spec["hair"] in ("bob", "spiky"):
        a, c = P(hx - rx, hy - ry), P(hx + rx, hy + ry)
        d.chord([a[0], a[1], c[0], c[1]], 220, 320, fill=hair)
    return img.resize((size, size), Image.LANCZOS)


def render_strip(specs, names, t, level, size, pulse):
    strip = Image.new("RGBA", (size * len(names), size), (0, 0, 0, 0))
    for i, n in enumerate(names):
        strip.alpha_composite(draw_character(specs[n], n, t, level if i == 0 else 0.0, size, i == 0, 0.0 if i == 0 else pulse),
                              (i * size, 0))
    return strip
