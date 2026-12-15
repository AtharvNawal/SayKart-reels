"""Reel 03 · "उधार वाला दोस्त" · Verma ji + neighbour, Aliganj, Lucknow · Udhaar limit + customer ledger · Live · comedy

Captions carry the story; music + SFX + the Sarvam Hindi voice-over (assets/vo/reel-03-sarvam.mp3), one line per scene,
music ducked under the voice. No rupee amounts anywhere.
Usage:
  python3 output/build_reel_03.py stills 1,6,9.5,13,19,24,28,31   -> output/stills_03.jpg
  python3 output/build_reel_03.py                                 -> output/reel-03-udhaar-wala-dost.mp4
  python3 output/build_reel_03.py --rec path/to/screen.mp4        -> same, with the real app screen recording in the phone (scene 5)
"""
import os, sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, SKIN, SKIN_D, FB, FBI, FM, font, text_spr,
                      sticker_spr, blit, pop, eo, eio, back, cl, P, zoom_img, RAYS_N, limb, uncle, particles_conf)

FPS = 60
REC = sys.argv[sys.argv.index("--rec") + 1] if "--rec" in sys.argv else None

# ======================= new look: bright Lucknow afternoon, Aliganj gali =======================
PINK = (246, 208, 196); PINK_D = (228, 180, 168); MINT = (200, 236, 218); MINT_D = (150, 210, 184)
SHUT = (60, 140, 90); SHUT_D = (44, 112, 70); WOOD = (126, 80, 50); WOOD_L = (156, 106, 68)

def lko_draw(d, S):
    rnd = random.Random(19)
    d.rectangle((0, 0, W * S, 1400 * S), fill=PINK)
    # chikankari-style lattice on the wall
    for y in range(600, 1400, 70):
        for x in range(0, W + 70, 70):
            xx = x + (35 if (y // 70) % 2 else 0)
            d.ellipse(((xx - 14) * S, (y - 14) * S, (xx + 14) * S, (y + 14) * S), outline=PINK_D, width=3 * S)
            d.ellipse(((xx - 4) * S, (y - 4) * S, (xx + 4) * S, (y + 4) * S), fill=PINK_D)
    # green shutter rolled up at the top
    d.rectangle((0, 0, W * S, 150 * S), fill=SHUT)
    for y in range(10, 150, 20): d.line((0, y * S, W * S, y * S), fill=SHUT_D, width=3 * S)
    d.rectangle((0, 145 * S, W * S, 168 * S), fill=(40, 80, 56))
    # signboard
    d.rounded_rectangle((80 * S, 200 * S, (W - 80) * S, 370 * S), radius=22 * S, fill=MUST)
    d.rounded_rectangle((98 * S, 218 * S, (W - 98) * S, 352 * S), radius=16 * S, outline=NAVY, width=5 * S)
    d.text((W / 2 * S, 266 * S), "वर्मा जनरल स्टोर", font=font(FB, 58 * S), fill=NAVY, anchor="mm")
    d.text((W / 2 * S, 324 * S), "अलीगंज · लखनऊ", font=font(FB, 32 * S), fill=NAVY, anchor="mm")
    # shelves
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (150, 70, 140), WHITE, (60, 160, 200)]
    for sy in (640, 900, 1160):
        x = 50
        while x < W - 80:
            c = rnd.choice(cols); w, h = rnd.randint(62, 92), rnd.randint(90, 150)
            if rnd.random() < 0.6:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 8) * S, (sy - h * 0.7) * S, (x + w - 8) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            else:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=22 * S, fill=(226, 236, 232))
                d.rounded_rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - 6) * S), radius=16 * S,
                                    fill=rnd.choice([(232, 180, 60), (200, 110, 50), (150, 170, 60), (240, 220, 170)]))
                d.rounded_rectangle(((x + 10) * S, (sy - h - 14) * S, (x + w - 10) * S, (sy - h + 4) * S), radius=6 * S, fill=c)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 22) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 22) * S, W * S, (sy + 32) * S), fill=WOOD)
    # counter
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for x in range(0, W, 180): d.line((x * S, 1440 * S, x * S, H * S), fill=(104, 62, 38), width=4 * S)

