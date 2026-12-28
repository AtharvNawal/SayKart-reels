"""Reel 07 · "Godown ka phone" · Gurpreet in a Nagpur wholesale godown · Distributor reorders on WhatsApp · COMING SOON

Hinglish on-screen text (Roman, as in scripts/reel-07.md), music (frantic dhol -> record stop -> relaxed groove) + SFX, no voice.
Coming soon: a "Coming soon" tag from scene 4 to the end, every app screen labelled "Mock-up · Coming soon".
Generic green chat bubbles only (no WhatsApp logo or chrome). "30" only as in the hook; no prices, no delivery times,
no named brands or shops ("Shop 1, Shop 2 ..."), only simple item counts in the mock-up.
Usage:
  python3 output/build_reel_07.py stills 1.5,5,9,13,19,24,29,33   -> output/stills_07.jpg
  python3 output/build_reel_07.py                                  -> output/reel-07-godown-ka-phone.mp4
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

# ======================= new look: winter godown, slate-blue + kraft-brown =======================
SLATE = (92, 112, 140); SLATE_D = (62, 78, 104); SLATE_L = (130, 150, 176)
KRAFT = (196, 150, 98); KRAFT_D = (160, 116, 70); KRAFT_L = (220, 180, 128); TAPE = (232, 206, 150)
SACK = (206, 186, 140); SACK_D = (170, 150, 108)
FLOOR = (120, 120, 126); FLOOR_D = (96, 96, 104)
TABLE = (128, 84, 52); TABLE_L = (156, 106, 68)
STEEL = (196, 202, 210); STEEL_D = (150, 156, 166)
CHAT_G = (214, 246, 200); CHAT_BG = (236, 229, 216); WA = (40, 120, 90)

def carton_pil(d, S, x, y, w, h):
    d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=KRAFT, outline=KRAFT_D, width=3 * S)
    d.rectangle(((x + w / 2 - 9) * S, y * S, (x + w / 2 + 9) * S, (y + h) * S), fill=TAPE)
    d.line((x * S, (y + 14) * S, (x + w) * S, (y + 14) * S), fill=KRAFT_D, width=2 * S)

def sack_pil(d, S, x, y, w, h):
    d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), radius=int(w * 0.3) * S, fill=SACK, outline=SACK_D, width=3 * S)
    d.ellipse(((x + w / 2 - 22) * S, (y - 16) * S, (x + w / 2 + 22) * S, (y + 18) * S), fill=SACK_D)
    for k in range(1, 4): d.line(((x + 12) * S, (y + h * k / 4) * S, (x + w - 12) * S, (y + h * k / 4) * S), fill=SACK_D, width=2 * S)

def godown_draw(d, S):
    """inside a wholesale godown: slate walls, half-open rolling shutter with cold light, carton + sack stacks, tube light, calendar"""
    d.rectangle((0, 0, W * S, 1500 * S), fill=SLATE)
    for x in range(0, W, 120): d.line((x * S, 0, x * S, 1500 * S), fill=SLATE_D, width=2 * S)   # corrugated wall
    # rolling shutter, half open, on the right
    sx0, sx1 = 600, 1040
    d.rectangle((sx0 * S, 380 * S, sx1 * S, 1500 * S), fill=(214, 228, 240))          # cold morning light outside
    d.rectangle((sx0 * S, 1180 * S, sx1 * S, 1500 * S), fill=(176, 190, 204))          # street outside
    for y in range(380, 900, 26): d.rectangle((sx0 * S, y * S, sx1 * S, (y + 22) * S), fill=SLATE_L, outline=SLATE_D, width=2 * S)
    d.rectangle(((sx0 - 24) * S, 360 * S, (sx0) * S, 1500 * S), fill=SLATE_D)
    d.rectangle((sx1 * S, 360 * S, (sx1 + 24) * S, 1500 * S), fill=SLATE_D)
    # tube light
    d.rounded_rectangle((140 * S, 150 * S, 500 * S, 176 * S), radius=12 * S, fill=(250, 252, 255))
    d.rectangle((130 * S, 176 * S, 510 * S, 186 * S), fill=SLATE_D)
    # wall calendar (no numbers)
    d.rectangle((110 * S, 300 * S, 330 * S, 560 * S), fill=WHITE, outline=SLATE_D, width=3 * S)
    d.rectangle((110 * S, 300 * S, 330 * S, 360 * S), fill=RED)
    for r in range(5):
        for c in range(5): d.rectangle(((128 + c * 40) * S, (380 + r * 34) * S, (152 + c * 40) * S, (400 + r * 34) * S), fill=(220, 220, 226))
    # carton stacks left, sacks right-front
    for col, (x, n) in enumerate(((20, 6), (180, 5), (370, 4))):
        for k in range(n): carton_pil(d, S, x + (k % 2) * 8, 1500 - (k + 1) * 150, 170, 150)
    for k, (x, y) in enumerate(((720, 1350), (860, 1360), (790, 1240))): sack_pil(d, S, x, y, 150, 150)
    d.rectangle((0, 1500 * S, W * S, H * S), fill=FLOOR)
    for y in range(1540, H, 70): d.line((0, y * S, W * S, y * S), fill=FLOOR_D, width=2 * S)
BG_GD = L.pil_bg(godown_draw, SLATE)

def front_draw(d, S):
    """outside the godown: building facade, wide shutter opening, street, low winter sun"""
    for y in range(0, 900, 4):
        k = y / 900; c = tuple(int((170, 200, 230)[i] * (1 - k) + (250, 214, 150)[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    d.ellipse((780 * S, 520 * S, 960 * S, 700 * S), fill=(255, 236, 170))
    d.rectangle((40 * S, 300 * S, 1040 * S, 1500 * S), fill=SLATE_D)
    d.rectangle((40 * S, 300 * S, 1040 * S, 340 * S), fill=SLATE)
    d.rounded_rectangle((200 * S, 360 * S, 880 * S, 470 * S), radius=14 * S, fill=NAVY)
    d.text((540 * S, 415 * S), "WHOLESALE GODOWN", font=font(FB, 52 * S), fill=MUST, anchor="mm")
    d.rectangle((120 * S, 520 * S, 960 * S, 1500 * S), fill=(70, 62, 60))     # inside, dark
    for col, x in enumerate((140, 310, 640, 800)):
        for k in range(5): carton_pil(d, S, x, 1500 - (k + 1) * 140, 150, 140)
    d.rectangle((0, 1500 * S, W * S, H * S), fill=(150, 146, 150))
    d.rectangle((0, 1500 * S, W * S, 1526 * S), fill=(190, 186, 190))
BG_FR = L.pil_bg(front_draw, SLATE)

def bg_rays():
    return L.rays_img(SLATE, SLATE_D)
RAYS_S = bg_rays()

# ======================= helpers (same style as reels 05/06) =======================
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

def capf(img, lines, lt, t0, y=300, size=70, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None, x=W / 2):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), x, y, lt, t0, 0.36, rot, out_t)
def tagf(img, txt, lt, t0, x=W / 2, y=250, bg=NAVY, col=WHITE, size=38, out_t=None):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), x, y, lt, t0, 0.3, 0, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.1) < 0.12

SOON = sticker_spr(["COMING SOON"], 34, FB, NAVY, MUST, None, (26, 12), 22, True)
def soon(img, lt=9, t0=-1):
    pop(img, SOON, W - 190, 120, lt, t0, 0.3, 4)

def tint(img, col, a):
    cv2.addWeighted(img, 1 - a, np.full_like(img, col), a, 0, img)

_GLOW = {}
def glow(img, x, y, r, col, a):
    key = (int(r), col)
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
G_SK = (190, 132, 92); G_SK_D = (160, 104, 68); BEARD = (40, 34, 34); TURBAN = (232, 120, 36); TURBAN_D = (196, 92, 24)
JACKET = (78, 102, 84); JACKET_D = (58, 78, 64); JACKET_L = (100, 126, 106)
def gurpreet(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None,
             lphone=False, rphone=False, brows=0.0, eyes="open"):
    """Gurpreet, 45: saffron turban, full dark beard, quilted olive jacket over a shirt"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-180), Y(195)), P(X(180), Y(195)), P(X(215), Y(600)), P(X(-215), Y(600))], np.int32)
    cv2.fillPoly(img, [body], JACKET, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(195)), (int(180 * S), int(62 * S)), 0, 180, 360, JACKET, -1, cv2.LINE_AA)
    for k in range(6): cv2.line(img, P(X(-200), Y(250 + k * 60)), P(X(200), Y(250 + k * 60)), JACKET_D, int(4 * S), cv2.LINE_AA)  # quilting
    cv2.fillPoly(img, [np.array([P(X(-46), Y(160)), P(X(46), Y(160)), P(X(0), Y(260))], np.int32)], (230, 230, 236), cv2.LINE_AA)  # shirt
    cv2.line(img, P(X(0), Y(260)), P(X(0), Y(600)), JACKET_D, int(6 * S), cv2.LINE_AA)   # zip
    cv2.rectangle(img, P(X(-36), Y(110)), P(X(36), Y(170)), G_SK_D, -1, cv2.LINE_AA)
    hands = {}
    for sd, hand, ph in ((-1, lhand, lphone), (1, rhand, rphone)):
        sh = (X(sd * 165), Y(245))
        if hand is None: hand = (X(sd * 195), Y(520))
        el = ((sh[0] + hand[0]) / 2 + sd * 50 * S, (sh[1] + hand[1]) / 2 + 40 * S)
        cv2.circle(img, P(*sh), int(52 * S), JACKET, -1, cv2.LINE_AA)
        limb(img, sh, el, hand, 68 * S, JACKET)
        cv2.circle(img, P(*el), int(30 * S), JACKET_L, -1, cv2.LINE_AA)
        hands[sd] = (hand, ph)
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 112), Y(14)), (int(20 * S), int(30 * S)), 0, 0, 360, G_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(112 * S), int(136 * S)), 0, 0, 360, G_SK, -1, cv2.LINE_AA)
    # full beard
    cv2.ellipse(img, P(hx(0), Y(70)), (int(116 * S), int(110 * S)), 0, 0, 180, BEARD, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(hx(-116), Y(20)), P(hx(-80), Y(80)), BEARD, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(hx(80), Y(20)), P(hx(116), Y(80)), BEARD, -1, cv2.LINE_AA)
    # turban: layered dome
    cv2.ellipse(img, P(hx(0), Y(-70)), (int(132 * S), int(100 * S)), 0, 180, 360, TURBAN, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(hx(-132), Y(-72)), P(hx(132), Y(-40)), TURBAN, -1, cv2.LINE_AA)
    for k in range(3):
        cv2.ellipse(img, P(hx(0), Y(-40 - k * 30)), (int((128 - k * 14) * S), int(60 * S)), 0, 200, 340, TURBAN_D, int(6 * S), cv2.LINE_AA)
    cv2.fillPoly(img, [np.array([P(hx(-20), Y(-44)), P(hx(20), Y(-44)), P(hx(0), Y(-150))], np.int32)], TURBAN_D, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        cv2.line(img, P(ex - 24 * S, ey - 36 * S - sd * brows * 8 * S), P(ex + 24 * S, ey - 40 * S + sd * brows * 8 * S), BEARD, int(10 * S), cv2.LINE_AA)
        if blink or eyes == "closed":
            cv2.ellipse(img, P(ex, ey), (int(15 * S), int(8 * S)), 0, 0, 180, INK, int(5 * S), cv2.LINE_AA)
        elif eyes == "spiral":
            for a in range(0, 720, 30):
                r = a / 720 * 15 * S; cv2.circle(img, P(ex + r * math.cos(math.radians(a + t * 600)), ey + r * math.sin(math.radians(a + t * 600))), max(1, int(2 * S)), INK, -1)
        else:
            r = 16 if eyes == "wide" else 13
            if eyes == "wide": cv2.circle(img, P(ex, ey), int(22 * S), WHITE, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex, ey), int(r * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(28)), (int(14 * S), int(18 * S)), 0, 0, 360, G_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(58)), (int(52 * S), int(16 * S)), 0, 180, 360, BEARD, -1, cv2.LINE_AA)   # moustache
    my = Y(86); lip = (150, 60, 60)
    if mouth == "smile": cv2.ellipse(img, P(hx(0), my - 6 * S), (int(30 * S), int(15 * S)), 0, 10, 170, lip, int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(38 * S), int(26 * S)), 0, 0, 180, (110, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(28 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 14)) * 16 + 5
        cv2.ellipse(img, P(hx(0), my), (int(22 * S), int(o * S)), 0, 0, 360, (110, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "o": cv2.ellipse(img, P(hx(0), my), (int(16 * S), int(20 * S)), 0, 0, 360, (110, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "wavy":
        pts = [P(hx(-28 + i * 7), my + 5 * S * math.sin(i * 1.4 + t * 10)) for i in range(9)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, (230, 200, 190), int(6 * S), cv2.LINE_AA)
    else: cv2.line(img, P(hx(-24), my), P(hx(24), my), (230, 200, 190), int(7 * S), cv2.LINE_AA)
    for sd, (hand, ph) in hands.items():
        if ph:
            pts = cv2.boxPoints(((hand[0], hand[1] - 30 * S), (64 * S, 126 * S), sd * 18))
            cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(34 * S), G_SK, -1, cv2.LINE_AA)

C_SK = (170, 112, 76); C_SK_D = (140, 88, 56); CAP = (196, 48, 52); SWEAT = (40, 140, 150); SWEAT_D = (28, 110, 120)
def chhotu(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None, thumb=False):
    """godown helper: red woollen cap with a pom-pom, teal sweater, young face"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-150), Y(190)), P(X(150), Y(190)), P(X(170), Y(580)), P(X(-170), Y(580))], np.int32)
    cv2.fillPoly(img, [body], SWEAT, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(190)), (int(150 * S), int(56 * S)), 0, 180, 360, SWEAT, -1, cv2.LINE_AA)
    for k in range(4): cv2.line(img, P(X(-160), Y(300 + k * 70)), P(X(160), Y(300 + k * 70)), SWEAT_D, int(8 * S), cv2.LINE_AA)
    cv2.rectangle(img, P(X(-32), Y(110)), P(X(32), Y(170)), C_SK_D, -1, cv2.LINE_AA)
    out = {}
    for sd, hand in ((-1, lhand), (1, rhand)):
        sh = (X(sd * 140), Y(235))
        if hand is None: hand = (X(sd * 170), Y(500))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(44 * S), SWEAT, -1, cv2.LINE_AA)
        limb(img, sh, el, hand, 56 * S, SWEAT)
        out[sd] = hand
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 104), Y(12)), (int(18 * S), int(28 * S)), 0, 0, 360, C_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(104 * S), int(126 * S)), 0, 0, 360, C_SK, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-56)), (int(110 * S), int(90 * S)), 0, 180, 360, CAP, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(hx(-112), Y(-66)), P(hx(112), Y(-30)), (226, 226, 230), -1, cv2.LINE_AA)
    cv2.circle(img, P(hx(0), Y(-150)), int(30 * S), (226, 226, 230), -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 40), Y(4)
        if blink: cv2.line(img, P(ex - 13 * S, ey), P(ex + 13 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(12 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, P(hx(sd * 66), Y(44)), int(13 * S), (220, 130, 120), -1, cv2.LINE_AA)
    my = Y(74)
    if mouth == "talk":
        o = abs(math.sin(t * 13)) * 16 + 5
        cv2.ellipse(img, P(hx(0), my), (int(22 * S), int(o * S)), 0, 0, 360, (110, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(36 * S), int(24 * S)), 0, 0, 180, (110, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(26 * S), int(7 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o": cv2.ellipse(img, P(hx(0), my), (int(15 * S), int(18 * S)), 0, 0, 360, (110, 30, 40), -1, cv2.LINE_AA)
    else: cv2.ellipse(img, P(hx(0), my - 6 * S), (int(30 * S), int(15 * S)), 0, 10, 170, (120, 40, 40), int(7 * S), cv2.LINE_AA)
    return out

def hand_dot(img, h, s, col):
    cv2.circle(img, P(*h), int(32 * s), col, -1, cv2.LINE_AA)
def thumbs_up(img, h, s, col):
    cv2.circle(img, P(*h), int(34 * s), col, -1, cv2.LINE_AA)
    rr(img, h[0] - 12 * s, h[1] - 80 * s, h[0] + 12 * s, h[1] - 10 * s, 12 * s, col)

# ======================= props =======================
def carton(img, x, y, w=200, h=150, label=None):
    cv2.rectangle(img, P(x - w / 2, y - h / 2), P(x + w / 2, y + h / 2), KRAFT, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(x - w / 2, y - h / 2), P(x + w / 2, y + h / 2), KRAFT_D, 4, cv2.LINE_AA)
    cv2.rectangle(img, P(x - 10, y - h / 2), P(x + 10, y + h / 2), TAPE, -1)
    cv2.line(img, P(x - w / 2, y - h / 2 + 16), P(x + w / 2, y - h / 2 + 16), KRAFT_D, 3, cv2.LINE_AA)
    if label:
        rr(img, x - 70, y + 4, x + 70, y + 50, 8, WHITE)
        blit(img, text_spr(label, FB, 26, NAVY), x, y + 26)

def mini_phone(img, x, y, ring=0.0, t=0, s=1.0, screen=(60, 90, 150)):
    sh = 8 * math.sin(t * 70) * ring
    rr(img, x - 46 * s + sh, y - 86 * s, x + 46 * s + sh, y + 86 * s, 16 * s, (20, 22, 30))
    rr(img, x - 38 * s + sh, y - 76 * s, x + 38 * s + sh, y + 76 * s, 10 * s, screen if ring <= 0 else (90, 200, 120))
    if ring > 0:
        for k in range(3):
            r = (40 + k * 26 + (t * 120) % 26) * s
            for sd in (-1, 1):
                cv2.ellipse(img, P(x + sh, y - 30 * s), (int(r + 30 * s), int(r + 30 * s)), 0, 90 - sd * 90 - 35, 90 - sd * 90 + 35,
                            MUST, int(7 * s), cv2.LINE_AA)

def chai(img, x, y, s=1.0, steam=1.0, t=0, tilt=0.0, level=1.0):
    M = cv2.getRotationMatrix2D((x, y), tilt, 1.0)
    pts = np.array([[x - 34 * s, y - 60 * s], [x + 34 * s, y - 60 * s], [x + 26 * s, y + 50 * s], [x - 26 * s, y + 50 * s]])
    pts = cv2.transform(pts[None], M)[0].astype(np.int32)
    cv2.fillPoly(img, [pts], STEEL, cv2.LINE_AA)
    lvl = np.array([[x - 31 * s, y - 52 * s], [x + 31 * s, y - 52 * s], [x + 29 * s, y - 36 * s], [x - 29 * s, y - 36 * s]])
    if level > 0: cv2.fillPoly(img, [cv2.transform(lvl[None], M)[0].astype(np.int32)], (170, 110, 60), cv2.LINE_AA)
    cv2.polylines(img, [pts], True, STEEL_D, int(3 * s), cv2.LINE_AA)
    for k in range(3):
        if steam <= 0: break
        ph = (t * 0.8 + k / 3) % 1
        pts2 = [P(x + (k - 1) * 18 * s + 10 * s * math.sin(ph * 8 + j * 0.6), y - 70 * s - ph * 90 * s - j * 10 * s) for j in range(6)]
        col = tuple(int(c) for c in (np.array((240, 240, 245)) * steam * (1 - ph) + np.array(img[min(H - 1, max(0, int(y - 120 * s))), min(W - 1, max(0, int(x)))]) * (1 - steam * (1 - ph))))
        cv2.polylines(img, [np.array(pts2, np.int32)], False, col, int(6 * s), cv2.LINE_AA)

SCRIBBLE_TXT = ["do peti?", "teen!!", "wahi jo...", "kaun?", "Sharma?", "?? 2 ya 3", "pichhli baar"]
def clipboard(img, cx, cy, s=1.0, mess=1.0, neat=0.0, rot=0.0, t=0):
    """hero prop. mess: 0..1 how much scribble is visible; neat: 0..1 how many tidy ticked lines"""
    w, h = 300 * s, 400 * s
    pad = int(max(w, h) * 0.8)
    tile = np.zeros((2 * pad, 2 * pad, 4), np.uint8)
    c = pad
    def R(x0, y0, x1, y1, r, col):
        rr(tile, c + x0, c + y0, c + x1, c + y1, r, col + (255,))
    R(-w / 2, -h / 2, w / 2, h / 2, 18 * s, (150, 100, 60))
    R(-w / 2 + 18 * s, -h / 2 + 40 * s, w / 2 - 18 * s, h / 2 - 18 * s, 6 * s, (252, 250, 244))
    R(-60 * s, -h / 2 - 14 * s, 60 * s, -h / 2 + 34 * s, 10 * s, (180, 186, 196))
    rnd = random.Random(7)
    nl = 7
    for i in range(nl):
        y = -h / 2 + 80 * s + i * 42 * s
        if neat > 0:
            p = cl(neat * nl - i)
            if p <= 0: continue
            cv2.line(tile, P(c - w / 2 + 40 * s, c + y), P(c - w / 2 + 40 * s + (w - 130 * s) * p, c + y), NAVY + (255,), int(9 * s), cv2.LINE_AA)
            if p >= 1:
                r = 13 * s; x, yy = c + w / 2 - 50 * s, c + y
                cv2.circle(tile, P(x, yy), int(r), GREEN + (255,), -1, cv2.LINE_AA)
                cv2.polylines(tile, [np.array([P(x - r * 0.42, yy), P(x - r * 0.1, yy + r * 0.36), P(x + r * 0.48, yy - r * 0.36)], np.int32)],
                              False, (255, 255, 255, 255), max(2, int(r * 0.22)), cv2.LINE_AA)
        else:
            p = cl(mess * nl - i)
            if p <= 0: continue
            pts = [P(c - w / 2 + 34 * s + j * 12 * s, c + y + rnd.uniform(-9, 9) * s + 4 * s * math.sin(j)) for j in range(int(1 + 18 * p))]
            if len(pts) > 1: cv2.polylines(tile, [np.array(pts, np.int32)], False, (40, 40, 60, 255), int(4 * s), cv2.LINE_AA)
            if p >= 1 and i % 2 == 0:
                cv2.line(tile, P(c - w / 2 + 30 * s, c + y + 10 * s), P(c + w / 2 - 40 * s, c + y - 12 * s), RED + (255,), int(5 * s), cv2.LINE_AA)
    if neat <= 0 and mess > 0.6:
        for k in range(3):
            q = text_spr(SCRIBBLE_TXT[k * 2 % len(SCRIBBLE_TXT)], FBI, max(10, int(26 * s)), (200, 40, 40))
            hh, ww = q.shape[:2]; x0 = int(c - w / 2 + 40 * s + (k % 2) * 80 * s); y0 = int(c - h / 2 + 90 * s + k * 100 * s)
            if x0 + ww < tile.shape[1] and y0 + hh < tile.shape[0]:
                roi = tile[y0:y0 + hh, x0:x0 + ww]; a = q[..., 3:4].astype(np.float32) / 255
                roi[..., :3] = (q[..., :3] * a + roi[..., :3] * (1 - a)).astype(np.uint8)
                roi[..., 3] = np.maximum(roi[..., 3], q[..., 3])
    blit(img, tile, cx, cy, 1.0, 1.0, rot)

def tempo(img, x, y, s=1.0, t=0, moving=True):
    """small goods three-wheeler: navy cabin, kraft cartons in the open back"""
    bob = 3 * math.sin(t * 30) if moving else 0
    for k in range(3):
        for j in range(2): carton(img, x - 250 * s + k * 120 * s, y - 210 * s - j * 100 * s + bob, 110 * s, 96 * s)
    rr(img, x - 330 * s, y - 120 * s + bob, x + 40 * s, y + 10 * s + bob, 10 * s, (230, 170, 30))
    rr(img, x + 30 * s, y - 300 * s + bob, x + 250 * s, y + 10 * s + bob, 40 * s, NAVY)
    rr(img, x + 120 * s, y - 270 * s + bob, x + 230 * s, y - 150 * s + bob, 16 * s, (190, 220, 240))
    for wx in (x - 240 * s, x + 170 * s):
        cv2.circle(img, P(wx, y + 30 * s), int(56 * s), (30, 30, 36), -1, cv2.LINE_AA)
        cv2.circle(img, P(wx, y + 30 * s), int(24 * s), (170, 170, 176), -1, cv2.LINE_AA)
        a = t * 600
        cv2.line(img, P(wx + 20 * s * math.cos(math.radians(a)), y + 30 * s + 20 * s * math.sin(math.radians(a))),
                 P(wx - 20 * s * math.cos(math.radians(a)), y + 30 * s - 20 * s * math.sin(math.radians(a))), (90, 90, 96), int(5 * s))
    if moving:
        for k in range(3):
            ph = (t * 2 + k / 3) % 1
            cv2.circle(img, P(x - 360 * s - ph * 140 * s, y + 10 * s - ph * 40 * s), int((14 + 30 * ph) * s), (210, 210, 214), -1, cv2.LINE_AA)

PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0, screen=CREAM):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, screen)
    rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))
    return x0, y0, x1, y1

def chat_header(img, x0, y0, x1, sc, name="Shop orders"):
    rr(img, x0, y0, x1, y0 + 150 * sc, 50 * sc, WA)
    cv2.rectangle(img, P(x0, y0 + 80 * sc), P(x1, y0 + 150 * sc), WA, -1)
    cv2.circle(img, P(x0 + 70 * sc, y0 + 100 * sc), int(32 * sc), (250, 230, 190), -1, cv2.LINE_AA)
    s_ = text_spr(name, FB, max(10, int(32 * sc)), WHITE); blit(img, s_, x0 + 120 * sc + s_.shape[1] / 2, y0 + 100 * sc)

def mock_label(img, cx, y, sc=1.0):
    blit(img, sticker_spr(["Mock-up · Coming soon"], max(14, int(30 * sc)), FB, NAVY, MUST, None, (20, 8), 16, False), cx, y)

def msg(img, x0, x1, y, lines, p, sc=1.0, who=None, fs=1.0):
    """incoming chat bubble (white, left-aligned) with a small shop label"""
    if p <= 0: return 0
    h = (40 + 40 * fs * len(lines) + (34 * fs if who else 0)) * sc
    yo = (1 - eo(p)) * 60
    a = cl(p * 2)
    over = img.copy()
    rr(over, x0, y + yo, x1, y + h + yo, 24 * sc, WHITE)
    cv2.addWeighted(over, a, img, 1 - a, 0, img)
    yy = y + yo + 30 * sc
    if who:
        s_ = text_spr(who, FB, int(26 * sc * fs), WA); blit(img, s_, x0 + 24 * sc + s_.shape[1] / 2, yy, 1, a); yy += 36 * sc * fs
    for l in lines:
        s_ = text_spr(l, FM, int(28 * sc * fs), INK); blit(img, s_, x0 + 24 * sc + s_.shape[1] / 2, yy + 6, 1, a); yy += 40 * sc * fs
    return h

# ======================= scenes (local time lt, duration d) =======================
TABLE_Y = 1330
def table(img):
    cv2.rectangle(img, (0, TABLE_Y), (W, H), TABLE, -1)
    cv2.rectangle(img, (0, TABLE_Y), (W, TABLE_Y + 34), TABLE_L, -1)
    for y in range(TABLE_Y + 80, H, 90): cv2.line(img, (0, y), (W, y), (110, 72, 44), 3, cv2.LINE_AA)

HOOK = sticker_spr(["Godown ka phone"], 88, FB, NAVY, MUST, None, (56, 30), 40)
RING = 0.9
def sc_hook(lt, d):
    img = BG_GD.copy()
    glow(img, 320, 170, 220, (250, 252, 255), 0.25)
    ring = lt > RING
    jolt = 10 * math.sin(lt * 50) * math.exp(-(lt - RING) * 5) if ring else 0
    gurpreet(img, 540, 900 + jolt, 0.9, lt, mouth="o" if ring else "smile", blink=blinkf(lt) and not ring,
             eyes="wide" if ring else "open", look=0.0, lhand=(360, 1300), rhand=(800, 1250), brows=0.8 if ring else 0)
    table(img)
    chai(img, 860, 1270, 1.2, 1.0, lt)
    mini_phone(img, 220, 1380, 1.0 if ring else 0, lt, 1.1)
    mini_phone(img, 560, 1420, 1.0 if lt > RING + 0.25 else 0, lt + 0.3, 1.1)
    clipboard(img, 540, 1700, 0.9, mess=0.25, rot=-4)
    tagf(img, "NAGPUR · WHOLESALE GODOWN", lt, 0.3, W / 2, 330, WHITE, NAVY, 34)
    pop(img, HOOK, W / 2, 520, lt, 0.1, 0.38, -3)
    if ring:
        for k, (x, y) in enumerate(((220, 1200), (560, 1240))):
            if lt > RING + 0.25 * k:
                blit(img, text_spr("TRING!", FBI, 54, RED, 5, WHITE), x + 6 * math.sin(lt * 40 + k), y, 0.9 + 0.1 * math.sin(lt * 20), 1, 8 - 16 * k)
    return img

BUBS = [(["\"Wahi jo pichhli baar...\""], 300, 580, 0.5, -3), (["\"Do peti... nahi teen!\""], 780, 730, 1.6, 3),
        (["\"Kaun bol raha hai?\""], 820, 1130, 2.7, -2), (["\"Aur ek cheez...\""], 250, 1210, 3.6, 2)]
BUB_SPR = [sticker_spr(l, 44, FB, NAVY, WHITE, None, (30, 18), 26) for l, *_ in BUBS]
def sc_chaos(lt, d):
    img = BG_GD.copy()
    sh = 5 * math.sin(lt * 40)
    # phone to left ear, right hand scribbling, second phone ringing on the table
    gurpreet(img, 470 + sh, 960, 0.85, lt, mouth="talk", eyes="wide", look=0.4, lphone=True, lhand=(340, 950),
             rhand=(640 + 30 * math.sin(lt * 18), 1340 + 20 * math.sin(lt * 11)), brows=-0.6)
    table(img)
    clipboard(img, 700, 1520, 1.0, mess=cl(lt / 3.5), rot=6)
    gurpreet_hand = (640 + 30 * math.sin(lt * 18), 1340 + 20 * math.sin(lt * 11))
    cv2.line(img, P(gurpreet_hand[0] + 10, gurpreet_hand[1] - 10), P(gurpreet_hand[0] + 60, gurpreet_hand[1] + 80), NAVY, 10, cv2.LINE_AA)  # pen
    cv2.circle(img, P(*gurpreet_hand), int(30), G_SK, -1, cv2.LINE_AA)
    mini_phone(img, 200, 1460, 1.0, lt, 1.1)
    chai(img, 920, 1300, 1.1, cl(1 - lt / 2.5), lt)
    if lt > 3.0: blit(img, text_spr("thandi :(", FB, 30, WHITE), 920, 1190, 1, cl((lt - 3) * 3))
    for (l, x, y, t0, rot), spr in zip(BUBS, BUB_SPR):
        pop(img, spr, x + 4 * math.sin(lt * 9 + x), y, lt, t0, 0.3, rot)
    capf(img, ["30 dukaanein, 30 phone..."], lt, 0.2, 330, 64, hl={"30"}, bg=MUST)
    return img

KISKA = sticker_spr(["\"Sir, yeh kiska order hai?\""], 48, FB, NAVY, WHITE, {"kiska"}, (32, 18), 26)
def sc_whose(lt, d):
    img = BG_GD.copy()
    tint(img, SLATE_D, 0.25)
    lift = eo(lt / 0.5)
    hs = chhotu(img, 790, 1020, 0.72, lt, mouth="talk" if 0.4 < lt < 1.6 else "o", blink=blinkf(lt, 1.1), look=-0.6,
                lhand=(690, 1300 - 120 * lift), rhand=(890, 1300 - 120 * lift))
    carton(img, 790, 1250 - 120 * lift, 240, 170, "?")
    for h_ in hs.values(): hand_dot(img, h_, 0.72, C_SK)
    # big close-up of the messy clipboard, Gurpreet's eyes peeking over it
    gurpreet(img, 330, 1140, 0.7, lt, mouth="wavy", eyes="spiral" if lt > 1.8 else "wide", look=0.2, lhand=(200, 1500), rhand=(460, 1500))
    clipboard(img, 330, 1560, 1.25, mess=1.0, rot=-5 + 2 * math.sin(lt * 3))
    pop(img, KISKA, 640, 700, lt, 0.3, 0.32, 2)
    capf(img, ["Order likha, par kiska?"], lt, 1.6, 360, 64, hl={"kiska?"}, bg=MUST, rot=-3)
    return img

FREEZE_T = 0.15
def sc_freeze(lt, d):
    img = BG_GD.copy()
    tint(img, NAVY, 0.35 * eo(lt / 0.3))
    gurpreet(img, 540, 760, 0.75, lt, mouth="o" if lt < 2.0 else "smile", eyes="wide", look=0.0, brows=0.6,
             lhand=(380, 1120), rhand=(700, 1120))
    q = eo((lt - 0.5) / 0.6)
    sc = 0.8
    x0, y0, x1, y1 = phone_frame(img, 540, 1420 + 800 * (1 - q), sc, CHAT_BG)
    chat_header(img, x0, y0, x1, sc)
    hh = msg(img, x0 + 18, x1 - 70, y0 + 120, ["Reorder:", "Atta x 2, Tel x 1"], (lt - 1.4) / 0.35, sc, "Shop 1", 1.35)
    msg(img, x0 + 18, x1 - 70, y0 + 150 + hh, ["Reorder:", "Sabun x 3"], (lt - 2.4) / 0.35, sc, "Shop 2", 1.35)
    soon(img, lt, 1.0)
    capf(img, ["Ab reorder seedha", "WhatsApp pe"], lt, 0.6, 330, 64, hl={"WhatsApp"})
    if lt < 0.6:   # frozen phones: a quick "shh" pause icon
        blit(img, text_spr("...", FB, 90, WHITE), 540, 400, 1, cl(1 - lt * 2))
    return img

ORDERS = [("Shop 1", ["Atta x 2", "Tel x 1"]), ("Shop 2", ["Sabun x 3"]), ("Shop 3", ["Chai patti x 2"]),
          ("Shop 4", ["Atta x 1", "Biscuit x 4"]), ("Shop 5", ["Tel x 2"])]
T_IN = 0.8; T_GAP = 1.15; T_SHEET = T_IN + len(ORDERS) * T_GAP + 0.3
def sc_mock(lt, d):
    img = L.rays(RAYS_S, lt, 6)
    q = eo(lt / 0.5); sc = 0.74
    # left: the shared chat where shops drop their reorders
    lx0, ly0, lx1, ly1 = phone_frame(img, 275 - 400 * (1 - q), 1130, sc, CHAT_BG)
    chat_header(img, lx0, ly0, lx1, sc)
    yy = ly0 + 130
    vis = [k for k in range(len(ORDERS)) if lt > T_IN + k * T_GAP]
    first = max(0, len(vis) - 3)   # keep the last 3 on screen
    for k in vis[first:]:
        nm, items = ORDERS[k]
        h_ = msg(img, lx0 + 14, lx1 - 50, yy, ["Reorder:"] + items, (lt - T_IN - k * T_GAP) / 0.3, sc, nm, 1.3)
        yy += h_ + 14
    mock_label(img, (lx0 + lx1) / 2, ly1 + 50, 0.9)
    # right: SayKart turns them into clean order cards, then one sheet
    rx0, ry0, rx1, ry1 = phone_frame(img, 805 + 400 * (1 - q), 1130, sc)
    rr(img, rx0 + 16, ry0 + 60, rx1 - 16, ry0 + 150, 22, NAVY)
    blit(img, text_spr("Reorders", FB, 32, WHITE), (rx0 + rx1) / 2, ry0 + 105)
    for k, (nm, items) in enumerate(ORDERS):
        t0 = T_IN + k * T_GAP + 0.45; p = (lt - t0) / 0.3
        if p <= 0: continue
        cy_ = ry0 + 180 + k * 110; xo = (1 - eo(p)) * 120
        rr(img, rx0 + 20 + xo, cy_, rx1 - 20 + xo, cy_ + 96, 18, WHITE)
        s_ = text_spr(nm + " · Reorder", FB, 28, NAVY); blit(img, s_, rx0 + 42 + xo + s_.shape[1] / 2, cy_ + 34, 1, cl(p * 2))
        s_ = text_spr(", ".join(items), FM, 22, (110, 110, 125)); blit(img, s_, rx0 + 42 + xo + s_.shape[1] / 2, cy_ + 72, 1, cl(p * 2))
        tick(img, rx1 - 60 + xo, cy_ + 48, 24, (lt - t0 - 0.25) / 0.25)
    if lt > T_SHEET:
        p = (lt - T_SHEET) / 0.35
        rr(img, rx0 + 24, ry1 - 140, rx1 - 24, ry1 - 50, 30, GREEN)
        blit(img, text_spr("Order sheet ready", FB, 28, WHITE), (rx0 + rx1) / 2, ry1 - 95, 0.6 + 0.4 * back(p), cl(p * 3))
    mock_label(img, (rx0 + rx1) / 2, ry1 + 50, 0.9)
    if lt > T_IN + 0.5:
        x0, x1, y = lx1 + 4, rx0 - 4, 1130
        cv2.line(img, P(x0, y), P(x1 - 20, y), MUST, 12, cv2.LINE_AA)
        cv2.fillPoly(img, [np.array([P(x1, y), P(x1 - 40, y - 28), P(x1 - 40, y + 28)], np.int32)], MUST, cv2.LINE_AA)
    # the clipboard turns neat, line by line
    if lt > 2.0:
        p = eo((lt - 2.0) / 0.5)
        clipboard(img, 540, 2080 - 260 * p, 0.55, mess=0, neat=cl((lt - 2.4) / (T_SHEET - 2.4)), rot=8)
    capf(img, ["Har dukaan ka order,", "saaf-suthra"], lt, 0.4, 300, 62, hl={"saaf-suthra"})
    soon(img)
    return img

GARAM = sticker_spr(["\"Aaj chai garam hai!\""], 62, FB, NAVY, MUST, {"garam"}, (36, 20), 28)
T_SIP = 1.4
def sc_chai(lt, d):
    img = BG_GD.copy()
    glow(img, 820, 700, 360, (255, 236, 190), 0.25)
    # chhotu in the back with the right carton, thumbs up
    hs = chhotu(img, 830, 860, 0.55, lt, mouth="big", blink=blinkf(lt, 0.5), look=-0.5, lhand=(760, 1060), rhand=(930, 930))
    carton(img, 760, 1100, 160, 110, "Shop 2")
    thumbs_up(img, hs[1], 0.55, C_SK)
    sip = cl((lt - T_SIP) / 0.4) * (1 - cl((lt - T_SIP - 1.5) / 0.4))
    hand = (560 + 30 * sip, 1250 - 200 * sip)
    gurpreet(img, 420, 960 + 10 * math.sin(lt * 1.5), 0.85, lt, mouth="smile" if sip < 0.5 else "flat",
             eyes="closed" if sip > 0.5 else "open", blink=blinkf(lt, 0.9), look=0.3, lhand=(260, 1300), rhand=hand)
    table(img)
    chai(img, hand[0] + 20, hand[1] - 30, 1.15, 1.0, lt, tilt=-25 * sip)
    cv2.circle(img, P(*hand), 30, G_SK, -1, cv2.LINE_AA)
    clipboard(img, 300, 1580, 0.9, mess=0, neat=1.0, rot=-6)
    mini_phone(img, 700, 1460, 0, lt, 1.0)
    tick(img, 700, 1360, 30, (lt - 0.6) / 0.3)
    pop(img, GARAM, W / 2, 400, lt, T_SIP + 1.0, 0.34, -2)
    if sip > 0.6: blit(img, text_spr("aahh...", FBI, 46, WHITE, 4, NAVY), 600, 760, 1, cl((sip - 0.6) * 3))
    soon(img)
    return img

def sc_wide(lt, d):
    img = BG_FR.copy()
    shutter = 1 - eo(lt / 1.0)
    sy1 = 520 + (1500 - 520) * shutter
    cv2.rectangle(img, (120, 520), (960, int(sy1)), SLATE_L, -1)
    for y in range(520, int(sy1), 26): cv2.line(img, (120, y), (960, y), SLATE_D, 3)
    glow(img, 870, 610, 260, (255, 230, 160), 0.35)
    tx = 440 + max(0, lt - 0.8) * 300
    tempo(img, tx, 1560, 0.85, lt, moving=lt > 0.8)
    chhotu(img, 110, 1400, 0.42, lt, mouth="big", look=0.6, rhand=(170, 1250 + 30 * math.sin(lt * 10)))
    capf(img, ["Bina phone ke,", "saare orders saaf"], lt, 0.5, 260, 64, hl={"saaf"}, rot=-2)
    soon(img)
    return img

# ======================= timeline =======================
TL = [(sc_hook, 2.6), (sc_chaos, 5.0), (sc_whose, 3.6), (sc_freeze, 4.4), (sc_mock, 10.4), (sc_chai, 4.6), (sc_wide, 3.8)]
KINDS = ["whip", "zoom", "zoom", "whip", "zoom", "whip"]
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
        blit(f, SOON, W / 2, 1660)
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

# ======================= audio: frantic dhol -> record stop -> relaxed groove; ringtones + SFX =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(7)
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
    def dhol_lo():
        n = int(0.45 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(70 * (1 + 1.6 * np.exp(-x / 0.04))) / SR) * env(n, 0.001, 0.2)
    def dhol_hi():
        n = int(0.2 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 320 * x) * 0.6 + np.convolve(rng.standard_normal(n), np.ones(3) / 3, "same") * 0.4) * env(n, 0.0005, 0.05)
    def pluck(f, dur=0.6):
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum(h * np.sin(2 * np.pi * f * m * x) for m, h in ((1, 1), (2, .6), (3, .4), (4, .25)))
        return np.tanh(1.4 * s) * env(n, 0.001, 0.35)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    S = STARTS
    # frantic part: fast dhol (scenes 1-3)
    t = 0.0; beat = 0; B = 60 / 132 / 2
    while t < S[3]:
        pb = beat % 8
        if pb in (0, 3, 6): add(music, dhol_lo(), t, 0.45)
        if pb in (2, 4, 5, 7): add(music, dhol_hi(), t, 0.22)
        if pb == 0: add(music, tone([110, 98, 123.5, 110][(beat // 8) % 4], B * 7, 0.01, 0.6, (1, .4)), t, 0.18)
        t += B; beat += 1
    # record stop at scene 4: pitch-down sweep
    n = int(0.6 * SR); x = np.arange(n) / SR
    add(music, np.sin(2 * np.pi * np.cumsum(220 * np.exp(-x * 3)) / SR) * np.exp(-x * 3) * 0.6, S[3] - 0.05, 0.5)
    # calm groove from mid scene 4 to the end
    t = S[3] + 2.2; beat = 0; B = 60 / 96
    chords = [[196, 246.9, 293.7], [174.6, 220, 261.6], [220, 261.6, 329.6], [196, 246.9, 293.7]]
    while t < MAIN_END:
        pb = beat % 4
        if pb in (0, 2): add(music, dhol_lo(), t, 0.36)
        if pb in (1, 3): add(music, dhol_hi(), t, 0.14)
        add(music, noise(0.05, 0.012), t + B / 2, 0.05)
        if pb == 0:
            ch = chords[(beat // 4) % 4]
            for k, f in enumerate(ch): add(music, tone(f, B * 4, 0.02, 1.2, (1, .3, .1)), t + k * 0.01, 0.05)
            add(music, tone(ch[0] / 2, B * 3.5, 0.01, 1.2, (1, .3)), t, 0.14)
        t += B; beat += 1
    mel = [(S[4] + 0.6, [587, 659, 784]), (S[4] + 4.4, [784, 659, 587, 659]), (S[4] + 8.0, [659, 784, 880, 784]),
           (S[5] + T_SIP + 1.0, [880, 784, 659]), (S[6] + 0.4, [587, 659, 784, 988])]
    for t0, notes in mel:
        for k, f in enumerate(notes): add(music, pluck(f), t0 + k * 0.3, 0.05)
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # godown room tone in scenes 1-3
    amb = np.convolve(rng.standard_normal(Ln), np.ones(300) / 300, "same") * 2.5
    sfx += amb * (tt < S[3]) * 0.2
    # two clashing ringtones (scene 1 from RING, all through scene 2, phone B fades in scene 3)
    def ring(t0, t1, f1, f2, per, g):
        t = t0
        while t < t1:
            for k in range(6): add(sfx, tone(f1 if k % 2 == 0 else f2, 0.07, 0.002, 0.05, (1, .3)), t + k * 0.075, g)
            t += per
    ring(S[0] + RING, S[2] + 0.5, 1320, 1760, 0.9, 0.06)
    ring(S[0] + RING + 0.25, S[2] + 1.5, 950, 1190, 1.15, 0.05)
    for k in range(14): add(sfx, np.convolve(noise(0.12, 0.05, False), np.ones(30) / 30, "same"), S[1] + 0.3 + k * 0.3, 0.25)   # scribble
    add(sfx, noise(0.3, 0.08), S[1] + 3.8, 0.2)                                                   # paper tear
    for (_, _, _, t0, _) in BUBS: add(sfx, tone(700, 0.1, 0.001, 0.04, (1, .4)), S[1] + t0, 0.08)  # bubble pops
    add(sfx, tone(80, 0.3, 0.001, 0.08, (1, .6, .3)) + noise(0.3, 0.05, False) * 0.3, S[2] + 0.45, 0.4)   # carton thud
    for i, fq in enumerate((1047, 1319, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.4, (1, .2)), S[3] + 0.9 + i * 0.06, 0.06)   # chat slides up
    for t0 in (1.4, 2.4): add(sfx, tone(1100, 0.1, 0.001, 0.04, (1, .3)), S[3] + t0, 0.12)     # message pops
    for k in range(len(ORDERS)):
        add(sfx, tone(1100, 0.1, 0.001, 0.04, (1, .3)), S[4] + T_IN + k * T_GAP, 0.12)           # message pop
        add(sfx, tone(1500, 0.08, 0.001, 0.03, (1, .3)), S[4] + T_IN + k * T_GAP + 0.7, 0.09)     # soft tick
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.35), S[4] + T_SHEET + i * 0.07, 0.07)
    # slurp + sigh
    n = int(0.6 * SR); x = np.arange(n) / SR
    slurp = np.convolve(rng.standard_normal(n), np.ones(20) / 20, "same") * np.sin(np.pi * x / 0.6) * (1 + np.sin(2 * np.pi * 9 * x))
    add(sfx, slurp, S[5] + T_SIP + 0.3, 0.5)
    n = int(1.0 * SR); x = np.arange(n) / SR
    add(sfx, np.convolve(rng.standard_normal(n), np.ones(60) / 60, "same") * np.sin(np.pi * x) ** 2, S[5] + T_SIP + 1.0, 0.6)
    # shutter rattle + tempo engine
    for k in range(22): add(sfx, noise(0.04, 0.015) * 0.8 + tone(300 + 40 * (k % 3), 0.04, 0.001, 0.01, (1,)), S[6] + k * 0.045, 0.12)
    n = int(3.0 * SR); x = np.arange(n) / SR
    eng = np.sign(np.sin(2 * np.pi * 38 * x)) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * x)) * np.minimum(1, x / 0.3)
    add(sfx, np.convolve(eng, np.ones(40) / 40, "same"), S[6] + 0.8, 0.06)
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
        sheet.save(os.path.join(HERE, "stills_07.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_07.wav"); out = os.path.join(HERE, "reel-07-godown-ka-phone.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part07_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts07.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
