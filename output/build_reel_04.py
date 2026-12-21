"""Reel 04 · "Does the galla match?" (गल्ला जुळला का?) · Baba + son Amit, near Panchavati, Nashik · Din ka hisaab (closing) · Live

English on-screen text; Hinglish voice-over (assets/vo/reel-04, from output/make_vo_reel_04.py) + music (santoor +
bansuri over a soft tabla theka) + SFX, music ducked under the voice. No rupee amounts anywhere:
the closing is shown as a "Bills" bar and a "Cash" bar that meet with a tick.
Usage:
  python3 output/build_reel_04.py stills 1.2,5,9,13,19,24,30,33   -> output/stills_04.jpg
  python3 output/build_reel_04.py                                  -> output/reel-04-galla-julla-ka.mp4
  python3 output/build_reel_04.py --rec path/to/screen.mp4         -> same, with the real app screen recording in the phone (scene 5)
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, SKIN, SKIN_D, FB, FBI, FM, font, text_spr,
                      sticker_spr, blit, pop, eo, eio, back, cl, P, zoom_img, limb, uncle, particles_conf, khata)

FPS = 60
REC = sys.argv[sys.argv.index("--rec") + 1] if "--rec" in sys.argv else None

# ======================= new look: Nashik at closing time, late night =======================
TEAL = (14, 62, 78); TEAL_D = (8, 42, 56); TEAL_L = (30, 96, 112)
WARM = (255, 232, 186); WARM_D = (236, 206, 150)
SHUT = (120, 132, 140); SHUT_D = (92, 104, 112)
WOOD = (120, 74, 44); WOOD_L = (150, 98, 62); WOOD_D = (96, 56, 32)
BRASS = (214, 160, 60); BRASS_D = (170, 120, 40)

def sky(d, S, y1):
    for y in range(0, y1, 4):   # vertical gradient
        k = y / y1
        c = tuple(int(TEAL_D[i] * (1 - k) + TEAL[i] * k) for i in range(3))
        d.rectangle((0, y * S, W * S, (y + 4) * S), fill=c)
    rnd = random.Random(4)
    for _ in range(60):
        x, y = rnd.randint(0, W), rnd.randint(10, y1 - 120); r = rnd.choice((2, 2, 3, 4))
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(220, 236, 240))
    d.ellipse((840 * S, 60 * S, 960 * S, 180 * S), fill=(250, 240, 210))     # moon
    d.ellipse((870 * S, 50 * S, 990 * S, 170 * S), fill=TEAL_D)
    # distant temple shikhara silhouette + town roofline (no named temple)
    sil = (6, 34, 46)
    base = y1
    pts = [(470, base), (470, base - 120), (500, base - 160), (520, base - 260), (540, base - 300), (560, base - 260),
           (580, base - 160), (610, base - 120), (610, base)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=sil)
    d.ellipse((528 * S, (base - 330) * S, 552 * S, (base - 300) * S), fill=sil)
    d.line((540 * S, (base - 330) * S, 540 * S, (base - 370) * S), fill=sil, width=4 * S)
    d.polygon([(540 * S, (base - 370) * S), (575 * S, (base - 360) * S), (540 * S, (base - 350) * S)], fill=(200, 110, 40))  # flag
    for x0, w, h in ((0, 160, 70), (150, 130, 110), (270, 180, 60), (640, 150, 90), (780, 120, 60), (890, 190, 100)):
        d.rectangle((x0 * S, (base - h) * S, (x0 + w) * S, base * S), fill=sil)

def nashik_draw(d, S):
    """inside-the-shop view from the street: night sky over the half-down shutter, warm tube-lit shelves"""
    rnd = random.Random(22)
    sky(d, S, 380)
    # facade + signboard
    d.rectangle((0, 380 * S, W * S, 520 * S), fill=(236, 222, 196))
    d.rounded_rectangle((90 * S, 398 * S, (W - 90) * S, 506 * S), radius=18 * S, fill=NAVY)
    d.text((W / 2 * S, 438 * S), "Baba's Kirana", font=font(FB, 50 * S), fill=MUST, anchor="mm")
    d.text((W / 2 * S, 484 * S), "Panchavati · Nashik", font=font(FB, 28 * S), fill=WHITE, anchor="mm")
    # warm interior
    d.rectangle((0, 520 * S, W * S, 1400 * S), fill=WARM)
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (130, 70, 140), (60, 160, 200), (250, 250, 240)]
    for sy in (900, 1160):
        x = 40
        while x < W - 70:
            c = rnd.choice(cols); w, h = rnd.randint(60, 90), rnd.randint(90, 150)
            if rnd.random() < 0.55:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 8) * S, (sy - h * 0.7) * S, (x + w - 8) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            else:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=20 * S, fill=(230, 226, 212))
                d.rounded_rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - 6) * S), radius=14 * S,
                                    fill=rnd.choice([(232, 180, 60), (200, 110, 50), (150, 170, 60), (240, 220, 170)]))
                d.rounded_rectangle(((x + 10) * S, (sy - h - 12) * S, (x + w - 10) * S, (sy - h + 4) * S), radius=6 * S, fill=c)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 22) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 22) * S, W * S, (sy + 32) * S), fill=WOOD)
    # tube light
    d.rounded_rectangle((330 * S, 690 * S, 750 * S, 712 * S), radius=10 * S, fill=(255, 255, 250))
    d.rectangle((320 * S, 712 * S, 760 * S, 720 * S), fill=(190, 190, 180))
    # half-down rolling shutter over the top of the opening
    d.rectangle((0, 520 * S, W * S, 670 * S), fill=SHUT)
    for y in range(530, 670, 18): d.line((0, y * S, W * S, y * S), fill=SHUT_D, width=4 * S)
    d.rectangle((0, 664 * S, W * S, 682 * S), fill=(70, 80, 88))
    for x in (120, W - 120): d.rounded_rectangle(((x - 30) * S, 668 * S, (x + 30) * S, 690 * S), radius=6 * S, fill=(60, 66, 72))
    # counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1436 * S), fill=WOOD_L)
    for x in range(0, W, 180): d.line((x * S, 1436 * S, x * S, H * S), fill=WOOD_D, width=4 * S)

BG = L.pil_bg(nashik_draw, WARM)
def counter(img, x0=0, x1=W): img[1400:, x0:x1] = BG[1400:, x0:x1]

def street_draw(d, S):
    """outside view for the last scene: sky, the shop front, open shutter area drawn per frame"""
    sky(d, S, 640)
    d.rectangle((0, 640 * S, W * S, 1600 * S), fill=(206, 190, 164))
    for y in range(700, 1600, 90):
        for x in range(0 if (y // 90) % 2 else 60, W, 120):
            d.rectangle((x * S, y * S, (x + 110) * S, (y + 80) * S), outline=(190, 172, 146), width=3 * S)
    d.rounded_rectangle((90 * S, 670 * S, (W - 90) * S, 790 * S), radius=18 * S, fill=NAVY)
    d.text((W / 2 * S, 714 * S), "Baba's Kirana", font=font(FB, 52 * S), fill=MUST, anchor="mm")
    d.text((W / 2 * S, 762 * S), "Panchavati · Nashik", font=font(FB, 28 * S), fill=WHITE, anchor="mm")
    d.rectangle((0, 1600 * S, W * S, H * S), fill=(70, 74, 84))
    d.rectangle((0, 1600 * S, W * S, 1630 * S), fill=(150, 146, 140))

BG_ST = L.pil_bg(street_draw, TEAL)
OPEN = (140, 840, 940, 1600)   # shop opening in the street view

def bg_teal():
    bg = np.full((H, W, 3), TEAL, np.uint8)
    for y in range(40, H, 70):
        for x in range(40 + (35 if (y // 70) % 2 else 0), W, 70):
            cv2.circle(bg, (x, y), 4, TEAL_L, -1, cv2.LINE_AA)
    return bg
BG_TE = bg_teal()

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
def blinkf(t, seed=0): return ((t + seed) % 3.2) < 0.12

_GLOW = {}
def glow(img, x, y, r, col, a):
    """soft additive-ish light blob; the blurred disc is cached and blended only inside its box"""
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

def diya(img, x, y, t, s=1.0):
    glow(img, x, y - 30 * s, 70 * s, (255, 200, 90), 0.35)
    cv2.ellipse(img, P(x, y), (int(40 * s), int(20 * s)), 0, 0, 180, BRASS, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(x, y), (int(40 * s), int(8 * s)), 0, 0, 360, BRASS_D, -1, cv2.LINE_AA)
    fl = 1 + 0.12 * math.sin(t * 17) + 0.08 * math.sin(t * 29)
    cv2.ellipse(img, P(x + 18 * s, y - 18 * s * fl), (int(9 * s), int(20 * s * fl)), 0, 0, 360, (255, 170, 40), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(x + 18 * s, y - 14 * s * fl), (int(4 * s), int(10 * s * fl)), 0, 0, 360, (255, 245, 200), -1, cv2.LINE_AA)

def tube_glow(img): glow(img, 540, 700, 220, (255, 255, 235), 0.25)

def clock(img, cx, cy, r, t, base=0.0):
    cv2.circle(img, P(cx, cy), int(r + 10), NAVY, -1, cv2.LINE_AA); cv2.circle(img, P(cx, cy), int(r), WHITE, -1, cv2.LINE_AA)
    for k in range(12):
        a = k * math.pi / 6; cv2.circle(img, P(cx + 0.82 * r * math.cos(a), cy + 0.82 * r * math.sin(a)), 4, NAVY, -1, cv2.LINE_AA)
    a = -math.pi / 2 + int(t) * math.pi / 30
    cv2.line(img, P(cx, cy), P(cx + 0.75 * r * math.cos(a), cy + 0.75 * r * math.sin(a)), RED, 4, cv2.LINE_AA)
    m = -math.pi / 2 + (base + t * 0.8) * math.pi / 30
    cv2.line(img, P(cx, cy), P(cx + 0.68 * r * math.cos(m), cy + 0.68 * r * math.sin(m)), NAVY, 7, cv2.LINE_AA)
    hh = -math.pi / 2 + (10 + (base + t * 0.8) / 60) * math.pi / 6   # ~10 o'clock
    cv2.line(img, P(cx, cy), P(cx + 0.45 * r * math.cos(hh), cy + 0.45 * r * math.sin(hh)), NAVY, 9, cv2.LINE_AA)

def shop(lt):
    img = BG.copy(); tube_glow(img)
    diya(img, 940, 1150, lt, 0.9)
    return img

# ======================= characters =======================
def baba(img, cx, cy, s=1.0, t=0, legs=False, pencil=True, **kw):
    """Baba, 62: reel_lib uncle in a white kurta + white Gandhi topi, pencil behind the ear; legs=True adds the dhoti"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    if legs:
        dh = (250, 250, 244)
        pts = np.array([P(X(-200), Y(540)), P(X(200), Y(540)), P(X(170), Y(900)), P(X(30), Y(900)), P(X(0), Y(700)),
                        P(X(-30), Y(900)), P(X(-170), Y(900))], np.int32)
        cv2.fillPoly(img, [pts], dh, cv2.LINE_AA); cv2.polylines(img, [pts], True, (220, 220, 212), int(4 * S), cv2.LINE_AA)
        for sd in (-1, 1):
            cv2.line(img, P(X(sd * 60), Y(560)), P(X(sd * 110), Y(890)), (226, 226, 218), int(4 * S), cv2.LINE_AA)  # folds
            cv2.ellipse(img, P(X(sd * 100), Y(930)), (int(34 * S), int(20 * S)), 0, 0, 360, SKIN, -1, cv2.LINE_AA)
            cv2.ellipse(img, P(X(sd * 104), Y(946)), (int(50 * S), int(14 * S)), 0, 0, 360, (110, 64, 36), -1, cv2.LINE_AA)
    uncle(img, cx, cy, s, t, **kw)
    hx = cx + kw.get("tilt", 0.0) * 20 * S
    if pencil:
        cv2.line(img, P(hx + 112 * S, Y(-60)), P(hx + 168 * S, Y(50)), (240, 190, 40), int(12 * S), cv2.LINE_AA)
        cv2.line(img, P(hx + 160 * S, Y(34)), P(hx + 172 * S, Y(58)), (60, 50, 40), int(6 * S), cv2.LINE_AA)
    # Gandhi topi
    topi = np.array([P(hx - 126 * S, Y(-92)), P(hx + 126 * S, Y(-92)), P(hx + 112 * S, Y(-168)), P(hx - 118 * S, Y(-150))], np.int32)
    cv2.fillPoly(img, [topi], (252, 252, 248), cv2.LINE_AA)
    cv2.polylines(img, [topi], True, (215, 215, 208), int(4 * S), cv2.LINE_AA)
    cv2.line(img, P(hx - 122 * S, Y(-106)), P(hx + 122 * S, Y(-106)), (222, 222, 214), int(5 * S), cv2.LINE_AA)
    cv2.line(img, P(hx - 110 * S, Y(-150)), P(hx + 108 * S, Y(-164)), (226, 226, 218), int(3 * S), cv2.LINE_AA)