BG = L.pil_bg(lko_draw, PINK)
def counter(img, x0=0, x1=W): img[1400:, x0:x1] = BG[1400:, x0:x1]

def bg_mint():
    bg = np.full((H, W, 3), MINT, np.uint8)
    for y in range(40, H, 60):
        for x in range(40 + (30 if (y // 60) % 2 else 0), W, 60):
            cv2.circle(bg, (x, y), 3, MINT_D, -1, cv2.LINE_AA)
    return bg
BG_MI = bg_mint()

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
def tagf(img, txt, lt, t0, x=W / 2, y=250, bg=NAVY, col=WHITE, size=38, out_t=None):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), x, y, lt, t0, 0.3, 0, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.0) < 0.12

# ======================= characters =======================
SHIRT = (150, 190, 230); SHIRT_D = (120, 160, 205)
def verma(img, cx, cy, s=1.0, t=0, lhand=None, rhand=None, **kw):
    """Verma ji: reel_lib uncle in a light-blue half-sleeve shirt with pens in the pocket"""
    old = L.KURTA; L.KURTA = SHIRT
    try: uncle(img, cx, cy, s, t, lhand=lhand, rhand=rhand, **kw)
    finally: L.KURTA = old
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    # half sleeves: forearms in skin (same elbow maths as uncle's arm())
    for sd, hand in ((-1, lhand), (1, rhand)):
        sh = (X(sd * 165), Y(215))
        if hand is None: hand = (sh[0] + sd * 40 * S, sh[1] + 300 * S)
        mx, my = (sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2
        el = (mx + sd * 70 * S, my + 40 * S)
        cv2.circle(img, P(*el), int(42 * S), SHIRT_D, -1, cv2.LINE_AA)   # sleeve cuff
        limb(img, el, el, hand, 62 * S, SKIN)
        cv2.circle(img, P(*hand), int(40 * S), SKIN, -1, cv2.LINE_AA)
    # pocket with pens (left chest)
    px, py = X(-80), Y(300)
    if py < H:
        rr(img, px - 50 * S, py - 10 * S, px + 50 * S, py + 80 * S, 8 * S, SHIRT_D)
        for k, c in enumerate((NAVY, RED, (30, 30, 30))):
            x = px - 26 * S + k * 26 * S
            cv2.rectangle(img, P(x - 7 * S, py - 60 * S), P(x + 7 * S, py + 10 * S), c, -1, cv2.LINE_AA)
            cv2.rectangle(img, P(x - 2 * S, py - 50 * S), P(x + 9 * S, py - 20 * S), (200, 200, 200), -1, cv2.LINE_AA)

TRACK = (200, 40, 50); TRACK_D = (160, 28, 38); NSK = (190, 128, 90)
def neighbour(img, cx, cy, s=1.0, t=0, mouth="grin", blink=False, look=0.0, walk=0.0, rhand=None, lhand=None,
              sweat=0.0, note=None, whistle=False):
    """Pappu bhaiya: red tracksuit with white stripes, slippers; cx,cy = head centre; full length"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    sw = math.sin(walk * 9) if walk else 0
    # legs + slippers
    for sd in (-1, 1):
        fx = X(sd * 60 + sd * sw * 40)
        cv2.line(img, P(X(sd * 60), Y(520)), P(fx, Y(880)), TRACK, int(90 * S), cv2.LINE_AA)
        cv2.line(img, P(X(sd * 60 + sd * 36), Y(540)), P(fx + sd * 36 * S, Y(860)), WHITE, int(10 * S), cv2.LINE_AA)
        cv2.ellipse(img, P(fx, Y(930)), (int(34 * S), int(22 * S)), 0, 0, 360, NSK, -1, cv2.LINE_AA)
        cv2.ellipse(img, P(fx, Y(946)), (int(46 * S), int(16 * S)), 0, 0, 360, (60, 130, 200), -1, cv2.LINE_AA)   # slipper
        cv2.line(img, P(fx - 16 * S, Y(918)), P(fx + 16 * S, Y(918)), (60, 130, 200), int(8 * S), cv2.LINE_AA)
    # body
    body = np.array([P(X(-150), Y(190)), P(X(150), Y(190)), P(X(170), Y(560)), P(X(-170), Y(560))], np.int32)
    cv2.fillPoly(img, [body], TRACK, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(190)), (int(150 * S), int(56 * S)), 0, 180, 360, TRACK, -1, cv2.LINE_AA)
    cv2.line(img, P(X(0), Y(150)), P(X(0), Y(560)), (230, 230, 230), int(6 * S), cv2.LINE_AA)   # zip
    cv2.rectangle(img, P(X(-34), Y(100)), P(X(34), Y(170)), NSK, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(150)), (int(70 * S), int(34 * S)), 0, 0, 180, TRACK_D, -1, cv2.LINE_AA)   # collar
    # arms with stripes
    def arm(sd, hand):
        sh = (X(sd * 150), Y(220))
        if hand is None: hand = (X(sd * 190), Y(500))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        limb(img, sh, el, hand, 70 * S, TRACK)
        cv2.line(img, P(sh[0] + sd * 20 * S, sh[1]), P(el[0] + sd * 20 * S, el[1]), WHITE, int(8 * S), cv2.LINE_AA)
        cv2.circle(img, P(*hand), int(34 * S), NSK, -1, cv2.LINE_AA)
        return hand
    arm(-1, lhand); hr = arm(1, rhand)
    if note is not None:   # cash note in hand (no denomination shown)
        q = note
        rr(img, hr[0] - 70 * S, hr[1] - 110 * S * q, hr[0] + 70 * S, hr[1] - 40 * S * q + 20 * S, 6 * S, (150, 200, 150))
        cv2.circle(img, P(hr[0], hr[1] - 60 * S * q), int(16 * S), (110, 170, 120), int(4 * S), cv2.LINE_AA)
        cv2.circle(img, P(*hr), int(34 * S), NSK, -1, cv2.LINE_AA)
    # head
    hx = lambda dx: X(dx + look * 16)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(112 * S), int(134 * S)), 0, 0, 360, NSK, -1, cv2.LINE_AA)
    for k in range(7):   # curly hair
        cv2.circle(img, P(hx(-96 + k * 32), Y(-112 + 10 * abs(k - 3))), int(34 * S), (30, 22, 20), -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-8)
        bro = -46 if mouth != "o" else -60
        cv2.line(img, P(ex - 22 * S, ey + bro * S), P(ex + 22 * S, ey + (bro - 6 * sd) * S), (30, 22, 20), int(9 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(30)), (int(12 * S), int(16 * S)), 0, 0, 360, (160, 100, 70), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(50)), (int(46 * S), int(12 * S)), 0, 180, 360, (30, 22, 20), -1, cv2.LINE_AA)   # thin moustache
    my = Y(78)
    if mouth == "grin":
        cv2.ellipse(img, P(hx(0), my - 4 * S), (int(48 * S), int(30 * S)), 0, 0, 180, (120, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(hx(0), my - 2 * S), (int(40 * S), int(10 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o":
        cv2.ellipse(img, P(hx(0), my + 4 * S), (int(16 * S), int(22 * S)), 0, 0, 360, (120, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 15)) * 18 + 5
        cv2.ellipse(img, P(hx(0), my), (int(26 * S), int(o * S)), 0, 0, 360, (120, 30, 40), -1, cv2.LINE_AA)
    elif mouth == "whistle":
        cv2.circle(img, P(hx(10), my), int(10 * S), (120, 30, 40), -1, cv2.LINE_AA)
    else:
        cv2.ellipse(img, P(hx(0), my - 6 * S), (int(30 * S), int(15 * S)), 0, 10, 170, (120, 30, 40), int(7 * S), cv2.LINE_AA)
    if sweat > 0:
        L.teardrop(img, hx(104), Y(-50 + 50 * ((t * 1.3) % 1)), 13 * S * sweat, (120, 190, 240))
    if whistle:
        for k in range(2):
            ph = (t * 0.9 + k * 0.5) % 1
            blit(img, text_spr("♪", FB, int(60 * S), NAVY), hx(70) + ph * 90 * S, Y(40) - ph * 160 * S, 1, 1 - ph)

# ======================= props =======================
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

def app_header(img, x0, y0, x1, title):
    rr(img, x0 + 26, y0 + 70, x1 - 26, y0 + 170, 28, NAVY)
    blit(img, text_spr(title, FB, 40, WHITE), (x0 + x1) / 2, y0 + 120)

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

PACKETS = [(MUST, "बिस्किट"), ((60, 160, 200), "चाय पत्ती"), ((240, 120, 40), "नमकीन")]
DAYS = ["सोमवार", "बुधवार", "शुक्रवार"]
def packet(img, x, y, s, i, rot=0):
    c, _ = PACKETS[i]
    spr = np.zeros((int(170 * s), int(130 * s), 4), np.uint8)
    rr(spr, 6, 6, spr.shape[1] - 6, spr.shape[0] - 6, 12 * s, c + (255,))
    cv2.rectangle(spr, P(16 * s, 60 * s), P(spr.shape[1] - 16 * s, 100 * s), (252, 246, 230, 255), -1)
    blit(img, spr, x, y, 1, 1, rot)

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["उधार वाला दोस्त"], 92, FB, NAVY, MUST, None, (56, 30), 40)
NB_IN = 1.75   # neighbour enters on "और ये हैं इनके उधार वाले दोस्त"

def sc_hook(lt, d):
    img = BG.copy()
    q = eo((lt - NB_IN) / 0.5)
    verma(img, 360, 1000, 0.85, lt, mood="neutral" if lt < NB_IN + 0.4 else "worried", look=0.5 * q,
          mouth="smile" if lt < NB_IN + 0.4 else "flat", blink=blinkf(lt))
    counter(img)
    if q > 0:
        neighbour(img, 1260 - 450 * q, 1080, 0.72, lt, mouth="grin", look=-0.6, walk=lt if q < 1 else 0,
                  rhand=(1260 - 450 * q - 150, 1080 + 200), blink=blinkf(lt, 0.5))
    pop(img, HOOK, W / 2, 520, lt, 0.4, 0.38, -3)
    tagf(img, "वर्मा जी", lt, 0.35, 330, 1480, NAVY, WHITE, 44)
    if lt > NB_IN + 0.3: tagf(img, "उधार वाले दोस्त", lt, NB_IN + 0.3, 800, 860, RED, WHITE, 40)
    tagf(img, "LUCKNOW · अलीगंज", lt, 0.9, W / 2, 660, WHITE, NAVY, 34)
    return img

DAY_T = [0.25, 2.11, 3.75]   # line-relative: सोमवार / बुधवार / शुक्रवार (+ VO offset)
KAL = sticker_spr(["कल दे दूँगा!"], 50, FB, NAVY, WHITE, None, (30, 16), 26)
def sc_montage(lt, d):
    img = BG.copy()
    k = sum(1 for t0 in DAY_T if lt >= t0) - 1
    verma(img, 360, 1000, 0.85, lt, mood="worried" if k >= 1 else "neutral", mouth="flat" if k < 2 else "wavy",
          look=0.5, blink=blinkf(lt), rhand=(360 + 200, 1000 + 330))
    counter(img)
    neighbour(img, 810, 1080, 0.72, lt, mouth="talk" if k >= 0 and lt - DAY_T[k] < 1.0 else "grin", look=-0.5,
              rhand=(810 - 170, 1080 + 240 - 60 * math.sin(cl((lt - DAY_T[max(k, 0)]) / 0.4) * math.pi)), blink=blinkf(lt, 0.3))
    for i, t0 in enumerate(DAY_T):
        if lt < t0: continue
        p = eo((lt - t0) / 0.45)
        if i == k:   # packet flies from shelf to his hand
            packet(img, 300 + (560 - 300) * p, 900 + (1320 - 900) * p - 220 * math.sin(p * math.pi), 0.8, i, 360 * p)
        else:        # earlier packets stacked in his arm
            packet(img, 700 - i * 30, 1330 - i * 40, 0.7, i, -10 + i * 8)
    if k >= 0:
        pop(img, sticker_spr([DAYS[k]], 64, FB, WHITE, NAVY, None, (40, 20), 30), W / 2, 520, lt, DAY_T[k], 0.3, -2)
        for i in range(k + 1):
            pop(img, KAL, 800, 870, lt, DAY_T[i] + 0.4, 0.3, (-6, 5, -3)[i],
                out_t=(DAY_T[i + 1] if i + 1 <= k else None))
        blit(img, text_spr("×" + "123"[k], FB, 70, RED, 6, WHITE), 990, 800, 1, 1, 10)
    return img

QM = text_spr("?", FBI, 130, NAVY, 6, WHITE)
def sc_confused(lt, d):
    img = BG_MI.copy()
    verma(img, 430, 1160, 1.0, lt, mood="chaos" if lt > 0.9 else "worried", mouth="wavy", blink=False, look=-0.2)
    # thought bubble: blank page + question marks
    for k, (x, y, r) in enumerate(((560, 880, 20), (620, 800, 30))):
        if lt > 0.15 + k * 0.1: cv2.circle(img, P(x, y), r, WHITE, -1, cv2.LINE_AA)
    if lt > 0.35:
        q = back((lt - 0.35) / 0.35)
        cv2.ellipse(img, P(700, 600), (int(260 * q), int(190 * q)), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
        if q > 0.9:
            rr(img, 600, 480, 800, 720, 10, (252, 246, 228))
            for k in range(6): cv2.line(img, P(620, 520 + k * 34), P(780, 520 + k * 34), (190, 205, 225), 3, cv2.LINE_AA)
    for i, (x, y) in enumerate(((560, 520), (860, 560), (700, 420), (840, 720))):
        if lt > 0.6 + i * 0.15:
            blit(img, QM, x + 8 * math.sin(lt * 8 + i), y, 0.7 + 0.3 * back((lt - 0.6 - i * 0.15) / 0.3), 1, 12 * math.sin(lt * 5 + i))
    neighbour(img, 920, 1380, 0.5, lt, mouth="whistle", look=-0.8, whistle=True, blink=blinkf(lt, 0.2))
    capf(img, ["कितना हुआ?"], lt, 0.25, 230, 74)
    capf(img, ["किसी को याद नहीं!"], lt, 1.3, 1780, 64, hl={"याद", "नहीं!"}, rot=2)
    return img

LEDGER = [("सोमवार", "बिस्किट"), ("बुधवार", "चाय पत्ती"), ("शुक्रवार", "नमकीन")]
def ledger_rows(img, x0, x1, y, lt, t0=0.0, gap=0.3, green=None):
    for i, (dname, item) in enumerate(LEDGER):
        q = (lt - t0 - i * gap) / 0.3
        if q <= 0: continue
        yy = y + i * 120; xo = (1 - eo(q)) * 240; a = cl(q * 2)
        ov = img.copy(); rr(ov, x0 + xo, yy, x1 + xo, yy + 100, 20, WHITE); cv2.addWeighted(ov, a, img, 1 - a, 0, img)
        blit(img, text_spr(dname, FB, 36, NAVY), x0 + 30 + xo + text_spr(dname, FB, 36, NAVY).shape[1] / 2, yy + 32, 1, a)
        blit(img, text_spr(item, FM, 30, (110, 110, 125)), x0 + 30 + xo + text_spr(item, FM, 30, (110, 110, 125)).shape[1] / 2, yy + 72, 1, a)
        tagc = GREEN if green is not None and lt > green else RED
        txt = "जमा" if tagc == GREEN else "उधार"
        rr(img, x1 - 150 + xo, yy + 30, x1 - 20 + xo, yy + 72, 18, tagc)
        blit(img, text_spr(txt, FB, 28, WHITE), x1 - 85 + xo, yy + 51, 1, a)

def avatar(img, x, y):
    cv2.circle(img, P(x, y), 46, TRACK, -1, cv2.LINE_AA)
    blit(img, text_spr("P", FB, 50, WHITE), x, y + 2)

def sc_ledger(lt, d):
    img = L.rays(RAYS_N, lt, 8)
    cx, cy = 540, 1150
    x0, y0, x1, y1 = phone_frame(img, cx, cy, 0.95)
    app_header(img, x0, y0, x1, "ग्राहक का खाता")
    avatar(img, x0 + 90, y0 + 250)
    blit(img, text_spr("Pappu bhaiya", FB, 42, NAVY), x0 + 150 + text_spr("Pappu bhaiya", FB, 42, NAVY).shape[1] / 2, y0 + 250)
    ledger_rows(img, x0 + 34, x1 - 34, y0 + 340, lt, 0.9, 0.35)
    # Verma ji peeks in, clicking his pen
    if lt > 2.4:
        q = eo((lt - 2.4) / 0.4)
        verma(img, 150, 2020 - 330 * q, 0.62, lt, mood="smug", mouth="smirk", look=0.8, blink=blinkf(lt))
    capf(img, ["हर ग्राहक का पूरा खाता,", "एक जगह"], lt, 0.3, 270, 64, hl={"पूरा", "खाता,"})
    return img

LIM_SET, TRY_T, DENY_T = 1.2, 2.3, 2.86   # "लिमिट सेट करो" / tap + उधार / "तो उधार बंद"
def sc_limit(lt, d):
    img = BG_MI.copy()
    cx, cy = 600, 1140
    x0, y0, x1, y1 = phone_frame(img, cx, cy, 0.95)
    rf = rec_frames()
    if rf:
        fr, fps = rf
        f = fr[min(int(lt * fps), len(fr) - 1)]
        sw, sh = x1 - x0, y1 - y0; fh, fw = f.shape[:2]; sc = max(sw / fw, sh / fh)
        f2 = cv2.resize(f, (int(fw * sc) + 1, int(fh * sc) + 1), interpolation=cv2.INTER_AREA)
        oy, ox = (f2.shape[0] - sh) // 2, (f2.shape[1] - sw) // 2
        mask = np.zeros((sh, sw), np.uint8); rr(mask, 0, 0, sw - 1, sh - 1, 56, 255)
        roi = img[y0:y1, x0:x1]; roi[mask > 0] = f2[oy:oy + sh, ox:ox + sw][mask > 0]
    else:
        app_header(img, x0, y0, x1, "Pappu bhaiya · खाता")
        ledger_rows(img, x0 + 34, x1 - 34, y0 + 220, 9.0)
        # udhaar limit bar (no amounts)
        by = y0 + 640
        blit(img, text_spr("उधार Limit", FB, 40, NAVY), (x0 + x1) / 2, by)
        rr(img, x0 + 50, by + 50, x1 - 50, by + 100, 25, (225, 225, 230))
        fill = cl((lt - 0.2) / (LIM_SET - 0.2))
        full = lt > DENY_T - 0.1
        rr(img, x0 + 50, by + 50, x0 + 50 + (x1 - x0 - 100) * fill, by + 100, 25, RED if full else MUST)
        if lt > LIM_SET:
            tick(img, x1 - 70, by, 24, (lt - LIM_SET) / 0.25)
            blit(img, text_spr("Set", FB, 30, GREEN), x1 - 130, by + 2, 1, cl((lt - LIM_SET) * 4))
        # + udhaar button
        bt = y1 - 140
        press = TRY_T - 0.1 < lt < TRY_T + 0.1
        rr(img, x0 + 40, bt - 56 + (6 if press else 0), x1 - 40, bt + 56, 30, NAVY)
        blit(img, text_spr("+ नया उधार", FB, 44, WHITE), (x0 + x1) / 2, bt + (3 if press else 0))
        if TRY_T - 0.6 < lt < TRY_T + 0.1:
            q = eo((lt - TRY_T + 0.6) / 0.5)
            cv2.circle(img, P((x0 + x1) / 2 + 60, bt + 200 - 190 * q), 44, SKIN, -1, cv2.LINE_AA)
        if lt > DENY_T:   # limit message
            q = (lt - DENY_T) / 0.3
            sh_ = math.sin((lt - DENY_T) * 50) * 14 * math.exp(-(lt - DENY_T) * 6)
            spr = sticker_spr(["Limit पूरी", "उधार बंद"], 54, FB, WHITE, RED, None, (40, 22), 28)
            blit(img, spr, (x0 + x1) / 2 + sh_, by - 220, 0.4 + 0.6 * back(q), cl(q * 3))
    # neighbour's face drops at the side
    nq = eo(lt / 0.4)
    shock = lt > DENY_T
    neighbour(img, 140 - 200 * (1 - nq), 1500, 0.5, lt, mouth="o" if shock else "grin", look=0.8, sweat=1.0 if shock else 0,
              blink=blinkf(lt, 0.8))
    capf(img, ["Limit पूरी?"], lt, 0.3, 250, 74, hl={"Limit"})
    capf(img, ["तो उधार बंद!"], lt, DENY_T, 390, 74, hl={"बंद!"}, rot=2, bg=MUST)
    return img

PAY_T = 0.9
def sc_pay(lt, d):
    img = BG.copy()
    paid = lt > PAY_T + 0.5
    verma(img, 360, 1000, 0.85, lt, mood="happy" if paid else "smug", mouth="big" if paid else "smirk", look=0.5,
          blink=blinkf(lt), rhand=(360 + 220, 1000 + 330 - (60 if paid else 0)))
    counter(img)
    pat = lt < PAY_T
    q = eo((lt - PAY_T) / 0.4)
    neighbour(img, 790, 1080, 0.72, lt, mouth="talk" if lt < 1.9 else "grin", look=-0.5, blink=blinkf(lt, 0.4),
              rhand=(790 + 120, 1080 + 380 + 20 * math.sin(lt * 20)) if pat else (790 - 140 - 60 * q, 1080 + 260 - 60 * q),
              lhand=(790 - 120, 1080 + 380 + 20 * math.cos(lt * 20)) if pat else None, note=None if pat else q, sweat=0.6)
    if paid:
        spr = sticker_spr(["जमा"], 48, FB, WHITE, GREEN, None, (30, 14), 24)
        pop(img, spr, 560, 1300, lt, PAY_T + 0.5, 0.3)
        tick(img, 640, 1300, 30, (lt - PAY_T - 0.6) / 0.25)
        particles_conf(img, lt, PAY_T + 0.5, 30, 7)
    capf(img, ["\"अच्छा… आज ही", "दे देता हूँ!\""], lt, 0.3, 560, 62, hl={"आज", "ही"}, rot=-2)
    return img

def sc_end(lt, d):
    img = BG.copy()
    verma(img, 360, 1000, 0.85, lt, mood="happy", mouth="big", look=0.4, blink=False)
    counter(img)
    q = eio(cl((lt - 2.0) / 1.0))
    neighbour(img, 790 + 500 * q, 1080, 0.72, lt, mouth="grin", look=0.4 if q > 0 else -0.4, walk=lt if q > 0 else 0,
              blink=blinkf(lt, 0.5), lhand=(790 + 500 * q - 130, 1080 + 150))
    capf(img, ["दोस्ती भी पक्की,"], lt, 0.2, 520, 70, hl={"पक्की,"})
    capf(img, ["हिसाब भी पक्का"], lt, 1.1, 660, 70, hl={"पक्का"}, rot=2)
    return img

# ======================= timeline + voice =======================
TL = [(sc_hook, 4.6), (sc_montage, 5.8), (sc_confused, 3.2), (sc_ledger, 4.8), (sc_limit, 6.0), (sc_pay, 3.4), (sc_end, 3.2)]
KINDS = ["whip", "zoom", "whip", "zoom", "whip", "whip"]
VO_FILE = os.path.join(HERE, "..", "assets", "vo", "reel-03-sarvam.mp3")
VO_LINES = [(0.07, 3.98), (4.64, 9.78), (10.41, 12.52), (13.12, 16.81), (17.36, 20.77), (21.36, 23.19), (23.75, 26.16)]
VO_OFF = [0.3, 0.25, 0.3, 0.3, 0.3, 0.3, 0.2]
VO_PAD = 0.05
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

# ======================= audio: comic whistle + pizzicato, record scratch, SFX, voice with ducking =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(3)
    music = np.zeros(Ln); sfx = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def whistle(f, dur):
        n = int(dur * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * f * x + 0.6 * np.sin(2 * np.pi * 6 * x)) * np.minimum(1, x / 0.03) * np.minimum(1, (dur - x) / 0.05)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def drum(f, d=0.14, bend=0.8):
        n = int(0.5 * SR); x = np.arange(n) / SR
        ff = f * (1 + bend * np.exp(-x / 0.02)); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.001, d)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    def slipper(t0, g=0.35):
        for k in range(2):
            s = np.convolve(noise(0.06, 0.012, False), np.ones(30) / 30, "same"); add(sfx, s, t0 + k * 0.16, g)
    S = STARTS
    BPM = 104; B = 60 / BPM
    bass = [98.0, 130.8, 146.8, 123.5]   # G C D B (pizzicato roots)
    mel = [784.0, 880.0, 784.0, 659.3, 587.3, 659.3, 784.0, 0, 880.0, 987.8, 880.0, 784.0, 659.3, 587.3, 523.3, 0]
    t = 0.0; beat = 0
    while t < MAIN_END:
        pb = beat % 4; bar = (beat // 4) % 4
        if S[3] - 0.5 < t < S[3]: t += B; beat += 1; continue     # silence for the record scratch
        bright = t >= S[4]
        add(music, tone(bass[bar] * (1 if pb % 2 == 0 else 1.5), 0.3, 0.002, 0.12, (1, .5, .2)), t, 0.22)
        add(music, drum(70, 0.12), t, 0.2 if pb in (0, 2) else 0.0)
        add(music, noise(0.04, 0.01), t + B / 2, 0.05 if not bright else 0.08)
        if bright: add(music, noise(0.05, 0.02), t + B * 0.75, 0.04)
        f = mel[(beat * 2) % 16]
        if f: add(music, whistle(f * (1.0 if not bright else 1.122), B * 0.9), t, 0.035)
        f2 = mel[(beat * 2 + 1) % 16]
        if f2 and bright: add(music, whistle(f2 * 1.122, B * 0.45), t + B / 2, 0.03)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # record scratch before the app reveal
    n = int(0.35 * SR); x = np.arange(n) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(600 - 1400 * x) / SR) * rng.standard_normal(n) * 0.5 * np.exp(-x / 0.2), S[3] - 0.45, 0.35)
    # slippers on entry, each montage visit and exit
    slipper(S[0] + NB_IN - 0.2)
    for t0 in DAY_T: slipper(S[1] + t0 - 0.1, 0.25); add(sfx, noise(0.25, 0.08), S[1] + t0 + 0.1, 0.08)   # packet rustle
    slipper(S[6] + 2.0, 0.3); slipper(S[6] + 2.4, 0.25)
    # pen click, taps, buzz, cash, ding
    add(sfx, tone(3000, 0.04, 0.0005, 0.01, (1,)), S[3] + 2.6, 0.2)
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[4] + LIM_SET, 0.14)
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[4] + TRY_T, 0.14)
    n = int(0.4 * SR); x = np.arange(n) / SR
    add(sfx, np.sign(np.sin(2 * np.pi * 110 * x)) * env(n, 0.005, 0.25), S[4] + DENY_T, 0.12)
    add(sfx, noise(0.3, 0.1), S[5] + PAY_T + 0.2, 0.12)
    for i, fq in enumerate((784, 988, 1175, 1568)): add(sfx, tone(fq, 0.8, 0.002, 0.3), S[5] + PAY_T + 0.5 + i * 0.07, 0.07)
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
        sheet.save(os.path.join(HERE, "stills_03.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    wav = os.path.join(HERE, "mix_03.wav"); out = os.path.join(HERE, "reel-03-udhaar-wala-dost.mp4")
    make_audio(wav)
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", out], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("done", N, out)
