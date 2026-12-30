"""Reel 08 · "नेट गेलं, बिल नाही?" · Ganesh dada, small-town market, Satara, New Year's Eve · Offline billing + sync · Live

Marathi on-screen text in Devanagari (app words "Offline", "Online", "Sync", "Bill" in English as the app shows them),
music (festive dhol groove -> silence at the power cut -> candle-light suspense pad -> groove back with the lights) + SFX,
no voice. Live: no "Coming soon" tag. No prices, no amounts, no bill counts, no battery or time claims: bills show items only.
The phone in scenes 4 and 6 shows an illustrated billing screen; pass --rec with Atharv's real screen recording to put the
real app there instead (scene 4 uses the start of the clip, scene 6 the last 4.5 s, where the bills sync).
Usage:
  python3 output/build_reel_08.py stills 1.2,4.5,8.5,14,22,26.5,31,33.5   -> output/stills_08.jpg
  python3 output/build_reel_08.py                                          -> output/reel-08-net-gela-bill-nahi.mp4
  python3 output/build_reel_08.py --rec path/to/screen.mp4                 -> same, with the real app in the phone
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, FB, FBI, FM, font, text_spr,
                      sticker_spr, blit, pop, eo, eio, back, cl, P, zoom_img, limb)

FPS = 60
REC = sys.argv[sys.argv.index("--rec") + 1] if "--rec" in sys.argv else None

# ======================= new look: New Year's Eve night market, indigo + candle orange =======================
IND = (34, 30, 92); IND_D = (14, 12, 44); IND_L = (70, 60, 150)
CANDLE = (255, 160, 50); CANDLE_L = (255, 214, 120)
WOOD = (120, 72, 40); WOOD_L = (150, 96, 58); STEEL = (196, 202, 210); STEEL_D = (150, 158, 170)
WALL = (232, 214, 182); TEAL = (30, 120, 120)
FAIRY = [(255, 90, 90), (255, 210, 60), (90, 220, 120), (90, 170, 255), (255, 140, 220)]

def lights_pts(x0, x1, y, sag, n):
    return [(x0 + (x1 - x0) * k / n, y + sag * math.sin(math.pi * k / n)) for k in range(n + 1)]
STRINGS = [lights_pts(0, W, 150, 60, 18), lights_pts(0, W, 560, 40, 18), lights_pts(70, W - 70, 1330, 24, 16)]

def market_draw(d, S):
    # night sky + distant rooftops of the lane
    for y in range(0, 700, 4):
        k = y / 700; c = tuple(int(IND_D[i] * (1 - k) + IND[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    rnd = random.Random(8)
    for _ in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(20, 300); r = rnd.uniform(1.5, 3.5)
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(230, 230, 255))
    for (x0, x1, top, c) in ((0, 260, 260, (40, 34, 86)), (230, 520, 330, (48, 40, 100)), (560, 840, 290, (40, 34, 86)), (820, W, 240, (48, 40, 100))):
        d.rectangle((x0 * S, top * S, x1 * S, 700 * S), fill=c)
        for xx in range(x0 + 30, x1 - 40, 80):
            for yy in range(top + 40, 640, 110):
                d.rectangle((xx * S, yy * S, (xx + 36) * S, (yy + 50) * S), fill=(255, 210, 110) if rnd.random() < 0.55 else (30, 26, 70))
    # shop front: wooden frame, teal board with the shop's name
    d.rectangle((0, 300 * S, W * S, 330 * S), fill=(80, 46, 26))
    d.rectangle((0, 330 * S, 70 * S, H * S), fill=WOOD); d.rectangle(((W - 70) * S, 330 * S, W * S, H * S), fill=WOOD)
    d.rounded_rectangle((90 * S, 340 * S, (W - 90) * S, 520 * S), radius=20 * S, fill=TEAL)
    d.rounded_rectangle((104 * S, 354 * S, (W - 104) * S, 506 * S), radius=14 * S, outline=MUST, width=5 * S)
    d.text((W / 2 * S, 412 * S), "गणेश किराणा स्टोअर", font=font(FB, 60 * S), fill=WHITE, anchor="mm")
    d.text((W / 2 * S, 474 * S), "सातारा", font=font(FB, 32 * S), fill=MUST, anchor="mm")
    # inside: shelves of steel jars and snack packets (no brands)
    d.rectangle((70 * S, 540 * S, (W - 70) * S, 1400 * S), fill=WALL)
    for sy in (780, 990, 1200):
        x = 100; rnd2 = random.Random(sy)
        while x < W - 130:
            if rnd2.random() < 0.5:
                w = rnd2.randint(60, 84); h = rnd2.randint(110, 160)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=10 * S, fill=STEEL)
                d.rectangle(((x + 8) * S, (sy - h + 6) * S, (x + 18) * S, (sy - 8) * S), fill=(236, 240, 246))
                d.rounded_rectangle(((x - 4) * S, (sy - h - 10) * S, (x + w + 4) * S, (sy - h + 6) * S), radius=6 * S, fill=STEEL_D)
            else:
                w = rnd2.randint(54, 76); h = rnd2.randint(90, 130); c = rnd2.choice([RED, MUST, GREEN, (60, 120, 190), (240, 120, 40), (150, 60, 160)])
                d.polygon([(x * S, (sy - h) * S), ((x + w) * S, (sy - h) * S), ((x + w - 4) * S, sy * S), ((x + 4) * S, sy * S)], fill=c)
                d.rectangle(((x + 4) * S, (sy - h) * S, (x + w - 4) * S, (sy - h + 10) * S), fill=tuple(int(v * 0.8) for v in c))
                d.ellipse(((x + w / 2 - 16) * S, (sy - h * 0.6) * S, (x + w / 2 + 16) * S, (sy - h * 0.6 + 32) * S), fill=(252, 246, 230))
            x += w + rnd2.randint(8, 16)
        d.rectangle((90 * S, sy * S, (W - 90) * S, (sy + 18) * S), fill=WOOD)
    # counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for k in range(6): d.line((0, (1480 + k * 80) * S, W * S, (1480 + k * 80) * S), fill=(100, 58, 32), width=4 * S)
    for pts in STRINGS:   # the fairy-light wire
        d.line([(x * S, y * S) for x, y in pts], fill=(30, 30, 30), width=3 * S)

BG = L.pil_bg(market_draw, IND)
COUNTER_Y = 1400
def counter(img, x0=0, x1=W): img[COUNTER_Y:, x0:x1] = BG[COUNTER_Y:, x0:x1]

def darken(img, k=0.22):
    """power cut: everything drops to blue-black"""
    out = img.astype(np.float32) * k + np.array((8, 10, 34), np.float32) * (1 - k)
    return out.astype(np.uint8)

def fairy(img, lt, on=1.0):
    if on <= 0: return
    for si, pts in enumerate(STRINGS):
        for k, (x, y) in enumerate(pts):
            c = FAIRY[(k + si) % 5]
            tw = 0.6 + 0.4 * math.sin(lt * 5 + k * 1.7 + si)
            glow(img, x, y + 12, 26, c, 0.45 * on * tw)
            cv2.circle(img, P(x, y + 12), 9, tuple(int(v * on + 30 * (1 - on)) for v in c), -1, cv2.LINE_AA)

def street_draw(d, S):
    for y in range(0, 1200, 4):
        k = y / 1200; c = tuple(int(IND_D[i] * (1 - k) + IND_L[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    for sd in (-1, 1):
        xa, xb = (0, 380) if sd < 0 else (700, W)
        pts = [(xa * S, 260 * S), (xb * S, 560 * S), (xb * S, 1200 * S), (xa * S, 1560 * S)] if sd < 0 else \
              [(xa * S, 560 * S), (xb * S, 260 * S), (xb * S, 1560 * S), (xa * S, 1200 * S)]
        d.polygon(pts, fill=(52, 44, 104) if sd < 0 else (60, 50, 116))
        for k in range(4):
            if sd < 0: x0_, x1_ = 20 + k * 90, 80 + k * 90
            else: x0_, x1_ = W - 80 - k * 90, W - 20 - k * 90
            for yy in range(760 + (3 - k) * 40, 1260 - k * 40, 120):
                d.rectangle((x0_ * S, yy * S, x1_ * S, (yy + 60) * S), fill=(255, 200, 110) if (yy // 120 + k) % 3 else (36, 30, 76))
    d.polygon([(0, 1560 * S), (380 * S, 1200 * S), (700 * S, 1200 * S), (W * S, 1560 * S), (W * S, H * S), (0, H * S)], fill=(70, 58, 84))
    for k in range(5): d.line((0, (1260 + k * 150) * S, W * S, (1260 + k * 150) * S), fill=(60, 50, 74), width=3 * S)
BG_ST = L.pil_bg(street_draw, IND)

def bg_grad(c1, c2):
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        k = y / H; bg[y] = tuple(int(c1[i] * (1 - k) + c2[i] * k) for i in range(3))
    return bg
BG_CANDLE = bg_grad((30, 20, 40), (90, 44, 20))

# ======================= helpers =======================
def rr(img, x0, y0, x1, y1, r, col):
    r = int(max(1, min(r, (x1 - x0) / 2, (y1 - y0) / 2)))
    cv2.rectangle(img, P(x0 + r, y0), P(x1 - r, y1), col, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(x0, y0 + r), P(x1, y1 - r), col, -1, cv2.LINE_AA)
    for (a, b) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(img, P(a, b), r, col, -1, cv2.LINE_AA)

def tick(img, x, y, r, p=1.0, col=GREEN):
    if p <= 0: return
    cv2.circle(img, P(x, y), int(r * (0.5 + 0.5 * back(p))), col, -1, cv2.LINE_AA)
    if p > 0.5:
        cv2.polylines(img, [np.array([P(x - r * 0.42, y), P(x - r * 0.1, y + r * 0.36), P(x + r * 0.48, y - r * 0.36)], np.int32)],
                      False, WHITE, max(2, int(r * 0.2)), cv2.LINE_AA)

def cross(img, x, y, r, p=1.0):
    if p <= 0: return
    cv2.circle(img, P(x, y), int(r * (0.5 + 0.5 * back(p))), RED, -1, cv2.LINE_AA)
    if p > 0.5:
        for sd in (-1, 1): cv2.line(img, P(x - r * 0.4, y - sd * r * 0.4), P(x + r * 0.4, y + sd * r * 0.4), WHITE, max(2, int(r * 0.2)), cv2.LINE_AA)

def capf(img, lines, lt, t0, y=300, size=70, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None, x=W / 2):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), x, y, lt, t0, 0.36, rot, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.1) < 0.12

_GLOW = {}
def glow(img, x, y, r, col, a):
    key = int(r)
    if key not in _GLOW:
        R = int(r * 2); m = np.zeros((2 * R, 2 * R), np.float32); cv2.circle(m, (R, R), int(r), 1.0, -1, cv2.LINE_AA)
        _GLOW[key] = cv2.GaussianBlur(m, (0, 0), r / 2.5)[..., None]
    m = _GLOW[key]; R = m.shape[0] // 2
    x0, y0 = int(x) - R, int(y) - R
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if cx0 >= cx1 or cy0 >= cy1: return
    mm = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] * a
    roi = img[cy0:cy1, cx0:cx1].astype(np.float32)
    img[cy0:cy1, cx0:cx1] = (roi * (1 - mm) + np.array(col, np.float32) * mm).astype(np.uint8)

def candle(img, x, y, lt, lit=1.0, s=1.0, seed=0):
    rr(img, x - 26 * s, y - 120 * s, x + 26 * s, y, 8 * s, (250, 244, 226))
    cv2.ellipse(img, P(x, y), (int(60 * s), int(16 * s)), 0, 0, 360, (200, 200, 210), -1, cv2.LINE_AA)   # steel plate
    rr(img, x - 26 * s, y - 120 * s, x + 26 * s, y, 8 * s, (250, 244, 226))
    cv2.line(img, P(x, y - 120 * s), P(x, y - 136 * s), INK, max(2, int(4 * s)))
    if lit > 0:
        fl = 1 + 0.12 * math.sin(lt * 23 + seed) + 0.08 * math.sin(lt * 37 + seed * 2)
        glow(img, x, y - 160 * s, 190 * s, CANDLE, 0.35 * lit)
        h = 52 * s * fl * (0.4 + 0.6 * lit)
        sway = 4 * s * math.sin(lt * 9 + seed)
        cv2.ellipse(img, P(x + sway, y - 140 * s - h * 0.35), (int(15 * s), int(h * 0.62)), 0, 0, 360, CANDLE, -1, cv2.LINE_AA)
        cv2.ellipse(img, P(x + sway * 0.6, y - 140 * s - h * 0.25), (int(7 * s), int(h * 0.36)), 0, 0, 360, CANDLE_L, -1, cv2.LINE_AA)

def signal_card(img, cx, cy, level, lt, s=1.0, crossed=0.0, alpha=1.0):
    """the hero prop: a big network-bars sticker; level 0..4 bars, crossed 0..1 pops a red cross"""
    w, h = 300 * s, 250 * s
    rr(img, cx - w / 2 + 10, cy - h / 2 + 16, cx + w / 2 + 10, cy + h / 2 + 16, 40 * s, (0, 0, 0))
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 40 * s, WHITE)
    for k in range(4):
        bh = (40 + 36 * k) * s; bx = cx - 100 * s + k * 56 * s; by = cy + 80 * s
        on = level > k + 0.5
        rr(img, bx, by - bh, bx + 38 * s, by, 8 * s, NAVY if on else (210, 214, 222))
    if crossed > 0: cross(img, cx + w / 2 - 30 * s, cy - h / 2 + 30 * s, 50 * s, crossed)

def queue_person(img, x, y, s, col, lt, seed=0, packet=None, wave_=0.0, alpha_dark=False):
    """a customer in the queue, as a flat silhouette with a snack packet held up"""
    bob = 6 * s * math.sin(lt * 3 + seed)
    cv2.ellipse(img, P(x, y + 260 * s), (int(130 * s), int(260 * s)), 0, 180, 360, col, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(x - 130 * s, y + 260 * s), P(x + 130 * s, y + 700 * s), col, -1)
    cv2.circle(img, P(x, y - 20 * s + bob), int(80 * s), col, -1, cv2.LINE_AA)
    if packet is not None:
        hx, hy = x + 120 * s, y + 80 * s - 40 * s * wave_ * abs(math.sin(lt * 8 + seed))
        limb(img, (x + 90 * s, y + 200 * s), (x + 150 * s, y + 170 * s), (hx, hy), 46 * s, col)
        rr(img, hx - 34 * s, hy - 70 * s, hx + 34 * s, hy + 20 * s, 8 * s, packet)
        cv2.ellipse(img, P(hx, hy - 26 * s), (int(16 * s), int(16 * s)), 0, 0, 360, (252, 246, 230), -1, cv2.LINE_AA)
        cv2.circle(img, P(hx, hy + 10 * s), int(24 * s), col, -1, cv2.LINE_AA)

QUEUE = [(130, 980, 0.72, (70, 60, 110), RED), (320, 940, 0.66, (90, 74, 120), MUST), (40, 1020, 0.8, (60, 50, 96), GREEN)]

# ======================= Ganesh dada =======================
INKB = (40, 30, 30)
G_SK = (186, 124, 86); G_SK_D = (154, 98, 64); G_HAIR = (50, 46, 46); G_GREY = (150, 146, 146)
SHIRT = (196, 220, 240); SHIRT_D = (160, 190, 220); SWEATER = (120, 44, 50); SWEATER_D = (90, 30, 36)
MUFF = (228, 171, 16); MUFF_D = (190, 60, 40)
def face(img, X, Y, S, t, mouth, blink, look, mood="neutral", eyes="normal"):
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 114), Y(12)), (int(20 * S), int(30 * S)), 0, 0, 360, G_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(116 * S), int(136 * S)), 0, 0, 360, G_SK, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        tilt = (8 if mood == "worried" else -6 if mood == "proud" else 0) * sd
        cv2.line(img, P(ex - 22 * S, ey - 40 * S + tilt * S), P(ex + 22 * S, ey - 42 * S - tilt * S), G_GREY, int(9 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        elif eyes == "wide":
            cv2.circle(img, P(ex, ey), int(22 * S), WHITE, -1, cv2.LINE_AA); cv2.circle(img, P(ex, ey), int(11 * S), INK, -1, cv2.LINE_AA)
        elif eyes == "happy":
            cv2.ellipse(img, P(ex, ey + 4 * S), (int(15 * S), int(12 * S)), 0, 180, 360, INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(12 * S), int(16 * S)), 0, 0, 360, G_SK_D, -1, cv2.LINE_AA)
    my = Y(86); lip = (130, 40, 46)
    if mouth == "smile": cv2.ellipse(img, P(hx(0), my - 6 * S), (int(32 * S), int(17 * S)), 0, 10, 170, lip, int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(38 * S), int(28 * S)), 0, 0, 180, (130, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(28 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o": cv2.ellipse(img, P(hx(0), my), (int(16 * S), int(22 * S)), 0, 0, 360, (130, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 15)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(24 * S), int(o * S)), 0, 0, 360, (130, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "blow": cv2.circle(img, P(hx(0), my), int(10 * S), (130, 30, 40), -1, cv2.LINE_AA)
    else: cv2.line(img, P(hx(-26), my), P(hx(26), my + 3 * S), lip, int(7 * S), cv2.LINE_AA)
    # thick salt-and-pepper moustache
    for sd in (-1, 1):
        cv2.ellipse(img, P(hx(sd * 26), Y(58)), (int(36 * S), int(14 * S)), sd * 12, 0, 360, G_HAIR, -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(sd * 30), Y(56)), (int(16 * S), int(5 * S)), sd * 12, 0, 360, G_GREY, -1, cv2.LINE_AA)
    return hx

def ganesh(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, mood="neutral", eyes="normal",
           rhand=None, lhand=None, phone=None, match=None, sweat=False, shade=1.0):
    """Ganesh dada, 48: light-blue shirt under a maroon sleeveless V-neck sweater, mustard-and-red muffler, moustache"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-165), Y(200)), P(X(165), Y(200)), P(X(195), Y(600)), P(X(-195), Y(600))], np.int32)
    cv2.fillPoly(img, [body], SHIRT, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(165 * S), int(60 * S)), 0, 180, 360, SHIRT, -1, cv2.LINE_AA)
    vest = np.array([P(X(-120), Y(190)), P(X(-40), Y(170)), P(X(0), Y(330)), P(X(40), Y(170)), P(X(120), Y(190)),
                     P(X(165), Y(600)), P(X(-165), Y(600))], np.int32)
    cv2.fillPoly(img, [vest], SWEATER, cv2.LINE_AA)
    for k in range(7): cv2.line(img, P(X(-150 + k * 50), Y(360)), P(X(-155 + k * 52), Y(596)), SWEATER_D, int(4 * S), cv2.LINE_AA)  # knit ribs
    cv2.line(img, P(X(-170), Y(560)), P(X(170), Y(560)), SWEATER_D, int(14 * S), cv2.LINE_AA)
    cv2.rectangle(img, P(X(-34), Y(110)), P(X(34), Y(170)), G_SK_D, -1, cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 155), Y(250))
        if hand is None: hand = (X(sd * 190), Y(520))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(48 * S), SHIRT, -1, cv2.LINE_AA)
        limb(img, sh, el, hand, 62 * S, SHIRT)
        cv2.line(img, P(el[0] + (hand[0] - el[0]) * 0.8 - 30 * S, el[1] + (hand[1] - el[1]) * 0.8), P(el[0] + (hand[0] - el[0]) * 0.8 + 30 * S, el[1] + (hand[1] - el[1]) * 0.8), SHIRT_D, int(8 * S), cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(32 * S), G_SK, -1, cv2.LINE_AA)
        return hand
    hl = arm(-1, lhand); hr = arm(1, rhand)
    if phone is not None:
        pts = cv2.boxPoints(((hr[0] - 6 * S, hr[1] - 56 * S), (74 * S, 136 * S), phone))
        cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
        cv2.circle(img, P(hr[0] + 6 * S, hr[1] - 4 * S), int(30 * S), G_SK, -1, cv2.LINE_AA)
    if match is not None:   # matchstick in the right hand; match = flame 0..1
        tip = (hr[0] + 50 * S, hr[1] - 50 * S)
        cv2.line(img, P(hr[0], hr[1]), P(*tip), (230, 200, 150), int(7 * S), cv2.LINE_AA)
        cv2.circle(img, P(*tip), int(8 * S), (180, 40, 30), -1, cv2.LINE_AA)
        if match > 0:
            glow(img, tip[0], tip[1] - 20 * S, 120 * S, CANDLE, 0.4 * match)
            cv2.ellipse(img, P(tip[0], tip[1] - 22 * S), (int(11 * S), int(24 * S * match)), 0, 0, 360, CANDLE, -1, cv2.LINE_AA)
    # muffler round the neck, one end hanging over the sweater
    cv2.ellipse(img, P(X(0), Y(165)), (int(110 * S), int(42 * S)), 0, 0, 360, MUFF, -1, cv2.LINE_AA)
    for k in range(5): cv2.line(img, P(X(-90 + k * 45), Y(135)), P(X(-90 + k * 45), Y(200)), MUFF_D, int(7 * S), cv2.LINE_AA)
    endp = np.array([P(X(40), Y(170)), P(X(100), Y(175)), P(X(110), Y(430)), P(X(54), Y(430))], np.int32)
    cv2.fillPoly(img, [endp], MUFF, cv2.LINE_AA)
    for k in range(4): cv2.line(img, P(X(44 + k * 1), Y(220 + k * 55)), P(X(106 + k * 1), Y(220 + k * 55)), MUFF_D, int(8 * S), cv2.LINE_AA)
    for k in range(5): cv2.line(img, P(X(58 + k * 12), Y(430)), P(X(58 + k * 12), Y(458)), MUFF, int(4 * S), cv2.LINE_AA)
    hx = face(img, X, Y, S, t, mouth, blink, look, mood, eyes)
    # short hair, grey at the temples, slightly receding
    cv2.ellipse(img, P(hx(0), Y(-82)), (int(118 * S), int(68 * S)), 0, 190, 350, G_HAIR, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        cv2.ellipse(img, P(hx(sd * 106), Y(-44)), (int(18 * S), int(42 * S)), 0, 0, 360, G_GREY, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-100)), (int(60 * S), int(22 * S)), 0, 0, 360, G_SK, -1, cv2.LINE_AA)   # receding forehead
    cv2.circle(img, P(hx(0), Y(-56)), int(9 * S), RED, -1, cv2.LINE_AA)   # small tilak
    if sweat: L.teardrop(img, hx(118), Y(-70 + 40 * ((t * 1.4) % 1)), 13 * S, (120, 190, 240))
    return hl, hr