SK = (204, 148, 104); SK_D = (172, 116, 78); HAIR = (30, 22, 20)
POLO = (178, 60, 52); POLO_D = (146, 44, 40); JEANS = (52, 84, 140); JEANS_D = (40, 66, 116)
def amit(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None, legs=False, phone=False):
    """Amit, 30: brick-red polo T-shirt, jeans, neat short hair, light stubble"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    if legs:
        for sd in (-1, 1):
            cv2.line(img, P(X(sd * 70), Y(540)), P(X(sd * 80), Y(900)), JEANS, int(96 * S), cv2.LINE_AA)
            cv2.line(img, P(X(sd * 70 + sd * 30), Y(560)), P(X(sd * 80 + sd * 30), Y(890)), JEANS_D, int(5 * S), cv2.LINE_AA)
            cv2.ellipse(img, P(X(sd * 86), Y(930)), (int(56 * S), int(24 * S)), 0, 0, 360, (240, 240, 240), -1, cv2.LINE_AA)  # sneakers
            cv2.ellipse(img, P(X(sd * 86), Y(942)), (int(56 * S), int(10 * S)), 0, 0, 360, (90, 90, 100), -1, cv2.LINE_AA)
        cv2.rectangle(img, P(X(-160), Y(530)), P(X(160), Y(570)), (60, 40, 30), -1, cv2.LINE_AA)   # belt
    body = np.array([P(X(-160), Y(195)), P(X(160), Y(195)), P(X(175), Y(560)), P(X(-175), Y(560))], np.int32)
    cv2.fillPoly(img, [body], POLO, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(195)), (int(160 * S), int(58 * S)), 0, 180, 360, POLO, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(X(-36), Y(105)), P(X(36), Y(175)), SK_D, -1, cv2.LINE_AA)
    for sd in (-1, 1):   # collar
        cv2.fillPoly(img, [np.array([P(X(0), Y(200)), P(X(sd * 70), Y(148)), P(X(sd * 80), Y(200)), P(X(sd * 20), Y(230))], np.int32)],
                     POLO_D, cv2.LINE_AA)
    cv2.line(img, P(X(0), Y(200)), P(X(0), Y(300)), POLO_D, int(5 * S), cv2.LINE_AA)
    for k in range(2): cv2.circle(img, P(X(0), Y(240 + k * 40)), int(7 * S), WHITE, -1, cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 150), Y(240))
        if hand is None: hand = (X(sd * 185), Y(510))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        cv2.circle(img, P(*sh), int(46 * S), POLO, -1, cv2.LINE_AA)
        limb(img, (sh[0] + (el[0] - sh[0]) * 0.35, sh[1] + (el[1] - sh[1]) * 0.35), el, hand, 60 * S, SK)
        cv2.circle(img, P((sh[0] * 0.65 + el[0] * 0.35), (sh[1] * 0.65 + el[1] * 0.35)), int(40 * S), POLO_D, -1, cv2.LINE_AA)  # sleeve
        cv2.circle(img, P(*hand), int(34 * S), SK, -1, cv2.LINE_AA)
        return hand
    arm(-1, lhand); hr = arm(1, rhand)
    if phone:
        pts = cv2.boxPoints(((hr[0] - 10 * S, hr[1] - 50 * S), (70 * S, 130 * S), -10))
        cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
        cv2.circle(img, P(hr[0] + 8 * S, hr[1]), int(32 * S), SK, -1, cv2.LINE_AA)
    hx = lambda dx: X(dx + look * 16)
    for sd in (-1, 1): cv2.ellipse(img, P(hx(sd * 112), Y(10)), (int(22 * S), int(32 * S)), 0, 0, 360, SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(112 * S), int(136 * S)), 0, 0, 360, SK, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(70)), (int(92 * S), int(62 * S)), 0, 0, 180, (186, 132, 94), -1, cv2.LINE_AA)   # stubble
    cv2.ellipse(img, P(hx(0), Y(40)), (int(70 * S), int(40 * S)), 0, 0, 180, SK, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        cv2.line(img, P(ex - 22 * S, ey - 40 * S), P(ex + 22 * S, ey - 42 * S), HAIR, int(9 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(11 * S), int(15 * S)), 0, 0, 360, SK_D, -1, cv2.LINE_AA)
    my = Y(78)
    if mouth == "smile":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(34 * S), int(18 * S)), 0, 10, 170, (120, 36, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(40 * S), int(28 * S)), 0, 0, 180, (120, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(30 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 14)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(24 * S), int(o * S)), 0, 0, 360, (120, 30, 40), -1, cv2.LINE_AA)
    else:
        cv2.line(img, P(hx(-24), my), P(hx(24), my), (120, 36, 40), int(7 * S), cv2.LINE_AA)
    # neat short hair with a side part
    cv2.ellipse(img, P(hx(0), Y(-70)), (int(118 * S), int(80 * S)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(20), Y(-118)), (int(96 * S), int(40 * S)), -8, 0, 360, HAIR, -1, cv2.LINE_AA)
    cv2.line(img, P(hx(-40), Y(-148)), P(hx(-56), Y(-96)), (80, 60, 50), int(4 * S), cv2.LINE_AA)
    for sd in (-1, 1): cv2.rectangle(img, P(hx(sd * 112 - 10), Y(-70)), P(hx(sd * 112 + 10), Y(-10)), HAIR, -1, cv2.LINE_AA)

# ======================= props =======================
NOTE_G = (150, 200, 150); NOTE_P = (230, 176, 196); NOTE_B = (176, 196, 230)
def note(img, x, y, s=1.0, col=NOTE_G, rot=0):
    spr = np.zeros((int(70 * s), int(140 * s), 4), np.uint8)
    rr(spr, 2, 2, spr.shape[1] - 2, spr.shape[0] - 2, 6 * s, col + (255,))
    cv2.rectangle(spr, P(8 * s, 8 * s), P(spr.shape[1] - 8 * s, spr.shape[0] - 8 * s), tuple(int(c * 0.8) for c in col) + (255,), max(1, int(3 * s)))
    cv2.circle(spr, P(spr.shape[1] / 2, spr.shape[0] / 2), int(16 * s), tuple(int(c * 0.75) for c in col) + (255,), max(1, int(4 * s)))
    blit(img, spr, x, y, 1, 1, rot)

def galla(img, cx, y, op, s=1.0):
    """cash drawer at the counter front. op 0 closed .. 1 open (tray with note stacks; no denominations)"""
    w = 420 * s; d = 150 * s * op
    if op > 0.02:
        tray = np.array([P(cx - w / 2 + 20 * s, y - d * 0.3), P(cx + w / 2 - 20 * s, y - d * 0.3), P(cx + w / 2, y + d * 0.7),
                         P(cx - w / 2, y + d * 0.7)], np.int32)
        cv2.fillPoly(img, [tray], (82, 48, 28), cv2.LINE_AA)
        for k in range(4):
            fx = cx - w / 2 + (k + 0.5) * w / 4
            col = (NOTE_G, NOTE_P, NOTE_B, NOTE_G)[k]
            for j in range(3):
                rr(img, fx - 40 * s, y - d * 0.2 + j * 6 * s, fx + 40 * s, y + d * 0.5 + j * 6 * s - 10 * s, 4 * s, tuple(int(c * (0.85 + 0.05 * j)) for c in col))
            if k: cv2.line(img, P(cx - w / 2 + k * w / 4, y - d * 0.3), P(cx - w / 2 + k * w / 4, y + d * 0.7), WOOD_D, int(6 * s), cv2.LINE_AA)
    fy = y + d * 0.7
    rr(img, cx - w / 2, fy, cx + w / 2, fy + 110 * s, 10 * s, WOOD_L)
    cv2.rectangle(img, P(cx - w / 2 + 14 * s, fy + 14 * s), P(cx + w / 2 - 14 * s, fy + 96 * s), WOOD_D, int(4 * s), cv2.LINE_AA)
    cv2.ellipse(img, P(cx, fy + 55 * s), (int(40 * s), int(14 * s)), 0, 0, 360, BRASS, -1, cv2.LINE_AA)

PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0, rot=0.0):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, CREAM)
    rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))
    return int(x0), int(y0), int(x1), int(y1)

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

def paste_rec(img, x0, y0, x1, y1, lt, sc):
    fr, fps = rec_frames()
    f = fr[min(int(lt * fps), len(fr) - 1)]
    sw, sh = x1 - x0, y1 - y0; fh, fw = f.shape[:2]; k = max(sw / fw, sh / fh)
    f2 = cv2.resize(f, (int(fw * k) + 1, int(fh * k) + 1), interpolation=cv2.INTER_AREA)
    oy, ox = (f2.shape[0] - sh) // 2, (f2.shape[1] - sw) // 2
    mask = np.zeros((sh, sw), np.uint8); rr(mask, 0, 0, sw - 1, sh - 1, 56 * sc, 255)
    roi = img[y0:y1, x0:x1]; roi[mask > 0] = f2[oy:oy + sh, ox:ox + sw][mask > 0]

# illustrative closing screen (used only when no --rec recording is given); no amounts anywhere
ROWS = ["Morning bills", "Afternoon bills", "Evening bills", "Udhaar received"]
T_ROWS, T_CASH, T_TYPE, T_BTN, T_OK = 0.8, 3.4, 3.9, 5.3, 5.9
def closing_ui(img, x0, y0, x1, y1, lt, sc):
    def T(txt, f, size, col): return text_spr(txt, f, max(10, int(size * sc)), col)
    rr(img, x0 + 22 * sc, y0 + 70 * sc, x1 - 22 * sc, y0 + 170 * sc, 26 * sc, NAVY)
    blit(img, T("Din ka hisaab", FB, 42, WHITE), (x0 + x1) / 2, y0 + 120 * sc)
    blit(img, T("Today", FM, 30, (110, 110, 125)), (x0 + x1) / 2, y0 + 210 * sc)
    for i, r in enumerate(ROWS):
        q = (lt - T_ROWS - i * 0.3) / 0.3
        if q <= 0: continue
        yy = y0 + (250 + i * 108) * sc; xo = (1 - eo(q)) * 200 * sc
        rr(img, x0 + 30 * sc + xo, yy, x1 - 30 * sc + xo, yy + 92 * sc, 20 * sc, WHITE)
        s_ = T(r, FB, 32, NAVY); blit(img, s_, x0 + 60 * sc + xo + s_.shape[1] / 2, yy + 46 * sc, 1, cl(q * 2))
        tick(img, x1 - 80 * sc + xo, yy + 46 * sc, 22 * sc, (lt - T_ROWS - i * 0.3 - 0.2) / 0.25)
    # counted cash input (masked dots, no amount)
    cy_ = y0 + 730 * sc
    if lt > T_CASH:
        a = cl((lt - T_CASH) / 0.3)
        s_ = T("Cash in the galla", FB, 32, NAVY); blit(img, s_, x0 + 40 * sc + s_.shape[1] / 2, cy_, 1, a)
        rr(img, x0 + 30 * sc, cy_ + 34 * sc, x1 - 30 * sc, cy_ + 124 * sc, 20 * sc, WHITE)
        cv2.rectangle(img, P(x0 + 30 * sc, cy_ + 118 * sc), P(x1 - 30 * sc, cy_ + 124 * sc), MUST, -1)
        nd = int(cl((lt - T_TYPE) / 1.0) * 5)
        for k in range(nd): cv2.circle(img, P(x0 + 80 * sc + k * 44 * sc, cy_ + 79 * sc), int(11 * sc), NAVY, -1, cv2.LINE_AA)
    # button / result
    by = y1 - 130 * sc
    if lt < T_OK:
        if lt > T_CASH + 0.4:
            press = T_BTN - 0.08 < lt < T_BTN + 0.12
            rr(img, x0 + 40 * sc, by - 56 * sc + (6 if press else 0), x1 - 40 * sc, by + 56 * sc, 30 * sc, NAVY)
            blit(img, T("Match closing", FB, 40, WHITE), (x0 + x1) / 2, by + (3 if press else 0))
            if T_BTN - 0.6 < lt < T_BTN + 0.15:   # fingertip
                q = eo((lt - T_BTN + 0.6) / 0.5)
                cv2.circle(img, P((x0 + x1) / 2 + 70 * sc, by + 220 * sc - 200 * sc * q), int(44 * sc), SK, -1, cv2.LINE_AA)
    else:
        q = (lt - T_OK) / 0.35
        rr(img, x0 + 40 * sc, by - 60 * sc, x1 - 40 * sc, by + 60 * sc, 30 * sc, GREEN)
        blit(img, T("Closing matched", FB, 38, WHITE), (x0 + x1) / 2 - 30 * sc, by, 0.6 + 0.4 * back(q), cl(q * 3))
        tick(img, x1 - 100 * sc, by, 28 * sc, (lt - T_OK - 0.1) / 0.3)

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["Does the galla", "match?"], 84, FB, NAVY, MUST, None, (56, 30), 40)
G_OPEN = 0.45
def sc_hook(lt, d):
    img = shop(lt)
    baba(img, 400, 1020, 0.82, lt, mood="neutral", look=0.2, mouth="flat" if lt > 1.0 else "smile", blink=blinkf(lt),
         lhand=(300, 1390), rhand=(520, 1390))
    amit(img, 860, 1090, 0.7, lt, mouth="smile", look=-0.7 if lt > 1.2 else 0.3, blink=blinkf(lt, 0.7),
         rhand=(900, 1380), phone=lt < 1.2)
    counter(img)
    galla(img, 420, 1420, eo((lt - G_OPEN) / 0.3))
    pop(img, HOOK, W / 2, 1700, lt, 0.2, 0.38, -3)
    tagf(img, "NASHIK · PANCHAVATI", lt, 0.8, W / 2, 580, WHITE, NAVY, 34)
    tagf(img, "Baba", lt, 1.0, 150, 1240, NAVY, WHITE, 40)
    return img

FLICKS = [0.9 + 0.55 * k for k in range(7)]
def sc_count(lt, d):
    img = shop(lt)
    clock(img, 900, 780, 62, lt, 52)
    k = sum(1 for t0 in FLICKS if lt >= t0)
    ph = (lt - FLICKS[k - 1]) / 0.4 if k else 1
    lick = k and ph < 0.25
    rh = (560, 1330) if not lick else (470, 1110)
    if k and 0.25 <= ph < 1: rh = (560 - 120 * math.sin(ph * math.pi), 1330 - 40 * math.sin(ph * math.pi))
    baba(img, 420, 1000, 0.85, lt, mood="neutral", look=0.3, mouth="o" if lick else "flat", blink=blinkf(lt),
         lhand=(300, 1330), rhand=rh)
    counter(img)
    khata(img, 760, 1560, 0.62, flip=((lt - 1.6) % 1.6) / 0.6 if 1.6 < lt and ((lt - 1.6) % 1.6) < 0.6 else 0)
    galla(img, 300, 1660, 1.0, 0.6)
    # note stacks: left hand pile shrinks, counted pile on the counter grows
    for j in range(max(0, 6 - k)): note(img, 300, 1330 - j * 6, 0.9, (NOTE_G, NOTE_P)[j % 2], -8)
    for j in range(k): note(img, 540 + (j % 2) * 8, 1460 - j * 7, 0.9, (NOTE_G, NOTE_P)[j % 2], 6 - j * 2)
    if k and 0.25 <= ph < 1: note(img, rh[0], rh[1] - 20, 0.9, (NOTE_G, NOTE_P)[(k - 1) % 2], -40 * (1 - ph))
    capf(img, ["Every night,", "the same count…"], lt, 0.3, 340, 64, hl={"same", "count…"})
    tagf(img, "Count notes, check the book", lt, 2.0, W / 2, 1830, MUST, NAVY, 40)
    return img

QM = text_spr("?", FBI, 130, WHITE, 6, NAVY)
def sc_confused(lt, d):
    img = BG_TE.copy()
    baba(img, 420, 1180, 1.0, lt, mood="chaos" if lt > 0.9 else "worried", mouth="wavy", look=-0.2, blink=False, sweat=0.8)
    for k, (x, y, r) in enumerate(((580, 920, 20), (640, 840, 30))):
        if lt > 0.15 + k * 0.1: cv2.circle(img, P(x, y), r, WHITE, -1, cv2.LINE_AA)
    if lt > 0.35:
        q = back((lt - 0.35) / 0.35)
        cv2.ellipse(img, P(720, 620), (int(270 * q), int(190 * q)), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
        if q > 0.9:   # scribbled, crossed-out totals (no digits)
            rnd = random.Random(3)
            for j in range(5):
                yy = 520 + j * 48; x0 = 560 + rnd.randint(0, 40)
                pts = [P(x0 + i * 14, yy + 8 * math.sin(i * 1.9 + j)) for i in range(rnd.randint(10, 18))]
                cv2.polylines(img, [np.array(pts, np.int32)], False, (60, 70, 140), 4, cv2.LINE_AA)
                if j in (1, 3): cv2.line(img, P(x0 - 10, yy), P(x0 + 230, yy - 6), RED, 5, cv2.LINE_AA)
    for i, (x, y) in enumerate(((560, 470), (900, 520), (980, 760), (520, 790))):
        if lt > 0.7 + i * 0.15:
            blit(img, QM, x + 8 * math.sin(lt * 8 + i), y, 0.6 + 0.3 * back((lt - 0.7 - i * 0.15) / 0.3), 1, 12 * math.sin(lt * 5 + i))
    amit(img, 920, 1520, 0.5, lt, mouth="smile", look=-0.8, blink=blinkf(lt, 0.2))
    capf(img, ["Where did it go wrong?"], lt, 0.25, 250, 74)
    capf(img, ["Count again!"], lt, 1.6, 1790, 72, hl={"again!"}, rot=2, bg=MUST)
    return img

SLIDE_T, LEAN_T = 0.4, 1.9
HE_BAGHA = sticker_spr(["\"Baba, look at this.\""], 50, FB, NAVY, WHITE, None, (32, 18), 26)
def sc_phone(lt, d):
    img = shop(lt)
    lean = eo((lt - LEAN_T) / 0.5)
    adj = LEAN_T - 0.4 < lt < LEAN_T + 0.2
    baba(img, 330 + 60 * lean, 1000 + 40 * lean, 0.82, lt, mood="neutral", look=0.7 * lean, mouth="o" if lean > 0.5 else "flat",
         blink=blinkf(lt), lhand=(230, 1380), rhand=(330, 1000 - 170) if adj else (520, 1390), tilt=0.4 * lean)
    q = eo((lt - SLIDE_T) / 0.7)
    amit(img, 840, 1080, 0.72, lt, mouth="talk" if 0.3 < lt < 1.6 else "smile", look=-0.6, blink=blinkf(lt, 0.5),
         rhand=(840 - 260 * q, 1440))
    counter(img)
    galla(img, 300, 1660, 1.0, 0.6)
    # phone lying on the counter, sliding across, screen up
    px = 820 - 300 * q
    x0, y0, x1, y1 = phone_frame(img, px, 1620, 0.33)
    rr(img, x0 + 8, y0 + 24, x1 - 8, y0 + 64, 12, NAVY)
    blit(img, text_spr("Din ka hisaab", FB, 15, WHITE), (x0 + x1) / 2, y0 + 44)
    for i in range(4): rr(img, x0 + 12, y0 + 80 + i * 44, x1 - 12, y0 + 114 + i * 44, 8, WHITE)
    if q < 1: cv2.circle(img, P(px + 120, 1640), 36, SK, -1, cv2.LINE_AA)
    pop(img, HE_BAGHA, 800, 760, lt, 0.4, 0.3, 3, out_t=2.3)
    capf(img, ["All of today's bills,", "in one place"], lt, 2.2, 330, 62, hl={"one", "place"})
    return img

B_RISE, C_RISE, MEET = (1.2, 3.0), (3.9, 5.9), 5.95
def bar(img, x, base, hmax, p, col, label, lt, t0):
    if lt < t0: return
    rr(img, x - 55, base - hmax, x + 55, base, 24, (255, 255, 255))
    rr(img, x - 55, base - hmax, x + 55, base, 24, (220, 228, 232))
    h = hmax * eo(p)
    if h > 10: rr(img, x - 55, base - h, x + 55, base, 24, col)
    blit(img, text_spr(label, FB, 40, WHITE), x, base + 46, 1, cl((lt - t0) * 4))

def sc_app(lt, d):
    img = L.rays(L.RAYS_N, lt, 6)
    q = eo(lt / 0.5)
    cx, cy, sc = 380, 1120 + 900 * (1 - q), 0.8
    x0, y0, x1, y1 = phone_frame(img, cx, cy, sc)
    if rec_frames(): paste_rec(img, x0, y0, x1, y1, lt, sc)
    else: closing_ui(img, x0, y0, x1, y1, lt, sc)
    base, hmax = 1560, 640
    pb = cl((lt - B_RISE[0]) / (B_RISE[1] - B_RISE[0])); pc = cl((lt - C_RISE[0]) / (C_RISE[1] - C_RISE[0]))
    bar(img, 820, base, hmax, pb, MUST, "Bills", lt, B_RISE[0] - 0.2)
    bar(img, 980, base, hmax, pc, (60, 170, 200), "Cash", lt, C_RISE[0] - 0.4)
    if lt > B_RISE[1]: tick(img, 820, base - hmax - 60, 34, (lt - B_RISE[1]) / 0.25)
    if lt > C_RISE[1]: tick(img, 980, base - hmax - 60, 34, (lt - C_RISE[1]) / 0.25)
    if lt > MEET:
        a = cl((lt - MEET) / 0.2)
        cv2.line(img, P(800, base - hmax), P(800 + 200 * a, base - hmax), WHITE, 8, cv2.LINE_AA)
        particles_conf(img, lt, MEET + 0.1, 50, 11)
    capf(img, ["Bills"], lt, B_RISE[1], 250, 60, x=300, rot=-3)
    if lt > B_RISE[1] + 0.2: tick(img, 420, 250, 34, (lt - B_RISE[1] - 0.2) / 0.25)
    capf(img, ["Cash"], lt, C_RISE[1] - 0.1, 250, 60, x=700, rot=3)
    if lt > C_RISE[1] + 0.1: tick(img, 840, 250, 34, (lt - C_RISE[1] - 0.1) / 0.25)
    capf(img, ["It matches!"], lt, MEET + 0.1, 400, 84, hl={"matches!"}, bg=MUST, rot=-2)
    if lt < B_RISE[0]: capf(img, ["Day's closing"], lt, 0.4, 300, 66, out_t=B_RISE[1] - 0.05)
    return img

CLOSE_T, PAT_T = 0.3, 1.1
LAVKAR = sticker_spr(["\"Home early today!\""], 64, FB, NAVY, WHITE, {"early", "today!\""}, (40, 22), 30)
def sc_happy(lt, d):
    img = shop(lt)
    pat = lt > PAT_T
    bounce = 14 * abs(math.sin((lt - PAT_T) * 9)) if PAT_T < lt < PAT_T + 1.0 else 0
    gl = lt > 2.0
    nod = 10 * math.sin((lt - 2.0) * 7) if 2.0 < lt < 3.2 else 0
    baba(img, 400, 1010 + nod * 0.5, 0.84, lt, mood="happy", look=0.5, mouth="big" if lt > 2.0 else "smile", blink=False,
         lhand=(300, 1390) if not gl else (330, 1010 - 40), rhand=(700, 1060 + 200 - bounce) if pat else (520, 1390),
         glasses_off=gl)
    if gl:   # glasses dangling from his hand
        for sd in (-1, 1): cv2.circle(img, P(330 + sd * 30, 1010 - 100), 22, (45, 40, 40), 4, cv2.LINE_AA)
    amit(img, 820, 1080 + bounce * 0.3, 0.72, lt, mouth="big" if pat else "smile", look=-0.5, blink=blinkf(lt, 0.9))
    if pat:   # Baba's hand on Amit's shoulder (drawn over him)
        cv2.circle(img, P(700, 1260 - bounce), 30, SKIN, -1, cv2.LINE_AA)
    counter(img)
    galla(img, 420, 1420, 1 - eo((lt - CLOSE_T) / 0.25))
    pop(img, LAVKAR, W / 2, 560, lt, 1.4, 0.36, -2)
    if lt > 2.2:
        L.particles_conf(img, lt, 2.2, 24, 5, [MUST, WHITE, (255, 200, 90)])
    return img

SHUT_T = (0.4, 2.0)
def sc_shutter(lt, d):
    img = BG_ST.copy()
    x0, y0, x1, y1 = OPEN
    img[y0:y1, x0:x1] = BG[y0 + 200:y1 + 200, x0:x1] if y1 + 200 <= 1920 else BG[y0:y1, x0:x1]
    glow(img, 540, 1100, 260, (255, 230, 160), 0.25)
    diya(img, 860, 1160, lt, 1.0)
    p = eio(cl((lt - SHUT_T[0]) / (SHUT_T[1] - SHUT_T[0])))
    sy = y0 + (y1 - y0) * (0.15 + 0.85 * p)
    cv2.rectangle(img, P(x0, y0), P(x1, sy), SHUT, -1)
    for yy in range(y0 + 10, int(sy), 22): cv2.line(img, P(x0, yy), P(x1, yy), SHUT_D, 4, cv2.LINE_AA)
    cv2.rectangle(img, P(x0, sy - 18), P(x1, sy), (70, 80, 88), -1)
    for x in (x0 - 20, x1 + 20): cv2.rectangle(img, P(x - 14, y0), P(x + 14, y1), (90, 96, 104), -1)
    # warm light spill on the pavement while it's still open
    ov = img.copy(); cv2.ellipse(ov, P(540, 1660), (420, 60), 0, 0, 360, (255, 220, 150), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.25 * (1 - p), img, 1 - 0.25 * (1 - p), 0, img)
    hand_y = sy + 10
    pull = lt < SHUT_T[1] + 0.1
    baba(img, 400, 1010, 0.62, lt, legs=True, mood="happy", mouth="smile", look=0.3, blink=blinkf(lt),
         rhand=(500, min(hand_y, 1300)) if pull else None, glasses_off=False)
    amit(img, 700, 1030, 0.6, lt, legs=True, mouth="big", look=-0.3, blink=blinkf(lt, 0.4),
         lhand=(600, min(hand_y, 1300)) if pull else None)
    capf(img, ["Daily closing,", "now easy"], lt, 1.6, 330, 72, hl={"now", "easy"})
    return img

# ======================= timeline =======================
TL = [(sc_hook, 4.3), (sc_count, 5.0), (sc_confused, 3.6), (sc_phone, 4.7), (sc_app, 10.0), (sc_happy, 4.0), (sc_shutter, 4.4)]
# Hinglish voice-over (Kokoro TTS, output/make_vo_reel_04.py): (scene index, local start, file id)
VO_DIR = os.path.join(HERE, "..", "assets", "vo", "reel-04")
VO = [(0, 0.35, "s1"), (1, 0.3, "s2"), (2, 0.2, "s3"), (3, 0.35, "s4"), (4, 0.35, "s5a"), (4, 3.7, "s5b"), (5, 1.3, "s6"), (6, 1.4, "s7")]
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

# ======================= audio: santoor + bansuri over a soft tabla theka, SFX =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(4)
    music = np.zeros(Ln); sfx = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def santoor(f, dur=0.9):   # hammered string: bright partials, slight detune shimmer
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum(h * np.sin(2 * np.pi * f * m * x) for m, h in ((1, 1), (2, .5), (3, .3), (4.02, .15)))
        s += 0.6 * np.sin(2 * np.pi * f * 1.004 * x)
        return s * env(n, 0.001, 0.35)
    def flute(f, dur):
        n = int(dur * SR); x = np.arange(n) / SR
        vib = 0.004 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x / 0.3)
        s = np.sin(2 * np.pi * np.cumsum(f * (1 + vib)) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f * (1 + vib)) / SR)
        br = np.convolve(rng.standard_normal(n), np.ones(20) / 20, "same") * 0.25
        return (s + br) * np.minimum(1, x / 0.08) * np.minimum(1, (dur - x) / 0.12)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def tabla(f, d=0.18, bend=0.4):
        n = int(0.6 * SR); x = np.arange(n) / SR
        ff = f * (1 + bend * np.exp(-x / 0.03)); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.001, d)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    def wood(t0, g=0.4):   # galla "khat-khat"
        for k in range(2):
            add(sfx, tone(180 + 40 * k, 0.12, 0.0005, 0.03, (1, .6, .3)), t0 + k * 0.11, g)
            add(sfx, np.convolve(noise(0.05, 0.01, False), np.ones(12) / 12, "same"), t0 + k * 0.11, g * 0.8)
    def bell(t0, g=0.12):
        n = int(3.0 * SR); x = np.arange(n) / SR
        s = sum(h * np.sin(2 * np.pi * 520 * m * x) * np.exp(-x / (1.4 / m)) for m, h in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .1)))
        add(sfx, s * np.minimum(1, x / 0.002), t0, g)
    S = STARTS
    D = 293.7   # D, raag-ish pentatonic: Sa Re Ga Pa Dha
    sc = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    mel = [0, 2, 3, 2, 4, 3, 2, 1, 0, 1, 2, 4, 3, 2, 1, 0]
    t = 0.0; beat = 0
    while t < MAIN_END:
        bright = t >= S[4]
        B = 60 / (84 if not bright else 100)
        pb = beat % 8
        # theka: dha (low+high) on 1 and 5, na elsewhere, soft
        if pb in (0, 4): add(music, tabla(90, 0.25, 0.6), t, 0.32)
        add(music, tabla(380 if pb % 2 == 0 else 430, 0.08, 0.1), t + (B / 2 if pb % 2 else 0), 0.10 if not bright else 0.14)
        if bright and pb in (2, 6): add(music, tabla(110, 0.15, 0.5), t + B / 2, 0.18)
        # santoor: tremolo arpeggio of the tonic chord, melody note per beat
        note_i = mel[beat % 16]
        f = D * 2 * sc[note_i] * (1 if not bright else 9 / 8)
        add(music, santoor(f), t, 0.07)
        if bright or pb % 2 == 0: add(music, santoor(f * (3 / 2 if note_i < 3 else 1 / 2)), t + B / 2, 0.04)
        # drone
        if pb == 0:
            n = int(B * 8 * SR); x = np.arange(n) / SR
            dr = (np.sin(2 * np.pi * D / 2 * x) + 0.5 * np.sin(2 * np.pi * D * 3 / 4 * x)) * np.minimum(1, x / 0.5) * np.minimum(1, (B * 8 - x) / 0.5)
            add(music, dr, t, 0.05)
        t += B; beat += 1
    # bansuri phrases: soft in the opening, warmer over the app reveal + ending
    for t0, notes in ((S[1] + 0.3, [3, 4, 3, 2]), (S[2] + 0.2, [2, 1, 0]), (S[4] + 0.5, [0, 2, 3, 4, 5]),
                      (S[4] + 6.1, [5, 4, 5]), (S[5] + 1.4, [3, 4, 5, 4]), (S[6] + 1.6, [2, 3, 2, 0])):
        tt0 = t0
        for nn in notes:
            dur = 0.55; add(music, flute(D * 2 * sc[nn] * (9 / 8 if t0 >= S[4] else 1), dur), tt0, 0.06); tt0 += dur * 0.95
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # SFX
    wood(S[0] + G_OPEN, 0.45)
    for t0 in FLICKS: add(sfx, noise(0.06, 0.015), S[1] + t0 + 0.25, 0.1)                    # note flick
    for k in range(int(TL[1][1] + TL[2][1])): add(sfx, tone(2400, 0.02, 0.0005, 0.006, (1,)), S[1] + 0.2 + k, 0.10)  # clock tick
    add(sfx, noise(0.4, 0.12), S[1] + 1.6, 0.06); add(sfx, noise(0.4, 0.12), S[1] + 3.2, 0.06)   # page rustle
    for i, fq in enumerate((1047, 1319, 1568)): add(sfx, tone(fq, 1.0, 0.002, 0.5, (1, .2)), S[3] + 0.05 + i * 0.06, 0.06)  # "aha" chime
    add(sfx, np.convolve(noise(0.6, 0.3, False), np.ones(60) / 60, "same"), S[3] + SLIDE_T, 0.25)  # phone slide
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[4] + T_TYPE, 0.12)
    for k in range(5): add(sfx, tone(1500, 0.05, 0.001, 0.015, (1,)), S[4] + T_TYPE + k * 0.2, 0.08)
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[4] + T_BTN, 0.14)
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.35), S[4] + MEET + i * 0.07, 0.08)  # success
    wood(S[5] + CLOSE_T, 0.45)
    n = int(1.6 * SR); x = np.arange(n) / SR   # shutter rattle
    rat = rng.standard_normal(n) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * x))) * np.minimum(1, x / 0.05) * np.minimum(1, (1.6 - x) / 0.1)
    add(sfx, np.convolve(rat, np.ones(6) / 6, "same"), S[6] + SHUT_T[0], 0.12)
    add(sfx, tone(90, 0.3, 0.001, 0.08, (1, .5)), S[6] + SHUT_T[1], 0.4)
    bell(S[6] + 0.6, 0.1)
    for b in range(1, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.15)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    vo = np.zeros(Ln)
    for si, t0, vid in VO:
        fp = os.path.join(VO_DIR, vid + ".wav")
        if not os.path.exists(fp): continue
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fp, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                           capture_output=True).stdout, np.float32).astype(np.float64)
        raw /= np.max(np.abs(raw)) / 0.95; fd = int(0.015 * SR)
        raw[:fd] *= np.linspace(0, 1, fd); raw[-fd:] *= np.linspace(1, 0, fd)
        add(vo, raw, S[si] + t0)
    e = np.convolve(np.abs(vo), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
    if np.any(e > 1e-4): e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.clip(np.convolve(e, k_, "full")[:Ln], 0, 1)
    bed = np.tanh(music * 1.4 * (1 - 0.62 * e)) * 0.55 + sfx * (1 - 0.4 * e) * 0.75
    mix = np.tanh((vo * 0.92 + bed) * 1.1); mix /= np.max(np.abs(mix)) / 0.89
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
        sheet.save(os.path.join(HERE, "stills_04.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_04.wav"); out = os.path.join(HERE, "reel-04-galla-julla-ka.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part04_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts04.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
