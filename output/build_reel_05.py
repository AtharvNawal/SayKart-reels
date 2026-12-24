"""Reel 05 · "Office se order" · Anjali in a Mumbai cab (Andheri) · Customer WhatsApp voice order · COMING SOON

Hinglish on-screen text (Roman, as in scripts/reel-05.md), music (lo-fi beat + Rhodes + city ambience) + SFX, no voice.
Coming soon: a "Coming soon" tag from scene 4 to the end, every app screen labelled "Mock-up · Coming soon".
Generic green chat bubbles only (no WhatsApp logo or chrome). No prices, no delivery times, no stock counts.
Usage:
  python3 output/build_reel_05.py stills 1.5,5,9,13,19,24,29,33   -> output/stills_05.jpg
  python3 output/build_reel_05.py                                  -> output/reel-05-office-se-order.mp4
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

# ======================= new look: Mumbai dusk, coral/purple =======================
CORAL = (240, 120, 96); CORAL_D = (200, 84, 76); PURP = (78, 52, 112); PURP_D = (46, 30, 78)
DUSK_O = (252, 160, 90); CAB_Y = (250, 200, 30); CAB_K = (28, 28, 34)
SEAT = (120, 40, 50); SEAT_L = (150, 58, 66)
CHAT_G = (214, 246, 200); CHAT_BG = (236, 229, 216)

def dusk(d, S, y0, y1, x0=0, x1=W):
    for y in range(y0, y1, 4):
        k = (y - y0) / max(1, (y1 - y0))
        if k < 0.6: c = tuple(int(PURP[i] * (1 - k / 0.6) + CORAL[i] * (k / 0.6)) for i in range(3))
        else: c = tuple(int(CORAL[i] * (1 - (k - 0.6) / 0.4) + DUSK_O[i] * ((k - 0.6) / 0.4)) for i in range(3))
        d.rectangle((x0 * S, y * S, x1 * S, (y + 4) * S), fill=c)

def skyline(d, S, base, x0=0, x1=W, seed=5):
    """generic Mumbai silhouette: towers + a cable-stayed bridge pylon (no named landmark text)"""
    rnd = random.Random(seed); sil = PURP_D
    x = x0
    while x < x1:
        w = rnd.randint(50, 110); h = rnd.randint(80, 300)
        d.rectangle((x * S, (base - h) * S, (x + w) * S, base * S), fill=sil)
        for wy in range(base - h + 20, base - 10, 34):
            for wx in range(x + 10, x + w - 12, 24):
                if rnd.random() < 0.35: d.rectangle((wx * S, wy * S, (wx + 10) * S, (wy + 14) * S), fill=(255, 214, 130))
        x += w + rnd.randint(4, 20)

def cab_draw(d, S):
    """back seat of a kaali-peeli cab, seen from the front: two side windows with dusk + city, black roof, maroon seat"""
    d.rectangle((0, 0, W * S, H * S), fill=CAB_K)
    for (wx0, wx1) in ((0, 330), (750, W)):
        dusk(d, S, 260, 1060, wx0, wx1)
        skyline(d, S, 900, wx0 - 60, wx1 + 60, seed=wx0 + 3)
        # flyover deck
        d.rectangle((wx0 * S, 900 * S, wx1 * S, 940 * S), fill=(60, 40, 90))
        d.rectangle((wx0 * S, 940 * S, wx1 * S, 1060 * S), fill=(40, 30, 62))
        # raindrops on the glass
        rnd = random.Random(wx0)
        for _ in range(26):
            x, y = rnd.randint(wx0 + 10, wx1 - 10), rnd.randint(280, 1040); r = rnd.choice((4, 5, 7))
            d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r * 1.3) * S), outline=(255, 235, 220), width=2 * S)
    # window frames
    for (wx0, wx1) in ((0, 330), (750, W)):
        d.rounded_rectangle(((wx0 - 20) * S, 240 * S, (wx1 + 20) * S, 1080 * S), radius=60 * S, outline=(18, 18, 22), width=40 * S)
    # rear seat back + headrest
    d.rounded_rectangle((250 * S, 760 * S, 830 * S, 1700 * S), radius=80 * S, fill=SEAT)
    for x in range(300, 800, 70): d.line((x * S, 800 * S, x * S, 1660 * S), fill=SEAT_L, width=6 * S)
    d.rectangle((0, 1560 * S, W * S, H * S), fill=(90, 30, 40))       # seat cushion
    d.rectangle((0, 1560 * S, W * S, 1590 * S), fill=SEAT_L)
    # roof liner with the yellow edge of the cab body
    d.rectangle((0, 0, W * S, 200 * S), fill=(40, 40, 46))
    d.rectangle((0, 200 * S, W * S, 228 * S), fill=CAB_Y)

BG_CAB = L.pil_bg(cab_draw, CAB_K)
WIN = ((0, 260, 330, 1060), (750, 260, W, 1060))

_GLOW = {}
def glow(img, x, y, r, col, a):
    key = (int(r), col)
    if key not in _GLOW:
        R = int(r * 2); m = np.zeros((2 * R, 2 * R), np.float32); cv2.circle(m, (R, R), int(r), 1.0, -1, cv2.LINE_AA)
        _GLOW[key] = cv2.GaussianBlur(m, (0, 0), r / 2.5)[..., None]
    m = _GLOW[key]; R = m.shape[0] // 2
    x0, y0 = int(x) - R, int(y) - R; x1, y1 = x0 + 2 * R, y0 + 2 * R
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx0 >= cx1 or cy0 >= cy1: return
    mm = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] * a
    roi = img[cy0:cy1, cx0:cx1].astype(np.float32)
    img[cy0:cy1, cx0:cx1] = (roi * (1 - mm) + np.array(col, np.float32) * mm).astype(np.uint8)

LIGHTS = [(random.Random(k).uniform(0, 1), random.Random(k + 50).choice((990, 1010, 1030)),
           random.Random(k + 90).choice(((255, 60, 50), (255, 90, 60), (255, 230, 160)))) for k in range(10)]
def traffic(img, lt, speed=0.08):
    """slow-crawling blurred tail lights in both windows"""
    for (wx0, wy0, wx1, wy1) in WIN:
        sub = img[wy0:wy1, wx0:wx1]
        for k, (ph, y, col) in enumerate(LIGHTS):
            x = wx0 + ((ph + lt * speed * (1 + 0.3 * (k % 3))) % 1.2 - 0.1) * (wx1 - wx0)
            glow(img, x, y, 26, col, 0.7)
    for (wx0, wy0, wx1, wy1) in WIN:   # re-cover what spilled outside the glass
        pass

def cab(lt, speed=0.08):
    img = BG_CAB.copy(); traffic(img, lt, speed)
    # redraw frames over the glow spill
    for (wx0, wx1) in ((0, 330), (750, W)):
        cv2.rectangle(img, P(wx0 - 40 if wx0 else 0, 1060), P(wx1 + 40 if wx1 < W else W, 1100), (18, 18, 22), -1)
    return img

def bg_coral():
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        k = y / H; bg[y] = tuple(int(CORAL[i] * (1 - k) + PURP[i] * k) for i in range(3))
    for y in range(40, H, 80):
        for x in range(40 + (40 if (y // 80) % 2 else 0), W, 80):
            cv2.circle(bg, (x, y), 4, tuple(min(255, int(c) + 30) for c in bg[y, x]), -1, cv2.LINE_AA)
    return bg
BG_CO = bg_coral()

def street_draw(d, S):
    dusk(d, S, 0, 900)
    skyline(d, S, 900, -40, W + 40, seed=11)
    d.rectangle((0, 900 * S, W * S, H * S), fill=(96, 84, 110))
    d.rectangle((0, 1500 * S, W * S, H * S), fill=(70, 64, 86))
    d.rectangle((0, 1500 * S, W * S, 1526 * S), fill=(150, 140, 150))
    # kirana shop front
    d.rectangle((80 * S, 760 * S, 1000 * S, 1500 * S), fill=(246, 226, 186))
    d.rounded_rectangle((110 * S, 780 * S, 970 * S, 900 * S), radius=16 * S, fill=NAVY)
    d.text((W / 2 * S, 822 * S), "Bhaiya General Store", font=font(FB, 46 * S), fill=MUST, anchor="mm")
    d.text((W / 2 * S, 870 * S), "Andheri · Mumbai", font=font(FB, 26 * S), fill=WHITE, anchor="mm")
    rnd = random.Random(8); cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (60, 160, 200), (250, 250, 240)]
    for sy in (1060, 1220):
        x = 120
        while x < 940:
            c = rnd.choice(cols); w, h = rnd.randint(50, 80), rnd.randint(80, 130)
            d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
            d.rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            x += w + rnd.randint(8, 18)
        d.rectangle((100 * S, sy * S, 980 * S, (sy + 18) * S), fill=(150, 98, 62))
    # string lights
    for x in range(100, 1000, 50):
        d.ellipse(((x - 8) * S, (752 + 10 * math.sin(x / 40)) * S, (x + 8) * S, (768 + 10 * math.sin(x / 40)) * S), fill=(255, 220, 120))
BG_ST = L.pil_bg(street_draw, CORAL)
COUNTER_Y = 1330

def counter(img):
    cv2.rectangle(img, (80, COUNTER_Y), (1000, 1500), (150, 98, 62), -1)
    cv2.rectangle(img, (80, COUNTER_Y), (1000, COUNTER_Y + 30), (176, 120, 80), -1)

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

def capf(img, lines, lt, t0, y=300, size=70, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None, x=W / 2):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), x, y, lt, t0, 0.36, rot, out_t)
def tagf(img, txt, lt, t0, x=W / 2, y=250, bg=NAVY, col=WHITE, size=38, out_t=None):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), x, y, lt, t0, 0.3, 0, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.1) < 0.12

SOON = sticker_spr(["COMING SOON"], 34, FB, NAVY, MUST, None, (26, 12), 22, True)
def soon(img, lt=9, t0=-1):
    pop(img, SOON, W - 190, 120, lt, t0, 0.3, 4)

def arrow(img, x0, y, x1, col=WHITE, th=14):
    cv2.line(img, P(x0, y), P(x1 - 20, y), col, th, cv2.LINE_AA)
    cv2.fillPoly(img, [np.array([P(x1, y), P(x1 - 40, y - 28), P(x1 - 40, y + 28)], np.int32)], col, cv2.LINE_AA)

# ======================= characters =======================
A_SK = (214, 160, 122); A_SK_D = (184, 128, 94); A_HAIR = (30, 20, 22)
KURTA_A = (176, 50, 86); KURTA_D = (140, 36, 66); BLAZER = (40, 52, 92); BLAZER_D = (28, 38, 70)
def anjali(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None, phone=None,
           strap=True, buds=True, brows=0.0):
    """Anjali, 34: magenta kurta under a navy blazer, hair in a low bun, white earphones, laptop-bag strap"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    cv2.ellipse(img, P(X(0), Y(-10)), (int(132 * S), int(150 * S)), 0, 0, 360, A_HAIR, -1, cv2.LINE_AA)   # hair back
    cv2.circle(img, P(X(-110), Y(120)), int(52 * S), A_HAIR, -1, cv2.LINE_AA)                            # low bun
    cv2.circle(img, P(X(-128), Y(104)), int(12 * S), MUST, -1, cv2.LINE_AA)                              # clip
    # kurta body + blazer
    body = np.array([P(X(-165), Y(200)), P(X(165), Y(200)), P(X(205), Y(580)), P(X(-205), Y(580))], np.int32)
    cv2.fillPoly(img, [body], BLAZER, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(165 * S), int(60 * S)), 0, 180, 360, BLAZER, -1, cv2.LINE_AA)
    vee = np.array([P(X(-70), Y(165)), P(X(70), Y(165)), P(X(40), Y(580)), P(X(-40), Y(580))], np.int32)
    cv2.fillPoly(img, [vee], KURTA_A, cv2.LINE_AA)
    for sd in (-1, 1):   # lapels
        cv2.fillPoly(img, [np.array([P(X(sd * 70), Y(165)), P(X(sd * 105), Y(220)), P(X(sd * 60), Y(330)), P(X(sd * 38), Y(330))], np.int32)],
                     BLAZER_D, cv2.LINE_AA)
    cv2.rectangle(img, P(X(-34), Y(110)), P(X(34), Y(178)), A_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(172)), (int(48 * S), int(26 * S)), 0, 0, 180, A_SK_D, -1, cv2.LINE_AA)
    for k in range(5): cv2.circle(img, P(X(0), Y(200 + k * 22)), int(5 * S), MUST, -1, cv2.LINE_AA)       # kurta embroidery
    if strap: cv2.line(img, P(X(-130), Y(190)), P(X(150), Y(560)), (110, 70, 40), int(26 * S), cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 150), Y(245))
        if hand is None: hand = (X(sd * 180), Y(520))
        el = ((sh[0] + hand[0]) / 2 + sd * 46 * S, (sh[1] + hand[1]) / 2 + 36 * S)
        cv2.circle(img, P(*sh), int(48 * S), BLAZER, -1, cv2.LINE_AA)
        limb(img, sh, el, hand, 62 * S, BLAZER)
        cv2.circle(img, P(*hand), int(32 * S), A_SK, -1, cv2.LINE_AA)
        return hand
    hl = arm(-1, lhand); hr = arm(1, rhand)
    if phone is not None:   # phone in the right hand
        pts = cv2.boxPoints(((hr[0] - 6 * S, hr[1] - 56 * S), (74 * S, 136 * S), phone))
        cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
        cv2.circle(img, P(hr[0] + 6 * S, hr[1] - 4 * S), int(30 * S), A_SK, -1, cv2.LINE_AA)
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 114), Y(12)), (int(20 * S), int(30 * S)), 0, 0, 360, A_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(114 * S), int(138 * S)), 0, 0, 360, A_SK, -1, cv2.LINE_AA)
    # middle-parted hair framing the face
    cv2.ellipse(img, P(hx(-40), Y(-96)), (int(92 * S), int(60 * S)), 16, 180, 360, A_HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(40), Y(-96)), (int(92 * S), int(60 * S)), -16, 180, 360, A_HAIR, -1, cv2.LINE_AA)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 104), Y(-40)), (int(22 * S), int(70 * S)), sd * 8, 0, 360, A_HAIR, -1, cv2.LINE_AA)
    cv2.circle(img, P(hx(0), Y(-50)), int(6 * S), RED, -1, cv2.LINE_AA)   # small bindi
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        cv2.line(img, P(ex - 22 * S, ey - 38 * S - sd * brows * 8 * S), P(ex + 22 * S, ey - 42 * S + sd * brows * 8 * S), A_HAIR, int(8 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, P(hx(sd * 70), Y(40)), int(15 * S), (236, 150, 140), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(10 * S), int(14 * S)), 0, 0, 360, A_SK_D, -1, cv2.LINE_AA)
    my = Y(76); lip = (170, 50, 70)
    if mouth == "smile": cv2.ellipse(img, P(hx(0), my - 6 * S), (int(32 * S), int(17 * S)), 0, 10, 170, lip, int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(38 * S), int(26 * S)), 0, 0, 180, (130, 30, 50), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(28 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 14)) * 17 + 5
        cv2.ellipse(img, P(hx(0), my), (int(23 * S), int(o * S)), 0, 0, 360, (130, 30, 50), -1, cv2.LINE_AA)
    elif mouth == "o": cv2.ellipse(img, P(hx(0), my), (int(16 * S), int(20 * S)), 0, 0, 360, (130, 30, 50), -1, cv2.LINE_AA)
    elif mouth == "wavy":
        pts = [P(hx(-28 + i * 7), my + 5 * S * math.sin(i * 1.4)) for i in range(9)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, lip, int(6 * S), cv2.LINE_AA)
    else: cv2.line(img, P(hx(-24), my), P(hx(24), my), lip, int(7 * S), cv2.LINE_AA)
    if buds:   # white earphones + wire
        for sd in (-1, 1):
            bx, by = hx(sd * 116), Y(20)
            cv2.circle(img, P(bx, by), int(13 * S), WHITE, -1, cv2.LINE_AA)
            cv2.line(img, P(bx, by + 10 * S), P(X(sd * 30), Y(240)), (240, 240, 240), int(4 * S), cv2.LINE_AA)
    return hl, hr