# ======================= phone: SayKart billing, offline -> online =======================
PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0, screen=CREAM):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.3, img, 0.7, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, screen)
    return int(x0), int(y0), int(x1), int(y1)
def notch(img, cx, y0, sc): rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))

BILLS = [["चिवडा", "शेंगदाणे", "बिस्किट"], ["फरसाण", "कोल्ड ड्रिंक"], ["चकली", "गूळ", "पोहे"], ["मेणबत्ती", "काडेपेटी"]]
def app_screen(img, x0, y0, x1, y1, sc, online, cur_bill, cur_items, saved, synced_p):
    """illustrated billing screen: status pill, the bill being made (items only), saved bills with sync state"""
    rr(img, x0, y0, x1, y0 + 170 * sc, 50 * sc, NAVY); cv2.rectangle(img, P(x0, y0 + 90 * sc), P(x1, y0 + 170 * sc), NAVY, -1)
    blit(img, text_spr("SayKart · Bill", FB, int(32 * sc), WHITE), x0 + 40 * sc + text_spr("SayKart · Bill", FB, int(32 * sc), WHITE).shape[1] / 2, y0 + 112 * sc)
    pill = sticker_spr(["Online" if online else "Offline"], int(24 * sc), FB, WHITE, GREEN if online else (120, 124, 140), None, (14, 6), 14, False)
    blit(img, pill, x1 - 30 * sc - pill.shape[1] / 2, y0 + 112 * sc)
    # current bill
    by = y0 + 200 * sc
    if cur_bill is not None:
        rr(img, x0 + 20 * sc, by, x1 - 20 * sc, by + 360 * sc, 26 * sc, WHITE)
        blit(img, text_spr("नवीन बिल", FB, int(30 * sc), NAVY), x0 + 120 * sc, by + 40 * sc)
        for j, it in enumerate(BILLS[cur_bill][:cur_items]):
            s_ = text_spr(it, FM, int(32 * sc), INK); blit(img, s_, x0 + 50 * sc + s_.shape[1] / 2, by + 100 * sc + j * 62 * sc)
            tick(img, x1 - 70 * sc, by + 100 * sc + j * 62 * sc, 16 * sc, 1, NAVY)
        rr(img, x0 + 60 * sc, by + 280 * sc, x1 - 60 * sc, by + 340 * sc, 30 * sc, MUST if cur_items >= len(BILLS[cur_bill]) else (230, 220, 190))
        s_ = text_spr("Save Bill", FB, int(28 * sc), NAVY); blit(img, s_, (x0 + x1) / 2, by + 310 * sc)
    # saved bills list
    ly = by + 400 * sc
    blit(img, text_spr("Saved bills", FB, int(28 * sc), NAVY), x0 + 40 * sc + text_spr("Saved bills", FB, int(28 * sc), NAVY).shape[1] / 2, ly)
    for j, (bi, p) in enumerate(saved[-4:]):
        yy = ly + 50 * sc + j * 100 * sc; xo = (1 - eo(p)) * 60 * sc
        rr(img, x0 + 20 * sc + xo, yy, x1 - 20 * sc + xo, yy + 84 * sc, 20 * sc, (255, 250, 236))
        s_ = text_spr(", ".join(BILLS[bi][:2]) + ("…" if len(BILLS[bi]) > 2 else ""), FM, int(26 * sc), INK)
        blit(img, s_, x0 + 44 * sc + xo + s_.shape[1] / 2, yy + 42 * sc)
        sp = synced_p[j] if j < len(synced_p) else 0
        if sp > 0: tick(img, x1 - 60 * sc + xo, yy + 42 * sc, 22 * sc, sp)
        else:   # waiting to sync: grey clock
            cv2.circle(img, P(x1 - 60 * sc + xo, yy + 42 * sc), int(20 * sc), (150, 154, 168), max(2, int(4 * sc)), cv2.LINE_AA)
            cv2.line(img, P(x1 - 60 * sc + xo, yy + 42 * sc), P(x1 - 60 * sc + xo, yy + 30 * sc), (150, 154, 168), max(2, int(4 * sc)))
            cv2.line(img, P(x1 - 60 * sc + xo, yy + 42 * sc), P(x1 - 50 * sc + xo, yy + 46 * sc), (150, 154, 168), max(2, int(4 * sc)))

