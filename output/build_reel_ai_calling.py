"""Bonus reel · "हर भाषा में, हर कॉल" · SayKart AI calling · Live
A shopkeeper's hands are full and the counter phone keeps ringing. SayKart AI picks up, talks to each caller in their own
language (Hindi, Marathi, English, + more), and writes every call down as an order waiting for confirmation.
Captions carry the story; music + SFX + a Kokoro voice-over (narrator, callers on a phone line, the AI). No prices, stats or city names.
Usage:
  python3 output/build_reel_ai_calling.py stills 1,5,9,13,19,25,29,33   -> output/stills_ai.jpg
  python3 output/build_reel_ai_calling.py                               -> output/reel-ai-calling-har-bhasha.mp4
  python3 output/build_reel_ai_calling.py --rec screen.mp4              -> same, real app recording in the orders phone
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

# ======================= new look: winter evening, aqua wall, string lights =======================
AQUA = (196, 228, 232); AQUA_D = (150, 200, 208); PLUM = (110, 60, 120); PLUM_D = (86, 44, 96)
WOOD = (120, 78, 52); WOOD_L = (152, 104, 70); LAV = (228, 218, 244); LAV_D = (206, 192, 232)
MAROON = (150, 44, 60); MAROON_D = (120, 32, 46)

def shop_draw(d, S):
    rnd = random.Random(42)
    d.rectangle((0, 0, W * S, 1400 * S), fill=AQUA)
    for y in range(560, 1400, 80):                       # tile pattern
        for x in range(0, W + 80, 80):
            xx = x + (40 if (y // 80) % 2 else 0)
            d.polygon([((xx) * S, (y - 18) * S), ((xx + 18) * S, y * S), (xx * S, (y + 18) * S), ((xx - 18) * S, y * S)],
                      outline=AQUA_D, width=3 * S)
    d.rectangle((0, 0, W * S, 140 * S), fill=PLUM)       # plum shutter
    for y in range(10, 140, 20): d.line((0, y * S, W * S, y * S), fill=PLUM_D, width=3 * S)
    d.rectangle((0, 136 * S, W * S, 156 * S), fill=(60, 30, 66))
    # string lights
    pts = [(x, 200 + 40 * math.sin(x / W * math.pi * 3)) for x in range(0, W + 1, 20)]
    d.line([(x * S, y * S) for x, y in pts], fill=(60, 60, 70), width=3 * S)
    for i, (x, y) in enumerate(pts[::3]):
        c = [MUST, (240, 120, 60), (120, 200, 120), (240, 90, 140)][i % 4]
        d.ellipse(((x - 10) * S, (y + 4) * S, (x + 10) * S, (y + 30) * S), fill=c)
    # shelves
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), PLUM, WHITE, (60, 160, 200)]
    for sy in (600, 860, 1120):
        x = 50
        while x < W - 80:
            c = rnd.choice(cols); w, h = rnd.randint(60, 90), rnd.randint(90, 150)
            if rnd.random() < 0.55:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 8) * S, (sy - h * 0.7) * S, (x + w - 8) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            else:
                d.ellipse((x * S, (sy - h * 0.8) * S, (x + w) * S, sy * S), fill=c)
                d.rectangle(((x + w * 0.3) * S, (sy - h) * S, (x + w * 0.7) * S, (sy - h * 0.7) * S), fill=c)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 22) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 22) * S, W * S, (sy + 32) * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1400 * S, W * S, 1440 * S), fill=WOOD_L)
    for x in range(0, W, 180): d.line((x * S, 1440 * S, x * S, H * S), fill=(100, 62, 40), width=4 * S)

BG = L.pil_bg(shop_draw, AQUA)
def counter(img): img[1400:] = BG[1400:]

def bg_lav():
    bg = np.full((H, W, 3), LAV, np.uint8)
    for k in range(-H, W + H, 90):
        cv2.line(bg, (k, 0), (k + H, H), LAV_D, 22, cv2.LINE_AA)
    return bg
BG_LV = bg_lav()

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
def blinkf(t, seed=0): return ((t + seed) % 3.0) < 0.12

# ======================= characters =======================
def bhaiya(img, cx, cy, s=1.0, t=0, busy=True, **kw):
    """Shopkeeper: reel_lib uncle in a maroon kurta + navy woollen cap; busy = sack in one hand, steel scoop in the other"""
    old = L.KURTA; L.KURTA = MAROON
    S = s
    lh = rh = None
    if busy:
        bob = 14 * math.sin(t * 7)
        lh = (cx - 230 * S, cy + 330 * S + bob); rh = (cx + 240 * S, cy + 300 * S - bob)
    try: uncle(img, cx, cy, s, t, lhand=kw.pop("lhand", lh), rhand=kw.pop("rhand", rh), **kw)
    finally: L.KURTA = old
    # woollen cap
    cv2.ellipse(img, P(cx, cy - 92 * S), (int(138 * S), int(92 * S)), 0, 180, 360, NAVY, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(cx - 140 * S, cy - 104 * S), P(cx + 140 * S, cy - 70 * S), (20, 60, 130), -1, cv2.LINE_AA)
    for k in range(-5, 6): cv2.line(img, P(cx + k * 24 * S, cy - 102 * S), P(cx + k * 24 * S, cy - 72 * S), NAVY, int(3 * S), cv2.LINE_AA)
    cv2.circle(img, P(cx, cy - 186 * S), int(24 * S), MUST, -1, cv2.LINE_AA)
    if busy:
        # sack of rice/atta in left hand
        x, y = lh
        rr(img, x - 80 * S, y - 40 * S, x + 70 * S, y + 150 * S, 30 * S, (226, 206, 160))
        cv2.line(img, P(x - 60 * S, y + 40 * S), P(x + 50 * S, y + 40 * S), (190, 160, 110), int(6 * S), cv2.LINE_AA)
        cv2.circle(img, P(x, y), int(40 * S), SKIN, -1, cv2.LINE_AA)
        # steel scoop in right hand
        x, y = rh
        cv2.ellipse(img, P(x + 40 * S, y - 60 * S), (int(70 * S), int(44 * S)), -20, 0, 360, (200, 205, 215), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(x + 40 * S, y - 66 * S), (int(56 * S), int(28 * S)), -20, 0, 360, (240, 225, 180), -1, cv2.LINE_AA)
        cv2.circle(img, P(x, y), int(40 * S), SKIN, -1, cv2.LINE_AA)

def caller_spr(kind, r=120):
    """round avatar sprites: 0 = Hindi caller (man, moustache), 1 = Marathi caller (kaku, bun, bindi), 2 = English caller (young, hoodie)"""
    S = r / 120; n = 2 * r
    im = np.zeros((n, n, 3), np.uint8)
    bgc = [(255, 214, 140), (190, 230, 200), (190, 210, 250)][kind]; im[:] = bgc
    X = lambda dx: r + dx * S; Y = lambda dy: r + dy * S
    skin = [(196, 136, 96), (210, 150, 110), (180, 120, 86)][kind]
    cloth = [(60, 120, 200), (30, 140, 90), (240, 120, 40)][kind]
    cv2.ellipse(im, P(X(0), Y(150)), (int(110 * S), int(70 * S)), 0, 180, 360, cloth, -1, cv2.LINE_AA)
    if kind == 1:   # bun behind head
        cv2.circle(im, P(X(0), Y(-62)), int(34 * S), (40, 30, 30), -1, cv2.LINE_AA)
        cv2.line(im, P(X(-30), Y(120)), P(X(60), Y(70)), (200, 50, 60), int(16 * S), cv2.LINE_AA)   # saree pallu
    cv2.ellipse(im, P(X(0), Y(10)), (int(56 * S), int(66 * S)), 0, 0, 360, skin, -1, cv2.LINE_AA)
    hair = (40, 30, 30) if kind != 1 else (90, 80, 80)
    if kind == 0: cv2.ellipse(im, P(X(0), Y(-36)), (int(58 * S), int(32 * S)), 0, 180, 360, hair, -1, cv2.LINE_AA)
    if kind == 1: cv2.ellipse(im, P(X(0), Y(-30)), (int(58 * S), int(34 * S)), 0, 180, 360, hair, -1, cv2.LINE_AA)
    if kind == 2:
        for k in range(5): cv2.circle(im, P(X(-44 + k * 22), Y(-50 + 6 * abs(k - 2))), int(20 * S), hair, -1, cv2.LINE_AA)
        cv2.ellipse(im, P(X(0), Y(20)), (int(80 * S), int(100 * S)), 0, 30, 150, cloth, int(18 * S), cv2.LINE_AA)   # hood
    for sd in (-1, 1):
        cv2.circle(im, P(X(sd * 22), Y(4)), int(6 * S), INK, -1, cv2.LINE_AA)
    cv2.ellipse(im, P(X(0), Y(36)), (int(18 * S), int(9 * S)), 0, 0, 180, (120, 40, 40), -1, cv2.LINE_AA)
    if kind == 0: cv2.ellipse(im, P(X(0), Y(26)), (int(24 * S), int(7 * S)), 0, 180, 360, (40, 30, 30), -1, cv2.LINE_AA)
    if kind == 1:
        cv2.circle(im, P(X(0), Y(-22)), int(6 * S), RED, -1, cv2.LINE_AA)
        cv2.circle(im, P(X(14), Y(22)), int(4 * S), MUST, -1, cv2.LINE_AA)   # nose ring
    # phone at ear
    pts = cv2.boxPoints(((X(62), Y(10)), (26 * S, 60 * S), 15))
    cv2.fillPoly(im, [pts.astype(np.int32)], NAVY, cv2.LINE_AA)
    a = np.zeros((n, n), np.uint8); cv2.circle(a, (r, r), r - 2, 255, -1, cv2.LINE_AA)
    out = np.dstack([im, a])
    ring = np.zeros((n + 16, n + 16, 4), np.uint8)
    cv2.circle(ring, (r + 8, r + 8), r + 6, (255, 255, 255, 255), -1, cv2.LINE_AA)
    ring[8:8 + n, 8:8 + n][a > 0] = out[a > 0]
    return ring
CALLERS = [caller_spr(k) for k in range(3)]

def ai_badge(img, x, y, sc, t, on=True):
    """SayKart AI orb with sound rings"""
    if on:
        for k in range(3):
            ph = (t * 0.9 + k / 3) % 1
            cv2.circle(img, P(x, y), int((70 + 90 * ph) * sc), tuple(int(c * (0.4 + 0.6 * ph) + 255 * (0.6 - 0.6 * ph) * 0) for c in MUST),
                       max(1, int(6 * sc * (1 - ph))), cv2.LINE_AA)
    cv2.circle(img, P(x, y), int(70 * sc), NAVY, -1, cv2.LINE_AA)
    cv2.circle(img, P(x, y), int(70 * sc), MUST, int(6 * sc), cv2.LINE_AA)
    blit(img, text_spr("AI", FB, int(56 * sc), WHITE), x, y + 2 * sc)

def wave_bars(img, x, y, w, t, col=NAVY, active=True, n=15):
    for i in range(n):
        hgt = (10 + 40 * abs(math.sin(t * 9 + i * 0.9)) * (0.5 + 0.5 * math.sin(i * 1.7))) if active else 8
        xx = x - w / 2 + i * w / (n - 1)
        cv2.line(img, P(xx, y - hgt / 2), P(xx, y + hgt / 2), col, 10, cv2.LINE_AA)

# ======================= phone =======================
PW, PH = 640, 1240
def phone_frame(img, cx, cy, sc=1.0, scr=CREAM):
    w, h = PW * sc, PH * sc
    sh = img.copy(); rr(sh, cx - w / 2 + 22, cy - h / 2 + 36, cx + w / 2 + 22, cy + h / 2 + 36, 70 * sc, (0, 0, 0))
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    rr(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 74 * sc, (20, 22, 30))
    x0, y0, x1, y1 = cx - w / 2 + 20 * sc, cy - h / 2 + 20 * sc, cx + w / 2 - 20 * sc, cy + h / 2 - 20 * sc
    rr(img, x0, y0, x1, y1, 56 * sc, scr)
    rr(img, cx - 70 * sc, y0 + 14 * sc, cx + 70 * sc, y0 + 44 * sc, 15 * sc, (20, 22, 30))
    return int(x0), int(y0), int(x1), int(y1)

def app_header(img, x0, y0, x1, title):
    rr(img, x0 + 26, y0 + 70, x1 - 26, y0 + 170, 28, NAVY)
    blit(img, text_spr(title, FB, 40, WHITE), (x0 + x1) / 2, y0 + 120)

def counter_phone(img, x, y, t, ringing):
    """small phone lying on the counter, shaking + ring arcs when ringing"""
    sh = 8 * math.sin(t * 60) if ringing else 0
    pts = cv2.boxPoints(((x + sh, y), (150, 260), 78))
    cv2.fillPoly(img, [pts.astype(np.int32)], (20, 22, 30), cv2.LINE_AA)
    pts2 = cv2.boxPoints(((x + sh, y), (128, 236), 78))
    cv2.fillPoly(img, [pts2.astype(np.int32)], (90, 200, 130) if ringing else (60, 70, 90), cv2.LINE_AA)
    if ringing:
        for k in range(3):
            ph = (t * 2 + k / 3) % 1
            cv2.ellipse(img, P(x, y - 30), (int(90 + 80 * ph), int(60 + 60 * ph)), 0, 200, 340, RED, max(1, int(8 * (1 - ph))), cv2.LINE_AA)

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

# ======================= voice-over (Kokoro, assets/vo/ai-calling) =======================
import soundfile as sf
VO_DIR = os.path.join(HERE, "..", "assets", "vo", "ai-calling")
def vo_len(i):
    f = os.path.join(VO_DIR, i + ".wav")
    return sf.info(f).duration if os.path.exists(f) else 0.0
QT = [0.3, 0.3, 0.3]                                       # caller line starts (call-scene local time)
AT = [QT[c] + vo_len("c%d" % (c + 1)) + 0.15 for c in range(3)]  # AI answer starts right after the caller

# ======================= scenes (local time lt, duration d) =======================
HOOK = sticker_spr(["हाथ भरे हैं…", "फोन बज रहा है!"], 80, FB, NAVY, MUST, None, (56, 30), 40)

def sc_hook(lt, d):
    img = BG.copy()
    bhaiya(img, 430, 1000, 0.82, lt, busy=True, mood="worried", mouth="wavy", look=0.7, blink=blinkf(lt), sweat=0.8 if lt > 1.5 else 0)
    counter(img)
    counter_phone(img, 860, 1560, lt, ringing=(lt % 1.2) < 0.8)
    pop(img, HOOK, W / 2, 470, lt, 0.3, 0.38, -3)
    tagf(img, "दुकान की रोज़ की कहानी", lt, 1.0, W / 2, 700, WHITE, NAVY, 36)
    return img

CALL_T = [0.2, 1.3, 2.4]
def sc_missed(lt, d):
    img = L.rays(RAYS_N, lt, 8)
    x0, y0, x1, y1 = phone_frame(img, 540, 1180, 0.9)
    k = sum(1 for t0 in CALL_T if lt >= t0) - 1
    ringing = k >= 0 and lt - CALL_T[k] < 0.75
    cx = (x0 + x1) / 2
    if ringing:
        blit(img, text_spr("Incoming call…", FB, 40, NAVY), cx, y0 + 200)
        blit(img, CALLERS[k], cx, y0 + 380, 0.75 + 0.04 * math.sin(lt * 20))
        for sd, c in ((-1, GREEN), (1, RED)):
            cv2.circle(img, P(cx + sd * 150, y1 - 110), 52, c, -1, cv2.LINE_AA)
    else:
        blit(img, text_spr("कोई उठा नहीं पाया", FB, 40, (110, 110, 125)), cx, y0 + 200)
    for i in range(k + 1):   # missed-call notifications stack up
        if i == k and ringing: continue
        q = eo((lt - CALL_T[i] - 0.75) / 0.25)
        yy = y0 + 540 + i * 125
        rr(img, x0 + 30, yy, x1 - 30, yy + 110, 24, WHITE)
        cv2.circle(img, P(x0 + 90, yy + 55), 30, RED, -1, cv2.LINE_AA)
        blit(img, text_spr("Missed call", FB, 36, RED), x0 + 250, yy + 55, 1, q)
    capf(img, ["कॉल छूटा…"], lt, 0.3, 250, 72)
    capf(img, ["तो ऑर्डर भी छूटा?"], lt, 1.4, 1830, 64, hl={"ऑर्डर"}, rot=2, bg=MUST)
    return img

PICK = 0.9
def sc_ai(lt, d):
    img = BG_LV.copy()
    x0, y0, x1, y1 = phone_frame(img, 540, 1120, 0.9)
    cx = (x0 + x1) / 2
    on = lt > PICK
    blit(img, text_spr("SayKart AI", FB, 46, NAVY), cx, y0 + 200)
    blit(img, text_spr("कॉल चालू" if on else "Incoming call…", FB, 36, GREEN if on else (110, 110, 125)), cx, y0 + 260)
    ai_badge(img, cx, y0 + 520, 1.4, lt, on)
    if on: wave_bars(img, cx, y0 + 800, 380, lt)
    if lt < PICK + 0.3:
        q = cl((lt - PICK) / 0.3)
        cv2.circle(img, P(cx, y1 - 170), int(70 * (1 + 0.4 * q)), GREEN, -1, cv2.LINE_AA)
    capf(img, ["अब कॉल उठाएगा"], lt, 0.2, 250, 70)
    capf(img, ["SayKart AI"], lt, PICK, 390, 84, bg=NAVY, col=WHITE, rot=2)
    return img

CALLS = [
    ("हिंदी", ["भैया, 2 किलो चीनी", "और 1 साबुन भेज दो"], ["जी! 2 किलो चीनी, 1 साबुन।", "ऑर्डर नोट कर लिया"]),
    ("मराठी", ["दादा, 1 लिटर तेल आणि", "अर्धा किलो पोहे पाठवा"], ["हो! 1 लिटर तेल, अर्धा किलो पोहे.", "ऑर्डर नोंदवली"]),
    ("English", ["Hi, can you send", "1 bread and 12 eggs?"], ["Sure! 1 bread, 12 eggs.", "Order noted"]),
]
CALL_SPR = [(sticker_spr(q, 50, FB, INK, WHITE, None, (36, 22), 30), sticker_spr(a, 46, FB, WHITE, NAVY, None, (36, 22), 30),
             sticker_spr([lang], 46, FB, NAVY, MUST, None, (34, 14), 26, False)) for lang, q, a in CALLS]

def sc_call(i):
    def f(lt, d):
        img = BG_LV.copy() if i != 1 else BG.copy()
        if i == 1:   # dim shop wall so bubbles read
            img = cv2.addWeighted(img, 0.55, np.full_like(img, LAV), 0.45, 0)
        q_spr, a_spr, chip = CALL_SPR[i]; Q_T, A_T = QT[i], AT[i]
        pop(img, chip, W / 2, 240, lt, 0.1, 0.3)
        blit(img, text_spr("कॉल " + "१२३"[i] + " · भाषा:", FB, 34, NAVY), W / 2, 160, 1, cl(lt * 4))
        # caller (top-left) speaks
        cq = eo(lt / 0.35)
        blit(img, CALLERS[i], 220 - 300 * (1 - cq), 520, 1.0)
        if Q_T < lt < A_T: wave_bars(img, 220, 700, 160, lt, MUST, True, 9)
        pop(img, q_spr, 640, 560, lt, Q_T, 0.34, -2)
        # AI (right) answers in the same language
        ai_badge(img, 860, 1080, 1.1, lt, lt > A_T)
        if lt > A_T: wave_bars(img, 860, 1230, 200, lt, NAVY, True, 9)
        pop(img, a_spr, 480, 1080, lt, A_T, 0.34, 2)
        # shopkeeper keeps working at the bottom, now smiling
        bhaiya(img, 300, 1620, 0.55, lt, busy=True, mood="happy", mouth="smile", look=0.6, blink=blinkf(lt, i))
        tagf(img, "बात उसी भाषा में", lt, A_T + 0.5, 800, 1500, GREEN, WHITE, 36)
        return img
    return f

LANGS = ["हिंदी", "मराठी", "English", "+ और भाषाएँ"]
LANG_SPR = [sticker_spr([l], 52, FB, WHITE if k == 3 else NAVY, NAVY if k == 3 else WHITE, None, (36, 18), 30) for k, l in enumerate(LANGS)]
def sc_langs(lt, d):
    img = L.rays(RAYS_N, lt, 8)
    ai_badge(img, W / 2, 1060, 1.8, lt, True)
    for k, spr in enumerate(LANG_SPR):
        ang = lt * 0.6 + k * math.pi / 2
        x = W / 2 + 330 * math.cos(ang); y = 1060 + 330 * math.sin(ang) * 0.8
        blit(img, spr, x, y, 0.4 + 0.6 * back((lt - 0.2 - k * 0.2) / 0.3), cl((lt - 0.2 - k * 0.2) * 4))
    capf(img, ["ग्राहक जिस भाषा में बोले,"], lt, 0.2, 330, 62, hl={"भाषा"})
    capf(img, ["AI उसी में जवाब दे"], lt, 1.9, 1640, 66, hl={"AI"}, rot=2, bg=MUST)
    return img

ORDERS = [("Sharma ji", "चीनी 2 किलो · साबुन 1", 0), ("Kulkarni kaku", "तेल 1 लिटर · पोहे ½ किलो", 1), ("Rahul", "Bread 1 · Eggs 12", 2)]
CONF_T = [2.4, 2.9, 3.4]
def sc_orders(lt, d):
    img = BG_LV.copy()
    x0, y0, x1, y1 = phone_frame(img, 540, 1130, 0.95)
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
        app_header(img, x0, y0, x1, "कॉल से आए ऑर्डर")
        for i, (name, items, k) in enumerate(ORDERS):
            q = (lt - 0.4 - i * 0.35) / 0.3
            if q <= 0: continue
            yy = y0 + 220 + i * 230; xo = (1 - eo(q)) * 240; a = cl(q * 2)
            ov = img.copy(); rr(ov, x0 + 30 + xo, yy, x1 - 30 + xo, yy + 200, 24, WHITE); cv2.addWeighted(ov, a, img, 1 - a, 0, img)
            blit(img, CALLERS[k], x0 + 100 + xo, yy + 80, 0.42, a)
            sp = text_spr(name, FB, 36, NAVY); blit(img, sp, x0 + 160 + xo + sp.shape[1] / 2, yy + 56, 1, a)
            sp = text_spr(items, FM, 26, (100, 100, 115)); blit(img, sp, x0 + 160 + xo + sp.shape[1] / 2, yy + 104, 1, a)
            done = lt > CONF_T[i]
            rr(img, x0 + 60 + xo, yy + 140, x0 + 60 + xo + (230 if done else 330), yy + 184, 20, GREEN if done else MUST)
            sp = text_spr("Confirmed" if done else "Confirmation बाकी", FB, 26, WHITE if done else NAVY)
            blit(img, sp, x0 + 60 + xo + (115 if done else 165), yy + 162, 1, a)
            if done: tick(img, x1 - 90 + xo, yy + 160, 30, (lt - CONF_T[i]) / 0.25)
    capf(img, ["हर कॉल,"], lt, 0.2, 250, 72)
    capf(img, ["एक साफ़ ऑर्डर"], lt, 0.8, 380, 72, hl={"साफ़"}, rot=2, bg=MUST)
    return img

def sc_end(lt, d):
    img = BG.copy()
    bhaiya(img, 540, 1000, 0.82, lt, busy=False, mood="happy", mouth="big", look=0.0, blink=False, chai=lt)
    counter(img)
    counter_phone(img, 870, 1560, lt, ringing=False)
    ai_badge(img, 870, 1440, 0.5, lt, True)
    capf(img, ["हाथ भी फ्री,"], lt, 0.2, 460, 72, hl={"फ्री,"})
    capf(img, ["ऑर्डर भी पक्का"], lt, 1.0, 600, 72, hl={"पक्का"}, rot=2)
    tagf(img, "SayKart AI calling", lt, 1.7, W / 2, 1780, NAVY, WHITE, 44)
    return img

# ======================= timeline =======================
VO_OFF = 0.2
def fit(base, i): return max(base, VO_OFF + vo_len(i) + 0.3)
TL = [(sc_hook, fit(3.6, "n1")), (sc_missed, fit(3.3, "n2")), (sc_ai, fit(3.2, "n3"))] + \
     [(sc_call(c), max(4.2, AT[c] + vo_len("a%d" % (c + 1)) + 0.35)) for c in range(3)] + \
     [(sc_langs, fit(3.2, "n4")), (sc_orders, fit(4.0, "n5")), (sc_end, fit(3.2, "n6"))]
VO_PLAN = [("n1", 0, VO_OFF), ("n2", 1, VO_OFF), ("n3", 2, VO_OFF)] + \
          sum([[("c%d" % (c + 1), 3 + c, QT[c]), ("a%d" % (c + 1), 3 + c, AT[c])] for c in range(3)], []) + \
          [("n4", 6, VO_OFF), ("n5", 7, VO_OFF), ("n6", 8, VO_OFF)]
KINDS = ["whip", "zoom", "whip", "whip", "whip", "zoom", "whip", "whip"]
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

# ======================= audio: marimba + tabla-ish groove, phone rings, AI chimes =======================
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(11)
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
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    def ring(t0, dur=0.7, g=0.16):
        n = int(dur * SR); x = np.arange(n) / SR
        s = (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > 0)
        s *= np.minimum(1, x / 0.01) * np.minimum(1, (dur - x) / 0.02); add(sfx, s, t0, g)
    S = STARTS
    BPM = 112; B = 60 / BPM
    chords = [(220.0, 277.2, 329.6), (196.0, 246.9, 293.7), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]   # A G F G
    mel = [659.3, 0, 587.3, 659.3, 784.0, 0, 659.3, 587.3, 523.3, 0, 587.3, 0, 659.3, 587.3, 523.3, 440.0]
    t = 0.0; beat = 0
    while t < MAIN_END:
        pb = beat % 4; bar = (beat // 4) % 4
        tense = t < S[2]                     # rings and missed calls: sparse, tense
        bright = t >= S[2] + PICK            # AI picks up: full groove
        add(music, tone(chords[bar][0] / 2, 0.4, 0.004, 0.18, (1, .4)), t, 0.22 if pb in (0, 2) else 0.0)
        add(music, drum(95, 0.10, 1.2), t, 0.18 if pb in (0, 2) else 0.0)          # dagga
        add(music, tone(520, 0.12, 0.001, 0.05, (1, .6, .3)), t + B / 2, 0.06 if not tense else 0.03)   # tabla-ish na
        if bright:
            add(music, tone(620, 0.1, 0.001, 0.04, (1, .5)), t + B * 0.75, 0.04)
            add(music, noise(0.05, 0.02), t + B / 2, 0.05)
            for k, fq in enumerate(chords[bar]):
                if pb == 0: add(music, tone(fq * 2, 1.6, 0.01, 0.6, (1, .2)), t, 0.035)
            f = mel[(beat * 2) % 16]
            if f: add(music, tone(f, B * 0.6, 0.001, 0.12, (1, .3, .1)), t, 0.05)     # marimba
            f2 = mel[(beat * 2 + 1) % 16]
            if f2: add(music, tone(f2, B * 0.5, 0.001, 0.1, (1, .3, .1)), t + B / 2, 0.04)
        elif pb == 0:
            add(music, tone(chords[bar][1], 1.4, 0.05, 0.5, (1, .3)), t, 0.04)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    # phone rings in the hook and missed-call scene
    for t0 in np.arange(0.0, 4.0, 1.2): ring(S[0] + t0, 0.7, 0.08)
    for t0 in CALL_T: ring(S[1] + t0, 0.7, 0.14); add(sfx, tone(330, 0.25, 0.002, 0.1, (1, .3)), S[1] + t0 + 0.78, 0.1)
    # pickup click + AI chime
    add(sfx, noise(0.03, 0.006), S[2] + PICK, 0.3)
    for i, fq in enumerate((880, 1320)): add(sfx, tone(fq, 0.5, 0.002, 0.2, (1, .2)), S[2] + PICK + 0.05 + i * 0.09, 0.08)
    # each call: soft ring, pop on caller bubble, chime on AI answer, typing ticks
    for c in range(3):
        s0 = S[3 + c]
        ring(s0 + 0.0, 0.35, 0.07)
        add(sfx, tone(700, 0.08, 0.001, 0.03, (1, .3)), s0 + QT[c] - 0.1, 0.1)
        for i, fq in enumerate((988, 1319)): add(sfx, tone(fq, 0.4, 0.002, 0.15, (1, .2)), s0 + AT[c] - 0.2 + i * 0.08, 0.05)
    # orders slide in, confirmations ding
    for i in range(3): add(sfx, whoosh(0.2), S[7] + 0.4 + i * 0.35, 0.06)
    for i, t0 in enumerate(CONF_T): add(sfx, tone(1046.5 * (1 + 0.25 * i), 0.5, 0.002, 0.2), S[7] + t0, 0.08)
    for b in range(1, len(TL)): add(sfx, whoosh(0.36), S[b] - 0.2, 0.16)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    # voice: callers through a phone-line band-pass, AI with a light sheen, narrator clean; music ducked under it
    vo = np.zeros(Ln)
    def load(i, filt):
        f = os.path.join(VO_DIR, i + ".wav")
        if not os.path.exists(f): return None
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", filt, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                         capture_output=True).stdout, np.float32).astype(np.float64)
        return x / (np.max(np.abs(x)) + 1e-9) * 0.9
    for i, sc_i, off in VO_PLAN:
        filt = ("highpass=f=350,lowpass=f=3200,acompressor=threshold=0.2:ratio=4,volume=1.2" if i[0] == "c" else
                "highpass=f=90,aecho=0.8:0.5:30:0.12,acompressor=threshold=0.3:ratio=3" if i[0] == "a" else
                "highpass=f=80,acompressor=threshold=0.25:ratio=3,treble=g=2")
        x = load(i, filt)
        if x is not None: add(vo, x * (0.85 if i[0] == "c" else 1.0), S[sc_i] + off)
    e = np.convolve(np.abs(vo), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
    if np.any(e > 1e-4): e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.clip(np.convolve(e, k_, "full")[:Ln], 0, 1)
    bed = np.tanh(music * 1.3 * (1 - 0.65 * e)) * 0.5 + sfx * (1 - 0.45 * e) * 0.7
    mix = np.tanh((vo * 0.95 + bed) * 1.1); mix /= np.max(np.abs(mix)) / 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        sheet = Image.new("RGB", (360 * 4, 640 * ((len(ts) + 3) // 4)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((360, 640)), ((i % 4) * 360, (i // 4) * 640))
        sheet.save(os.path.join(HERE, "stills_ai.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    wav = os.path.join(HERE, "mix_ai.wav"); out = os.path.join(HERE, "reel-ai-calling-har-bhasha.mp4")
    make_audio(wav)
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", out], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("done", N, out)
