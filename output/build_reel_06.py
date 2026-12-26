"""Reel 06 · "साखर म्हणा, Sugar मिळेल" · Aaji + cashier Rohan, Mahadwar Road, Kolhapur · Nickname search in Marathi/Hindi · Live

Marathi on-screen text in Devanagari (item names shown both ways: Marathi word -> item name), music (dholki + harmonium
folk groove) + SFX, no voice. Live: no "Coming soon" tag. No prices, no stock counts: item cards show only names.
The phone in scene 5 shows an illustrated search screen; pass --rec with Atharv's real screen recording to put the real
app there instead.
Usage:
  python3 output/build_reel_06.py stills 1.5,5,9,12.5,17,22,28,32   -> output/stills_06.jpg
  python3 output/build_reel_06.py                                    -> output/reel-06-sakhar-mhana.mp4
  python3 output/build_reel_06.py --rec path/to/screen.mp4           -> same, with the real app screen recording in the phone (scene 5)
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, FB, FBI, FM, font, text_spr,
                      sticker_spr, blit, pop, eo, eio, back, cl, P, zoom_img, limb, particles_conf)

FPS = 60
REC = sys.argv[sys.argv.index("--rec") + 1] if "--rec" in sys.argv else None

# ======================= new look: Kolhapur late morning, saffron + maroon =======================
SAFF = (244, 140, 40); SAFF_L = (252, 186, 90); MAROON = (128, 30, 44); MAROON_D = (92, 20, 32)
STONE = (196, 164, 128); STONE_D = (160, 128, 96); SKY = (255, 226, 170)
WOOD = (130, 78, 44); WOOD_L = (160, 104, 64); STEEL = (196, 202, 210); STEEL_D = (150, 158, 170)
SACK = (214, 186, 136); SACK_D = (184, 154, 104)
MARI = [(250, 150, 20), (255, 196, 30), (240, 110, 20)]

def marigold_string(d, S, x0, x1, y, sag=40, r=11, seed=0):
    rnd = random.Random(seed)
    n = int((x1 - x0) / (r * 1.6))
    for i in range(n + 1):
        k = i / n; x = x0 + (x1 - x0) * k; yy = y + sag * math.sin(math.pi * k)
        c = MARI[rnd.randint(0, 2)]
        d.ellipse(((x - r) * S, (yy - r) * S, (x + r) * S, (yy + r) * S), fill=c)
        d.ellipse(((x - r * 0.4) * S, (yy - r * 0.4) * S, (x + r * 0.4) * S, (yy + r * 0.4) * S), fill=(200, 80, 10))

def hanging_garlands(d, S, x0, x1, y, step=90, ln=170, seed=3):
    rnd = random.Random(seed)
    for x in range(int(x0), int(x1), step):
        for j in range(int(ln / 22)):
            c = MARI[(j + x) % 3]; r = 11
            d.ellipse(((x - r) * S, (y + j * 22 - r) * S, (x + r) * S, (y + j * 22 + r) * S), fill=c)
        d.polygon([((x - 10) * S, (y + ln) * S), ((x + 10) * S, (y + ln) * S), (x * S, (y + ln + 26) * S)], fill=(40, 130, 60))

def kolhapur_draw(d, S):
    # sunlit street behind: warm sky + an old stone gateway arch (generic, no name)
    for y in range(0, 700, 4):
        k = y / 700; c = tuple(int(SKY[i] * (1 - k) + (250, 200, 140)[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    d.rectangle((300 * S, 90 * S, 780 * S, 700 * S), fill=STONE)
    d.ellipse((400 * S, 260 * S, 680 * S, 540 * S), fill=SKY)
    d.rectangle((400 * S, 400 * S, 680 * S, 700 * S), fill=SKY)
    for yy in range(110, 700, 46):
        d.line((300 * S, yy * S, 780 * S, yy * S), fill=STONE_D, width=3 * S)
    for x in range(300, 780, 60): d.rectangle((x * S, 60 * S, (x + 34) * S, 92 * S), fill=STONE)   # crenellations
    d.polygon([(300 * S, 90 * S), (780 * S, 90 * S), (760 * S, 110 * S), (320 * S, 110 * S)], fill=STONE_D)
    # side buildings
    d.rectangle((0, 160 * S, 300 * S, 700 * S), fill=(236, 170, 120)); d.rectangle((780 * S, 200 * S, W * S, 700 * S), fill=(220, 150, 110))
    for (x0, x1) in ((30, 270), (810, 1050)):
        for yy in (240, 400):
            for xx in range(x0, x1, 90): d.rounded_rectangle((xx * S, yy * S, (xx + 56) * S, (yy + 90) * S), radius=20 * S, fill=(120, 70, 60))
    # shop front: maroon frame with saffron board
    d.rectangle((0, 300 * S, W * S, 330 * S), fill=MAROON_D)
    d.rectangle((0, 330 * S, 70 * S, H * S), fill=MAROON); d.rectangle(((W - 70) * S, 330 * S, W * S, H * S), fill=MAROON)
    d.rounded_rectangle((90 * S, 340 * S, (W - 90) * S, 520 * S), radius=20 * S, fill=SAFF)
    d.rounded_rectangle((104 * S, 354 * S, (W - 104) * S, 506 * S), radius=14 * S, outline=MAROON, width=5 * S)
    d.text((W / 2 * S, 412 * S), "पाटील किराणा स्टोअर", font=font(FB, 60 * S), fill=MAROON_D, anchor="mm")
    d.text((W / 2 * S, 474 * S), "महाद्वार रोड · कोल्हापूर", font=font(FB, 32 * S), fill=WHITE, anchor="mm")
    marigold_string(d, S, 70, W - 70, 520, 46, 13, 1)
    # shelves of steel dabbas left and right, sunlit street visible through the middle top
    d.rectangle((70 * S, 560 * S, (W - 70) * S, 1400 * S), fill=(246, 222, 182))
    for sy in (760, 960, 1160):
        x = 100
        rnd = random.Random(sy)
        while x < W - 120:
            if rnd.random() < 0.6:   # steel dabba stack
                w = rnd.randint(60, 84); h = rnd.randint(110, 160)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=10 * S, fill=STEEL)
                d.rectangle(((x + 8) * S, (sy - h + 6) * S, (x + 18) * S, (sy - 8) * S), fill=(236, 240, 246))
                d.rectangle((x * S, (sy - h * 0.55) * S, (x + w) * S, (sy - h * 0.5) * S), fill=STEEL_D)
                d.rounded_rectangle(((x - 4) * S, (sy - h - 10) * S, (x + w + 4) * S, (sy - h + 6) * S), radius=6 * S, fill=STEEL_D)
            else:   # coloured packet
                w = rnd.randint(50, 76); h = rnd.randint(80, 120); c = rnd.choice([SAFF, MAROON, MUST, GREEN, (60, 120, 190), (240, 236, 222)])
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            x += w + rnd.randint(8, 16)
        d.rectangle((90 * S, sy * S, (W - 90) * S, (sy + 18) * S), fill=WOOD)
    hanging_garlands(d, S, 130, W - 100, 540, 140, 150, 5)
    # gunny sacks on the floor + counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for k in range(6): d.line((0, (1480 + k * 80) * S, W * S, (1480 + k * 80) * S), fill=(110, 64, 36), width=4 * S)

BG = L.pil_bg(kolhapur_draw, SKY)
COUNTER_Y = 1400
def counter(img, x0=0, x1=W): img[COUNTER_Y:, x0:x1] = BG[COUNTER_Y:, x0:x1]

def sacks(img, xs=(140, 940), y=1560):
    for x in xs:
        cv2.ellipse(img, P(x, y), (120, 150), 0, 0, 360, SACK, -1, cv2.LINE_AA)
        cv2.rectangle(img, P(x - 120, y), P(x + 120, y + 200), SACK, -1)
        cv2.ellipse(img, P(x, y - 120), (100, 34), 0, 0, 360, SACK_D, -1, cv2.LINE_AA)
        cv2.ellipse(img, P(x, y - 124), (84, 24), 0, 0, 360, (240, 220, 170), -1, cv2.LINE_AA)
        for k in range(4): cv2.line(img, P(x - 110, y - 40 + k * 60), P(x + 110, y - 40 + k * 60), SACK_D, 3, cv2.LINE_AA)

def bg_saff():
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        k = y / H; bg[y] = tuple(int(SAFF_L[i] * (1 - k) + MAROON[i] * k) for i in range(3))
    for y in range(40, H, 80):
        for x in range(40 + (40 if (y // 80) % 2 else 0), W, 80):
            cv2.circle(bg, (x, y), 5, tuple(min(255, int(c) + 26) for c in bg[y, x]), -1, cv2.LINE_AA)
    return bg
BG_SA = bg_saff()

def bg_maroon():
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        k = y / H; bg[y] = tuple(int(MAROON[i] * (1 - k) + MAROON_D[i] * k) for i in range(3))
    return bg
BG_MA = bg_maroon()

def street_draw(d, S):
    for y in range(0, 1100, 4):
        k = y / 1100; c = tuple(int(SKY[i] * (1 - k) + (250, 196, 130)[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    # the stone gateway at the end of the lane
    d.rectangle((380 * S, 420 * S, 700 * S, 1100 * S), fill=STONE)
    d.ellipse((450 * S, 620 * S, 630 * S, 800 * S), fill=SKY); d.rectangle((450 * S, 710 * S, 630 * S, 1100 * S), fill=SKY)
    for x in range(380, 700, 46): d.rectangle((x * S, 396 * S, (x + 26) * S, 422 * S), fill=STONE)
    # lane shops on both sides in perspective
    for sd in (-1, 1):
        xa, xb = (0, 380) if sd < 0 else (700, W)
        pts = [(xa * S, 200 * S), (xb * S, 420 * S), (xb * S, 1100 * S), (xa * S, 1500 * S)] if sd < 0 else \
              [(xa * S, 420 * S), (xb * S, 200 * S), (xb * S, 1500 * S), (xa * S, 1100 * S)]
        d.polygon(pts, fill=(232, 156, 110) if sd < 0 else (222, 142, 104))
        for k, c in enumerate((MAROON, SAFF, (40, 120, 110), MUST)):
            if sd < 0: x0_, x1_ = 20 + k * 90, 90 + k * 90; y0_ = 600 + (1 - k / 4) * 160; y1_ = 1300 - k * 50
            else: x0_, x1_ = W - 90 - k * 90, W - 20 - k * 90; y0_ = 600 + (1 - k / 4) * 160; y1_ = 1300 - k * 50
            d.rectangle((x0_ * S, y0_ * S, x1_ * S, y1_ * S), fill=c)
    d.polygon([(0, 1500 * S), (380 * S, 1100 * S), (700 * S, 1100 * S), (W * S, 1500 * S), (W * S, H * S), (0, H * S)], fill=(170, 140, 110))
    for k in range(5):
        y = 1150 + k * 160; d.line((0, y * S, W * S, y * S), fill=(150, 122, 96), width=3 * S)
    for k in range(4): marigold_string(d, S, 0, W, 250 + k * 180, 70, 12, 10 + k)

BG_ST = L.pil_bg(street_draw, SKY)

# ======================= helpers =======================
def rr(img, x0, y0, x1, y1, r, col):
    r = int(max(1, min(r, (x1 - x0) / 2, (y1 - y0) / 2)))
    cv2.rectangle(img, P(x0 + r, y0), P(x1 - r, y1), col, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(x0, y0 + r), P(x1, y1 - r), col, -1, cv2.LINE_AA)
    for (a, b) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(img, P(a, b), r, col, -1, cv2.LINE_AA)

def tick(img, x, y, r, p=1.0):
    if p <= 0: return
    cv2.circle(img, P(x, y), int(r * (0.5 + 0.5 * back(p))), GREEN, -1, cv2.LINE_AA)
    if p > 0.5:
        cv2.polylines(img, [np.array([P(x - r * 0.42, y), P(x - r * 0.1, y + r * 0.36), P(x + r * 0.48, y - r * 0.36)], np.int32)],
                      False, WHITE, max(2, int(r * 0.2)), cv2.LINE_AA)

def arrow(img, x0, y, x1, col=NAVY, th=8):
    cv2.line(img, P(x0, y), P(x1 - 12, y), col, th, cv2.LINE_AA)
    cv2.fillPoly(img, [np.array([P(x1, y), P(x1 - 22, y - 15), P(x1 - 22, y + 15)], np.int32)], col, cv2.LINE_AA)

def capf(img, lines, lt, t0, y=300, size=70, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None, x=W / 2):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), x, y, lt, t0, 0.36, rot, out_t)
def tagf(img, txt, lt, t0, x=W / 2, y=250, bg=NAVY, col=WHITE, size=38, out_t=None):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), x, y, lt, t0, 0.3, 0, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.3) < 0.12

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

# ======================= characters =======================
INKB = (40, 30, 30)
def face(img, X, Y, S, t, mouth, blink, look, skin, skin_d, brows=INKB, mood="neutral", eyes="normal"):
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 114), Y(12)), (int(20 * S), int(30 * S)), 0, 0, 360, skin_d, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(116 * S), int(136 * S)), 0, 0, 360, skin, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        tilt = (8 if mood == "worried" else -6 if mood == "proud" else 0) * sd
        cv2.line(img, P(ex - 22 * S, ey - 40 * S + tilt * S), P(ex + 22 * S, ey - 42 * S - tilt * S), brows, int(8 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        elif eyes == "wide":
            cv2.circle(img, P(ex, ey), int(22 * S), WHITE, -1, cv2.LINE_AA); cv2.circle(img, P(ex, ey), int(11 * S), INK, -1, cv2.LINE_AA)
        elif eyes == "happy":
            cv2.ellipse(img, P(ex, ey + 4 * S), (int(15 * S), int(12 * S)), 0, 180, 360, INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, P(hx(sd * 70), Y(42)), int(15 * S), (230, 140, 120), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(10 * S), int(14 * S)), 0, 0, 360, skin_d, -1, cv2.LINE_AA)
    my = Y(78); lip = (130, 40, 46)
    if mouth == "smile": cv2.ellipse(img, P(hx(0), my - 6 * S), (int(32 * S), int(17 * S)), 0, 10, 170, lip, int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(38 * S), int(28 * S)), 0, 0, 180, (130, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(28 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o": cv2.ellipse(img, P(hx(0), my), (int(16 * S), int(22 * S)), 0, 0, 360, (130, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 15)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(24 * S), int(o * S)), 0, 0, 360, (130, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "wavy":
        pts = [P(hx(-28 + i * 7), my + 5 * S * math.sin(i * 1.4)) for i in range(9)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, lip, int(6 * S), cv2.LINE_AA)
    else: cv2.line(img, P(hx(-26), my), P(hx(26), my + 3 * S), lip, int(7 * S), cv2.LINE_AA)
    return hx

A_SK = (190, 132, 96); A_SK_D = (160, 104, 72); A_HAIR = (214, 214, 220); A_HAIR_D = (170, 170, 180)
NAUV = (36, 120, 70); NAUV_D = (24, 92, 52); NAUV_B = (200, 40, 60)
def aaji(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, mood="neutral", eyes="normal",
         rhand=None, lhand=None, bag=None, legs=False, step=0.0, tap=0.0):
    """Aaji, 70: green nine-yard (nauvari) saree with a red-and-gold border, pallu over the head's back, grey bun, gold nath"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    cv2.circle(img, P(X(look * 16 - 10), Y(-140)), int(56 * S), A_HAIR, -1, cv2.LINE_AA)        # bun
    cv2.ellipse(img, P(X(look * 16 + 30), Y(-170)), (int(16 * S), int(12 * S)), 30, 0, 360, (250, 250, 240), -1, cv2.LINE_AA)  # gajra
    if legs:   # nauvari is tucked like a dhoti: two legs + border at the ankles
        for sd in (-1, 1):
            lift = (step * sd) * 30 * S
            ft = (X(sd * 70), Y(880) - max(0, lift))
            cv2.fillPoly(img, [np.array([P(X(sd * 10), Y(560)), P(X(sd * 150), Y(560)), P(ft[0] + sd * 50 * S, ft[1] - 20 * S), P(ft[0] - sd * 40 * S, ft[1] - 20 * S)], np.int32)], NAUV, cv2.LINE_AA)
            cv2.line(img, P(ft[0] - 46 * S, ft[1] - 24 * S), P(ft[0] + 50 * S, ft[1] - 24 * S), NAUV_B, int(14 * S), cv2.LINE_AA)
            fy = ft[1] - (abs(math.sin(tap * 12)) * 18 * S if (tap and sd == 1) else 0)
            cv2.ellipse(img, P(ft[0], fy), (int(46 * S), int(18 * S)), 0, 0, 360, A_SK_D, -1, cv2.LINE_AA)
            cv2.ellipse(img, P(ft[0], fy + 6 * S), (int(50 * S), int(12 * S)), 0, 0, 180, (110, 60, 40), -1, cv2.LINE_AA)  # chappal
    body = np.array([P(X(-160), Y(200)), P(X(160), Y(200)), P(X(205), Y(600)), P(X(-205), Y(600))], np.int32)
    cv2.fillPoly(img, [body], NAUV, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(160 * S), int(60 * S)), 0, 180, 360, NAUV, -1, cv2.LINE_AA)
    for k in range(6): cv2.line(img, P(X(-150 + k * 60), Y(260)), P(X(-170 + k * 68), Y(596)), NAUV_D, int(5 * S), cv2.LINE_AA)  # pleats
    pal = np.array([P(X(-160), Y(180)), P(X(-50), Y(150)), P(X(205), Y(540)), P(X(130), Y(600))], np.int32)   # pallu
    cv2.fillPoly(img, [pal], NAUV_D, cv2.LINE_AA)
    cv2.line(img, P(X(-50), Y(150)), P(X(205), Y(540)), NAUV_B, int(20 * S), cv2.LINE_AA)
    cv2.line(img, P(X(-50), Y(150)), P(X(205), Y(540)), MUST, int(6 * S), cv2.LINE_AA)
    cv2.rectangle(img, P(X(-34), Y(110)), P(X(34), Y(178)), A_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(172)), (int(46 * S), int(22 * S)), 0, 0, 180, A_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(180)), (int(42 * S), int(30 * S)), 0, 0, 180, MUST, int(5 * S), cv2.LINE_AA)   # gold chain
    def arm(sd, hand):
        sh = (X(sd * 150), Y(250))
        if hand is None: hand = (X(sd * 185), Y(520))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(44 * S), (200, 40, 60), -1, cv2.LINE_AA)   # red blouse sleeve
        limb(img, (sh[0] + (el[0] - sh[0]) * 0.4, sh[1] + (el[1] - sh[1]) * 0.4), el, hand, 54 * S, A_SK)
        cv2.circle(img, P(sh[0] * 0.6 + el[0] * 0.4, sh[1] * 0.6 + el[1] * 0.4), int(36 * S), (200, 40, 60), -1, cv2.LINE_AA)
        for k in range(3):   # green glass bangles
            p = 0.8 + k * 0.05
            cv2.circle(img, P(el[0] + (hand[0] - el[0]) * p, el[1] + (hand[1] - el[1]) * p), int(30 * S), (30, 160, 80), int(5 * S), cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(30 * S), A_SK, -1, cv2.LINE_AA)
        return hand
    hl = arm(-1, lhand); hr = arm(1, rhand)
    if bag is not None:   # cloth bag hanging from the left hand; bag = fullness 0..1
        bx, by = hl
        cv2.ellipse(img, P(bx, by), (int(40 * S), int(40 * S)), 0, 180, 360, (230, 210, 170), int(8 * S), cv2.LINE_AA)
        rr(img, bx - 70 * S, by + 20 * S, bx + 70 * S, by + 190 * S, 22 * S, (236, 220, 180))
        for k in range(3): cv2.line(img, P(bx - 70 * S, by + 60 * S + k * 40 * S), P(bx + 70 * S, by + 60 * S + k * 40 * S), (210, 120, 60), int(5 * S), cv2.LINE_AA)
        if bag > 0.5:
            cv2.circle(img, P(bx - 30 * S, by + 10 * S), int(26 * S), (60, 160, 70), -1, cv2.LINE_AA)   # dhania sticking out
            rr(img, bx + 4 * S, by - 30 * S, bx + 50 * S, by + 40 * S, 8 * S, SAFF)
    hx = face(img, X, Y, S, t, mouth, blink, look, A_SK, A_SK_D, (150, 150, 156), mood, eyes)
    # grey hair, centre parting, with the pallu edge over the back of the head
    cv2.ellipse(img, P(hx(0), Y(-70)), (int(122 * S), int(84 * S)), 0, 180, 360, A_HAIR, -1, cv2.LINE_AA)
    cv2.line(img, P(hx(0), Y(-152)), P(hx(0), Y(-100)), A_HAIR_D, int(4 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-60)), (int(146 * S), int(112 * S)), 0, 200, 340, NAUV_D, int(22 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-60)), (int(158 * S), int(122 * S)), 0, 200, 340, NAUV_B, int(8 * S), cv2.LINE_AA)
    # big round kumkum + wrinkles
    cv2.circle(img, P(hx(0), Y(-52)), int(13 * S), RED, -1, cv2.LINE_AA)
    for k in range(2): cv2.ellipse(img, P(hx(0), Y(-80 - k * 14)), (int(40 * S), int(10 * S)), 0, 200, 340, A_SK_D, int(3 * S), cv2.LINE_AA)
    for sd in (-1, 1): cv2.line(img, P(hx(sd * 74), Y(-14)), P(hx(sd * 86), Y(-4)), A_SK_D, int(3 * S), cv2.LINE_AA)
    # nath: big gold ring on the left nostril with a pearl
    cv2.ellipse(img, P(hx(-24), Y(46)), (int(30 * S), int(28 * S)), 0, -60, 250, MUST, int(5 * S), cv2.LINE_AA)
    cv2.circle(img, P(hx(-50), Y(64)), int(8 * S), (250, 250, 245), -1, cv2.LINE_AA)
    cv2.circle(img, P(hx(-8), Y(30)), int(6 * S), RED, -1, cv2.LINE_AA)
    for sd in (-1, 1): cv2.circle(img, P(hx(sd * 116), Y(42)), int(12 * S), MUST, -1, cv2.LINE_AA)   # earrings
    if mood == "worried": L.teardrop(img, hx(110), Y(-60 + 40 * ((t * 1.2) % 1)), 12 * S, (120, 190, 240))
    return hl, hr