REC_FR = None
def rec_frames():
    global REC_FR
    if REC_FR is None and REC:
        cap = cv2.VideoCapture(REC); fr = []; fps = cap.get(cv2.CAP_PROP_FPS) or 30
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        REC_FR = (fr, fps)
    return REC_FR
def paste_rec(img, x0, y0, x1, y1, t_rec):
    fr, fps = rec_frames()
    f = fr[int(cl(t_rec * fps, 0, len(fr) - 1))]
    w, h = x1 - x0, y1 - y0; s = max(w / f.shape[1], h / f.shape[0])
    f = cv2.resize(f, (int(f.shape[1] * s) + 1, int(f.shape[0] * s) + 1), interpolation=cv2.INTER_AREA)
    ox, oy = (f.shape[1] - w) // 2, (f.shape[0] - h) // 2
    img[y0:y1, x0:x1] = f[oy:oy + h, ox:ox + w]

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["नेट गेलं,", "बिल नाही?"], 92, FB, NAVY, MUST, None, (56, 30), 40)
def shop(lt, g_kw=None, gx=720, lit=1.0, queue_n=3, queue_kw=None):
    img = BG.copy()
    glow(img, 540, 900, 380, (255, 230, 170), 0.18 * lit)
    ganesh(img, gx, 1060, 0.8, lt, **(g_kw or {}))
    counter(img, 360, W)
    for i in range(queue_n):
        x, y, s, col, pk = QUEUE[i]
        queue_person(img, x, y, s, col, lt, i, pk, **(queue_kw or {}))
    if lit < 1: img = darken(img, 0.22 + 0.78 * lit)
    fairy(img, lt, lit)
    return img

