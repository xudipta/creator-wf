"""Parameter-driven character renderer (Pillow). Characters are data, not code:
a channel describes them in channels/<channel>/cast.json and this module draws them.

render_strip(specs, names, t, level, size, beat) -> RGBA image (len(names)*size wide).
The speaker is beat["speaker"] if given, else the first name: its mouth follows `level` (0..1) and it gestures; the others react.
`beat` = {"idx": caption line number, "since": seconds into the line, "dur": line length};
each new line triggers a new action per character (nod, tilt, chin, shrug, lean, surprise, laugh). See channels/philosophy/characters.md for the vocabulary.
"""
import math
import zlib
from PIL import Image, ImageDraw

SS = 2  # supersampling for smooth edges
HEADS = {"oval": (.21, .245), "round": (.245, .23)}
EYES, BROWS, MOUTHS = {"round", "big", "dot", "slit"}, {"flat", "skeptic", "soft", "worried"}, {"line", "smirk", "cat"}
HAIRS, ACCESSORIES = {"none", "tufts", "spiky", "bob"}, {"glasses", "mustache", "bowtie", "scarf", "hood", "freckles",
                                                "whiskers", "stripes", "patch", "tail", "collar"}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


SPEAKER_ACTIONS = ["beat", "point", "beat", "chin", "beat", "open"]
REACTOR_ACTIONS = ["nod", "tilt", "chin", "shrug", "lean", "surprise", "laugh", "nod"]
REST = ((.30, .88), (.28, 1.02))
# (elbow, hand) offsets from the centre line, viewer-right arm; the other arm mirrors it.
POSES = {"point": ((.36, .80), (.32, .44)), "chin": ((.27, .88), (.07, .62)),
         "open": ((.36, .84), (.42, .72)), "shrug": ((.37, .80), (.42, .70)),
         "surprise": ((.32, .70), (.24, .46)), "laugh": ((.27, .88), (.08, .84))}
BOTH = {"open", "shrug", "surprise"}


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _lerp(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def pick_action(name, speaking, idx):
    seed = zlib.crc32(f"{name}:{idx}".encode())
    return SPEAKER_ACTIONS[idx % len(SPEAKER_ACTIONS)] if speaking else REACTOR_ACTIONS[seed % len(REACTOR_ACTIONS)]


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
    if spec.get("ears", "none") not in ("none", "cat"):
        bad.append(f"{name}: ears must be none or cat")
    for key in ("inner_ear", "muzzle", "iris", "patch_color", "caption"):
        v = spec.get(key)
        if v is not None and (len(v) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in v)):
            bad.append(f"{name}: {key} must be a 6-digit hex colour")
    return bad