M_SK = (176, 120, 84); M_SK_D = (146, 94, 62); SHIRT = (120, 170, 200); SHIRT_D = (90, 140, 172)
def bhaiya(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None):
    """kirana bhaiya: light-blue checked half-sleeve shirt, moustache, receding hair"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-170), Y(195)), P(X(170), Y(195)), P(X(190), Y(580)), P(X(-190), Y(580))], np.int32)
    cv2.fillPoly(img, [body], SHIRT, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(195)), (int(170 * S), int(58 * S)), 0, 180, 360, SHIRT, -1, cv2.LINE_AA)
    for k in range(-3, 4): cv2.line(img, P(X(k * 50), Y(200)), P(X(k * 55), Y(578)), SHIRT_D, int(4 * S), cv2.LINE_AA)
    for k in range(5): cv2.line(img, P(X(-180), Y(260 + k * 70)), P(X(180), Y(260 + k * 70)), SHIRT_D, int(4 * S), cv2.LINE_AA)
    cv2.rectangle(img, P(X(-36), Y(105)), P(X(36), Y(175)), M_SK_D, -1, cv2.LINE_AA)
    cv2.fillPoly(img, [np.array([P(X(-60), Y(160)), P(X(0), Y(230)), P(X(60), Y(160))], np.int32)], M_SK_D, cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 158), Y(240))
        if hand is None: hand = (X(sd * 190), Y(510))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(48 * S), SHIRT, -1, cv2.LINE_AA)
        limb(img, (sh[0] + (el[0] - sh[0]) * 0.35, sh[1] + (el[1] - sh[1]) * 0.35), el, hand, 60 * S, M_SK)
        cv2.circle(img, P((sh[0] * 0.65 + el[0] * 0.35), (sh[1] * 0.65 + el[1] * 0.35)), int(42 * S), SHIRT_D, -1, cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(34 * S), M_SK, -1, cv2.LINE_AA)
        return hand
    arm(-1, lhand); arm(1, rhand)
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 112), Y(10)), (int(22 * S), int(32 * S)), 0, 0, 360, M_SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(112 * S), int(136 * S)), 0, 0, 360, M_SK, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-40)), (int(116 * S), int(110 * S)), 0, 180, 360, (40, 30, 28), int(30 * S), cv2.LINE_AA)  # receding hair
    cv2.ellipse(img, P(hx(0), Y(-60)), (int(80 * S), int(80 * S)), 0, 200, 340, M_SK, int(40 * S), cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        cv2.line(img, P(ex - 22 * S, ey - 40 * S), P(ex + 22 * S, ey - 42 * S), (40, 30, 28), int(9 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(12 * S), int(16 * S)), 0, 0, 360, M_SK_D, -1, cv2.LINE_AA)
    my = Y(82)
    if mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(40 * S), int(28 * S)), 0, 0, 180, (120, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(30 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 13)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(24 * S), int(o * S)), 0, 0, 360, (120, 30, 40), -1, cv2.LINE_AA)
    else: cv2.ellipse(img, P(hx(0), my - 6 * S), (int(34 * S), int(18 * S)), 0, 10, 170, (120, 36, 40), int(7 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(56)), (int(46 * S), int(16 * S)), 0, 180, 360, (40, 30, 28), -1, cv2.LINE_AA)   # moustache

# ======================= props =======================
def laptop(img, cx, cy, s=1.0, ping=False):
    rr(img, cx - 230 * s, cy - 150 * s, cx + 230 * s, cy + 10 * s, 16 * s, (200, 204, 214))
    rr(img, cx - 214 * s, cy - 138 * s, cx + 214 * s, cy - 4 * s, 10 * s, (40, 60, 100) if not ping else (60, 90, 150))
    rr(img, cx - 270 * s, cy + 6 * s, cx + 270 * s, cy + 40 * s, 12 * s, (170, 174, 186))
    for k in range(3): cv2.line(img, P(cx - 180 * s, cy - 110 * s + k * 30 * s), P(cx + (60 - k * 40) * s, cy - 110 * s + k * 30 * s), (120, 150, 200), int(8 * s), cv2.LINE_AA)

def milk(img, x, y, s=1.0):
    pts = np.array([P(x - 60 * s, y - 70 * s), P(x + 60 * s, y - 70 * s), P(x + 70 * s, y + 80 * s), P(x - 70 * s, y + 80 * s)], np.int32)
    cv2.fillPoly(img, [pts], WHITE, cv2.LINE_AA); cv2.polylines(img, [pts], True, (60, 120, 200), int(5 * s), cv2.LINE_AA)
    cv2.rectangle(img, P(x - 50 * s, y - 10 * s), P(x + 50 * s, y + 30 * s), (60, 120, 200), -1, cv2.LINE_AA)
    blit(img, text_spr("DOODH", FB, int(24 * s), WHITE), x, y + 10 * s)
def atta(img, x, y, s=1.0):
    rr(img, x - 70 * s, y - 80 * s, x + 70 * s, y + 80 * s, 24 * s, (236, 200, 120))
    cv2.rectangle(img, P(x - 70 * s, y - 80 * s), P(x + 70 * s, y - 50 * s), (200, 150, 70), -1, cv2.LINE_AA)
    blit(img, text_spr("ATTA", FB, int(28 * s), (120, 70, 30)), x, y + 10 * s)
def eggs(img, x, y, s=1.0):
    rr(img, x - 90 * s, y - 10 * s, x + 90 * s, y + 60 * s, 14 * s, (180, 150, 120))
    for k in range(3): cv2.ellipse(img, P(x - 55 * s + k * 55 * s, y - 14 * s), (int(24 * s), int(32 * s)), 0, 0, 360, (252, 244, 226), -1, cv2.LINE_AA)
    blit(img, text_spr("ANDE", FB, int(24 * s), WHITE), x, y + 28 * s)
def tiffin(img, x, y, s=1.0):
    for k in range(3): rr(img, x - 70 * s, y - 70 * s + k * 50 * s, x + 70 * s, y - 26 * s + k * 50 * s, 14 * s, (200, 206, 214))
    cv2.line(img, P(x - 80 * s, y - 80 * s), P(x - 80 * s, y + 80 * s), (120, 126, 136), int(8 * s), cv2.LINE_AA)
    cv2.line(img, P(x + 80 * s, y - 80 * s), P(x + 80 * s, y + 80 * s), (120, 126, 136), int(8 * s), cv2.LINE_AA)
    cv2.ellipse(img, P(x, y - 80 * s), (int(80 * s), int(40 * s)), 0, 180, 360, (120, 126, 136), int(8 * s), cv2.LINE_AA)

def wave_bars(img, cx, cy, w, h, lt, active=1.0, n=22, col=MUST, seed=0):
    bw = w / n
    for i in range(n):
        a = 0.25 + 0.75 * abs(math.sin(lt * 9 + i * 0.9 + seed)) * abs(math.sin(lt * 3.1 + i * 0.37))
        a = 0.18 + (a - 0.18) * active
        bh = max(8, h * a)
        rr(img, cx - w / 2 + i * bw + bw * 0.2, cy - bh / 2, cx - w / 2 + (i + 1) * bw - bw * 0.2, cy + bh / 2, bw * 0.3, col)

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

def chat_header(img, x0, y0, x1, sc, name="Bhaiya General Store"):
    rr(img, x0, y0, x1, y0 + 150 * sc, 50 * sc, (40, 120, 90))
    cv2.rectangle(img, P(x0, y0 + 80 * sc), P(x1, y0 + 150 * sc), (40, 120, 90), -1)
    cv2.circle(img, P(x0 + 70 * sc, y0 + 100 * sc), int(32 * sc), (250, 230, 190), -1, cv2.LINE_AA)
    s_ = text_spr(name, FB, max(10, int(30 * sc)), WHITE); blit(img, s_, x0 + 120 * sc + s_.shape[1] / 2, y0 + 100 * sc)

def mock_label(img, cx, y, sc=1.0):
    blit(img, sticker_spr(["Mock-up · Coming soon"], max(14, int(30 * sc)), FB, NAVY, MUST, None, (20, 8), 16, False), cx, y)

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["Office se order?"], 86, FB, NAVY, MUST, None, (56, 30), 40)
FREEZE = 1.0
KHATAM = sticker_spr(["\"Ghar pe doodh khatam!\""], 52, FB, NAVY, WHITE, {"doodh", "khatam!\""}, (34, 20), 28)
def sc_hook(lt, d):
    img = cab(lt)
    fr = lt > FREEZE
    sh = 6 * math.sin(lt * 60) * math.exp(-(lt - FREEZE) * 6) if fr else 0
    anjali(img, 540 + sh, 960, 0.9, lt, mouth="o" if fr else "smile", look=0.0 if fr else -0.5, blink=False if fr else blinkf(lt),
           lhand=(420, 1440), rhand=(660, 1440), brows=0.8 if fr else 0)
    laptop(img, 540, 1520, 1.1)
    pop(img, HOOK, W / 2, 1760, lt, 0.15, 0.38, -3)
    tagf(img, "MUMBAI · ANDHERI", lt, 0.5, W / 2, 330, WHITE, NAVY, 34)
    pop(img, KHATAM, W / 2, 560, lt, FREEZE + 0.1, 0.32, 2)
    return img

PING = 2.6
THOUGHTS = [(milk, 250, 640, 0.5), (atta, 830, 620, 0.9), (eggs, 220, 1040, 1.3), (tiffin, 860, 1040, 1.7)]
def sc_list(lt, d):
    img = BG_CO.copy()
    for k, (fn, x, y, t0) in enumerate(THOUGHTS):
        if lt < t0: continue
        q = back((lt - t0) / 0.3); yy = y + 8 * math.sin(lt * 3 + k)
        cv2.ellipse(img, P(x, yy), (int(150 * q), int(130 * q)), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
        for j, (dx, dy, r) in enumerate(((0.35, 0.55, 22), (0.6, 0.75, 14))):
            cv2.circle(img, P(x + (540 - x) * dx, yy + (1150 - yy) * dy), int(r * q), WHITE, -1, cv2.LINE_AA)
        if q > 0.6: fn(img, x, yy, 0.9 * min(1, q))
    worried = lt > 1.0
    anjali(img, 540, 1260, 0.85, lt, mouth="wavy" if worried else "flat", look=0.0, blink=blinkf(lt, 0.4), brows=-0.8 if worried else 0)
    laptop(img, 540, 1820, 1.2, ping=lt > PING)
    if lt > PING:
        q = back((lt - PING) / 0.3)
        blit(img, sticker_spr(["Meeting reminder"], 34, FB, WHITE, NAVY, None, (26, 12), 20, False), 540, 1650, q)
    capf(img, ["Meeting, traffic,", "aur ghar ki list…"], lt, 0.2, 300, 66, hl={"ghar", "list…"})
    return img

TYPED = "doodh 2, aata.. aata?? atta, ande, ti"
T_DEL = 2.3
def sc_type(lt, d):
    img = BG_CO.copy()
    x0, y0, x1, y1 = phone_frame(img, 540, 1130, 0.95, CHAT_BG)
    sc = 0.95
    chat_header(img, x0, y0, x1, sc)
    # text box
    by = y1 - 140 * sc
    rr(img, x0 + 20 * sc, by - 50 * sc, x1 - 120 * sc, by + 50 * sc, 50 * sc, WHITE)
    cv2.circle(img, P(x1 - 65 * sc, by), int(46 * sc), (40, 120, 90), -1, cv2.LINE_AA)
    if lt < T_DEL: n = int(cl(lt / 2.0) * len(TYPED))
    else: n = int(len(TYPED) * (1 - cl((lt - T_DEL) / 0.5)))
    txt = TYPED[:n]
    if len(txt) > 22: txt = "…" + txt[-21:]
    if txt:
        s_ = text_spr(txt, FM, 30, INK); blit(img, s_, x0 + 46 * sc + s_.shape[1] / 2, by)
        cx_ = x0 + 46 * sc + s_.shape[1] - 18
    else: cx_ = x0 + 60 * sc
    if int(lt * 3) % 2 == 0: cv2.line(img, P(cx_, by - 22), P(cx_, by + 22), (40, 120, 90), 4)
    # autocorrect red squiggle
    if 0.6 < lt < T_DEL + 0.3:
        pts = [P(x0 + 200 + i * 10, by + 30 + 5 * math.sin(i * 1.6)) for i in range(16)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, RED, 3, cv2.LINE_AA)
    # thumb
    th = (700 + 30 * math.sin(lt * 22), 1700 + 14 * abs(math.sin(lt * 22))) if lt < T_DEL else (880, 1700)
    cv2.ellipse(img, P(*th), (60, 90), -30, 0, 360, A_SK, -1, cv2.LINE_AA)
    capf(img, ["Type karna?"], lt, 0.2, 260, 72, rot=-3)
    capf(img, ["Time kahan hai!"], lt, T_DEL, 400, 72, hl={"Time", "kahan"}, bg=MUST, rot=2)
    return img

T_MIC, T_SENT = 0.9, 4.0
def sc_voice(lt, d):
    img = cab(lt, 0.05)
    talking = T_MIC < lt < T_SENT
    anjali(img, 540, 960, 0.9, lt, mouth="talk" if talking else "smile", look=0.3, blink=blinkf(lt, 0.2),
           lhand=(420, 1440), rhand=(700, 1080), phone=-12)
    laptop(img, 540, 1520, 1.1)
    # big floating voice-note card
    q = eo((lt - 0.3) / 0.4)
    cy = 1700 + 300 * (1 - q)
    rr(img, 110, cy - 110, 970, cy + 110, 60, WHITE)
    mic_r = 62 * (1 + (0.12 * abs(math.sin(lt * 8)) if talking else 0))
    cv2.circle(img, P(210, cy), int(mic_r), RED if talking else (40, 120, 90), -1, cv2.LINE_AA)
    rr(img, 196, cy - 34, 224, cy + 10, 14, WHITE); cv2.ellipse(img, P(210, cy), (26, 28), 0, 0, 180, WHITE, 5, cv2.LINE_AA)
    cv2.line(img, P(210, cy + 28), P(210, cy + 42), WHITE, 5)
    wave_bars(img, 600, cy, 600, 150, lt, 1.0 if talking else 0.15)
    if lt > T_SENT:
        p = eo((lt - T_SENT) / 0.4)
        blit(img, sticker_spr(["Voice note sent"], 34, FB, WHITE, GREEN, None, (24, 10), 20, False), 540, cy - 170 - 40 * p, 1, cl(p * 3))
    soon(img, lt, 0.6)
    capf(img, ["Bas bolo,", "voice note bhejo"], lt, 0.5, 400, 70, hl={"bolo,"})
    return img

ITEMS = [("Doodh", "× 2"), ("Atta", "× 1"), ("Ande", "× 1")]
T_NOTE, T_LIST, T_PACK = 0.6, 2.4, 7.0
def sc_mock(lt, d):
    img = L.rays(L.RAYS_N, lt, 6)
    q = eo(lt / 0.5)
    sc = 0.74
    # left: her chat with the voice-note bubble
    lx0, ly0, lx1, ly1 = phone_frame(img, 275 - 400 * (1 - q), 1150, sc, CHAT_BG)
    chat_header(img, lx0, ly0, lx1, sc, "Bhaiya Store")
    if lt > T_NOTE:
        p = back((lt - T_NOTE) / 0.35)
        bx0, by0 = lx1 - 360, ly0 + 200
        rr(img, bx0, by0, lx1 - 24, by0 + 110, 30, CHAT_G)
        cv2.circle(img, P(bx0 + 50, by0 + 55), 26, (40, 120, 90), -1, cv2.LINE_AA)
        cv2.fillPoly(img, [np.array([P(bx0 + 42, by0 + 40), P(bx0 + 42, by0 + 70), P(bx0 + 64, by0 + 55)], np.int32)], WHITE, cv2.LINE_AA)
        wave_bars(img, bx0 + 200, by0 + 55, 220, 60, lt, 0.6 + 0.4 * (lt < T_LIST), 14, (40, 120, 90), 2)
        s_ = text_spr("0:12", FM, 20, (90, 100, 90)); blit(img, s_, lx1 - 70, by0 + 95)
        tagf(img, "Anjali", lt, T_NOTE, lx0 + 120, ly0 + 380, NAVY, WHITE, 30)
    mock_label(img, (lx0 + lx1) / 2, ly1 + 50, 0.9)
    # right: the shop's counter phone, SayKart turns it into an order list (illustrative, labelled)
    rx0, ry0, rx1, ry1 = phone_frame(img, 805 + 400 * (1 - q), 1150, sc)
    rr(img, rx0 + 16, ry0 + 60, rx1 - 16, ry0 + 150, 22, NAVY)
    blit(img, text_spr("Voice order", FB, 30, WHITE), (rx0 + rx1) / 2, ry0 + 105)
    for i, (nm, qt) in enumerate(ITEMS):
        t0 = T_LIST + i * 0.7; p = (lt - t0) / 0.3
        if p <= 0: continue
        yy = ry0 + 200 + i * 110; xo = (1 - eo(p)) * 120
        rr(img, rx0 + 20 + xo, yy, rx1 - 20 + xo, yy + 90, 18, WHITE)
        s_ = text_spr(nm, FB, 32, NAVY); blit(img, s_, rx0 + 44 + xo + s_.shape[1] / 2, yy + 34, 1, cl(p * 2))
        s_ = text_spr(qt, FM, 24, (110, 110, 125)); blit(img, s_, rx0 + 44 + xo + s_.shape[1] / 2, yy + 68, 1, cl(p * 2))
        tick(img, rx1 - 70 + xo, yy + 45, 24, (lt - t0 - 0.25) / 0.25)
    if lt > T_LIST + 2.4:
        p = (lt - T_LIST - 2.4) / 0.35
        rr(img, rx0 + 24, ry1 - 140, rx1 - 24, ry1 - 50, 30, GREEN)
        blit(img, text_spr("Order list ready", FB, 28, WHITE), (rx0 + rx1) / 2, ry1 - 95, 0.6 + 0.4 * back(p), cl(p * 3))
    mock_label(img, (rx0 + rx1) / 2, ry1 + 50, 0.9)
    if lt > T_NOTE + 0.5: arrow(img, lx1 + 4, 1150, rx0 - 4, MUST, 12)
    # bhaiya nods and starts packing
    if lt > T_PACK:
        p = eo((lt - T_PACK) / 0.4); nod = 8 * math.sin((lt - T_PACK) * 8)
        bhaiya(img, 820, 1960 - 260 * p + nod, 0.5, lt, mouth="big", look=-0.3, blink=blinkf(lt))
        capf(img, ["Packing shuru!"], lt, T_PACK + 0.3, 1830, 46, x=380, rot=-3, bg=MUST)
    capf(img, ["Voice note"], lt, 0.4, 260, 66, x=300, rot=-3)
    capf(img, ["Seedha order list"], lt, T_LIST, 400, 66, x=640, rot=2, hl={"order", "list"})
    if lt > T_LIST + 0.2: tick(img, 980, 330, 34, (lt - T_LIST - 0.2) / 0.25)
    soon(img)
    return img

T_HAND, T_HAAN = 1.0, 1.9
SAB = sticker_spr(["\"Bhaiya, sab ready?\""], 50, FB, NAVY, WHITE, None, (32, 18), 26)
HAAN = sticker_spr(["\"Haan didi!\""], 60, FB, NAVY, MUST, None, (36, 20), 28)
def sc_counter(lt, d):
    img = BG_ST.copy()
    glow(img, 540, 1000, 300, (255, 230, 170), 0.2)
    hand = eo((lt - T_HAND) / 0.5)
    bhaiya(img, 760, 1050, 0.62, lt, mouth="talk" if T_HAAN < lt < T_HAAN + 0.8 else "smile", look=-0.6, blink=blinkf(lt),
           lhand=(760 - 200 * hand, 1300), rhand=(900, 1330))
    counter(img)
    # the packet travels across the counter
    px = 640 - 170 * hand
    rr(img, px - 80, 1180, px + 80, 1320, 20, (250, 250, 245))
    cv2.ellipse(img, P(px, 1180), (50, 30), 0, 180, 360, (230, 230, 225), 10, cv2.LINE_AA)
    blit(img, text_spr("Doodh", FB, 22, NAVY), px, 1240); blit(img, text_spr("Atta · Ande", FB, 22, NAVY), px, 1275)
    took = lt > T_HAND + 0.5
    anjali(img, 300, 1220, 0.6, lt, mouth="talk" if 0.2 < lt < 0.9 else ("big" if lt > T_HAAN else "smile"), look=0.5,
           blink=blinkf(lt, 0.6), rhand=(px - 70, 1290) if took else (430, 1500), buds=lt < 2.6)
    if lt > 2.6:   # one earphone out, in her left hand
        cv2.circle(img, P(200, 1300), 12, WHITE, -1, cv2.LINE_AA)
    pop(img, SAB, 360, 520, lt, 0.1, 0.32, -2, out_t=T_HAAN + 0.3)
    pop(img, HAAN, 740, 700, lt, T_HAAN, 0.32, 3)
    if lt > T_HAAN + 0.4: particles_conf(img, lt, T_HAAN + 0.4, 22, 4, [MUST, WHITE, CORAL])
    soon(img)
    return img

def sc_walk(lt, d):
    img = BG_ST.copy()
    glow(img, 540, 1000, 300, (255, 230, 170), 0.15)
    counter(img)
    x = 260 + lt * 110; bob = 10 * abs(math.sin(lt * 6))
    # bag in her right hand (drawn before her arm overlaps)
    anjali(img, x, 1130 - bob, 0.6, lt, mouth="big", look=0.6, blink=blinkf(lt, 0.3), rhand=(x + 120, 1460 - bob), buds=False)
    rr(img, x + 70, 1440 - bob, x + 190, 1580 - bob, 18, (250, 250, 245))
    cv2.ellipse(img, P(x + 130, 1440 - bob), (40, 26), 0, 180, 360, (230, 230, 225), 8, cv2.LINE_AA)
    rr(img, x - 190, 1420 - bob, x - 50, 1560 - bob, 14, (110, 70, 40))   # laptop bag on the other side
    capf(img, ["Office se bolo,", "ghar pe saaman ready"], lt, 0.3, 380, 64, hl={"bolo,", "ready"})
    soon(img)
    return img

# ======================= timeline =======================
TL = [(sc_hook, 3.0), (sc_list, 4.4), (sc_type, 3.5), (sc_voice, 5.0), (sc_mock, 10.0), (sc_counter, 4.4), (sc_walk, 3.8)]
KINDS = ["whip", "zoom", "whip", "zoom", "whip", "zoom"]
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

# ======================= audio: lo-fi beat + Rhodes + sitar-ish line, city ambience, SFX =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(5)
    music = np.zeros(Ln); sfx = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def rhodes(f, dur=1.6):
        n = int(dur * SR); x = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * x + 0.8 * np.sin(2 * np.pi * f * x) * np.exp(-x / 0.3))
        return s * env(n, 0.004, 0.9) * (1 + 0.15 * np.sin(2 * np.pi * 4.5 * x))
    def sitar(f, dur=0.7):
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum(h * np.sin(2 * np.pi * f * m * x) for m, h in ((1, 1), (2, .7), (3, .5), (4, .35), (5, .25)))
        return np.tanh(1.5 * s) * env(n, 0.001, 0.4)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def kick():
        n = int(0.4 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(55 * (1 + 2.5 * np.exp(-x / 0.03))) / SR) * env(n, 0.001, 0.16)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    def horn(t0, g=0.08, f=420):
        n = int(0.45 * SR); x = np.arange(n) / SR
        s = np.sign(np.sin(2 * np.pi * f * x)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * x)) * 0.5
        add(sfx, np.convolve(s, np.ones(6) / 6, "same") * np.minimum(1, x / 0.02) * np.minimum(1, (0.45 - x) / 0.05), t0, g)
    S = STARTS
    # chords: Am7 - Fmaj7 - C - G (lo-fi)
    chords = [[220, 261.6, 329.6, 392], [174.6, 220, 261.6, 329.6], [261.6, 329.6, 392, 493.9], [196, 246.9, 293.7, 392]]
    t = 0.0; beat = 0
    while t < MAIN_END:
        bright = t >= S[4]
        B = 60 / (80 if not bright else 92)
        pb = beat % 4
        if pb in (0, 2) or (bright and pb == 3 and beat % 8 == 7): add(music, kick(), t, 0.42)
        if pb in (1, 3): add(music, np.convolve(noise(0.18, 0.06, False), np.ones(4) / 4, "same"), t, 0.16)   # snare
        for h in (0, 0.5): add(music, noise(0.05, 0.012), t + h * B + (0.03 if h else 0), 0.05 if not bright else 0.07)  # swung hats
        if pb == 0:
            ch = chords[(beat // 4) % 4]
            for k, f in enumerate(ch): add(music, rhodes(f, B * 4), t + k * 0.012, 0.05)
            add(music, tone(ch[0] / 2, B * 3.5, 0.01, 1.2, (1, .3)), t, 0.14)   # bass
        t += B; beat += 1
    # sitar-ish melodic hooks
    mel = [(S[0] + 0.2, [659, 587, 523, 440]), (S[3] + 0.9, [523, 587, 659]), (S[4] + 0.4, [440, 523, 587, 659, 784]),
           (S[4] + 5.0, [784, 659, 587, 659]), (S[5] + 1.9, [659, 784, 880]), (S[6] + 0.3, [784, 659, 587, 523])]
    for t0, notes in mel:
        for k, f in enumerate(notes): add(music, sitar(f), t0 + k * 0.32, 0.045)
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # city ambience under scenes 1-3 (+ softly in 4): rumble + distant horns + wipers
    amb = np.convolve(rng.standard_normal(Ln), np.ones(400) / 400, "same") * 3.0
    amb_env = np.clip(1 - (tt - S[3]) / 1.5, 0.25, 1) * (tt < S[4])
    sfx += amb * amb_env * 0.25
    horn(S[0] + 0.3, 0.07); horn(S[0] + 2.2, 0.05, 380); horn(S[1] + 3.0, 0.03, 460); horn(S[3] + 3.2, 0.03, 400)
    for k in range(int(S[3] / 1.4)):   # wipers
        add(sfx, np.convolve(noise(0.4, 0.2, False), np.ones(80) / 80, "same"), 0.5 + k * 1.4, 0.10)
    add(sfx, tone(880, 0.6, 0.002, 0.25, (1, .3)), S[0] + FREEZE, 0.08)                         # freeze sting
    for k, (_, _, _, t0) in enumerate(THOUGHTS): add(sfx, tone(900 + 120 * k, 0.12, 0.001, 0.05, (1,)), S[1] + t0, 0.08)  # bubble pops
    for i, fq in enumerate((1319, 1760)): add(sfx, tone(fq, 0.5, 0.002, 0.2, (1, .2)), S[1] + PING + i * 0.12, 0.07)  # laptop ping
    for k in range(18): add(sfx, tone(2200, 0.02, 0.0005, 0.006, (1,)) + noise(0.02, 0.005) * 0.3, S[2] + k * 0.11, 0.08)  # typing
    for k in range(5): add(sfx, tone(1600, 0.03, 0.0005, 0.01, (1,)), S[2] + T_DEL + k * 0.1, 0.07)   # delete clicks
    for i, fq in enumerate((1047, 1319, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.4, (1, .2)), S[3] + 0.3 + i * 0.06, 0.06)  # pop chime
    add(sfx, tone(1200, 0.06, 0.001, 0.02, (1, .3)), S[3] + T_MIC, 0.12)                             # mic tap
    add(sfx, whoosh(0.4), S[3] + T_SENT, 0.25)                                                       # sent
    for i in range(len(ITEMS)): add(sfx, tone(1500, 0.08, 0.001, 0.03, (1, .3)), S[4] + T_LIST + i * 0.7 + 0.3, 0.1)   # ticks
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.35), S[4] + T_LIST + 2.4 + i * 0.07, 0.07)
    add(sfx, tone(110, 0.2, 0.001, 0.06, (1, .5)), S[5] + 0.05, 0.25)                                # cab door
    add(sfx, np.convolve(noise(0.6, 0.25), np.ones(3) / 3, "same"), S[5] + T_HAND + 0.4, 0.1)        # bag rustle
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
        sheet.save(os.path.join(HERE, "stills_05.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_05.wav"); out = os.path.join(HERE, "reel-05-office-se-order.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part05_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts05.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
