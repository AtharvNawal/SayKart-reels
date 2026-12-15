"""Reel 02 · "संध्याकाळची गर्दी" · Sneha tai + son, Kothrud lane shop, Pune · Rush drafts + Save all bills · Live

Captions carry the story; music + SFX, with the Sarvam Marathi voice-over (assets/vo/reel-02-sarvam.mp3) placed per scene and the music ducked under it.
Usage:
  python3 output/build_reel_02.py stills 1.5,5,9,13,20,27,30.5,33   -> output/stills_02.jpg
  python3 output/build_reel_02.py                                   -> output/reel-02-sandhyakalchi-gardi.mp4
  python3 output/build_reel_02.py --rec path/to/screen.mp4          -> same, with the real app screen recording in the phone (scene 5)
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, FB, FBI, FM, font, text_spr, sticker_spr,
                      blit, pop, eo, eio, back, cl, P, zoom_img, RAYS_N, limb, shake_img, particles_conf)

FPS = 60
REC = sys.argv[sys.argv.index("--rec") + 1] if "--rec" in sys.argv else None

# ======================= new look: dusk, Kothrud lane shop =======================
VIO = (92, 62, 140); VIO_D = (58, 40, 98); PEACH = (250, 170, 120); BULB = (255, 214, 120)
WALL = (232, 196, 150); WOOD = (120, 72, 46); WOOD_L = (150, 98, 62); SHUT = (150, 156, 170); SHUT_D = (118, 124, 140)
CUST = [(226, 84, 70), (40, 150, 120), (230, 150, 30), (70, 110, 200), (180, 80, 160)]   # customer 1..5
DEV_N = ["१", "२", "३", "४", "५"]

def kothrud_draw(d, S):
    rnd = random.Random(7)
    # dusk sky through the open front (peach -> violet)
    for y in range(0, 330):
        q = y / 330
        c = tuple(int(VIO[k] * (1 - q) + PEACH[k] * q) for k in range(3))
        d.rectangle((0, y * S, W * S, (y + 1) * S), fill=c)
    for (x, r) in ((160, 70), (420, 54), (760, 80), (980, 60)):   # far rooftops
        d.rectangle(((x - r) * S, (300 - r) * S, (x + r) * S, 330 * S), fill=VIO_D)
    # half-raised shutter
    d.rectangle((0, 0, W * S, 120 * S), fill=SHUT)
    for y in range(8, 120, 18): d.line((0, y * S, W * S, y * S), fill=SHUT_D, width=3 * S)
    d.rectangle((0, 112 * S, W * S, 132 * S), fill=(90, 96, 110))
    # awning + string lights wire
    d.rectangle((0, 330 * S, W * S, 380 * S), fill=(200, 60, 50))
    for x in range(0, W, 90): d.rectangle((x * S, 330 * S, (x + 45) * S, 380 * S), fill=(245, 236, 220))
    # signboard
    d.rounded_rectangle((90 * S, 400 * S, (W - 90) * S, 560 * S), radius=22 * S, fill=NAVY)
    d.rounded_rectangle((108 * S, 418 * S, (W - 108) * S, 542 * S), radius=16 * S, outline=MUST, width=5 * S)
    d.text((W / 2 * S, 462 * S), "स्नेहा किराणा", font=font(FB, 56 * S), fill=MUST, anchor="mm")
    d.text((W / 2 * S, 516 * S), "कोथरूड · पुणे", font=font(FB, 32 * S), fill=WHITE, anchor="mm")
    # warm wall with shelves
    d.rectangle((0, 560 * S, W * S, 1400 * S), fill=WALL)
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (150, 70, 140), WHITE, (60, 160, 200)]
    for sy in (800, 1060, 1300):
        x = 40
        while x < W - 80:
            c = rnd.choice(cols); w, h = rnd.randint(60, 92), rnd.randint(90, 150)
            if rnd.random() < 0.55:    # packet
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 8) * S, (sy - h * 0.7) * S, (x + w - 8) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            else:                      # jar
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=22 * S, fill=(226, 236, 232))
                d.rounded_rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - 6) * S), radius=16 * S,
                                    fill=rnd.choice([(232, 180, 60), (200, 110, 50), (150, 170, 60), (240, 220, 170)]))
                d.rounded_rectangle(((x + 10) * S, (sy - h - 14) * S, (x + w - 10) * S, (sy - h + 4) * S), radius=6 * S, fill=c)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 22) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 22) * S, W * S, (sy + 32) * S), fill=WOOD)
    # bulb cord
    d.line((540 * S, 560 * S, 540 * S, 610 * S), fill=(40, 30, 30), width=4 * S)
    # counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for x in range(0, W, 180): d.line((x * S, 1440 * S, x * S, H * S), fill=(100, 58, 36), width=4 * S)

BG = L.pil_bg(kothrud_draw, WALL)
def counter(img): img[1400:] = BG[1400:]

def glow(img, x, y, r, col, a):
    ov = img.copy(); cv2.circle(ov, P(x, y), int(r), col, -1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)

LIGHTS = [(x, 352 + 22 * math.sin(x / 90 * math.pi)) for x in range(30, W, 60)]
def decor(img, t, calm=False):
    """string lights on the awning + warm bulb"""
    for i, (x, y) in enumerate(LIGHTS):
        on = 0.6 + 0.4 * math.sin(t * (2.5 if calm else 5) + i * 1.3)
        c = [(255, 220, 120), (255, 150, 120), (170, 230, 255)][i % 3]
        cv2.circle(img, P(x, y), 9, tuple(int(v * (0.6 + 0.4 * on)) for v in c), -1, cv2.LINE_AA)
    glow(img, 540, 640, 120, BULB, 0.18)
    cv2.circle(img, P(540, 635), 30, BULB, -1, cv2.LINE_AA)

def bg_cream():
    bg = np.full((H, W, 3), CREAM, np.uint8)
    for y in range(40, H, 54):
        for x in range(40 + (27 if (y // 54) % 2 else 0), W, 54):
            cv2.circle(bg, (x, y), 2, (232, 224, 204), -1, cv2.LINE_AA)
    return bg
BG_CR = bg_cream()

def bg_dusk():
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        q = y / H; bg[y] = tuple(int(VIO_D[k] * (1 - q) + VIO[k] * q) for k in range(3))
    return bg
BG_DUSK = bg_dusk()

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

def capf(img, lines, lt, t0, y=300, size=70, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), W / 2, y, lt, t0, 0.36, rot, out_t)
def tagf(img, txt, lt, t0, y=250, bg=NAVY, col=WHITE, size=38):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), W / 2, y, lt, t0, 0.3, 0)
def blinkf(t, seed=0): return ((t + seed) % 3.1) < 0.12

# ======================= characters =======================
SK = (206, 146, 104); SK_D = (176, 116, 80); HAIR = (32, 24, 24)
SAREE = (36, 140, 130); SAREE_D = (24, 110, 102); BORDER = MUST

def face(img, X, Y, S, t, mouth, blink, look, skin, brows=(40, 30, 30), mood="neutral"):
    hx = lambda dx: X(dx + look * 16)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(116 * S), int(136 * S)), 0, 0, 360, skin, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        tilt = (8 if mood == "worried" else 0) * sd
        cv2.line(img, P(ex - 22 * S, ey - 38 * S + tilt * S), P(ex + 22 * S, ey - 40 * S - tilt * S), brows, int(8 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, P(hx(sd * 70), Y(42)), int(15 * S), (236, 150, 130), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(10 * S), int(14 * S)), 0, 0, 360, SK_D, -1, cv2.LINE_AA)
    my = Y(76)
    if mouth == "smile":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(32 * S), int(17 * S)), 0, 10, 170, (140, 40, 50), int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(38 * S), int(28 * S)), 0, 0, 180, (140, 34, 45), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(28 * S), int(8 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o":
        cv2.ellipse(img, P(hx(0), my), (int(16 * S), int(22 * S)), 0, 0, 360, (140, 34, 45), -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 14)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(24 * S), int(o * S)), 0, 0, 360, (140, 34, 45), -1, cv2.LINE_AA)
    else:
        cv2.line(img, P(hx(-26), my), P(hx(26), my + 3 * S), (140, 40, 50), int(7 * S), cv2.LINE_AA)
    return hx

def sneha(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, mood="neutral", rhand=None, lhand=None, tuck=0.0):
    """Sneha tai: cotton saree with mustard border + pallu over the shoulder, hair in a bun"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    # bun behind the head
    cv2.circle(img, P(X(look * 16), Y(-150)), int(64 * S), HAIR, -1, cv2.LINE_AA)
    cv2.circle(img, P(X(look * 16 + 40), Y(-185)), int(12 * S), (250, 250, 250), -1, cv2.LINE_AA)   # small white flowers
    cv2.circle(img, P(X(look * 16 + 18), Y(-200)), int(12 * S), (250, 250, 250), -1, cv2.LINE_AA)
    # body: blouse + saree
    body = np.array([P(X(-165), Y(200)), P(X(165), Y(200)), P(X(220), Y(600)), P(X(-220), Y(600))], np.int32)
    cv2.fillPoly(img, [body], SAREE, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(165 * S), int(60 * S)), 0, 180, 360, SAREE, -1, cv2.LINE_AA)
    # pallu: diagonal band from left shoulder to right hip with mustard border
    pal = np.array([P(X(-165), Y(170)), P(X(-60), Y(150)), P(X(220), Y(560)), P(X(140), Y(600))], np.int32)
    cv2.fillPoly(img, [pal], SAREE_D, cv2.LINE_AA)
    cv2.line(img, P(X(-60), Y(150)), P(X(220), Y(560)), BORDER, int(18 * S), cv2.LINE_AA)
    cv2.line(img, P(X(-165), Y(172)), P(X(140), Y(600)), BORDER, int(12 * S), cv2.LINE_AA)
    # neck
    cv2.rectangle(img, P(X(-36), Y(110)), P(X(36), Y(180)), SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(172)), (int(46 * S), int(22 * S)), 0, 0, 180, SK_D, -1, cv2.LINE_AA)
    # mangalsutra-free simple chain
    cv2.ellipse(img, P(X(0), Y(178)), (int(40 * S), int(30 * S)), 0, 0, 180, MUST, int(4 * S), cv2.LINE_AA)
    # arms
    if rhand: limb(img, (X(150), Y(250)), (X(190), Y(420)), rhand, 64 * S, SK); cv2.circle(img, P(*rhand), int(34 * S), SK, -1, cv2.LINE_AA)
    if lhand: limb(img, (X(-150), Y(250)), (X(-190), Y(420)), lhand, 64 * S, SK); cv2.circle(img, P(*lhand), int(34 * S), SK, -1, cv2.LINE_AA)
    hx = face(img, X, Y, S, t, mouth, blink, look, SK, mood=mood)
    # hair: centre parting, pulled back
    cv2.ellipse(img, P(hx(0), Y(-70)), (int(122 * S), int(84 * S)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)
    cv2.line(img, P(hx(0), Y(-150)), P(hx(0), Y(-96)), (90, 60, 50), int(4 * S), cv2.LINE_AA)
    if tuck > 0:   # loose strand being tucked back
        sx = hx(100 + 20 * tuck); cv2.line(img, P(hx(80), Y(-90)), P(sx, Y(40 - 60 * tuck)), HAIR, int(6 * S), cv2.LINE_AA)
    cv2.circle(img, P(hx(0), Y(-48)), int(9 * S), RED, -1, cv2.LINE_AA)   # bindi
    for sd in (-1, 1): cv2.circle(img, P(hx(sd * 116), Y(40)), int(11 * S), MUST, -1, cv2.LINE_AA)
    if mood == "worried":
        L.teardrop(img, hx(110), Y(-60 + 40 * ((t * 1.2) % 1)), 12 * S, (120, 190, 240))

HOOD = (150, 40, 50); HOOD_D = (120, 30, 40)
def son(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, rhand=None, lhand=None, carry=None):
    """16-year-old son in a maroon school hoodie"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-160), Y(200)), P(X(160), Y(200)), P(X(205), Y(600)), P(X(-205), Y(600))], np.int32)
    cv2.fillPoly(img, [body], HOOD, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(160 * S), int(60 * S)), 0, 180, 360, HOOD, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(165)), (int(120 * S), int(50 * S)), 0, 0, 360, HOOD_D, -1, cv2.LINE_AA)   # hood around neck
    for sd in (-1, 1): cv2.line(img, P(X(sd * 30), Y(200)), P(X(sd * 36), Y(300)), WHITE, int(6 * S), cv2.LINE_AA)  # strings
    rr(img, X(-60), Y(330), X(60), Y(380), 10 * S, (250, 230, 200))   # school badge
    blit(img, text_spr("SCHOOL", FB, max(8, int(22 * S)), HOOD_D), X(0), Y(355))
    if rhand: limb(img, (X(150), Y(250)), (X(190), Y(420)), rhand, 66 * S, HOOD); cv2.circle(img, P(*rhand), int(32 * S), SK, -1, cv2.LINE_AA)
    if lhand: limb(img, (X(-150), Y(250)), (X(-190), Y(420)), lhand, 66 * S, HOOD); cv2.circle(img, P(*lhand), int(32 * S), SK, -1, cv2.LINE_AA)
    if carry is not None:   # carrying a packet in front
        cv2.circle(img, P(X(-60), Y(430)), int(32 * S), SK, -1, cv2.LINE_AA); cv2.circle(img, P(X(60), Y(430)), int(32 * S), SK, -1, cv2.LINE_AA)
        rr(img, X(-70), Y(300), X(70), Y(440), 12 * S, carry)
        rr(img, X(-50), Y(340), X(50), Y(380), 6 * S, (252, 246, 230))
    hx = face(img, X, Y, S * 0.95, t, mouth, blink, look, (212, 156, 112))
    # short messy hair
    cv2.ellipse(img, P(hx(0), Y(-78)), (int(118 * S), int(76 * S)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)
    for k in range(5):
        cv2.ellipse(img, P(hx(-70 + k * 34), Y(-112)), (int(28 * S), int(22 * S)), -20, 0, 360, HAIR, -1, cv2.LINE_AA)

def customer(img, i, cx, cy, s=1.0, t=0, bob=0.0, bag=False):
    """simple silhouette, back to camera, one colour each, numbered"""
    col = CUST[i]; d = tuple(int(c * 0.78) for c in col); S = s
    y = cy - abs(math.sin(t * 6 + i)) * 10 * bob
    cv2.ellipse(img, P(cx, y + 300 * S), (int(150 * S), int(260 * S)), 0, 180, 360, col, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(cx - 150 * S, y + 300 * S), P(cx + 150 * S, y + 600 * S), col, -1)
    cv2.circle(img, P(cx, y), int(82 * S), d, -1, cv2.LINE_AA)
    if bag:
        cv2.ellipse(img, P(cx + 150 * S, y + 300 * S), (int(30 * S), int(34 * S)), 0, 180, 360, (240, 236, 226), int(8 * S), cv2.LINE_AA)
        rr(img, cx + 105 * S, y + 300 * S, cx + 195 * S, y + 420 * S, 12 * S, (240, 236, 226))
    cv2.circle(img, P(cx, y + 200 * S), int(44 * S), WHITE, -1, cv2.LINE_AA)
    blit(img, text_spr(DEV_N[i], FB, int(52 * S), col), cx, y + 204 * S)

CX = [130, 330, 540, 750, 950]
def crowd(img, lt, enter=None, leave=None, bob=1.0, bag=False, ticks=None):
    for i in (0, 4, 1, 3, 2):
        x, y = CX[i], 1560 + (40 if i in (0, 4) else 0) + (-30 if i == 2 else 0)
        if enter is not None:
            q = eo((lt - enter - i * 0.18) / 0.45)
            if q <= 0: continue
            x += (1 - q) * (-700 if i < 2 else 700 if i > 2 else 0); y += (1 - q) * (600 if i == 2 else 0)
        if leave is not None:
            q = eio((lt - leave - i * 0.35) / 0.5)
            if q >= 1: continue
            x += q * (-900 if i < 2 else 900); y += q * 120
        customer(img, i, x, y, 0.82, lt, bob, bag)
        if ticks is not None: tick(img, x, y - 120, 38, (lt - ticks - i * 0.35) / 0.25)

# ======================= props: phone + bill chips =======================
PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, CREAM)
    rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))
    return int(x0), int(y0), int(x1), int(y1)

# what each customer called out (items only, no prices)
LISTS = [["साखर 1 kg", "चहा पावडर"], ["तेल 1 L", "पोहे"], ["दूध 2", "ब्रेड"], ["बिस्किट", "साबण"], ["तांदूळ 5 kg", "डाळ"]]

def chips(img, x0, x1, y, active, done=None, sc=1.0):
    n = 5; gap = (x1 - x0) / n
    for i in range(n):
        cx = x0 + gap * (i + 0.5); r = 40 * sc * (1.18 if i == active else 1.0)
        if i == active: cv2.circle(img, P(cx, y), int(r + 8 * sc), NAVY, -1, cv2.LINE_AA)
        cv2.circle(img, P(cx, y), int(r), CUST[i], -1, cv2.LINE_AA)
        if done is not None and done[i] > 0: tick(img, cx + 28 * sc, y - 28 * sc, 20 * sc, done[i])
        blit(img, text_spr(DEV_N[i], FB, int(40 * sc), WHITE), cx, y + 2)

def bill_rows(img, x0, x1, y, i, a=1.0, sc=1.0):
    rr(img, x0, y, x1, y + 70 * sc, 18 * sc, CUST[i])
    blit(img, text_spr("बिल " + DEV_N[i] + " · उघडं", FB, int(36 * sc), WHITE), (x0 + x1) / 2, y + 35 * sc, 1, a)
    for k, it in enumerate(LISTS[i]):
        yy = y + 110 * sc + k * 100 * sc
        rr(img, x0, yy, x1, yy + 80 * sc, 18 * sc, WHITE)
        blit(img, text_spr(it, FB, int(36 * sc), NAVY), x0 + 30 * sc + text_spr(it, FB, int(36 * sc), NAVY).shape[1] / 2, yy + 40 * sc, 1, a)
        cv2.circle(img, P(x1 - 46 * sc, yy + 40 * sc), int(18 * sc), CUST[i], -1, cv2.LINE_AA)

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

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["संध्याकाळची गर्दी!"], 92, FB, NAVY, MUST, None, (56, 30), 40)

def shop_base(lt, mouth="smile", mood="neutral", look=0.0, calm=False, **kw):
    img = BG.copy(); decor(img, lt, calm)
    sneha(img, 540, 1010, 0.92, lt, mouth=mouth, mood=mood, look=look, blink=blinkf(lt), **kw)
    return img

def sc_rush(lt, d):
    img = shop_base(lt, mouth="o" if lt > 0.6 else "smile", look=0.3 * math.sin(lt * 3))
    counter(img)
    crowd(img, lt, enter=0.05)
    pop(img, HOOK, W / 2, 740, lt, 0.55, 0.38, -3)
    tagf(img, "पुणे · कोथरूड", lt, 1.0, 880)
    return img

BUBS = [sticker_spr([LISTS[i][0]], 46, FB, WHITE, CUST[i], None, (26, 14), 24) for i in range(5)]
BUB_XY = [(190, 1130), (420, 1250), (650, 1130), (870, 1250), (560, 1370)]
def sc_five(lt, d):
    img = shop_base(lt, mouth="o", look=0.5 * math.sin(lt * 4))
    # son pulls packets from the shelf (right)
    q = eo((lt - 0.6) / 0.5)
    son(img, 1180 - 260 * q, 1060, 0.62, lt, mouth="smile", blink=blinkf(lt, 0.7), look=-0.6,
        carry=CUST[int(lt * 1.2) % 5] if lt > 1.2 else None)
    counter(img)
    crowd(img, lt, bob=1.0)
    for i in range(5):
        pop(img, BUBS[i], *BUB_XY[i], lt, 0.3 + i * 0.32, 0.3, (-6, 5, -3, 6, -4)[i])
    capf(img, ["एकाच वेळी ५ ग्राहक!"], lt, 0.1, 300, 74, hl={"५", "ग्राहक!"})
    return img

def clock(img, cx, cy, r, t):
    cv2.circle(img, P(cx, cy), int(r + 10), NAVY, -1, cv2.LINE_AA); cv2.circle(img, P(cx, cy), int(r), WHITE, -1, cv2.LINE_AA)
    for k in range(12):
        a = k * math.pi / 6; cv2.circle(img, P(cx + 0.82 * r * math.cos(a), cy + 0.82 * r * math.sin(a)), 5, NAVY, -1, cv2.LINE_AA)
    a = -math.pi / 2 + int(t * 2) * math.pi / 15
    cv2.line(img, P(cx, cy), P(cx + 0.72 * r * math.cos(a), cy + 0.72 * r * math.sin(a)), RED, 8, cv2.LINE_AA)
    cv2.line(img, P(cx, cy), P(cx + 0.45 * r * math.cos(a / 12 - 1), cy + 0.45 * r * math.sin(a / 12 - 1)), NAVY, 10, cv2.LINE_AA)

def sc_wait(lt, d):
    img = BG_CR.copy()
    sneha(img, 540, 1080, 1.0, lt, mouth="flat", mood="worried", look=-0.3, blink=blinkf(lt))
    # thought bubble: one long bill
    for k, (x, y, r) in enumerate(((680, 860, 18), (730, 790, 28))):
        if lt > 0.2 + k * 0.1: cv2.circle(img, P(x, y), r, WHITE, -1, cv2.LINE_AA)
    if lt > 0.4:
        q = back((lt - 0.4) / 0.35)
        bx, by = 790, 560
        ov = img.copy(); cv2.ellipse(ov, P(bx, by), (int(230 * q), int(190 * q)), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
        img = ov
        if q > 0.9:
            rr(img, bx - 110, by - 150, bx + 110, by + 150, 14, (252, 246, 228))
            off = (lt * 60) % 34
            for k in range(10):
                yy = by - 140 + k * 34 - off
                if by - 140 < yy < by + 140:
                    cv2.line(img, P(bx - 90, yy), P(bx + 40 + 30 * math.sin(k * 2.1), yy), (60, 70, 140), 4, cv2.LINE_AA)
            blit(img, text_spr("बिल १", FB, 34, CUST[0]), bx, by - 175)
    clock(img, 220, 640, 100, lt)
    # four other customers tapping feet
    for j, i in enumerate((1, 2, 3, 4)):
        x = 180 + j * 240; up = max(0, math.sin(lt * 12 + j * 1.6)) * 26
        cv2.rectangle(img, P(x - 50, 1660), P(x + 50, 1900), CUST[i], -1)
        cv2.ellipse(img, P(x + 20, 1660 - up), (70, 30), -8 * (up / 26), 0, 360, INK, -1, cv2.LINE_AA)
        cv2.circle(img, P(x, 1780), 34, WHITE, -1, cv2.LINE_AA); blit(img, text_spr(DEV_N[i], FB, 40, CUST[i]), x, 1782)
    capf(img, ["एक बिल संपेपर्यंत", "बाकीचे थांबणार?"], lt, 0.15, 280, 66, hl={"थांबणार?"})
    return img

CH_T0, CH_GAP = 0.7, 0.75
def sc_chips(lt, d):
    img = L.rays(RAYS_N, lt, 8)
    cx, cy = 540, 1140
    x0, y0, x1, y1 = phone_frame(img, cx, cy, 0.95)
    rr(img, x0 + 26, y0 + 70, x1 - 26, y0 + 170, 28, NAVY)
    blit(img, text_spr("बिलं", FB, 42, WHITE), (x0 + x1) / 2, y0 + 120)
    n_open = int(cl((lt - 0.2) / 0.12, 0, 5)) if lt > 0.2 else 0
    active = int(cl((lt - CH_T0) / CH_GAP, 0, 4))
    if n_open:
        sub = img.copy(); chips(sub, x0 + 20, x1 - 20, y0 + 250, active)
        gap = (x1 - x0 - 40) / 5
        m = np.zeros(img.shape[:2], bool); m[:, :int(x0 + 20 + gap * n_open)] = True
        img[m] = sub[m]
        bill_rows(img, x0 + 40, x1 - 40, y0 + 340, active)
    # finger tapping each chip
    if lt > CH_T0 - 0.2:
        gap = (x1 - x0 - 40) / 5; fx = x0 + 20 + gap * (active + 0.5)
        ph = (lt - CH_T0) % CH_GAP; press = 1 - cl(ph / 0.15)
        cv2.circle(img, P(fx + 26, y0 + 196 - 26 * (1 - press)), 34, (206, 146, 104), -1, cv2.LINE_AA)
        if ph < 0.25: cv2.circle(img, P(fx, y0 + 250), int(50 + 120 * ph), WHITE, 4, cv2.LINE_AA)
    capf(img, ["प्रत्येकाचं बिल", "उघडं राहतं"], lt, 0.12, 260, 70, hl={"उघडं"})
    return img

SAVE_T = 4.7   # = VO line 5 offset (0.35) + where "सेव्ह ऑल" starts inside the line (4.35)
def sc_saveall(lt, d):
    img = BG_DUSK.copy(); decor(img, lt)
    cx, cy = 600, 1130
    x0, y0, x1, y1 = phone_frame(img, cx, cy, 0.95)
    rf = rec_frames()
    if rf:   # real screen recording inside the phone
        fr, fps = rf
        f = fr[min(int(lt * fps), len(fr) - 1)]
        sw, sh = x1 - x0, y1 - y0; fh, fw = f.shape[:2]; sc = max(sw / fw, sh / fh)
        f2 = cv2.resize(f, (int(fw * sc) + 1, int(fh * sc) + 1), interpolation=cv2.INTER_AREA)
        oy, ox = (f2.shape[0] - sh) // 2, (f2.shape[1] - sw) // 2
        mask = np.zeros((sh, sw), np.uint8); rr(mask, 0, 0, sw - 1, sh - 1, 56, 255)
        roi = img[y0:y1, x0:x1]; roi[mask > 0] = f2[oy:oy + sh, ox:ox + sw][mask > 0]
    else:
        rr(img, x0 + 26, y0 + 70, x1 - 26, y0 + 170, 28, NAVY)
        blit(img, text_spr("बिलं", FB, 42, WHITE), (x0 + x1) / 2, y0 + 120)
        active = int((lt * 1.4) % 5) if lt < SAVE_T else -1
        done = [cl((lt - SAVE_T - 0.25 - i * 0.12) / 0.25) for i in range(5)]
        chips(img, x0 + 20, x1 - 20, y0 + 250, active, done)
        if lt < SAVE_T + 0.3:
            bill_rows(img, x0 + 40, x1 - 40, y0 + 340, max(active, 0))
        else:
            q = eo((lt - SAVE_T - 0.3) / 0.4)
            for i in range(5):
                yy = y0 + 350 + i * 96
                rr(img, x0 + 40 + (1 - q) * 300, yy, x1 - 40, yy + 80, 18, WHITE)
                blit(img, text_spr("बिल " + DEV_N[i], FB, 36, CUST[i]), x0 + 140 + (1 - q) * 300, yy + 40, 1, q)
                tick(img, x1 - 90, yy + 40, 26, (lt - SAVE_T - 0.5 - i * 0.12) / 0.25)
        # Save all button
        press = SAVE_T - 0.12 < lt < SAVE_T + 0.12
        by = y1 - 120
        rr(img, x0 + 40, by - 60 + (6 if press else 0), x1 - 40, by + 60, 34, GREEN if lt >= SAVE_T else MUST)
        blit(img, text_spr("Save all", FB, 52, WHITE if lt >= SAVE_T else NAVY), (x0 + x1) / 2, by + (3 if press else 0),
             1.0 + (0.06 * math.sin(lt * 8) if lt < SAVE_T else 0))
        if SAVE_T - 0.7 < lt < SAVE_T + 0.1:   # finger comes in
            q = eo((lt - SAVE_T + 0.7) / 0.6)
            cv2.circle(img, P((x0 + x1) / 2 + 60, by + 220 - 200 * q), 46, (206, 146, 104), -1, cv2.LINE_AA)
        if SAVE_T < lt < SAVE_T + 0.5:
            cv2.circle(img, P((x0 + x1) / 2, by), int(60 + 400 * (lt - SAVE_T)), WHITE, 5, cv2.LINE_AA)
    # son packing bags at the side
    son(img, 140, 1500, 0.5, lt, mouth="smile", blink=blinkf(lt, 0.4), look=0.6, carry=CUST[int(lt * 0.8) % 5])
    if lt > SAVE_T + 0.2: particles_conf(img, lt, SAVE_T + 0.2, 40, 3)
    capf(img, ["बिलं उघडी…"], lt, 0.12, 250, 70)
    capf(img, ["मग एकदम Save all"], lt, SAVE_T - 0.6, 390, 70, hl={"Save", "all"}, rot=2, bg=WHITE)
    return img

def sc_done(lt, d):
    hf = 1.6   # high-five moment
    q = eio(cl((lt - hf + 0.5) / 0.5)) * (1 - eio(cl((lt - hf - 0.6) / 0.4)))
    img = BG.copy(); decor(img, lt)
    son(img, 860, 1080, 0.72, lt, mouth="big" if q > 0.3 else "smile", blink=blinkf(lt, 0.6), look=-0.5,
        lhand=(720 - 60 * q, 1380 - 560 * q))
    sneha(img, 450, 1010, 0.92, lt, mouth="big" if q > 0.3 else "smile", blink=blinkf(lt), look=0.4,
          rhand=(620 + 35 * q, 1340 - 520 * q), tuck=cl((lt - 2.6) / 0.5))
    if q > 0.85:
        for k in range(8):
            a = k * math.pi / 4; cx_, cy_ = 657, 800
            cv2.line(img, P(cx_ + 60 * math.cos(a), cy_ + 60 * math.sin(a)), P(cx_ + 100 * math.cos(a), cy_ + 100 * math.sin(a)), MUST, 8, cv2.LINE_AA)
    counter(img)
    crowd(img, lt, leave=0.4, bob=0.4, bag=True, ticks=0.1)
    capf(img, ["गर्दी संपली,", "बिलं सगळी जागेवर"], lt, 0.15, 290, 68, hl={"जागेवर"})
    return img

def sc_calm(lt, d):
    img = shop_base(lt, mouth="smile", calm=True, tuck=0.0)
    counter(img)
    glow(img, 540, 640, 260, BULB, 0.08)
    capf(img, ["गर्दी कितीही असो,", "बिलिंग थांबत नाही"], lt, 0.15, 1640, 66, hl={"थांबत", "नाही"}, rot=-1.5, bg=WHITE)
    return img

# ======================= timeline =======================
TL = [(sc_rush, 2.6), (sc_five, 4.6), (sc_wait, 3.8), (sc_chips, 5.0), (sc_saveall, 7.4), (sc_done, 4.0), (sc_calm, 3.4)]
# Sarvam voice-over: one line per scene, (start, end) in the mp3; natural pauses inside a line are kept.
VO_FILE = os.path.join(HERE, "..", "assets", "vo", "reel-02-sarvam.mp3")
VO_LINES = [(0.06, 1.16), (1.77, 5.62), (6.18, 8.77), (9.36, 13.06), (13.60, 18.72), (19.27, 21.60), (22.15, 24.65)]
VO_OFF = [0.45, 0.25, 0.3, 0.3, 0.35, 0.3, 0.2]   # line starts this long after its scene starts
VO_PAD = 0.05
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

# ======================= audio: dhol/tasha build, light groove after Save all, SFX, no voice =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(2)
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
    def drum(f, d=0.14, bend=0.8):
        n = int(0.5 * SR); x = np.arange(n) / SR
        ff = f * (1 + bend * np.exp(-x / 0.02)); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.001, d)
    def tasha(g=1.0):   # bright crack
        return (noise(0.12, 0.03) * 0.8 + drum(520, 0.04, 0.3)[:int(0.12 * SR)] * 0.4) * g
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    def bell(t0, g=0.08):
        for f, gg in ((2093, 1), (2637, 0.6), (3136, 0.4)): add(sfx, tone(f, 1.0, 0.001, 0.35, (1, .2)), t0, g * gg)
    S = STARTS
    BPM = 116; B = 60 / BPM
    prog = [[146.8, 174.6, 220.0], [130.8, 164.8, 196.0], [116.5, 146.8, 174.6], [130.8, 164.8, 196.0]]
    save_abs = S[4] + SAVE_T
    t = 0.0; beat = 0
    while t < MAIN_END:
        pb = beat % 4; bar = (beat // 4) % 4
        build = cl(t / S[3]) if t < S[3] else 1.0
        light = t >= save_abs
        if pb == 0:
            n = int(4 * B * SR); x = np.arange(n) / SR
            add(music, np.sin(2 * np.pi * prog[bar][0] / 2 * x) * np.minimum(1, x / 0.02) * np.exp(-x / 1.2), t, 0.2)
            for f in prog[bar]: add(music, tone(f, 4 * B, 0.05, 1.4, (1, .3, .15)), t, 0.035)
        if not light:
            add(music, drum(85, 0.2), t, 0.34 if pb in (0, 2) else 0.18)            # dhol bass
            add(music, drum(220, 0.08, 0.5), t + B / 2, 0.12)                      # dhol treble
            if t > 1.0: add(music, tasha(), t + B * 0.75, 0.05 + 0.1 * build)
            if build > 0.5: add(music, tasha(), t + B * 0.25, 0.08 * build)
            if S[2] < t < S[3] and pb == 3:                                          # roll before the reveal
                for k in range(4): add(music, tasha(), t + k * B / 4, 0.07)
        else:
            add(music, drum(90, 0.16), t, 0.22 if pb == 0 else 0.1)
            add(music, noise(0.05, 0.015), t + B / 2, 0.05)
            mel = [587.3, 659.3, 784.0, 880.0, 784.0, 659.3, 587.3, 659.3]
            add(music, tone(mel[beat % 8], 0.45, 0.01, 0.22, (1, .3, .1)), t, 0.05)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # shop bell x5 as customers walk in + murmur
    for i in range(5): bell(S[0] + 0.1 + i * 0.18, 0.07)
    mur = np.convolve(rng.standard_normal(int(6.5 * SR)), np.ones(60) / 60, "same")
    mur *= np.sin(np.linspace(0, np.pi, len(mur))) * (1 + 0.5 * np.sin(np.linspace(0, 40, len(mur))))
    add(sfx, mur, S[0] + 0.4, 0.3)
    for i in range(5): add(sfx, tone(880 + i * 90, 0.15, 0.001, 0.04, (1, .3)), S[1] + 0.3 + i * 0.32, 0.08)
    # clock tick
    for k in np.arange(0.0, TL[2][1], 0.5): add(sfx, noise(0.03, 0.005), S[2] + k, 0.25)
    # chip taps
    for k in range(5): add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[3] + CH_T0 + k * CH_GAP, 0.14)
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), save_abs, 0.16)
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.9, 0.002, 0.3), save_abs + i * 0.07, 0.08)
    for i in range(5): add(sfx, tone(1568 + i * 120, 0.2, 0.002, 0.06), save_abs + 0.5 + i * 0.12, 0.06)
    # scene 6: five quick ticks, high-five clap
    for i in range(5): add(sfx, tone(1760, 0.15, 0.001, 0.05), S[5] + 0.2 + i * 0.35, 0.06)
    add(sfx, noise(0.12, 0.03, False), S[5] + 1.6, 0.4)
    for b in range(1, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.16)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    vo = np.zeros(Ln)
    if os.path.exists(VO_FILE):
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", VO_FILE, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                           capture_output=True).stdout, np.float32).astype(np.float64)
        raw /= np.max(np.abs(raw)) / 0.95
        for i, (a, b) in enumerate(VO_LINES):
            seg = raw[max(0, int((a - VO_PAD) * SR)):int((b + VO_PAD) * SR)].copy(); fd = int(0.015 * SR)
            seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
            add(vo, seg, S[i] + VO_OFF[i])
    e = np.convolve(np.abs(vo), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
    if np.any(e > 1e-4): e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.clip(np.convolve(e, k_, "full")[:Ln], 0, 1)
    bed = np.tanh(music * 1.3 * (1 - 0.62 * e)) * 0.55 + sfx * (1 - 0.4 * e) * 0.75
    mix = np.tanh((vo * 0.92 + bed) * 1.1); mix /= np.max(np.abs(mix)) / 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        sheet = Image.new("RGB", (360 * 4, 640 * ((len(ts) + 3) // 4)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((360, 640)), ((i % 4) * 360, (i // 4) * 640))
        sheet.save(os.path.join(HERE, "stills_02.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    wav = os.path.join(HERE, "mix_02.wav"); out = os.path.join(HERE, "reel-02-sandhyakalchi-gardi.mp4")
    make_audio(wav)
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", out], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("done", N, out)
