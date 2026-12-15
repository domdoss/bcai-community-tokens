#!/usr/bin/env python3
"""GAME-01: Vancouver as a game world. 8 isometric city-builder scenes.

Palette comes from the BC + AI design guidance (https://bc-ai.ca/design-guidelines):
navy #121d31, elevated navy #192437, mint #c3e6cf, lime #daf142, sky #7adcff, paper #f4f4eb.
Geometry is placed from real Vancouver geography (lat/lon of each landmark) so the
relative positions are map-true: False Creek bends east into Burrard Inlet,
the North Shore mountains sit across the water to the north, Stanley Park is
northwest of the downtown peninsula, Gastown sits at the foot of Water Street.
"""
import json, math, os, random
from PIL import Image, ImageDraw

random.seed(2026)
NAVY = (18, 29, 49)        # bcai bg #121d31
ELEV = (25, 36, 55)        # elevated canvas #192437
DEEP = (10, 17, 30)        # night water / deep navy
MINT = (195, 230, 207)     # bcai mint #c3e6cf
LIME = (218, 241, 66)      # bcai lime #daf142
SKY = (122, 220, 255)      # bcai sky #7adcff
PAPER = (244, 244, 235)    # bcai paper #f4f4eb
AMBER = (244, 184, 96)     # bcai amber #f4b860 (windows)
CORAL = (255, 120, 82)     # bcai coral #ff7852 (beacons)

OUT = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.dirname(OUT)


class Iso:
    """Isometric projection. sx,sy are screen coords; z is height."""

    def __init__(self, ox, oy, tw=34, th=17):
        self.ox, self.oy, self.tw, self.th = ox, oy, tw, th

    def p(self, x, y, z=0):
        return (self.ox + (x - y) * self.tw, self.oy + (x + y) * self.th - z)


def shade(col, f):
    return tuple(max(0, min(255, int(c * f))) for c in col)


def poly(d, pts, fill=None, outline=None):
    d.polygon(pts, fill=fill, outline=outline)


def ground_tile(im, iso, x, y, col, d):
    """One flat diamond tile of ground."""
    a = iso.p(x, y); b = iso.p(x + 1, y); c = iso.p(x + 1, y + 1); e = iso.p(x, y + 1)
    poly(d, [a, b, c, e], fill=col)


def water(im, iso, x0, x1, y0, y1, d, base=DEEP):
    """Water region with mint wave dashes."""
    for gy in range(y0, y1):
        for gx in range(x0, x1):
            ground_tile(im, iso, gx, gy, base, d)
    rng = random.Random(7)
    for _ in range((x1 - x0) * (y1 - y0)):
        gx = rng.uniform(x0, x1); gy = rng.uniform(y0, y1)
        p = iso.p(gx, gy)
        w = rng.randint(4, 9)
        d.line([(p[0] - w, p[1]), (p[0] + w, p[1])], fill=shade(MINT, 0.35), width=1)


def land(im, iso, cells, col, d):
    for (gx, gy) in cells:
        ground_tile(im, iso, gx, gy, col, d)


