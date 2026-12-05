"""Original vector 'thinker' character, drawn with Pillow. Swappable: any module here
exposing draw(t, level, size, colors) -> RGBA image can be selected with `Character:` in a profile.

t: seconds. level: 0..1 narration loudness (drives the mouth). size: output pixels (square).
colors: dict with hex strings body, skin, ink, glow.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

SS = 2  # supersampling for smooth edges
_glow_cache = {}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _glow(S, color):
    key = (S, color)
    if key not in _glow_cache:
        layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([S * .1, S * .08, S * .9, S * .88], fill=_rgb(color) + (70,))
        _glow_cache[key] = layer.filter(ImageFilter.GaussianBlur(S * .08))
    return _glow_cache[key].copy()


def draw(t, level, size, colors):
    S = size * SS
    img = _glow(S, colors["glow"])
    d = ImageDraw.Draw(img)
    ink, skin, body = _rgb(colors["ink"]), _rgb(colors["skin"]), _rgb(colors["body"])
    bob = math.sin(t * 2.0) * 0.012
    tilt = math.sin(t * 0.9) * 0.01

    def P(x, y):
        return (x * S, (y + bob) * S)

    def ell(cx, cy, rx, ry, fill):
        a, b = P(cx - rx, cy - ry), P(cx + rx, cy + ry)
        d.ellipse([a[0], a[1], b[0], b[1]], fill=fill)

    # shoulders and body
    a, b = P(.16, .66), P(.84, 1.2)
    d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=S * .14, fill=body)
    # neck
    a, b = P(.44, .55), P(.56, .70)
    d.rectangle([a[0], a[1], b[0], b[1]], fill=skin)
    # head (slight tilt by shifting x of features)
    hx = .5 + tilt
    ell(hx, .38, .23, .24, skin)
    # eyes: blink every 3.4s for 0.15s
    blink = (t % 3.4) < 0.15
    look_x, look_y = math.sin(t * 0.7) * .014, math.sin(t * 0.43) * .008
    for ex in (hx - .085, hx + .085):
        ell(ex, .37, .06, .07 * (0.12 if blink else 1), (255, 255, 255))
        if not blink:
            ell(ex + look_x, .37 + look_y, .026, .03, ink)
    # deadpan brows, lifted a touch with loudness
    lift = level * .012
    for ex in (hx - .085, hx + .085):
        a, b = P(ex - .06, .285 - lift), P(ex + .06, .285 - lift)
        d.line([a, b], fill=ink, width=int(S * .013))
    # mouth follows narration loudness
    mh = .006 + level * .05
    ell(hx, .49, .042, mh, ink)
    # floating thought bubbles
    for k, (bx, by, r) in enumerate(((.80, .30, .018), (.86, .20, .028), (.93, .08, .04))):
        off = math.sin(t * 1.3 + k) * .012
        a, b = (bx - r) * S, (by - r + off) * S
        d.ellipse([a, b, a + 2 * r * S, b + 2 * r * S], fill=(255, 255, 255, 150))
    return img.resize((size, size), Image.LANCZOS)