def sc_hook(lt, d):
    adj = lt < 1.0
    img = shop(lt, dict(mouth="smile", look=-0.5, blink=blinkf(lt), lhand=(600, 1170) if adj else (590, 1380),
                        rhand=(830, 1170) if adj else (860, 1380), eyes="happy" if lt > 1.2 else "normal"),
               queue_kw=dict(wave_=1.0))
    pop(img, HOOK, W / 2, 250, lt, 0.1, 0.38, -3)
    return img

CUT_T = 0.5
def sc_out(lt, d):
    lit = 1.0 if lt < CUT_T else (0.0 if lt > CUT_T + 0.35 else (0.6 if int((lt - CUT_T) * 20) % 2 else 0.1))
    img = shop(lt, dict(mouth="o" if lt > CUT_T else "smile", eyes="wide" if lt > CUT_T else "normal", look=0.2,
                        blink=False, lhand=(590, 1380), rhand=(860, 1380)),
               lit=lit, queue_kw=dict(wave_=0.0))
    sig_lvl = 4 if lt < CUT_T + 0.6 else max(0, 4 - (lt - CUT_T - 0.6) * 10)
    signal_card(img, 820, 760, sig_lvl, lt, 0.8, cl((lt - CUT_T - 1.1) / 0.3))
    for (txt, t0, x, y, rot) in (("अरे देवा!", 1.4, 250, 760, -5), ("आता काय?", 2.0, 360, 1060, 4)):
        pop(img, sticker_spr([txt], 54, FB, NAVY, WHITE, None, (30, 16), 26), x, y, lt, t0, 0.28, rot)
    capf(img, ["लाईट गेली, नेट गेलं…", "आणि रांग लागलेली!"], lt, 1.0, 300, 62, hl={"लाईट", "नेट"})
    return img