def draw_character(spec, name, t, level, size, speaking, beat):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    skin, hair = _rgb(spec["skin"]), _rgb(spec["hair_color"])
    ink, body, collar = _rgb(spec["rim"]), _rgb(spec["body_color"]), _rgb(spec["collar"])
    accent, brow_c = _rgb(spec["accent"]), _rgb(spec["brow_color"])
    acc = set(spec.get("accessories", []))
    seed = zlib.crc32(name.encode())
    ph = (seed % 628) / 100
    since, dur, idx = beat["since"], beat["dur"], beat["idx"]
    pulse = 0.0 if speaking else math.exp(-since * 5)
    action = pick_action(name, speaking, idx)
    w = 1.0 if action == "beat" else (0.0 if action == "none" else _ease(min(since / .25, (dur - since) / .35)))
    bob = math.sin(t * 2.0 + ph) * .012 + pulse * .012
    sx = shoulder = brow_lift = mouth_open = 0.0
    eye_open = 1.0
    widen = 1 + pulse * .2
    tilt_x = 0.0
    if action == "nod":
        bob += math.sin(since * 14) * .018 * w
    elif action == "tilt":
        tilt_x, brow_lift = .028 * w, .01 * w
    elif action == "lean":
        bob -= .03 * w
        widen += .1 * w
    elif action == "shrug":
        shoulder, brow_lift = -.02 * w, .02 * w
    elif action == "surprise":
        widen += .4 * w
        mouth_open, brow_lift = .035 * w, .03 * w
    elif action == "laugh":
        sx = math.sin(t * 34) * .006 * w
        mouth_open = (.03 + .025 * abs(math.sin(t * 16))) * w
        eye_open = 1 - .55 * w
    hx = .5 + math.sin(t * .9 + ph) * .01 + tilt_x
    hy = .38
    rx, ry = HEADS[spec["head"]]
    b = spec.get("body", .66)

    def P(x, y):
        return ((x + sx) * S, (y + bob) * S)

    def ell(cx, cy, w, h, fill=None, outline=None, width=1):
        a, c = P(cx - w, cy - h), P(cx + w, cy + h)
        d.ellipse([a[0], a[1], c[0], c[1]], fill=fill, outline=outline, width=width)

    def line(p, q, color, w):
        d.line([P(*p), P(*q)], fill=color, width=max(1, int(S * w)))

    # cat tail, behind the torso
    if "tail" in acc:
        wag = math.sin(t * 3.2 + ph) * .04 + (math.sin(t * 14) * .03 * w if action == "laugh" else 0)
        tx = .5 + b / 2
        tpts = [P(tx - .05, 1.05), P(tx + .05, .94), P(tx + .07 + wag, .80), P(tx + .02 + wag * 1.5, .66)]
        d.line(tpts, fill=skin, width=int(S * .06), joint="curve")
        for q in (tpts[0], tpts[-1]):
            d.ellipse([q[0] - S * .03, q[1] - S * .03, q[0] + S * .03, q[1] + S * .03], fill=skin)
    # torso
    a, c = P(.5 - b / 2, .66 + shoulder), P(.5 + b / 2, 1.3)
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
    # cat ears
    if spec.get("ears") == "cat":
        for s in (-1, 1):
            tri = [P(hx + s * (rx + .01), hy - .08), P(hx + s * (rx - .015), hy - ry - .10), P(hx + s * .07, hy - ry + .01)]
            d.polygon(tri, fill=skin)
            cx, cy = sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3
            inner = [(q[0] + (cx - q[0]) * .5, q[1] + (cy - q[1]) * .5) for q in tri]
            d.polygon(inner, fill=_rgb(spec.get("inner_ear", "F6B8A8")))
    # ears, side tufts
    for s in (-1, 1):
        if spec.get("ears") != "cat":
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
    if "collar" in acc:
        ell(.5, .685, .15, .028, fill=accent)
        ell(.5, .72, .022, .022, fill=(255, 213, 79))
    if "bowtie" in acc:
        for s in (-1, 1):
            d.polygon([P(.5, .70), P(.5 + s * .095, .655), P(.5 + s * .095, .745)], fill=accent)
        ell(.5, .70, .02, .02, fill=_shade(accent, .8))
    # head
    ell(hx + .008, hy + .008, rx, ry, fill=_shade(skin, .86))
    ell(hx, hy, rx, ry, fill=skin)
    if "stripes" in acc:
        for dx in (-.06, 0, .06):
            line((hx + dx, .19), (hx + dx * .8, .26), hair, .016)
    if "patch" in acc:
        ell(hx - .13, .21, .06, .05, fill=_rgb(spec["patch_color"]))
        ell(hx + .14, .45, .055, .05, fill=hair)
    if spec.get("muzzle"):
        ell(hx, .50, .115, .075, fill=_rgb(spec["muzzle"]))
    if "freckles" in acc:
        for s in (-1, 1):
            for dx, dy in ((0, 0), (.022, .012), (-.02, .016)):
                ell(hx + s * .13 + dx, .45 + dy, .007, .007, fill=_shade(skin, .72))
    if spec["mouth"] == "cat":
        d.polygon([P(hx - .024, .452), P(hx + .024, .452), P(hx, .48)], fill=(244, 143, 177))
    else:
        ell(hx, .44, .018, .013, fill=_shade(skin, .82))
    # eyes
    period = 3.0 + (seed % 10) / 7
    blink = ((t + ph) % period) < .15
    lx, ly = math.sin(t * .7 + ph) * .014, math.sin(t * .43 + ph) * .008
    for s in (-1, 1):
        ex, ey = hx + s * .085, .375
        if spec["eyes"] == "dot":
            ell(ex, ey, .03, .038 * (.15 if blink else widen * eye_open), fill=ink)
            if not blink:
                ell(ex - .008, ey - .012, .009, .009, fill=(255, 255, 255))
        elif spec["eyes"] == "slit":
            ell(ex, ey, .062, .072 * (.12 if blink else widen * eye_open), fill=_rgb(spec["iris"]))
            if not blink:
                ell(ex + lx, ey + ly, .012 + (widen - 1) * .04, .056, fill=ink)
                ell(ex + lx - .016, ey + ly - .022, .009, .009, fill=(255, 255, 255))
        else:
            big = spec["eyes"] == "big"
            w, h = (.072, .09) if big else (.06, .07)
            ell(ex, ey, w, h * (.12 if blink else widen * eye_open), fill=(255, 255, 255))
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
    lift = level * .01 + pulse * .025 + brow_lift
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
    my = .53 if spec["mouth"] == "cat" else (.525 if "mustache" in acc else .505)
    if speaking:
        ell(hx, my, .04, .006 + level * .05, fill=ink)
    elif mouth_open > .004:
        ell(hx, my, .04, .006 + mouth_open, fill=ink)
    elif spec["mouth"] == "cat":
        line((hx, .478), (hx, my - .012), ink, .006)
        for s in (-1, 1):
            a, c = P(hx + (s - 1) * .022 - (0 if s > 0 else 0), my - .022), P(hx + (s + 1) * .022, my + .018)
            d.arc([a[0], a[1], c[0], c[1]], 0, 180, fill=ink, width=max(2, int(S * .008)))
    elif spec["mouth"] == "smirk":
        line((hx - .035, my), (hx + .02, my), ink, .011)
        line((hx + .02, my), (hx + .05, my - .02), ink, .011)
    else:
        ell(hx, my, .035, .006, fill=ink)
    if "mustache" in acc:
        for s in (-1, 1):
            ell(hx + s * .034, .488, .05, .024, fill=hair)
    if "whiskers" in acc:
        for s in (-1, 1):
            for k in (-1, 0, 1):
                line((hx + s * .085, .51 + k * .012), (hx + s * .215, .485 + k * .05), (245, 245, 245), .005)
    # front hair (cap over forehead)
    if spec["hair"] in ("bob", "spiky"):
        a, c = P(hx - rx, hy - ry), P(hx + rx, hy + ry)
        d.chord([a[0], a[1], c[0], c[1]], 220, 320, fill=hair)
    # arms and hands, drawn last so hands can sit in front of the face
    side = 1 if zlib.crc32(f"{name}:{idx}".encode()) % 2 else -1
    sleeve, sleeve_edge = body, _shade(body, .72)
    for s in (1, -1):
        if action == "beat":
            if s == side:
                wobble = math.sin(t * 7 + ph)
                pose = ((.34, .84), (.34 + .02 * wobble, .80 - .12 * level))
            else:
                pose = REST
            k = 1.0
        elif action in POSES and (s == side or action in BOTH):
            pose, k = POSES[action], w
            if action == "laugh":
                pose = POSES["laugh"]
        else:
            pose, k = REST, 0.0
        elbow, hand = _lerp(REST[0], pose[0], k), _lerp(REST[1], pose[1], k)
        pts = [P(.5 + s * (b / 2 - .05), .72 + shoulder), P(.5 + s * elbow[0], elbow[1]), P(.5 + s * hand[0], hand[1])]
        for col, wd in ((sleeve_edge, .105), (sleeve, .085)):
            d.line(pts, fill=col, width=int(S * wd), joint="curve")
            for q in pts[1:]:
                r = S * wd / 2
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
        hp, r = pts[2], S * .045
        d.ellipse([hp[0] - r, hp[1] - r, hp[0] + r, hp[1] + r], fill=skin)
        if action == "point" and s == side and k > .5:
            d.line([hp, (hp[0], hp[1] - S * .08)], fill=skin, width=int(S * .026))
            d.ellipse([hp[0] - S * .013, hp[1] - S * .093, hp[0] + S * .013, hp[1] - S * .067], fill=skin)
    return img.resize((size, size), Image.LANCZOS)


def render_strip(specs, names, t, level, size, beat):
    speaker = beat.get("speaker") or names[0]
    strip = Image.new("RGBA", (size * len(names), size), (0, 0, 0, 0))
    for i, n in enumerate(names):
        strip.alpha_composite(draw_character(specs[n], n, t, level if n == speaker else 0.0, size, n == speaker, beat),
                              (i * size, 0))
    return strip