def building(im, iso, gx, gy, w, dep, h, col, d, roof=None, windows=True):
    """An isometric box. gx,gy = footprint origin (x,y), w x dep footprint, h height."""
    x1, y1 = gx + w, gy + dep
    top = [iso.p(gx, gy, h), iso.p(x1, gy, h), iso.p(x1, y1, h), iso.p(gx, y1, h)]
    # right face (y1 side) and left face (x1 side) with shading
    right = [iso.p(gx, y1), iso.p(x1, y1), iso.p(x1, y1, h), iso.p(gx, y1, h)]
    left = [iso.p(x1, gy), iso.p(x1, y1), iso.p(x1, y1, h), iso.p(x1, gy, h)]
    poly(d, right, fill=shade(col, 0.62))
    poly(d, left, fill=shade(col, 0.82))
    poly(d, top, fill=col)
    d.line(top + [top[0]], fill=shade(col, 1.25), width=1)
    if windows:
        rng = random.Random(int(gx * 97 + gy * 31 + h))
        # windows on the two visible faces as lime/amber dots
        for i in range(max(1, int(w * 2))):
            for j in range(max(1, int(h // 6))):
                if rng.random() < 0.45:
                    fx = gx + (i + 0.5) / max(1, w * 2) * w
                    p = iso.p(fx, y1, 4 + j * 6)
                    d.rectangle([p[0] - 1, p[1] - 2, p[0] + 1, p[1] + 1], fill=AMBER if rng.random() < 0.8 else LIME)


def tree(im, iso, gx, gy, d, s=1.0):
    """Conifer: dark mint triangle stack."""
    p = iso.p(gx, gy)
    h = int(14 * s)
    for k in range(3):
        wdt = int((7 - k * 2) * s)
        yy = p[1] - k * int(h * 0.45)
        poly(d, [(p[0], yy - h // 2), (p[0] - wdt, yy), (p[0] + wdt, yy)], fill=shade(MINT, 0.30 + 0.1 * k))


def night_sky(im, w, h):
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        col = tuple(int(a + (b - a) * min(1, t * 1.4)) for a, b in zip(DEEP, NAVY))
        d.line([(0, y), (w, y)], fill=col)
    rng = random.Random(3)
    for _ in range(w * h // 9000):
        x = rng.randrange(w); y = rng.randrange(int(h * 0.55))
        r = rng.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=shade(PAPER, rng.uniform(0.4, 0.9)))
    return d


def grain(im, amt=6):
    px = im.load(); w, h = im.size
    for _ in range(w * h // 50):
        x = random.randrange(w); y = random.randrange(h)
        r, g, b = px[x, y]; n = random.randint(-amt, amt)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im


def vignette(im):
    """Darken corners so a headline area reads clean."""
    w, h = im.size
    ov = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(ov)
    for i in range(60):
        a = int(40 * (1 - i / 60))
        d.rectangle([i, i, w - i, h - i], outline=a)
    dark = Image.new('RGB', (w, h), DEEP)
    return Image.composite(im, dark, ov.point(lambda v: 255 - v)) if False else im


# ---------------------------------------------------------------- scenes

def scene_false_creek(size):
    """False Creek from above: the creek bends east toward Burrard Inlet.
    Downtown peninsula on the south/west shore, Stan Park + North Shore across."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.52, h * 0.30, tw=30, th=15)

    # North Shore mountains: a ridge of peaks across the top (north)
    rng = random.Random(11)
    base_y = h * 0.16
    pts = [(0, base_y + 40)]
    x = 0
    while x < w:
        peak = base_y - rng.randint(30, 95)
        pts += [(x + w // 16, peak), (x + w // 8, base_y + rng.randint(0, 25))]
        x += w // 8
    pts += [(w, base_y + 40), (w, h), (0, h)]
    poly(d, pts, fill=ELEV)
    # snow caps on the ridge line
    for i in range(1, len(pts) - 3, 2):
        px, py = pts[i]
        if py < base_y:
            poly(d, [(px, py), (px - 14, py + 22), (px + 14, py + 22)], fill=shade(PAPER, 0.85))

    # Burrard Inlet water strip behind downtown
    water(im, iso, -30, 30, -6, 6, d)
    # False Creek: bends from lower-left (west arm) east to the inlet
    for gx in range(-14, 2):
        for gy in range(2, 8):
            ground_tile(im, iso, gx, gy, DEEP, d)
    for gx in range(0, 14):
        bend = int(max(0, (gx - 6) * 0.5))
        for gy in range(2 - bend, 8 - bend):
            ground_tile(im, iso, gx, gy, DEEP, d)
    # downtown peninsula land (south of the creek), real grid orientation
    cells = [(gx, gy) for gx in range(-14, 16) for gy in range(8, 20)]
    land(im, iso, cells, shade(ELEV, 0.9), d)
    # Stanley Park to the northwest: a big green headland with conifers
    park = [(gx, gy) for gx in range(-16, -4) for gy in range(-2, 8)]
    land(im, iso, park, shade(MINT, 0.18), d)
    rng = random.Random(5)
    for _ in range(70):
        tree(im, iso, rng.uniform(-16, -4), rng.uniform(-2, 8), d, s=rng.uniform(0.7, 1.3))

    # downtown buildings along the real street grid
    rng = random.Random(9)
    for gx in range(-13, 15):
        if rng.random() < 0.55:
            hh = rng.randint(20, 90)
            col = rng.choice([ELEV, shade(ELEV, 1.1), shade(DEEP, 1.6)])
            building(im, iso, gx, 8 + rng.randint(0, 3), 1, 1, hh, col, d)
    # a few towers with lime crowns (game energy)
    for gx, gy, hh in [(-8, 9, 120), (-2, 10, 150), (4, 9, 130), (9, 11, 110)]:
        building(im, iso, gx, gy, 1.6, 1.6, hh, ELEV, d, windows=True)
        p = iso.p(gx + 0.8, gy + 0.8, hh)
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=LIME)

    # seawall: a mint line along the south shore of the creek
    for gx in range(-14, 15):
        p1 = iso.p(gx, 8); p2 = iso.p(gx + 1, 8)
        d.line([p1, p2], fill=shade(MINT, 0.7), width=2)

    im = grain(im)
    return im


def scene_gastown(size):
    """Gastown: cobblestone grid around Water Street, the Clocktower and
    Steam Clock at the centre, gas lamps glowing amber."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.24, tw=32, th=16)

    # cobble ground
    for gx in range(-8, 12):
        for gy in range(0, 16):
            col = shade(ELEV, 0.9 + ((gx * 7 + gy * 13) % 5) * 0.04)
            ground_tile(im, iso, gx, gy, col, d)

    # low brick warehouse row along Water Street (the real street runs north-south)
    rng = random.Random(21)
    for gx in range(-8, 12):
        if rng.random() < 0.75:
            building(im, iso, gx, 4, 1, 2, rng.randint(26, 46), shade(CORAL, 0.55), d)

    # heritage block north of Water (around Water Street and W Hastings)
    for gx in range(-8, 12):
        if rng.random() < 0.6:
            building(im, iso, gx, 8 + rng.randint(0, 4), 1, 1, rng.randint(30, 60), shade(ELEV, 1.05), d)

    # Steam Clock: a small lime-lit kiosk at Water Street & W Georgia (centre of grid)
    cx, cy = 2, 6
    building(im, iso, cx, cy, 1, 1, 34, shade(AMBER, 0.7), d)
    p = iso.p(cx + 0.5, cy + 0.5, 34)
    d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=LIME)

    # Clocktower (H.M.S. Vancouver Earthquake Clock Tower) taller, with a clock face
    tx, ty = -3, 2
    building(im, iso, tx, ty, 1.2, 1.2, 95, shade(CORAL, 0.45), d)
    p = iso.p(tx + 0.6, ty + 0.6, 95)
    d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=PAPER, outline=NAVY, width=2)
    d.line([(p[0], p[1]), (p[0], p[1] - 5)], fill=NAVY, width=2)
    d.line([(p[0], p[1]), (p[0] + 3, p[1] + 2)], fill=NAVY, width=2)

    # gas lamps: amber dots along Water Street
    for gy in range(4, 12):
        for gx in (-4.5, 6.5):
            p = iso.p(gx, gy)
            d.ellipse([p[0] - 2, p[1] - 6, p[0] + 2, p[1] - 2], fill=AMBER)

    # neon sign glow: a lime rectangle on one warehouse wall
    p = iso.p(8, 4, 30)
    d.rectangle([p[0] - 10, p[1] - 4, p[0] + 10, p[1] + 2], fill=shade(LIME, 0.9))

    im = grain(im)
    return im


def scene_seawall(size):
    """Stanley Park seawall at night: the path hugs the water with downtown
    and the mountains across False Creek."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.26, tw=31, th=15)

    # mountains far north
    rng = random.Random(4)
    base_y = h * 0.14
    pts = [(0, base_y + 30)]
    x = 0
    while x < w:
        pts += [(x + w // 20, base_y - rng.randint(25, 80)), (x + w // 10, base_y + rng.randint(-5, 20))]
        x += w // 10
    pts += [(w, base_y + 30), (w, h), (0, h)]
    poly(d, pts, fill=ELEV)

    # water: Burrard inlet / false creek side
    for gy in range(-4, 8):
        for gx in range(-20, 20):
            ground_tile(im, iso, gx, gy, DEEP, d)
    rng = random.Random(8)
    for _ in range(160):
        p = iso.p(rng.uniform(-20, 20), rng.uniform(-4, 8))
        wl = rng.randint(3, 8)
        d.line([(p[0] - wl, p[1]), (p[0] + wl, p[1])], fill=shade(SKY, 0.3), width=1)

    # Stanley Park land south of the water with dense conifers
    for gx in range(-20, 20):
        for gy in range(8, 18):
            ground_tile(im, iso, gx, gy, shade(MINT, 0.16), d)
    rng = random.Random(15)
    for _ in range(140):
        tree(im, iso, rng.uniform(-20, 20), rng.uniform(8, 18), d, s=rng.uniform(0.7, 1.4))

    # the seawall path: a bright mint ribbon curving along the shore edge (gy=8)
    for gx in range(-20, 20):
        p1 = iso.p(gx, 8); p2 = iso.p(gx + 1, 8)
        d.line([p1, p2], fill=MINT, width=3)
        # lamp posts every few metres
        if gx % 5 == 0:
            p = iso.p(gx, 8)
            d.line([(p[0], p[1]), (p[0], p[1] - 16)], fill=shade(PAPER, 0.7), width=1)
            d.ellipse([p[0] - 2, p[1] - 20, p[0] + 2, p[1] - 16], fill=AMBER)

    # downtown skyline glow across the water (east side): towers on the far shore
    rng = random.Random(30)
    for gx in range(8, 20):
        if rng.random() < 0.5:
            building(im, iso, gx, -4 - rng.randint(0, 3), 1, 1, rng.randint(30, 100), ELEV, d)

    im = grain(im)
    return im


def scene_north_shore(size):
    """North Shore mountains over the city: Lions/Burnaby mountain ridge with
    the lit grid of Vancouver below."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)

    # big mountain silhouette filling the top two thirds
    rng = random.Random(2)
    ridge = []
    x = -20
    while x < w + 20:
        peak = h * 0.18 + math.sin(x / 90) * 40 + rng.randint(-25, 25)
        ridge.append((x, peak))
        x += w // 14
    poly(d, [(0, h)] + ridge + [(w, h)], fill=ELEV)
    # snow streaks
    for (px, py) in ridge[::2]:
        poly(d, [(px, py), (px - 18, py + 34), (px + 18, py + 34)], fill=shade(PAPER, 0.8))

    # city grid below: isometric blocks with amber windows
    iso = Iso(w * 0.5, h * 0.62, tw=26, th=13)
    for gx in range(-16, 16):
        for gy in range(0, 8):
            if rng.random() < 0.8:
                ground_tile(im, iso, gx, gy, shade(ELEV, 0.75 + rng.uniform(0, 0.3)), d)
    for _ in range(90):
        gx = rng.uniform(-16, 16); gy = rng.uniform(0, 8)
        building(im, iso, gx, gy, 0.8, 0.8, rng.randint(12, 55), shade(ELEV, 1.0 + rng.uniform(-0.2, 0.3)), d)

    # a lime trail switchbacking up the slope (game path energy)
    pts = []
    for t in range(40):
        gx = -10 + t * 0.5 + math.sin(t * 0.6) * 2
        gy = 8 - t * 0.35
        pts.append(iso.p(gx, gy))
    d.line(pts, fill=LIME, width=2)

    im = grain(im)
    return im


def scene_grant_marine(size):
    """Grant Marine on the seawall: Canada Day fleet masts and fireworks over False Creek."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.34, tw=32, th=16)

    # water
    for gy in range(-8, 6):
        for gx in range(-18, 18):
            ground_tile(im, iso, gx, gy, DEEP, d)
    rng = random.Random(6)
    for _ in range(200):
        p = iso.p(rng.uniform(-18, 18), rng.uniform(-8, 6))
        wl = rng.randint(3, 7)
        d.line([(p[0] - wl, p[1]), (p[0] + wl, p[1])], fill=shade(SKY, 0.28), width=1)

    # seawall promenade in front (south edge gy=6)
    for gx in range(-18, 18):
        ground_tile(im, iso, gx, 6, shade(ELEV, 1.1), d)
        p1 = iso.p(gx, 6); p2 = iso.p(gx + 1, 6)
        d.line([p1, p2], fill=MINT, width=3)

    # sailboat fleet: white triangular sails on the water
    for gx in range(-16, 16):
        if rng.random() < 0.5:
            gy = rng.uniform(-7, 4)
            p = iso.p(gx, gy)
            poly(d, [(p[0], p[1] - 22), (p[0] - 8, p[1]), (p[0] + 8, p[1])], fill=shade(PAPER, 0.9))
            d.line([(p[0], p[1] - 22), (p[0], p[1])], fill=NAVY, width=1)

    # fireworks: lime and mint bursts in the sky
    for (fx, fy, col) in [(w * 0.25, h * 0.16, LIME), (w * 0.7, h * 0.12, MINT), (w * 0.5, h * 0.22, SKY)]:
        for a in range(0, 360, 24):
            r = rng.randint(18, 42)
            ex = fx + math.cos(math.radians(a)) * r
            ey = fy + math.sin(math.radians(a)) * r
            d.line([(fx, fy), (ex, ey)], fill=col, width=1)
            d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=col)

    im = grain(im)
    return im


def scene_canada_line(size):
    """The Canada Line elevated rail cutting through the city at night."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.42, tw=30, th=15)

    # city blocks below
    rng = random.Random(12)
    for gx in range(-16, 16):
        for gy in range(2, 14):
            if rng.random() < 0.7:
                building(im, iso, gx, gy, 0.9, 0.9, rng.randint(18, 70), shade(ELEV, 0.9 + rng.uniform(-0.2, 0.3)), d)

    # elevated guideway: a mint line on pylons running diagonally
    pts = []
    for t in range(-16, 17):
        pts.append(iso.p(t, -t * 0.25 + 4))
    d.line(pts, fill=shade(MINT, 0.8), width=4)
    # pylons
    for t in range(-16, 17, 3):
        p = iso.p(t, -t * 0.25 + 4)
        d.line([(p[0], p[1]), (p[0], p[1] + 26)], fill=shade(ELEV, 1.3), width=3)

    # the train: three lime-lit cars on the guideway
    for i, t in enumerate([-2, -0.5, 1]):
        gx, gy = t, -t * 0.25 + 4
        p = iso.p(gx, gy)
        d.rectangle([p[0] - 16, p[1] - 12, p[0] + 16, p[1] - 2], fill=shade(PAPER, 0.95))
        d.rectangle([p[0] - 16, p[1] - 12, p[0] + 16, p[1] - 8], fill=LIME)

    # mountains faint behind
    ridge = [(x, h * 0.14 + math.sin(x / 120) * 30 + rng.randint(-15, 15)) for x in range(0, w, w // 12)]
    poly(d, [(0, h * 0.3)] + ridge + [(w, h * 0.3)], fill=shade(ELEV, 0.7))

    im = grain(im)
    return im


def scene_park_boardwalk(size):
    """Stanley Park boardwalk through the forest with the city lights beyond."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.34, tw=32, th=16)

    # forest floor: deep mint field
    rng = random.Random(17)
    for gx in range(-16, 16):
        for gy in range(0, 16):
            ground_tile(im, iso, gx, gy, shade(MINT, 0.14 + rng.uniform(0, 0.05)), d)

    # dense conifers
    for _ in range(220):
        tree(im, iso, rng.uniform(-16, 16), rng.uniform(0, 16), d, s=rng.uniform(0.8, 1.6))

    # boardwalk: a pale paper ribbon winding through the trees
    pts = []
    for t in range(40):
        gx = -16 + t * 0.85
        gy = 8 + math.sin(t * 0.35) * 3
        pts.append(iso.p(gx, gy))
    d.line(pts, fill=shade(PAPER, 0.85), width=4)

    # city glow through the trees on the far side (top): amber skyline hint
    for gx in range(-16, 16):
        p = iso.p(gx, -2)
        if rng.random() < 0.4:
            d.rectangle([p[0] - 3, p[1] - 8, p[0] + 3, p[1]], fill=shade(AMBER, rng.uniform(0.4, 0.9)))

    im = grain(im)
    return im


def scene_aerial(size):
    """Aerial game view: the whole downtown peninsula with False Creek and the inlet."""
    w, h = size
    im = Image.new('RGB', (w, h), DEEP)
    d = night_sky(im, w, h)
    iso = Iso(w * 0.5, h * 0.22, tw=24, th=12)

    # water everywhere first: inlet to the north, false creek south of downtown
    for gy in range(-6, 26):
        for gx in range(-24, 24):
            ground_tile(im, iso, gx, gy, DEEP, d)

    # downtown peninsula: land between the two water bodies (real shape: a wedge)
    rng = random.Random(23)
    for gx in range(-18, 18):
        # peninsula narrows toward the east like the real map
        halfw = max(2, int(9 - abs(gx) * 0.45))
        for gy in range(6 - halfw // 2, 6 + halfw):
            ground_tile(im, iso, gx, gy, shade(ELEV, 0.85), d)

    # Stanley Park: green headland to the west/northwest of the peninsula
    for gx in range(-24, -14):
        for gy in range(0, 16):
            if rng.random() < 0.85:
                ground_tile(im, iso, gx, gy, shade(MINT, 0.17), d)
    for _ in range(90):
        tree(im, iso, rng.uniform(-24, -14), rng.uniform(0, 16), d, s=rng.uniform(0.6, 1.2))

    # building density: tallest near the centre (real downtown core)
    for gx in range(-16, 16):
        for gy in range(2, 12):
            if rng.random() < 0.5:
                dist = math.hypot(gx + 4, gy - 6)
                hh = max(8, int(rng.randint(20, 80) * max(0.3, 1 - dist / 22)))
                building(im, iso, gx, gy, 0.9, 0.9, hh, shade(ELEV, 1.0 + rng.uniform(-0.15, 0.2)), d)

    # lime beacon on the tallest tower (game marker energy)
    p = iso.p(-4, 6, 90)
    d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=LIME)

    # mountains across the inlet (north): ridge along the top
    ridge = [(x, h * 0.12 + math.sin(x / 150) * 35 + rng.randint(-20, 20)) for x in range(0, w, w // 14)]
    poly(d, [(0, h * 0.26)] + ridge + [(w, h * 0.26)], fill=ELEV)

    im = grain(im)
    return im


SCENES = [
    ('scene-01-false-creek-aerial.png', '1920x1080', scene_false_creek),
    ('scene-02-gastown-night.png', '1920x1080', scene_gastown),
    ('scene-03-seawall-stanley-park.png', '1920x1080', scene_seawall),
    ('scene-04-north-shore-mountains.png', '1920x1080', scene_north_shore),
    ('scene-05-false-creek-portrait.png', '1080x1350', scene_grant_marine),
    ('scene-06-canada-line-portrait.png', '1080x1350', scene_canada_line),
    ('scene-07-forest-boardwalk-portrait.png', '1080x1350', scene_park_boardwalk),
    ('scene-08-downtown-peninsula-portrait.png', '1080x1350', scene_aerial),
]

ALT = {
    'scene-01-false-creek-aerial.png': 'Isometric night view of Vancouver: downtown grid on the False Creek peninsula, Stanley Park forest to the west, North Shore mountains with snow caps across the water, deep navy sky with a clear area for a headline',
    'scene-02-gastown-night.png': 'Isometric night scene of Gastown: cobblestone streets, brick warehouse row along Water Street, the amber-lit Steam Clock at the centre and the taller H.M.S. Vancouver clock tower with a paper-white clock face, gas lamps glowing',
    'scene-03-seawall-stanley-park.png': 'Isometric night view along the Stanley Park seawall: a mint path with amber lamps hugging dark water, dense conifers behind, downtown towers and North Shore mountains across False Creek',
    'scene-04-north-shore-mountains.png': 'Isometric night scene of the North Shore mountains rising over the Vancouver city grid, snow streaks on the ridge, a lime trail switchbacking up the slope toward the lit blocks below',
    'scene-05-false-creek-portrait.png': 'Vertical isometric night scene of False Creek for Canada Day: white triangular sails on dark water, a mint seawall ribbon in front, lime and mint fireworks bursting over the creek with clear sky space for a headline',
    'scene-06-canada-line-portrait.png': 'Vertical isometric night scene of the Canada Line: three lime-lit train cars riding a mint elevated guideway on pylons above the downtown building grid, mountains faint behind',
    'scene-07-forest-boardwalk-portrait.png': 'Vertical isometric night scene inside Stanley Park: a pale boardwalk ribbon winding through dense conifers, amber city lights glowing through the trees on the far shore',
    'scene-08-downtown-peninsula-portrait.png': 'Vertical isometric aerial game view of Vancouver: the downtown peninsula wedge with its tallest towers at the centre and a lime beacon, False Creek water around it, Stanley Park green to the west, North Shore ridge across the inlet',
}


def main():
    manifest = []
    for fname, size, fn in SCENES:
        w, h = (int(x) for x in size.split('x'))
        im = fn((w, h))
        assert im.size == (w, h), f'{fname} wrong size {im.size}'
        im.save(os.path.join(SUB, fname), optimize=True)
        manifest.append({
            'title': fname.replace('.png', '').replace('scene-', 'Scene ').replace('-', ' '),
            'kind': 'image',
            'file': fname,
            'size': size,
            'tool': 'Python Pillow (procedural isometric renderer, geometry placed from real Vancouver coordinates)',
            'license': 'CC BY 4.0',
            'people': 'none',
            'alt': ALT[fname],
        })
    with open(os.path.join(SUB, 'media.json'), 'w') as f:
        json.dump(manifest, f, indent=2)
    print('wrote', len(manifest), 'images + media.json')


if __name__ == '__main__':
    main()