R_SK = (200, 142, 102); R_SK_D = (170, 112, 76); R_HAIR = (28, 22, 22)
TEE = SAFF; TEE_D = (210, 110, 30)
def rohan(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, mood="neutral", eyes="normal",
          rhand=None, lhand=None, phone=None, sweat=False, wave_=0.0):
    """Rohan, 22: saffron shop T-shirt with a maroon "पाटील किराणा" print, short side-parted hair, phone in hand"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-160), Y(200)), P(X(160), Y(200)), P(X(190), Y(600)), P(X(-190), Y(600))], np.int32)
    cv2.fillPoly(img, [body], TEE, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(160 * S), int(58 * S)), 0, 180, 360, TEE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(168)), (int(58 * S), int(30 * S)), 0, 0, 180, TEE_D, int(8 * S), cv2.LINE_AA)
    rr(img, X(-90), Y(300), X(90), Y(380), 14 * S, MAROON)
    blit(img, text_spr("पाटील किराणा", FB, max(8, int(26 * S)), WHITE), X(0), Y(340))
    cv2.rectangle(img, P(X(-34), Y(110)), P(X(34), Y(170)), R_SK_D, -1, cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 150), Y(245))
        if hand is None: hand = (X(sd * 185), Y(520))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(48 * S), TEE, -1, cv2.LINE_AA)
        limb(img, (sh[0] + (el[0] - sh[0]) * 0.35, sh[1] + (el[1] - sh[1]) * 0.35), el, hand, 58 * S, R_SK)
        cv2.circle(img, P(sh[0] * 0.65 + el[0] * 0.35, sh[1] * 0.65 + el[1] * 0.35), int(42 * S), TEE_D, -1, cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(32 * S), R_SK, -1, cv2.LINE_AA)
        return hand
    hl = arm(-1, lhand); hr = arm(1, rhand)
    if phone is not None:
        pts = cv2.boxPoints(((hr[0] - 6 * S, hr[1] - 56 * S), (74 * S, 136 * S), phone))
        cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
        cv2.circle(img, P(hr[0] + 6 * S, hr[1] - 4 * S), int(30 * S), R_SK, -1, cv2.LINE_AA)
    hx = face(img, X, Y, S, t, mouth, blink, look, R_SK, R_SK_D, R_HAIR, mood, eyes)
    cv2.ellipse(img, P(hx(0), Y(-78)), (int(120 * S), int(78 * S)), 0, 180, 360, R_HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(30), Y(-110)), (int(96 * S), int(44 * S)), -12, 0, 360, R_HAIR, -1, cv2.LINE_AA)   # side-swept fringe
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 106), Y(-40)), (int(16 * S), int(40 * S)), 0, 0, 360, R_HAIR, -1, cv2.LINE_AA)
    if sweat:
        L.teardrop(img, hx(118), Y(-70 + 40 * ((t * 1.4) % 1)), 13 * S, (120, 190, 240))
        L.teardrop(img, hx(-120), Y(-40 + 40 * ((t * 1.1 + 0.5) % 1)), 10 * S, (120, 190, 240))
    return hl, hr

# ======================= phone: old screen + SayKart nickname search =======================
PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0, screen=CREAM):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, screen)
    return int(x0), int(y0), int(x1), int(y1)

def notch(img, cx, y0, sc): rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))

OLD_ITEMS = ["Salt 1kg", "Soap bar", "Semolina", "Soda", "Shampoo", "Sauce", "Starch", "Sooji", "Soya chunks",
             "Spices mix", "Sev", "Shoe polish", "Sabudana", "Sesame", "Snacks"]
def old_screen(img, x0, y0, x1, y1, lt, sc):
    """a generic English-only item list scrolling and scrolling (illustrative, no brand)"""
    cv2.rectangle(img, P(x0, y0 + 60 * sc), P(x1, y0 + 160 * sc), (90, 96, 110), -1)
    blit(img, text_spr("ITEMS (A-Z)", FB, int(32 * sc), WHITE), (x0 + x1) / 2, y0 + 110 * sc)
    rh = 92 * sc; off = (lt * 520 * sc) % (rh * len(OLD_ITEMS))
    top = y0 + 290 * sc; bot = y1 - 40 * sc
    can = img.copy(); t_, b_ = int(top), int(bot); x0_, x1_ = int(x0), int(x1)
    can[t_:b_, x0_:x1_] = 236
    for k in range(len(OLD_ITEMS) * 2):
        yy = top + k * rh - off
        if top - rh < yy < bot:
            cv2.rectangle(can, P(x0 + 16 * sc, yy + 8 * sc), P(x1 - 16 * sc, yy + rh - 8 * sc), (252, 252, 252), -1)
            s_ = text_spr(OLD_ITEMS[k % len(OLD_ITEMS)], FM, int(32 * sc), (70, 74, 86))
            blit(can, s_, x0 + 40 * sc + s_.shape[1] / 2, yy + rh / 2)
    img[t_:b_, x0_:x1_] = cv2.blur(can[t_:b_, x0_:x1_], (1, 9))   # motion blur from fast scrolling

SEARCH = [("साखर", "Sugar"), ("शेंगदाणे", "Groundnut"), ("पोहे", "Poha")]
def app_header(img, x0, y0, x1, sc):
    rr(img, x0, y0, x1, y0 + 170 * sc, 50 * sc, NAVY); cv2.rectangle(img, P(x0, y0 + 90 * sc), P(x1, y0 + 170 * sc), NAVY, -1)
    blit(img, text_spr("SayKart · नवीन बिल", FB, int(32 * sc), WHITE), (x0 + x1) / 2, y0 + 112 * sc)

def search_bar(img, x0, y, x1, sc, txt, cursor=True, lt=0):
    rr(img, x0 + 20 * sc, y, x1 - 20 * sc, y + 96 * sc, 48 * sc, WHITE)
    cv2.circle(img, P(x0 + 70 * sc, y + 44 * sc), int(17 * sc), (140, 146, 160), int(5 * sc), cv2.LINE_AA)
    cv2.line(img, P(x0 + 82 * sc, y + 58 * sc), P(x0 + 96 * sc, y + 72 * sc), (140, 146, 160), int(6 * sc), cv2.LINE_AA)
    cx_ = x0 + 116 * sc
    if txt:
        s_ = text_spr(txt, FB, int(38 * sc), NAVY); blit(img, s_, cx_ + s_.shape[1] / 2 - 14 * sc, y + 48 * sc)
        cx_ += s_.shape[1] - 24 * sc
    else:
        s_ = text_spr("वस्तू शोधा…", FM, int(32 * sc), (160, 164, 176)); blit(img, s_, cx_ + s_.shape[1] / 2 - 14 * sc, y + 48 * sc)
    if cursor and int(lt * 3) % 2 == 0: cv2.line(img, P(cx_, y + 24 * sc), P(cx_, y + 72 * sc), MUST, max(2, int(4 * sc)))

def result_card(img, x0, y, x1, sc, mr, en, p, added=0.0):
    if p <= 0: return
    xo = (1 - eo(p)) * 80 * sc; a = cl(p * 2)
    rr(img, x0 + 20 * sc + xo, y, x1 - 20 * sc + xo, y + 120 * sc, 22 * sc, (255, 248, 226) if added else WHITE)
    s_ = text_spr(en, FB, int(38 * sc), NAVY); blit(img, s_, x0 + 50 * sc + xo + s_.shape[1] / 2, y + 44 * sc, 1, a)
    s_ = sticker_spr([mr], int(26 * sc), FB, MAROON, (252, 226, 200), None, (14, 4), 12, False)
    blit(img, s_, x0 + 50 * sc + xo + s_.shape[1] / 2, y + 90 * sc, 1, a)
    if added > 0: tick(img, x1 - 70 * sc + xo, y + 60 * sc, 30 * sc, added)
    else:
        cv2.circle(img, P(x1 - 70 * sc + xo, y + 60 * sc), int(30 * sc), NAVY, -1, cv2.LINE_AA)
        cv2.line(img, P(x1 - 84 * sc + xo, y + 60 * sc), P(x1 - 56 * sc + xo, y + 60 * sc), WHITE, max(2, int(6 * sc)), cv2.LINE_AA)
        cv2.line(img, P(x1 - 70 * sc + xo, y + 46 * sc), P(x1 - 70 * sc + xo, y + 74 * sc), WHITE, max(2, int(6 * sc)), cv2.LINE_AA)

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

def paste_rec(img, x0, y0, x1, y1, lt):
    fr, fps = rec_frames()
    f = fr[min(len(fr) - 1, int(lt * fps))]
    w, h = x1 - x0, y1 - y0; s = max(w / f.shape[1], h / f.shape[0])
    f = cv2.resize(f, (int(f.shape[1] * s) + 1, int(f.shape[0] * s) + 1), interpolation=cv2.INTER_AREA)
    ox, oy = (f.shape[1] - w) // 2, (f.shape[0] - h) // 2
    img[y0:y1, x0:x1] = f[oy:oy + h, ox:ox + w]

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["साखर म्हणा,", "Sugar मिळेल?"], 84, FB, NAVY, MUST, None, (56, 30), 40)
SAKHAR = sticker_spr(["\"साखर दे रे!\""], 64, FB, MAROON, WHITE, None, (36, 20), 30)
def shop_scene(lt, aaji_kw=None, rohan_kw=None, ax=300, rx=780):
    img = BG.copy()
    glow(img, 540, 400, 320, (255, 240, 200), 0.25)
    rohan(img, rx, 1060, 0.78, lt, **(rohan_kw or {}))
    counter(img, 420, W)
    sacks(img, (980,), 1640)
    aaji(img, ax, 1120, 0.84, lt, **(aaji_kw or {}))
    return img

def sc_hook(lt, d):
    enter = eo(lt / 0.6)
    pointing = lt > 0.7
    img = shop_scene(lt,
                     dict(mouth="talk" if 0.7 < lt < 1.6 else "smile", look=0.6, blink=blinkf(lt), legs=True,
                          rhand=(560, 1180) if pointing else None, lhand=(160, 1520), bag=0.0),
                     dict(mouth="o" if lt > 1.2 else "flat", look=-0.6 if lt > 1.2 else 0.2, blink=False,
                          rhand=(860, 1360), lhand=(700, 1380), phone=0 if lt < 1.2 else -10),
                     ax=-200 + 500 * enter)
    pop(img, SAKHAR, 330, 820, lt, 0.8, 0.3, -3)
    pop(img, HOOK, W / 2, 230, lt, 0.1, 0.38, -3)
    return img

def sc_old(lt, d):
    img = BG_MA.copy()
    x0, y0, x1, y1 = phone_frame(img, 600, 1120, 0.86, (236, 236, 236))
    old_screen(img, x0, y0, x1, y1, lt, 0.86); notch(img, 600, y0, 0.86)
    # search box on the old screen: Marathi word, nothing found
    rr(img, x0 + 20, y0 + 180, x1 - 20, y0 + 270, 20, WHITE)
    s_ = text_spr("sakhar", FM, 32, (90, 94, 110)); blit(img, s_, x0 + 50 + s_.shape[1] / 2, y0 + 225)
    if lt > 1.3:
        p = back((lt - 1.3) / 0.3)
        blit(img, sticker_spr(["0 results"], 30, FB, WHITE, RED, None, (20, 8), 16, False), x1 - 110, y0 + 225, p)
    # nervous Rohan thumb + Aaji tapping her foot (bottom left)
    cv2.ellipse(img, P(760 + 26 * math.sin(lt * 20), 1680), (60, 90), -30, 0, 360, R_SK, -1, cv2.LINE_AA)
    aaji(img, 200, 1380, 0.5, lt, mouth="flat", mood="proud", look=0.8, blink=blinkf(lt, 0.3), legs=True, tap=lt,
         lhand=(130, 1620), rhand=(300, 1600))
    blit(img, sticker_spr(["टप टप"], 34, FB, WHITE, MAROON, None, (20, 8), 16, False), 330 + 6 * math.sin(lt * 24), 1700, 1)
    capf(img, ["आजी मराठीत बोलतात,", "सिस्टम इंग्रजीत…"], lt, 0.2, 300, 62, hl={"मराठीत", "इंग्रजीत…"})
    return img

WORDS = [("शेंगदाणे", 0.5, 240, 760, -6), ("गूळ", 1.1, 600, 640, 5), ("पोहे", 1.6, 860, 820, -4),
         ("तूरडाळ", 2.0, 380, 560, 4), ("चहा पावडर", 2.35, 700, 960, -5)]
def sc_list(lt, d):
    img = shop_scene(lt,
                     dict(mouth="talk", look=0.5, blink=False, legs=True, lhand=(160, 1520), bag=0.0,
                          rhand=(470 + 30 * math.sin(lt * 10), 1250)),
                     dict(mouth="o", eyes="wide", look=-0.5, rhand=(860, 1360), lhand=(700, 1380), phone=-10, sweat=lt > 1.5))
    for (w, t0, x, y, rot) in WORDS:
        pop(img, sticker_spr([w], 54, FB, MAROON, WHITE, None, (30, 16), 26), x, y + 6 * math.sin(lt * 4 + x), lt, t0, 0.28, rot)
    capf(img, ["एक मिनिट आजी!"], lt, 2.6, 300, 82, bg=MUST, rot=3)
    return img

TYPE_T0 = 1.6
def sc_turn(lt, d):
    img = BG_SA.copy()
    q = eo(lt / 0.5)
    rohan(img, 290, 1350 + 200 * (1 - q), 0.7, lt, mouth="big", eyes="happy" if lt > 0.6 else "normal", look=0.6,
          blink=False, rhand=(470, 1700), lhand=(200, 1860))
    sc = 0.78; cx = 700; cy = 1150 + 700 * (1 - q)
    x0, y0, x1, y1 = phone_frame(img, cx, cy, sc); notch(img, cx, y0, sc)
    app_header(img, x0, y0, x1, sc)
    word = "साखर"; n = int(cl((lt - TYPE_T0) / 0.8) * 5)
    txt = ["", "स", "सा", "साख", "साखर", "साखर"][n]
    search_bar(img, x0, y0 + 200 * sc, x1, sc, txt, True, lt)
    if lt > TYPE_T0 + 1.0:
        result_card(img, x0, y0 + 330 * sc, x1, sc, "साखर", "Sugar", (lt - TYPE_T0 - 1.0) / 0.3)
    # keyboard
    ky = y1 - 330 * sc
    rr(img, x0, ky, x1, y1, 40 * sc, (222, 226, 234))
    for r in range(3):
        for c in range(7):
            kx = x0 + 22 * sc + c * (x1 - x0 - 44 * sc) / 7
            on = TYPE_T0 < lt < TYPE_T0 + 0.9 and (int(lt * 12) % 7 == c) and r == 1
            rr(img, kx + 4, ky + 30 * sc + r * 92 * sc, kx + (x1 - x0 - 44 * sc) / 7 - 4, ky + 106 * sc + r * 92 * sc, 10, MUST if on else WHITE)
    capf(img, ["आता शब्द मराठी,", "शोध झटपट"], lt, 0.4, 290, 64, hl={"मराठी,", "झटपट"})
    return img

S_GAP = 3.0; S_T0 = 0.6
def sc_search(lt, d):
    img = L.rays(L.RAYS_M, lt, 6)
    q = eo(lt / 0.5)
    sc = 0.8; cx = 330 - 400 * (1 - q); cy = 1150
    x0, y0, x1, y1 = phone_frame(img, cx, cy, sc)
    k = min(2, int(max(0, lt - S_T0) // S_GAP)); lk = max(0, lt - S_T0 - k * S_GAP)
    if REC:
        paste_rec(img, x0, y0, x1, y1, lt)
    else:
        app_header(img, x0, y0, x1, sc)
        mr, en = SEARCH[k]
        n = int(cl((lk - 0.5) / 0.5) * len(mr))
        search_bar(img, x0, y0 + 200 * sc, x1, sc, mr[:n] if lt > S_T0 else "", True, lt)
        if lk > 1.0 and lt > S_T0: result_card(img, x0, y0 + 330 * sc, x1, sc, mr, en, (lk - 1.0) / 0.3, cl((lk - 1.8) / 0.25))
        # bill so far
        by = y1 - 300 * sc
        rr(img, x0 + 20 * sc, by, x1 - 20 * sc, y1 - 40 * sc, 26 * sc, (244, 238, 222))
        blit(img, text_spr("बिल", FB, int(32 * sc), NAVY), x0 + 80 * sc, by + 44 * sc)
        done = [i for i in range(3) if lt > S_T0 + i * S_GAP + 1.8]
        for j, i in enumerate(done):
            s_ = text_spr(SEARCH[i][1], FM, int(30 * sc), INK); blit(img, s_, x0 + 50 * sc + s_.shape[1] / 2, by + 100 * sc + j * 50 * sc)
            tick(img, x1 - 70 * sc, by + 100 * sc + j * 50 * sc, 16 * sc, 1)
    notch(img, cx, y0, sc)
    # the word flies in from Aaji's side as a sticker and lands in the search bar
    if lt > S_T0 and lk < 0.6:
        p = eio(lk / 0.5)
        wx = 900 + (cx - 900) * p; wy = 1800 + (y0 + 248 * sc - 1800) * p
        blit(img, sticker_spr([SEARCH[k][0]], 52, FB, MAROON, WHITE, None, (28, 14), 24), wx, wy, 1.0 - 0.4 * p, 1.0 - 0.6 * max(0, p - 0.7) / 0.3)
    # flip cards on the right: Marathi word -> item
    for i, (mr, en) in enumerate(SEARCH):
        t0 = S_T0 + i * S_GAP + 1.8
        if lt < t0: continue
        p = cl((lt - t0) / 0.35); yy = 820 + i * 300; fx = 820
        flip = abs(math.cos(math.pi * p)); front = p > 0.5
        wd = 380 * max(0.04, flip)
        rr(img, fx - wd / 2, yy - 110, fx + wd / 2, yy + 110, 30, WHITE if front else MAROON)
        if front and flip > 0.3:
            s1 = text_spr(mr, FB, 50, MAROON); s2 = text_spr(en, FB, 46, NAVY)
            blit(img, s1, fx, yy - 50, flip); arrow(img, fx - 175 * flip, yy + 40, fx - 115 * flip, MUST, 8)
            blit(img, s2, fx + 35 * flip, yy + 40, flip)
            tick(img, fx + wd / 2 - 10, yy - 100, 30, (lt - t0 - 0.35) / 0.25)
    capf(img, ["आजीचे शब्द,", "बरोबर वस्तू"], lt, 0.3, 300, 66, hl={"शब्द,", "वस्तू"})
    return img

def sc_pat(lt, d):
    img = BG.copy()
    glow(img, 540, 400, 320, (255, 240, 200), 0.25)
    lean = eo((lt - 0.2) / 0.6); pat = lt > 2.0
    pat_y = 830 + (abs(math.sin((lt - 2.0) * 9)) * 30 if pat else 0)
    rohan(img, 700, 1040 + (10 if pat and math.sin((lt - 2.0) * 9) > 0 else 0), 0.8, lt,
          mouth="big", eyes="happy" if pat else "normal", look=-0.4, rhand=(820, 1370), lhand=(560, 1240))
    counter(img, 380, W)
    # phone on the counter showing the bill
    rr(img, 520, 1300, 640, 1420, 14, (20, 22, 30)); rr(img, 530, 1310, 630, 1410, 10, CREAM)
    for j in range(3): cv2.line(img, P(545, 1335 + j * 25), P(605, 1335 + j * 25), NAVY, 5); tick(img, 615, 1335 + j * 25, 8, 1)
    adj = 0.8 < lt < 1.8
    aaji(img, 330 + 80 * lean, 1110 - 30 * lean, 0.86, lt, mouth="big" if pat else ("o" if lt < 1.0 else "smile"),
         mood="proud", eyes="happy" if pat else "normal", look=0.7, blink=blinkf(lt, 0.2), legs=True,
         rhand=(705, pat_y) if pat else ((300 + 80 * lean, 1100 - 30 * lean) if adj else None), lhand=(170, 1530), bag=0.0)
    capf(img, ["\"शाब्बास रे पोरा!\""], lt, 2.0, 300, 78, bg=MUST, rot=-3)
    if lt > 2.2: particles_conf(img, lt, 2.2, 26, 6, [SAFF, MUST, WHITE, MAROON])
    return img

def sc_walk(lt, d):
    img = BG_ST.copy()
    x = 360 + lt * 70; y = 1150 - lt * 20; s = 0.66 - lt * 0.03; bob = 10 * abs(math.sin(lt * 6))
    aaji(img, x, y - bob, s, lt, mouth="smile", look=0.4, blink=blinkf(lt, 0.4), legs=True, step=math.sin(lt * 6),
         lhand=(x - 150 * s, y + 520 * s - bob), bag=1.0)
    # Rohan waves from the shop edge (bottom right)
    wv = math.sin(lt * 10) * 40
    rohan(img, 900, 1640, 0.62, lt, mouth="big", eyes="happy", look=-0.6, rhand=(1000 + wv, 1430), lhand=(780, 1960))
    capf(img, ["तुमचे शब्द,", "तुमची दुकान"], lt, 0.3, 300, 70, hl={"शब्द,", "दुकान"})
    return img

# ======================= timeline =======================
TL = [(sc_hook, 2.8), (sc_old, 4.4), (sc_list, 3.6), (sc_turn, 4.4), (sc_search, 10.4), (sc_pat, 4.4), (sc_walk, 3.8)]
KINDS = ["whip", "zoom", "whip", "zoom", "whip", "whip"]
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
        if not (tc - TD <= T < tc + TD): continue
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
        out = cv2.GaussianBlur(out, (k, k), 0)
        fl = 0.5 * math.sin(math.pi * p)
        return cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0)
    return scene_at(T)

# ======================= audio: dholki + harmonium folk groove, SFX =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(6)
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
    def dha(f0=90, d=0.22):   # low dholki stroke with a pitch bend
        n = int(0.5 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-x / 0.05))) / SR) * env(n, 0.001, d)
    def ta(f0=420):   # high dholki stroke
        n = int(0.2 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * f0 * x) * 0.7 + np.concatenate([[0], np.diff(rng.standard_normal(n))]) * 0.25) * env(n, 0.0005, 0.05)
    def reed(f, dur):   # harmonium: bright reed with slow attack
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * x * (1 + 0.0015 * (k % 2))) for k in range(6))
        e = np.minimum(1, x / 0.06) * np.minimum(1, (dur - x) / 0.08).clip(0)
        return s * e
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    S = STARTS
    # D major-ish folk: D - G - A - D
    chords = [[293.7, 370, 440], [293.7, 392, 493.9], [277.2, 329.6, 440], [293.7, 370, 440]]
    t = 0.0; beat = 0
    while t < MAIN_END:
        full = t >= S[4]
        scratch_gap = S[1] <= t < S[1] + 0.5
        B = 60 / (108 if not full else 116)
        if not scratch_gap:
            pb = beat % 4
            # keherwa-ish: dha . ta dha | ta . dha ta
            add(music, dha(), t, 0.5 if pb in (0, 2) else 0.3)
            add(music, ta(), t + B / 2, 0.22)
            if pb in (1, 3): add(music, ta(520), t + B * 0.75, 0.14)
            if full and pb == 3: add(music, dha(110, 0.12), t + B * 0.5, 0.3)
            if pb == 0:
                ch = chords[(beat // 4) % 4]
                for f in ch: add(music, reed(f, B * 4 * 0.95), t, 0.032 if not full else 0.042)
                add(music, tone(ch[0] / 2, B * 3.6, 0.01, 1.2, (1, .3)), t, 0.14)
        t += B; beat += 1
    # harmonium melody hooks
    mel = [(S[0] + 0.2, [587, 659, 740, 659]), (S[2] + 0.3, [740, 880, 740, 659, 587]), (S[3] + 0.4, [587, 740, 880]),
           (S[4] + 0.3, [880, 740, 659, 740, 880, 988]), (S[4] + 5.5, [988, 880, 740, 880]), (S[5] + 2.0, [740, 880, 988, 1175]),
           (S[6] + 0.3, [880, 740, 659, 587])]
    for t0, notes in mel:
        for k, f in enumerate(notes): add(music, reed(f, 0.26), t0 + k * 0.27, 0.05)
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # market ambience under the shop scenes
    amb = np.convolve(rng.standard_normal(Ln), np.ones(300) / 300, "same") * 2.5
    sfx += amb * 0.12
    # SFX
    for i, fq in enumerate((2093, 2637)): add(sfx, tone(fq, 0.8, 0.001, 0.35, (1, .3)), S[0] + 0.15 + i * 0.09, 0.07)   # shop bell
    n = int(0.45 * SR); x = np.arange(n) / SR                                                                          # record scratch
    add(sfx, np.sin(2 * np.pi * np.cumsum(900 - 1500 * x) / SR) * np.convolve(rng.standard_normal(n), np.ones(5) / 5, "same") * env(n, 0.002, 0.2), S[1], 0.35)
    for k in range(int(4.0 / 0.25)): add(sfx, tone(140, 0.08, 0.001, 0.03, (1, .5)), S[1] + 0.4 + k * 0.25, 0.18)      # foot taps
    add(sfx, tone(330, 0.3, 0.002, 0.12, (1, .4)), S[1] + 1.3, 0.08)                                                    # 0 results buzz
    for (_, t0, *_r) in WORDS: add(sfx, tone(820 + 90 * WORDS.index((_, t0, *_r)), 0.12, 0.001, 0.05, (1,)), S[2] + t0, 0.09)  # bubble pops
    add(sfx, whoosh(0.3), S[2] + 2.6, 0.2)
    for i, fq in enumerate((1047, 1319, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.4, (1, .2)), S[3] + 0.5 + i * 0.06, 0.07)  # ding
    for k in range(5): add(sfx, tone(2200, 0.02, 0.0005, 0.006, (1,)) + noise(0.02, 0.005) * 0.3, S[3] + TYPE_T0 + k * 0.18, 0.08)  # typing
    for i in range(3):
        b = S[4] + S_T0 + i * S_GAP
        add(sfx, whoosh(0.4), b, 0.18)                                                                                  # word flies in
        for k in range(4): add(sfx, tone(2200, 0.02, 0.0005, 0.006, (1,)) + noise(0.02, 0.005) * 0.3, b + 0.5 + k * 0.12, 0.07)
        add(sfx, np.convolve(noise(0.12, 0.04, False), np.ones(20) / 20, "same"), b + 1.8, 0.25)                        # card flip
        add(sfx, tone(1500, 0.08, 0.001, 0.03, (1, .3)), b + 2.15, 0.11)                                                # tick
    for k in range(4): add(sfx, tone(180, 0.06, 0.001, 0.02, (1, .6))[:1920] + noise(0.04, 0.01) * 0.2, S[5] + 2.0 + k * 0.35, 0.22)  # head pats
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.35), S[5] + 2.2 + i * 0.07, 0.06)
    add(sfx, np.convolve(noise(0.6, 0.25), np.ones(3) / 3, "same"), S[6] + 0.2, 0.1)                                    # bag rustle
    for b in range(1, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.15)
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
        sheet.save(os.path.join(HERE, "stills_06.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_06.wav"); out = os.path.join(HERE, "reel-06-sakhar-mhana.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part06_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts06.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