def sc_candles(lt, d):
    img = darken(BG.copy(), 0.2)
    strike = 0.4; light1 = 1.0; light2 = 1.5
    m = cl((lt - strike) / 0.2) if lt < light2 + 0.4 else 0
    lit1 = cl((lt - light1) / 0.3); lit2 = cl((lt - light2) / 0.3)
    # warm candle light on Dada
    ganesh(img, 720, 1060, 0.8, lt, mouth="smile" if lt > 2.0 else "flat", eyes="happy" if lt > 2.4 else "normal", look=-0.5,
           blink=blinkf(lt, 0.4), lhand=(560, 1360), rhand=(660 if lt < light1 + 0.2 else 760, 1300) if lt < light2 + 0.4 else (860, 1380),
           match=m if lt < light2 + 0.4 else None)
    shade = img.copy(); img[:] = darken(shade, 0.5)
    counter(img, 360, W); img[COUNTER_Y:, 360:] = darken(img[COUNTER_Y:, 360:], 0.35)
    for i in range(3):
        x, y, s, col, pk = QUEUE[i]
        queue_person(img, x, y, s, tuple(int(c * 0.45) for c in col), lt, i, tuple(int(c * 0.5) for c in pk), wave_=1.0 if (i == 0 and lt > 1.8) else 0)
    candle(img, 600, 1460, lt, lit1, 1.0, 1); candle(img, 900, 1470, lt, lit2, 1.0, 2)
    glow(img, 720, 1000, 420, CANDLE, 0.18 * max(lit1, lit2))
    pop(img, sticker_spr(["\"दादा, बिल होईल का?\""], 52, FB, NAVY, WHITE, None, (30, 16), 26), 330, 760, lt, 1.6, 0.28, -4)
    capf(img, ["\"होईल ना, थांबा!\""], lt, 2.3, 300, 80, bg=MUST, rot=3)
    return img

