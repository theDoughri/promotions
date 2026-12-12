"""The iPhone Duo around a captured frame, so the film reads as shot on the
device: the cover screen with its big right-hand corners and its camera disc,
the black bezel, the metal edge, the power button and the other half of the
fold peeking out on the left. Drawn here (the simulator does not capture its
own chrome), measured off Apple's simulator window.

Everything is drawn 2x and scaled down for clean edges, on the website's own
ground colour so the film needs no frame of its own on the page.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

GROUND = (243, 243, 241)          # --bg in baggo_web/src/styles/global.css
SCREEN = (700, 1018)              # the cover screen, the capture halved
BEZEL, METAL, MARGIN, PEEK, BUTTON = 12, 6, 30, 26, 5
R_LEFT, R_RIGHT = 26, 112         # the screen's small and large corner radii
CAMERA = (0.880, 0.072, 0.039)    # centre x, centre y, radius, as shares of the screen's width/height/width

SS = 2


def _rr(draw, box, radii, fill):
    """Rounded rectangle with a radius per corner (tl, tr, br, bl)."""
    x0, y0, x1, y1 = box
    tl, tr, br, bl = radii
    pts = []

    def arc(cx, cy, r, a0):
        for k in range(0, 31):
            a = math.radians(a0 + 90 * k / 30)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    arc(x0 + tl, y0 + tl, tl, 180)   # top-left
    arc(x1 - tr, y0 + tr, tr, 270)   # top-right
    arc(x1 - br, y1 - br, br, 0)     # bottom-right
    arc(x0 + bl, y1 - bl, bl, 90)    # bottom-left
    draw.polygon(pts, fill=fill)


def size():
    w = PEEK + SCREEN[0] + 2 * (BEZEL + METAL) + BUTTON + 2 * MARGIN
    h = SCREEN[1] + 2 * (BEZEL + METAL) + 2 * MARGIN
    return w + w % 2, h + h % 2


def frame(screen: Image.Image) -> Image.Image:
    W, H = size()
    s = SS
    sw, sh = SCREEN
    edge = BEZEL + METAL
    # Screen's top-left corner on the canvas.
    sx = MARGIN + PEEK + edge
    sy = MARGIN + edge

    # The drop shadow, on the ground.
    canvas = Image.new("RGB", (W * s, H * s), GROUND)
    shadow = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(shadow)
    _rr(d, ((sx - edge + 6) * s, (sy - edge + 22) * s, (sx + sw + edge - 6) * s, (sy + sh + edge + 18) * s),
        [(R_LEFT + edge) * s] * 1 + [(R_RIGHT + edge) * s] * 2 + [(R_LEFT + edge) * s], 70)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26 * s))
    canvas.paste((17, 18, 20), (0, 0), shadow)

    d = ImageDraw.Draw(canvas)
    body = ((sx - edge) * s, (sy - edge) * s, (sx + sw + edge) * s, (sy + sh + edge) * s)
    radii = [(R_LEFT + edge) * s, (R_RIGHT + edge) * s, (R_RIGHT + edge) * s, (R_LEFT + edge) * s]
    # The other half of the fold, behind and a little lower, on the left.
    _rr(d, (body[0] - PEEK * s, body[1] + 22 * s, body[0] + 90 * s, body[3] - 10 * s),
        [26 * s, 6 * s, 6 * s, 26 * s], (86, 86, 90))
    # Power button on the right edge.
    by0, by1 = sy + int(sh * 0.29), sy + int(sh * 0.44)
    _rr(d, (body[2] - 2 * s, by0 * s, body[2] + BUTTON * s, by1 * s), [2 * s] * 4, (74, 74, 78))
    # Metal edge, then the black bezel inside it.
    _rr(d, body, radii, (118, 118, 122))
    _rr(d, (body[0] + METAL * s, body[1] + METAL * s, body[2] - METAL * s, body[3] - METAL * s),
        [r - METAL * s for r in radii], (8, 8, 9))

    # The screen, cut to its own corners.
    scr = screen.convert("RGB").resize((sw * s, sh * s), Image.LANCZOS)
    mask = Image.new("L", (sw * s, sh * s), 0)
    _rr(ImageDraw.Draw(mask), (0, 0, sw * s - 1, sh * s - 1),
        [R_LEFT * s, R_RIGHT * s, R_RIGHT * s, R_LEFT * s], 255)
    canvas.paste(scr, (sx * s, sy * s), mask)

    # The camera disc.
    cx, cy = sx + CAMERA[0] * sw, sy + CAMERA[1] * sh
    r = CAMERA[2] * sw
    d.ellipse(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), fill=(0, 0, 0))
    return canvas.resize((W, H), Image.LANCZOS)
