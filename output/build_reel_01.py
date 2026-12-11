"""Reel 01 · "खाता का क्या होगा?" · Rafiq bhai, Indore old market · Import your books (photo -> records) · Live

Usage:
  python3 output/build_reel_01.py stills 1.0,5.0,10.0      -> output/stills_01.jpg
  python3 output/build_reel_01.py                          -> output/reel-01-khata-ka-kya-hoga.mp4
  python3 output/build_reel_01.py --rec path/to/screen.mp4 -> same, with the real app screen recording inside the phone in scene 5
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, SKIN, SKIN_D, FB, FBI, FM, font, text_spr,
                      sticker_spr, blit, pop, eo, eio, back, cl, P, zoom_img, rays, RAYS_M, RAYS_N, uncle, shake_img,
                      particles_conf, khata)

FPS = 60
REC = None
if "--rec" in sys.argv:
    REC = sys.argv[sys.argv.index("--rec") + 1]

# ======================= new look: Indore old-market shop =======================
TEAL = (38, 120, 128); TEAL_D = (26, 92, 100); WOOD = (128, 78, 44); WOOD_L = (160, 104, 62)
BRASS = (205, 160, 60); BRASS_D = (160, 118, 34); SACK = (214, 186, 140); SACK_D = (180, 150, 104)
BEARD = (208, 208, 206); BEARD_D = (176, 176, 174)

def indore_draw(d, S):
    rnd = random.Random(11)
    # lime-washed teal wall with worn patches
    d.rectangle((0, 0, W * S, 1400 * S), fill=TEAL)
    for _ in range(26):
        x, y, r = rnd.randint(0, W), rnd.randint(260, 1300), rnd.randint(30, 90)
        d.ellipse(((x - r) * S, (y - r * 0.6) * S, (x + r) * S, (y + r * 0.6) * S), fill=(46, 132, 140))
    # signboard
    d.rounded_rectangle((90 * S, 40 * S, (W - 90) * S, 230 * S), radius=22 * S, fill=MUST)
    d.rounded_rectangle((110 * S, 60 * S, (W - 110) * S, 210 * S), radius=16 * S, outline=NAVY, width=6 * S)
    d.text((W / 2 * S, 120 * S), "RAFIQ GENERAL STORE", font=font(FB, 58 * S), fill=NAVY, anchor="mm")
    d.text((W / 2 * S, 182 * S), "पुराना बाज़ार · इंदौर", font=font(FB, 38 * S), fill=NAVY, anchor="mm")
    # tube light
    d.rounded_rectangle((330 * S, 268 * S, 750 * S, 292 * S), radius=12 * S, fill=(250, 252, 240))
    # wooden shelves with tins and jars
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (150, 70, 140), WHITE]
    for sy in (560, 820):
        x = 60
        while x < W - 90:
            c = rnd.choice(cols); kind = rnd.random()
            if kind < 0.5:   # tin
                w, h = rnd.randint(70, 96), rnd.randint(100, 150)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=10 * S, fill=c)
                d.rectangle((x * S, (sy - h * 0.6) * S, (x + w) * S, (sy - h * 0.4) * S), fill=(250, 244, 228))
            else:            # glass jar with lentils
                w, h = rnd.randint(78, 96), rnd.randint(110, 140)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=24 * S, fill=(214, 232, 230))
                d.rounded_rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - 6) * S), radius=18 * S,
                                    fill=rnd.choice([(232, 180, 60), (200, 110, 50), (150, 170, 60), (230, 210, 150)]))
                d.rounded_rectangle(((x + 10) * S, (sy - h - 16) * S, (x + w - 10) * S, (sy - h + 4) * S), radius=6 * S, fill=BRASS)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 24) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 24) * S, W * S, (sy + 34) * S), fill=WOOD)
    # grain sacks on the floor line
    for i, x in enumerate((70, 300, 800)):
        d.rounded_rectangle((x * S, 1150 * S, (x + 210) * S, 1400 * S), radius=50 * S, fill=SACK)
        d.ellipse(((x + 20) * S, 1120 * S, (x + 190) * S, 1190 * S), fill=SACK_D)
        d.ellipse(((x + 40) * S, 1128 * S, (x + 170) * S, 1178 * S), fill=rnd.choice([(240, 220, 160), (200, 120, 60), (250, 245, 235)]))
    # counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for x in range(0, W, 160): d.line((x * S, 1440 * S, x * S, H * S), fill=(108, 64, 36), width=4 * S)
    # brass scale on the counter (right)
    bx, by = 880, 1395
    d.rectangle(((bx - 8) * S, (by - 200) * S, (bx + 8) * S, by * S), fill=BRASS_D)
    d.rectangle(((bx - 120) * S, (by - 206) * S, (bx + 120) * S, (by - 194) * S), fill=BRASS_D)
    for sd in (-1, 1):
        px = bx + sd * 110
        d.line((px * S, (by - 200) * S, (px - 40) * S, (by - 110) * S), fill=BRASS_D, width=3 * S)
        d.line((px * S, (by - 200) * S, (px + 40) * S, (by - 110) * S), fill=BRASS_D, width=3 * S)
        d.chord(((px - 60) * S, (by - 140) * S, (px + 60) * S, (by - 80) * S), 0, 180, fill=BRASS)
    d.rounded_rectangle(((bx - 50) * S, (by - 14) * S, (bx + 50) * S, by * S), radius=6 * S, fill=BRASS_D)

BG = L.pil_bg(indore_draw, TEAL)
def counter(img): img[1400:] = BG[1400:]

def bg_cream():
    bg = np.full((H, W, 3), CREAM, np.uint8)
    for y in range(40, H, 54):
        for x in range(40 + (27 if (y // 54) % 2 else 0), W, 54):
            cv2.circle(bg, (x, y), 2, (232, 224, 204), -1, cv2.LINE_AA)
    return bg
BG_CR = bg_cream()

# ======================= Rafiq bhai: uncle + grey beard + glasses on a cord =======================
def rafiq(img, cx, cy, s=1.0, t=0, mood="neutral", look=0.0, mouth="smile", blink=False, glasses_off=False, **kw):
    S = s
    uncle(img, cx, cy, s, t, mood=mood, look=look, mouth="none", blink=blink, glasses_off=glasses_off, **kw)
    def X(dx): return cx + dx * S
    def Y(dy): return cy + dy * S
    def HX(dx): return cx + (dx + look * 18) * S
    # beard: sideburns + full lower face
    for sd in (-1, 1):
        cv2.ellipse(img, P(HX(sd * 112), Y(20)), (int(26 * S), int(70 * S)), 0, 0, 360, BEARD, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(HX(0), Y(56)), (int(126 * S), int(150 * S)), 0, 0, 180, BEARD, -1, cv2.LINE_AA)
    rnd = random.Random(2)
    for k in range(16):
        a = math.radians(20 + k * 9.4)
        x0, y0 = HX(0) + 100 * S * math.cos(a), Y(70) + 110 * S * math.sin(a)
        cv2.line(img, P(x0, y0), P(x0 + 6 * S * math.cos(a), y0 + 22 * S * math.sin(a)), BEARD_D, int(4 * S), cv2.LINE_AA)
    # mouth on top of the beard
    my = Y(98)
    if mouth == "smile":
        cv2.ellipse(img, P(HX(0), my - 6 * S), (int(36 * S), int(18 * S)), 0, 10, 170, (110, 40, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(HX(0), my - 4 * S), (int(42 * S), int(30 * S)), 0, 0, 180, (110, 30, 35), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(HX(0), my - 2 * S), (int(32 * S), int(9 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o":
        cv2.ellipse(img, P(HX(0), my + 4 * S), (int(18 * S), int(24 * S)), 0, 0, 360, (110, 30, 35), -1, cv2.LINE_AA)
    elif mouth == "wavy":
        pts = [P(HX(-32 + k * 5.3), my + 5 * S * math.sin(k * 1.3 + t * 10)) for k in range(13)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, (110, 40, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "flat":
        cv2.line(img, P(HX(-28), my), P(HX(28), my + 4 * S), (110, 40, 40), int(7 * S), cv2.LINE_AA)
    # moustache (lighter than beard)
    for sd in (-1, 1):
        cv2.ellipse(img, P(HX(sd * 30), Y(64)), (int(42 * S), int(17 * S)), sd * -14, 0, 360, (238, 238, 236), -1, cv2.LINE_AA)
    # glasses cord
    ey = Y(-14); cord = (60, 50, 50)
    if not glasses_off:
        for sd in (-1, 1):
            pts = [P(HX(sd * 90), ey), P(X(sd * 140), Y(60)), P(X(sd * 120), Y(150)), P(X(sd * 60), Y(186))]
            cv2.polylines(img, [np.array(pts, np.int32)], False, cord, max(1, int(4 * S)), cv2.LINE_AA)
    else:   # glasses hanging on the chest
        gy = Y(290)
        for sd in (-1, 1):
            cv2.polylines(img, [np.array([P(X(sd * 60), Y(180)), P(X(sd * 70), Y(240)), P(X(sd * 64), gy)], np.int32)], False, cord, max(1, int(4 * S)), cv2.LINE_AA)
            cv2.circle(img, P(X(sd * 34), gy + 6 * S), int(28 * S), (45, 40, 40), int(5 * S), cv2.LINE_AA)
        cv2.line(img, P(X(-8), gy), P(X(8), gy), (45, 40, 40), int(5 * S), cv2.LINE_AA)

def blinkf(t, seed=0): return ((t + seed) % 2.9) < 0.12

# ======================= helpers =======================
def capf(img, lines, lt, t0, y=380, size=66, hl=None, rot=-2.0, bg=WHITE, col=NAVY, out_t=None):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), W / 2, y, lt, t0, 0.36, rot, out_t)
def tagf(img, txt, lt, t0, y=250, bg=NAVY, col=WHITE, size=40):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), W / 2, y, lt, t0, 0.3, 0)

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

def closed_khata(img, cx, cy, s=1.0, rot=0.0):
    w, h = int(420 * s), int(560 * s)
    spr = np.zeros((h + 20, w + 40, 4), np.uint8)
    for k in range(5, 0, -1):   # page block
        cv2.rectangle(spr, (14 + k * 3, 6 + k * 2), (w + 4 + k * 3, h + k * 2), (245, 236, 212, 255), -1)
    cv2.rectangle(spr, (10, 4), (w, h), (150, 28, 28, 255), -1)
    cv2.rectangle(spr, (10, 4), (40, h), (110, 18, 18, 255), -1)
    cv2.rectangle(spr, (90, int(h * 0.3)), (w - 50, int(h * 0.48)), (245, 225, 170, 255), -1)
    lab = text_spr("खाता", FB, int(64 * s), (150, 28, 28))
    sp = spr.copy(); blit_rgba(sp, lab, (w + 50) / 2, h * 0.39)
    blit(img, sp, cx, cy, 1.0, 1.0, rot)

def blit_rgba(dst, spr, cx, cy):
    h, w = spr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32); a = s[:, :, 3:4] / 255
    d = dst[ya:yb, xa:xb].astype(np.float32)
    d[:, :, :3] = s[:, :, :3] * a + d[:, :, :3] * (1 - a); d[:, :, 3:4] = np.maximum(d[:, :, 3:4], s[:, :, 3:4])
    dst[ya:yb, xa:xb] = d.astype(np.uint8)

def dust(img, lt, t0, cx, cy, n=26, seed=3):
    p = (lt - t0)
    if p <= 0 or p > 1.1: return
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(math.pi, 2 * math.pi) if i % 3 else rnd.uniform(0, math.pi * 2)
        sp = rnd.uniform(200, 520); r = rnd.uniform(14, 34) * (1 + p)
        x, y = cx + math.cos(a) * sp * eo(p) * 1.4, cy + math.sin(a) * sp * eo(p) * 0.6 - 40 * p
        ov = img.copy(); cv2.circle(ov, P(x, y), int(r), (236, 224, 196), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55 * (1 - p / 1.1), img, 1 - 0.55 * (1 - p / 1.1), 0, img)

# ======================= phone (illustrated) =======================
PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, CREAM)
    return int(x0), int(y0), int(x1), int(y1)
def notch(img, cx, y0, sc=1.0): rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))

def app_header(img, x0, y0, x1, title, sc=1.0):
    rr(img, x0 + 26 * sc, y0 + 70 * sc, x1 - 26 * sc, y0 + 190 * sc, 30 * sc, NAVY)
    blit(img, text_spr(title, FB, int(42 * sc), WHITE), (x0 + x1) / 2, y0 + 130 * sc)

BOOK_ICON = None
def book_icon(img, cx, cy, r):
    cv2.circle(img, P(cx, cy), int(r), NAVY, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        pts = np.array([P(cx, cy - r * 0.32), P(cx + sd * r * 0.55, cy - r * 0.42), P(cx + sd * r * 0.55, cy + r * 0.36), P(cx, cy + r * 0.44)], np.int32)
        cv2.fillPoly(img, [pts], WHITE, cv2.LINE_AA)
    cv2.line(img, P(cx, cy - r * 0.32), P(cx, cy + r * 0.44), NAVY, max(2, int(r * 0.08)), cv2.LINE_AA)

def khata_in_rect(img, x0, y0, x1, y1, s, cx, cy, flip=0.0):
    tmp = img.copy(); tmp[y0:y1, x0:x1] = (60, 40, 30)
    khata(tmp, cx, cy, s, flip)
    img[y0:y1, x0:x1] = tmp[y0:y1, x0:x1]

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["खाता का क्या होगा?"], 92, FB, NAVY, MUST, None, (56, 30), 40)
def sc_hook(lt, d):
    img = BG.copy()
    rafiq(img, 540, 900, 0.95, lt, mood="worried", look=-0.4 + 0.3 * math.sin(lt * 2), mouth="o" if lt < 1.2 else "flat",
          blink=blinkf(lt))
    counter(img)
    # khata slams down from above
    land = 0.38
    y = -400 + (1520 + 400) * eio(cl(lt / land)) if lt < land else 1520 + 14 * math.exp(-(lt - land) * 9) * math.sin((lt - land) * 40)
    closed_khata(img, 540, y, 1.05, -4)
    dust(img, lt, land, 540, 1700)
    pop(img, HOOK, W / 2, 360, lt, 0.55, 0.38, -3)
    tagf(img, "INDORE · पुराना बाज़ार", lt, 0.9, 520, NAVY, WHITE, 38)
    if land <= lt < land + 0.3: img = shake_img(img, 26 * (1 - (lt - land) / 0.3), lt)
    if lt < land + 0.06 and lt >= land: img = cv2.addWeighted(img, 0.6, np.full_like(img, 255), 0.4, 0)
    return img

SCRIBBLES = ["शर्मा जी", "12/03", "सलीम भाई", "गुप्ता आंटी", "उधार", "05/11", "रमेश", "जमा", "पप्पू", "1998", "हिसाब"]
SCR_SPR = [sticker_spr([s], 40, FB, (60, 70, 140), (252, 246, 228), None, (22, 10), 14, True) for s in SCRIBBLES]
def sc_pages(lt, d):
    img = BG.copy()
    counter(img)
    rafiq(img, 900, 1150, 0.6, lt, mood="neutral", look=-0.8, mouth="flat", blink=blinkf(lt, 1))
    khata(img, 500, 1330, 1.55, flip=(lt * 1.6) % 1.0)
    rnd = random.Random(7)
    for i, spr in enumerate(SCR_SPR):
        t0 = 0.25 + i * 0.32
        p = (lt - t0)
        if p <= 0: continue
        x = rnd.uniform(160, 920); y0 = rnd.uniform(900, 1080)
        y = y0 - p * rnd.uniform(160, 240)
        blit(img, spr, x + 18 * math.sin(lt * 2 + i), y, 0.6 + 0.4 * eo(p / 0.4), cl(p * 3) * cl(1 - (p - 2.2) / 0.6), rnd.uniform(-12, 12))
    capf(img, ["सालों का हिसाब…"], lt, 0.1, 330, 74, hl={"हिसाब…"})
    capf(img, ["सब इसी में."], lt, 1.4, 480, 58, rot=2, bg=NAVY, col=WHITE)
    return img

THINK = sticker_spr(["सब दोबारा", "लिखना पड़ेगा?"], 56, FB, INK, WHITE)
def sc_worry(lt, d):
    img = BG.copy()
    rafiq(img, 540, 1000, 1.0, lt, mood="worried", look=0.5 * math.sin(lt * 1.8), mouth="wavy",
          blink=blinkf(lt, 0.4), phone_hand=(540 + 230, 1000 + 160), lhand=(540 - 230, 1000 + 170), sweat=cl((lt - 0.6) / 0.5))
    counter(img)
    # phone glow and the khata in the other hand
    closed_khata(img, 540 - 260, 1000 + 230, 0.42, 8)
    for i in range(3):   # thought dots
        pop(img, np.dstack([np.full((40 + i * 16, 40 + i * 16, 3), 255, np.uint8),
                             cv2.circle(np.zeros((40 + i * 16, 40 + i * 16), np.uint8), ((40 + i * 16) // 2,) * 2, (40 + i * 16) // 2 - 2, 255, -1, cv2.LINE_AA)]),
            700 + i * 50, 760 - i * 60, lt, 0.35 + i * 0.1, 0.25)
    pop(img, THINK, 700, 560, lt, 0.65, 0.34, 3)
    capf(img, ["App चाहिए…"], lt, 0.1, 300, 72)
    capf(img, ["पर पुराना खाता?"], lt, 1.15, 1640, 72, hl={"खाता?"}, rot=2)
    return img

TAP, CAM, FLASH = 2.45, 2.8, 3.95
BTN_T = text_spr("Import your books", FB, 38, NAVY)
BTN_S = text_spr("खाते की photo लो", FM, 30, (90, 90, 110))
def sc_photo(lt, d):
    img = L.rays(RAYS_M, lt, 10)
    p = eo(lt / 0.4)
    cx, cy = 540 + (1 - p) * 800, 1080
    x0, y0, x1, y1 = phone_frame(img, cx, cy)
    tap, cam, flash = TAP, CAM, FLASH
    if lt < cam:
        app_header(img, x0, y0, x1, "SayKart")
        # the one button this reel is about
        bx0, by0, bx1, by1 = x0 + 36, y0 + 420, x1 - 36, y0 + 640
        pr = 1 - 0.05 * math.sin(math.pi * cl((lt - tap) / 0.25)) if lt > tap else 1
        bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
        hw, hh = (bx1 - bx0) / 2 * pr, (by1 - by0) / 2 * pr
        rr(img, bcx - hw, bcy - hh, bcx + hw, bcy + hh, 36, MUST)
        book_icon(img, bx0 + 66, bcy, 44)
        blit(img, BTN_T, bcx + 48, bcy - 26); blit(img, BTN_S, bcx + 48, bcy + 30)
        # finger tap
        if lt > tap - 0.45:
            q = eo((lt - tap + 0.45) / 0.4)
            fx, fy = bcx + 190, bcy + 70 + (1 - q) * 500
            cv2.circle(img, P(fx, fy), 50, SKIN, -1, cv2.LINE_AA)
            cv2.rectangle(img, P(fx - 50, fy), P(fx + 50, fy + 400), SKIN, -1, cv2.LINE_AA)
            if lt > tap:
                r = (lt - tap) / 0.4
                if r < 1: cv2.circle(img, P(fx, fy - 30), int(40 + 80 * r), WHITE, max(1, int(8 * (1 - r))), cv2.LINE_AA)
    else:
        # camera viewfinder on a khata page
        khata_in_rect(img, x0, y0, x1, y1, 1.15, (x0 + x1) / 2, (y0 + y1) / 2 - 60)
        q = eo((lt - cam - 0.2) / 0.4)
        m = 60 + (1 - q) * 80
        fx0, fy0, fx1, fy1 = x0 + m, y0 + 260 + m * 0.5, x1 - m, y1 - 380 - m * 0.5
        for (x, y, sx, sy) in ((fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)):
            cv2.line(img, P(x, y), P(x + sx * 70, y), WHITE, 10, cv2.LINE_AA)
            cv2.line(img, P(x, y), P(x, y + sy * 70), WHITE, 10, cv2.LINE_AA)
        rr(img, x0, y1 - 260, x1, y1, 0, (20, 22, 30))
        sb = 1 - 0.15 * math.sin(math.pi * cl((lt - flash + 0.12) / 0.24))
        cv2.circle(img, P((x0 + x1) / 2, y1 - 130), 66, WHITE, 8, cv2.LINE_AA)
        cv2.circle(img, P((x0 + x1) / 2, y1 - 130), int(50 * sb), WHITE, -1, cv2.LINE_AA)
        rr(img, x0, y0, x1, y0 + 120, 0, (20, 22, 30))
        blit(img, text_spr("Import your books", FB, 34, WHITE), (x0 + x1) / 2, y0 + 80)
        if lt > flash + 0.25:   # thumbnail confirmation
            tp = (lt - flash - 0.25) / 0.3
            tx, ty = x0 + 110, y1 - 130
            rr(img, tx - 62, ty - 80, tx + 62, ty + 80, 14, WHITE)
            khata_in_rect(img, int(tx - 54), int(ty - 72), int(tx + 54), int(ty + 72), 0.4, tx, ty)
            tick(img, tx + 58, ty - 76, 26, tp)
    notch(img, cx, y0 - 20)
    if flash <= lt < flash + 0.2:
        a = 1 - (lt - flash) / 0.2
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    capf(img, ["बस खाते की photo लो."], lt, 0.12, 300, 66, hl={"photo"})
    return img

RECS = [("शर्मा जी", "3 entries"), ("सलीम भाई", "2 entries"), ("गुप्ता आंटी", "4 entries"), ("रमेश", "1 entry")]
REC_SPR = [(text_spr(a, FB, 44, NAVY), text_spr(b, FM, 30, (110, 110, 125))) for a, b in RECS]
REC_FR = None
REC_T0, REC_GAP, PEEK = 0.8, 0.4, 2.6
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

def sc_records(lt, d):
    img = L.rays(RAYS_N, lt, 8)
    cx, cy = 540, 1110
    x0, y0, x1, y1 = phone_frame(img, cx, cy)
    rf = rec_frames()
    if rf:   # real screen recording inside the phone
        fr, fps = rf
        f = fr[min(int(lt * fps), len(fr) - 1)]
        sw, sh = x1 - x0, y1 - y0
        fh, fw = f.shape[:2]; sc = max(sw / fw, sh / fh)
        f2 = cv2.resize(f, (int(fw * sc) + 1, int(fh * sc) + 1), interpolation=cv2.INTER_AREA)
        oy, ox = (f2.shape[0] - sh) // 2, (f2.shape[1] - sw) // 2
        mask = np.zeros((sh, sw), np.uint8); rr(mask, 0, 0, sw - 1, sh - 1, 56, 255)
        roi = img[y0:y1, x0:x1]; roi[mask > 0] = f2[oy:oy + sh, ox:ox + sw][mask > 0]
    else:
        app_header(img, x0, y0, x1, "Import your books")
        # the photographed page, with a scan line
        px0, py0, px1, py1 = x0 + 40, y0 + 220, x1 - 40, y0 + 460
        rr(img, px0 - 8, py0 - 8, px1 + 8, py1 + 8, 20, WHITE)
        khata_in_rect(img, px0, py0, px1, py1, 0.95, (px0 + px1) / 2, (py0 + py1) / 2)
        if lt < REC_T0 + 0.2:
            sy = py0 + (py1 - py0) * ((lt * 1.6) % 1.0)
            ov = img.copy(); cv2.rectangle(ov, P(px0, sy - 10), P(px1, sy + 10), MUST, -1)
            cv2.addWeighted(ov, 0.7, img, 0.3, 0, img)
        # records appear
        for i, (a, b) in enumerate(REC_SPR):
            t0 = REC_T0 + i * REC_GAP
            q = (lt - t0) / 0.35
            if q <= 0: continue
            y = py1 + 100 + i * 120
            xo = (1 - eo(q)) * 260
            ov = img.copy(); rr(ov, x0 + 36 + xo, y - 50, x1 - 36 + xo, y + 50, 22, WHITE)
            cv2.addWeighted(ov, cl(q * 2), img, 1 - cl(q * 2), 0, img)
            blit(img, a, x0 + 60 + xo + a.shape[1] / 2, y - 14, 1, cl(q * 2))
            blit(img, b, x0 + 60 + xo + b.shape[1] / 2, y + 26, 1, cl(q * 2))
            tick(img, x1 - 90 + xo, y, 26, (lt - t0 - 0.3) / 0.25)
        tr = REC_T0 + len(RECS) * REC_GAP + 0.3
        if lt > tr:
            q = (lt - tr) / 0.35
            rr(img, x0 + 36, y1 - 150, x1 - 36, y1 - 40, 30, GREEN)
            blit(img, text_spr("Records ready", FB, 42, WHITE), (x0 + x1) / 2 + 20, y1 - 95, back(q) if q < 1 else 1, cl(q * 3))
            tick(img, x0 + 100, y1 - 95, 24, q)
    notch(img, cx, y0 - 20)
    # Rafiq peeks in, glasses glinting
    if lt > PEEK:
        q = eo((lt - PEEK) / 0.4)
        rafiq(img, 170, 2000 - 330 * q, 0.7, lt, mood="happy", mouth="big", look=0.7, blink=blinkf(lt, 0.2))
        if PEEK + 0.45 < lt < PEEK + 0.85:
            g = (lt - PEEK - 0.45) / 0.4
            gx, gy = 170 + (52 + 0.7 * 18) * 0.7, 2000 - 330 - 14 * 0.7
            cv2.line(img, P(gx - 30 * g, gy - 30 * g), P(gx + 30 * g, gy + 30 * g), WHITE, 6, cv2.LINE_AA)
            cv2.line(img, P(gx - 30 * g, gy + 30 * g), P(gx + 30 * g, gy - 30 * g), WHITE, 6, cv2.LINE_AA)
    capf(img, ["Photo से records."], lt, 0.12, 300, 72, hl={"records."})
    if lt > PEEK + 0.2:
        capf(img, ["दोबारा लिखना? नहीं."], lt, PEEK + 0.3, 440, 54, rot=2, bg=MUST, col=NAVY)
    return img

def sc_relief(lt, d):
    img = BG.copy()
    rafiq(img, 430, 980, 1.0, lt, mood="relaxed", mouth="smile", glasses_off=True, chai=lt,
          rhand=(430 + 250, 980 + 300))
    counter(img)
    closed_khata(img, 790, 1540, 0.55, -6)
    tick(img, 930, 1340, 40, (lt - 1.25) / 0.3)
    capf(img, ["खाता भी safe,"], lt, 0.15, 300, 72, hl={"safe,"})
    capf(img, ["हिसाब भी digital."], lt, 1.2, 450, 72, hl={"digital."}, rot=2)
    return img

def sc_cta(lt, d):
    img = L.rays(RAYS_N, lt, 10)
    particles_conf(img, lt, 0.1, 50, 5)
    blit(img, text_spr("Pilot join करना है?", FB, 72, WHITE), W / 2, 760, 0.4 + 0.6 * back(lt / 0.3), cl(lt * 4))
    z = 0.4 + 0.6 * back((lt - 0.95) / 0.32) + 0.02 * math.sin(lt * 6)
    blit(img, text_spr("DM", FBI, 150, WHITE), W / 2, 930, z, cl((lt - 0.95) * 4))
    blit(img, text_spr("SAYKART", FBI, 190, MUST, 8, NAVY), W / 2, 1110, z, cl((lt - 1.05) * 4))
    return img

# ======================= timeline =======================
TL = [(sc_hook, 1.7), (sc_pages, 3.0), (sc_worry, 2.85), (sc_photo, 4.4), (sc_records, 4.2), (sc_relief, 2.45), (sc_cta, 2.4)]
# HeyGen voice-over, tightened: speech segments of each line (seconds in the wav); pauses inside a line
# are cut to GAP, and each line starts VO_OFF[i] after its scene starts (no gaps between lines)
VO_FILE = os.path.join(HERE, "..", "assets", "vo", "reel-01-heygen.wav")
VO_LINES = [[(0.35, 1.29)], [(1.83, 3.01), (3.36, 4.73)], [(5.31, 6.23), (6.73, 8.14)],
            [(8.80, 9.26), (9.67, 10.50), (10.87, 12.03), (12.37, 13.34)], [(13.84, 16.26), (16.61, 17.62)],
            [(17.90, 18.81), (19.53, 20.45)], [(20.83, 22.85)]]
VO_OFF = [0.35, 0.05, 0.05, 0.05, 0.05, 0.08, 0.05]
VO_PAD, VO_GAP = 0.04, 0.10
KINDS = ["whip", "whip", "zoom", "whip", "whip", "zoom"]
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
        if lt < 0.15: f = cv2.addWeighted(f, lt / 0.15, np.full_like(f, NAVY), 1 - lt / 0.15, 0)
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

# ======================= audio: warm harmonium + dholak, SFX, no voice =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(1)
    music = np.zeros(Ln); sfx = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def harmonium(f, dur):   # reedy sustained chord tone
        n = int(dur * SR); x = np.arange(n) / SR
        s = sum((0.6 ** k) * np.sign(np.sin(2 * np.pi * f * (k + 1) * x)) * 0.3 for k in range(3))
        s += 0.5 * np.sin(2 * np.pi * f * 1.003 * x)
        return s * np.minimum(1, x / 0.08) * np.minimum(1, (dur - x) / 0.15)
    def kick(g=1, d=0.16):
        n = int(0.5 * SR); x = np.arange(n) / SR
        f = 50 + 110 * np.exp(-x / 0.03); return g * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, d)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def dholak(f, d=0.12):
        n = int(0.4 * SR); x = np.arange(n) / SR
        ff = f * (1 + 0.6 * np.exp(-x / 0.02)); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.001, d)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    S = STARTS
    BPM = 96; B = 60 / BPM
    prog_soft = [[146.8, 174.6, 220.0], [130.8, 164.8, 196.0], [116.5, 146.8, 174.6], [110.0, 138.6, 164.8]]   # Dm C Bb A
    prog_up = [[146.8, 185.0, 220.0], [196.0, 246.9, 293.7], [164.8, 207.7, 246.9], [220.0, 277.2, 329.6]]     # D G E A
    t = 0.0; beat = 0
    while t < MAIN_END:
        up = t >= S[3]; bar = (beat // 4) % 4; pb = beat % 4
        prog = prog_up if up else prog_soft
        if pb == 0:
            for f in prog[bar]: add(music, harmonium(f, 4 * B), t, 0.05 if not up else 0.06)
            n = int(4 * B * SR); x = np.arange(n) / SR
            add(music, np.sin(2 * np.pi * prog[bar][0] / 2 * x) * np.minimum(1, x / 0.02) * np.exp(-x / 1.4), t, 0.2)
        if t >= S[1]:
            add(music, dholak(110), t, 0.16 if pb in (0, 2) else 0.08)
            add(music, dholak(260, 0.06), t + B / 2, 0.08)
            if up:
                add(music, dholak(330, 0.05), t + 0.75 * B, 0.06)
                if pb in (0, 2): add(music, kick(0.7), t)
                add(music, noise(0.05, 0.015), t + B / 2, 0.05)
        if t >= S[4] and t < S[6]:
            mel = [587.3, 659.3, 740.0, 880.0, 740.0, 659.3, 587.3, 659.3]
            add(music, tone(mel[beat % 8], 0.5, 0.01, 0.25, (1, .3, .1)), t, 0.05)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # khata slam
    add(sfx, kick(2.0, 0.25), S[0] + 0.38); add(sfx, noise(0.5, 0.12, False), S[0] + 0.38, 0.25)
    # page flips
    for k in np.arange(0.15, TL[1][1] - 0.2, 0.45): add(sfx, noise(0.14, 0.05), S[1] + k, 0.12)
    # thought pops
    for k in (0.35, 0.45, 0.55, 0.65, 1.15): add(sfx, tone(900, 0.12, 0.001, 0.03, (1, .3)), S[2] + k, 0.1)
    # tap, shutter
    add(sfx, tone(1200, 0.08, 0.001, 0.02, (1, .2)), S[3] + TAP, 0.15)
    add(sfx, noise(0.06, 0.01, False), S[3] + FLASH, 0.35); add(sfx, noise(0.1, 0.02, False), S[3] + FLASH + 0.08, 0.25)
    # scan + record ticks + ready chime
    add(sfx, whoosh(0.9) * 0.5, S[4] + 0.1, 0.12)
    for i in range(len(RECS)): add(sfx, tone(1318 + i * 110, 0.2, 0.002, 0.06), S[4] + REC_T0 + 0.3 + i * REC_GAP, 0.07)
    tr = S[4] + REC_T0 + len(RECS) * REC_GAP + 0.3
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.8, 0.002, 0.3), tr + i * 0.07, 0.07)
    add(sfx, tone(2400, 0.25, 0.001, 0.08, (1,)), S[4] + PEEK + 0.45, 0.05)
    add(sfx, tone(1568, 0.5, 0.002, 0.2), S[5] + 1.25, 0.07)
    # CTA hit
    add(sfx, kick(1.6, 0.5), S[6] + 0.95); add(sfx, noise(0.8, 0.3, False), S[6] + 0.95, 0.08)
    for b in range(1, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.18)
    # logo sound
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    vo = np.zeros(Ln)
    if os.path.exists(VO_FILE):
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", VO_FILE, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                           capture_output=True).stdout, np.float32).astype(np.float64)
        raw /= np.max(np.abs(raw)) / 0.95
        for i, segs in enumerate(VO_LINES):
            at = S[i] + VO_OFF[i]
            for a, b in segs:
                seg = raw[int((a - VO_PAD) * SR):int((b + VO_PAD) * SR)].copy(); fd = int(0.015 * SR)
                seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
                add(vo, seg, at); at += len(seg) / SR + VO_GAP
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
        sheet.save(os.path.join(HERE, "stills_01.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    wav = os.path.join(HERE, "mix_01.wav"); out = os.path.join(HERE, "reel-01-khata-ka-kya-hoga.mp4")
    make_audio(wav)
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", out], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("done", N, out)