B_T0 = 0.8; B_GAP = 2.2
def bill_state(t):
    """(current bill index, items shown, saved list [(bill, pop p)]) at billing time t"""
    k = int(max(0, t) // B_GAP); lk = max(0, t) - k * B_GAP
    saved = [(i, cl((t - (i * B_GAP + 1.7)) / 0.3)) for i in range(len(BILLS)) if t > i * B_GAP + 1.7]
    if k >= len(BILLS): return None, 0, saved
    return k, min(len(BILLS[k]), int(lk / 0.45)), saved

def sc_billing(lt, d):
    img = BG_CANDLE.copy()
    q = eo(lt / 0.5)
    sc = 0.95; cx = 540; cy = 1130 + 700 * (1 - q)
    x0, y0, x1, y1 = phone_frame(img, cx, cy, sc)
    if REC: paste_rec(img, x0, y0, x1, y1, lt)
    else:
        cb, ci, sv = bill_state(lt - B_T0)
        app_screen(img, x0, y0, x1, y1, sc, False, cb, ci, sv, [])
    notch(img, cx, y0, sc)
    # candle-glow framing: candles either side + warm vignette
    candle(img, 130, 1840, lt, 1, 1.1, 1); candle(img, 950, 1850, lt, 1, 1.1, 2)
    # Dada's thumb taps
    if not REC:
        cb, ci, sv = bill_state(lt - B_T0)
        tp = (lt * 2.2) % 1
        cv2.ellipse(img, P(x1 - 60 + 20 * math.sin(lt * 7), y1 - 40 - 30 * abs(math.sin(lt * 9))), (60, 90), -30, 0, 360, G_SK, -1, cv2.LINE_AA)
    # bills done -> little "Bill ✓" chips rise on the right (no numbers)
    for i in range(len(BILLS)):
        t0 = B_T0 + i * B_GAP + 1.7
        if lt < t0: continue
        p = cl((lt - t0) / 0.9)
        yy = 1500 - 700 * eo(p); a = 1 - cl((p - 0.7) / 0.3)
        chip = sticker_spr(["Bill"], 36, FB, NAVY, WHITE, None, (26, 10), 22, False)
        blit(img, chip, 960, yy, 1, a)
        if a > 0.3: tick(img, 1030, yy, 18, 1)
    capf(img, ["नेट नसलं तरी", "बिलिंग चालू"], lt, 0.4, 260, 68, hl={"नसलं", "चालू"})
    tick(img, 820, 330, 34, cl((lt - 0.8) / 0.3))
    return img

def sc_leave(lt, d):
    img = darken(BG.copy(), 0.2)
    ganesh(img, 720, 1060, 0.8, lt, mouth="big", eyes="happy", look=-0.6, blink=False,
           lhand=(590, 1380), rhand=(870 + 30 * math.sin(lt * 8), 1180))
    img[:] = darken(img, 0.6)
    counter(img, 360, W); img[COUNTER_Y:, 360:] = darken(img[COUNTER_Y:, 360:], 0.35)
    for i in range(3):   # customers walk off left one by one, waving
        x, y, s, col, pk = QUEUE[i]
        t0 = 0.3 + i * 1.1; p = eio((lt - t0) / 1.0)
        if p >= 1: continue
        queue_person(img, x - 600 * p, y, s, tuple(int(c * 0.5) for c in col), lt, i, tuple(int(c * 0.6) for c in pk), wave_=1.0)
    candle(img, 600, 1460, lt, 1, 1.0, 1); candle(img, 900, 1470, lt, 1, 1.0, 2)
    glow(img, 720, 1000, 420, CANDLE, 0.16)
    capf(img, ["रांग संपली,", "एकही ग्राहक परत गेला नाही"], lt, 0.4, 300, 58, hl={"संपली,"})
    return img

SYNC_T = 1.3
def sc_sync(lt, d):
    lit = 0.0 if lt < 0.4 else (1.0 if lt > 0.75 else (0.7 if int((lt - 0.4) * 20) % 2 else 0.2))
    img = BG.copy(); img = darken(img, 0.22 + 0.78 * lit); fairy(img, lt, lit)
    sc = 0.7; cx = 360; cy = 1150
    x0, y0, x1, y1 = phone_frame(img, cx, cy, sc)
    if REC:
        fr, fps = rec_frames(); paste_rec(img, x0, y0, x1, y1, len(fr) / fps - d + lt)
    else:
        sv = [(i, 1.0) for i in range(len(BILLS))]
        sp = [cl((lt - SYNC_T - 0.6 - j * 0.3) / 0.3) for j in range(4)]
        app_screen(img, x0, y0, x1, y1, sc, lt > SYNC_T, None, 0, sv, sp)
    notch(img, cx, y0, sc)
    lvl = 0 if lt < 0.8 else min(4, (lt - 0.8) * 6)
    signal_card(img, 830, 900, lvl, lt, 0.8)
    if lt > SYNC_T + 0.4:
        p = back((lt - SYNC_T - 0.4) / 0.35)
        st = sticker_spr(["Sync"], 76, FB, WHITE, GREEN, None, (40, 18), 30)
        blit(img, st, 800, 1240, p, 1, -4); tick(img, 920, 1240 - 4, 34 * p, 1, NAVY)
    capf(img, ["नेट आलं,", "सगळं Sync"], lt, 0.9, 300, 72, hl={"Sync"})
    return img

FW = [(0.3, 250, 520, MUST), (0.9, 800, 430, (255, 90, 120)), (1.6, 520, 300, (110, 200, 255)), (2.2, 180, 380, (120, 230, 140)),
      (2.8, 880, 560, MUST), (3.4, 600, 480, (255, 140, 220)), (4.0, 330, 260, (255, 210, 60))]
def firework(img, lt, t0, x, y, col):
    if lt < t0 - 0.5: return
    if lt < t0:   # rising trail
        p = (lt - (t0 - 0.5)) / 0.5; yy = 1300 + (y - 1300) * eo(p)
        cv2.circle(img, P(x, yy), 6, CANDLE_L, -1, cv2.LINE_AA); return
    p = (lt - t0) / 1.2
    if p > 1: return
    a = 1 - p * p; r = 300 * eo(p)
    glow(img, x, y, 220, col, 0.4 * a)
    for k in range(18):
        ang = k * math.pi / 9
        for j in range(3):
            rr_ = r * (1 - j * 0.12)
            px, py = x + rr_ * math.cos(ang), y + rr_ * math.sin(ang) + 60 * p * p
            cv2.circle(img, P(px, py), max(2, int((12 - j * 3) * a + 1)), col, -1, cv2.LINE_AA)

def sc_newyear(lt, d):
    img = BG_ST.copy()
    for (t0, x, y, c) in FW: firework(img, lt, t0, x, y, c)
    blow = 0.4 < lt < 1.4
    ganesh(img, 540, 1160, 0.86, lt, mouth="blow" if blow else "big", eyes="happy" if lt > 1.4 else "normal", look=0.0,
           blink=False, lhand=(380, 1600), rhand=(760 + 30 * math.sin(lt * 9), 1000) if lt > 1.5 else (700, 1580))
    counter_y = 1660
    img[counter_y:] = (np.array(WOOD) * 0.9).astype(np.uint8); img[counter_y:counter_y + 30] = WOOD_L
    for i, x in enumerate((330, 750)):
        candle(img, x, counter_y + 60, lt, 1 - cl((lt - 0.6 - i * 0.3) / 0.25), 0.9, i)
        if 0.6 + i * 0.3 < lt < 1.8 + i * 0.3:   # smoke curl
            k = (lt - 0.6 - i * 0.3) / 1.2
            cv2.circle(img, P(x + 20 * math.sin(k * 8), counter_y - 70 - k * 160), int(10 + 14 * k), (180, 180, 200), 2, cv2.LINE_AA)
    capf(img, ["Happy New Year!"], lt, 1.3, 260, 78, bg=MUST, rot=-3)
    capf(img, ["नवीन वर्षाच्या शुभेच्छा!"], lt, 1.8, 420, 62, rot=2)
    if lt > 1.8: L.particles_conf(img, lt, 1.8, 40, 8, [MUST, WHITE, (255, 90, 120), (110, 200, 255), (120, 230, 140)])
    return img

# ======================= timeline =======================
TL = [(sc_hook, 2.5), (sc_out, 4.0), (sc_candles, 3.5), (sc_billing, 10.0), (sc_leave, 4.5), (sc_sync, 4.5), (sc_newyear, 5.3)]
KINDS = ["cut", "zoom", "whip", "zoom", "whip", "whip"]
STARTS = [0.0]
for _, d in TL: STARTS.append(STARTS[-1] + d)
MAIN_END = STARTS[-1]
LOGO_IN = 1.0
LOGO_FR = L.LOGO[int(LOGO_IN * 30):]
LOGO_DUR = len(LOGO_FR) / 30
DUR = MAIN_END + LOGO_DUR + 0.9

def scene_at(T):
    for i, (fn, d) in enumerate(TL):
        if STARTS[i] <= T < STARTS[i + 1]: return fn(T - STARTS[i], d)
    fn, d = TL[-1]; return fn(d - 1e-3, d)

URL = text_spr("saykart.in", FB, 50, NAVY)
TD = 0.14
def frame(n):
    T = n / FPS
    if T >= MAIN_END:
        lt = T - MAIN_END
        f = LOGO_FR[min(int(lt * 30), len(LOGO_FR) - 1)].copy()
        if lt < 0.25: f = cv2.addWeighted(f, eio(lt / 0.25), scene_at(MAIN_END - 1e-3), 1 - eio(lt / 0.25), 0)
        p = (lt - (LOGO_DUR - 0.3)) / 0.35
        if p > 0: blit(f, URL, W / 2, 1540 + 20 * (1 - eo(p)), 1, cl(p))
        return f
    for b in range(1, len(TL)):
        tc = STARTS[b]; kind = KINDS[b - 1]
        if kind == "cut" or not (tc - TD <= T < tc + TD): continue
        p = (T - (tc - TD)) / (2 * TD)
        a = scene_at(min(T, tc - 1e-3)); bb = scene_at(max(T, tc))
        if kind == "whip":
            off = int(eio(p) * W)
            out = cv2.warpAffine(a, np.float32([[1, 0, -off], [0, 1, 0]]), (W, H))
            b2 = cv2.warpAffine(bb, np.float32([[1, 0, W - off], [0, 1, 0]]), (W, H))
            out[:, max(0, W - off):] = b2[:, max(0, W - off):]
            return cv2.blur(out, (int(1 + 90 * math.sin(math.pi * p)), 1))
        out = zoom_img(a, 1 + 0.6 * eio(p * 2)) if p < 0.5 else zoom_img(bb, 1.6 - 0.6 * eio((p - 0.5) * 2))
        k = int(1 + 30 * math.sin(math.pi * p)) | 1
        return cv2.GaussianBlur(out, (k, k), 0)
    return scene_at(T)

# ======================= audio: festive dhol groove, power-cut silence, candle pad, fireworks =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(8)
    music = np.zeros(Ln); sfx = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def dhol(f0=70, d=0.25):
        n = int(0.5 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * np.exp(-x / 0.04))) / SR) * env(n, 0.001, d)
    def tasha():
        n = int(0.15 * SR); return (np.concatenate([[0], np.diff(rng.standard_normal(n))]) * 0.5 + np.sin(2 * np.pi * 600 * np.arange(n) / SR) * 0.3) * env(n, 0.0005, 0.04)
    def banjo(f, dur=0.25):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum((0.55 ** k) * np.sin(2 * np.pi * f * (k + 1) * x) for k in range(5)) * env(n, 0.001, 0.12)
    def pad(f, dur):
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * m * x * (1 + 0.003 * j)) for j, m in enumerate((1, 1.5, 2)))
        return s * np.minimum(1, x / 0.8) * np.minimum(1, (dur - x) / 0.6).clip(0)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    S = STARTS
    cut = S[1] + CUT_T
    back_on = S[5] + 0.75
    G = [[392, 494, 587], [349, 440, 523], [330, 392, 494], [392, 494, 587]]
    def groove(t_from, t_to, bpm, gain=1.0):
        B = 60 / bpm; t = t_from; beat = 0
        while t < t_to:
            pb = beat % 4
            add(music, dhol(), t, 0.55 * gain if pb in (0, 2) else 0.35 * gain)
            add(music, tasha(), t + B / 2, 0.25 * gain)
            if pb in (1, 3): add(music, tasha(), t + B * 0.75, 0.15 * gain)
            ch = G[(beat // 4) % 4]
            add(music, banjo(ch[beat % 3] * 2), t, 0.06 * gain); add(music, banjo(ch[(beat + 1) % 3] * 2), t + B / 2, 0.045 * gain)
            if pb == 0: add(music, tone(ch[0] / 2, B * 3.6, 0.01, 1.2, (1, .3)), t, 0.14 * gain)
            t += B; beat += 1
    groove(0, cut, 120)
    # candle-light suspense pad that slowly builds, with a soft pulse
    pad_t0 = S[2] + 0.2; pad_t1 = back_on
    for k, f in enumerate((196, 233, 175, 196)):
        seg = (pad_t1 - pad_t0) / 4
        add(music, pad(f, seg + 0.6), pad_t0 + k * seg, 0.03 + 0.01 * k)
    t = S[3]; B = 0.5
    while t < back_on:
        prog = (t - S[3]) / (back_on - S[3]); add(music, dhol(60, 0.18), t, 0.2 + 0.25 * prog); t += B * (1 - 0.4 * prog)
    groove(back_on, MAIN_END, 126, 1.1)
    for t0, notes in ((S[0] + 0.2, [784, 880, 988, 880]), (back_on + 0.5, [988, 1175, 988, 880, 988, 1175]), (S[6] + 1.3, [1175, 988, 1175, 1318])):
        for k, f in enumerate(notes): add(music, banjo(f, 0.3), t0 + k * 0.22, 0.09)
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # SFX
    crowd = np.convolve(rng.standard_normal(Ln), np.ones(220) / 220, "same") * 3
    cm = np.zeros(Ln); cm[:int(cut * SR)] = 0.14; cm[int(S[4] * SR):int(S[5] * SR)] = 0.12; cm[int(back_on * SR):int(MAIN_END * SR)] = 0.1
    sfx += crowd * np.convolve(cm, np.ones(4800) / 4800, "same")
    add(sfx, tone(1800, 0.05, 0.0005, 0.01, (1,)) + noise(0.05, 0.01) * 0.5, cut, 0.4)               # switch click
    n = int(0.8 * SR); x = np.arange(n) / SR                                                          # power-down whoomp
    add(sfx, np.sin(2 * np.pi * np.cumsum(220 * np.exp(-x * 3)) / SR) * env(n, 0.002, 0.4), cut + 0.02, 0.45)
    n = int(1.0 * SR); x = np.arange(n) / SR                                                          # crowd groan
    add(sfx, np.convolve(rng.standard_normal(n), np.ones(60) / 60, "same") * 4 * np.sin(np.pi * x) * (1 + 0.3 * np.sin(2 * np.pi * 3 * x)), S[1] + 1.3, 0.35)
    add(sfx, tone(140, 0.2, 0.01, 0.1, (1, .5)), S[1] + 1.4, 0.15); add(sfx, tone(120, 0.25, 0.01, 0.12, (1, .5)), S[1] + 2.0, 0.15)
    add(sfx, tone(400, 0.25, 0.002, 0.1, (1, .4)), S[1] + CUT_T + 1.1, 0.1)                           # signal lost buzz
    add(sfx, np.convolve(noise(0.35, 0.15), np.ones(3) / 3, "same"), S[2] + 0.4, 0.4)                 # matchstick strike
    for t0 in (S[2] + 1.0, S[2] + 1.5): add(sfx, np.convolve(noise(0.4, 0.2, False), np.ones(40) / 40, "same"), t0, 0.25)   # candle catches
    for i in range(len(BILLS)):                                                                       # taps + "bill done" ding
        b = S[3] + B_T0 + i * B_GAP
        for k in range(len(BILLS[i])): add(sfx, tone(2200, 0.02, 0.0005, 0.006, (1,)) + noise(0.02, 0.005) * 0.3, b + 0.45 * (k + 1), 0.08)
        for j, fq in enumerate((1047, 1568)): add(sfx, tone(fq, 0.6, 0.002, 0.25, (1, .2)), b + 1.7 + j * 0.07, 0.07)
    for i in range(3): add(sfx, whoosh(0.4), S[4] + 0.3 + i * 1.1, 0.1)
    n = int(0.6 * SR); x = np.arange(n) / SR                                                          # power-up hum
    add(sfx, np.sin(2 * np.pi * np.cumsum(60 + 200 * x) / SR) * np.minimum(1, x / 0.3), S[5] + 0.4, 0.25)
    for j, fq in enumerate((784, 988, 1175, 1568, 1976)): add(sfx, tone(fq, 0.7, 0.002, 0.3, (1, .2)), S[5] + SYNC_T + 0.4 + j * 0.08, 0.07)   # sync chime
    for j in range(4): add(sfx, tone(1500, 0.08, 0.001, 0.03, (1, .3)), S[5] + SYNC_T + 0.6 + j * 0.3, 0.09)
    for (t0, *_r) in FW:                                                                              # firework whistles + bursts
        n = int(0.5 * SR); x = np.arange(n) / SR
        add(sfx, np.sin(2 * np.pi * np.cumsum(900 + 1400 * x) / SR) * 0.3 * np.minimum(1, x / 0.05), S[6] + t0 - 0.5, 0.12)
        add(sfx, np.convolve(noise(0.9, 0.3, False), np.ones(6) / 6, "same"), S[6] + t0, 0.3); add(sfx, tone(60, 0.5, 0.001, 0.2, (1,)), S[6] + t0, 0.3)
    add(sfx, np.convolve(noise(0.3, 0.12, False), np.ones(30) / 30, "same"), S[6] + 0.5, 0.25)       # blowing out candles
    for b in range(2, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.13)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    mix = np.tanh(np.tanh(music * 1.4) * 0.6 + sfx * 0.8); mix /= np.max(np.abs(mix)) / 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

def render_part(args):
    a, b, out = args
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); return out

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        sheet = Image.new("RGB", (360 * 4, 640 * ((len(ts) + 3) // 4)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((360, 640)), ((i % 4) * 360, (i // 4) * 640))
        sheet.save(os.path.join(HERE, "stills_08.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_08.wav"); out = os.path.join(HERE, "reel-08-net-gela-bill-nahi.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part08_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts08.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
