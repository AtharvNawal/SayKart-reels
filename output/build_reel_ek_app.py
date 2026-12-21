"""Brand reel · "One app. The whole dukaan." · Kavita didi's shop, morning to night · Live features only

One continuous shop scene: the sun (then the moon) moves across the sky band while the phone flips through one live feature
per hour of the day. English on-screen text, Hinglish voice-over (assets/vo/ek-app, from output/make_vo_ek_app.py),
music ducked under the voice. Phone screens are illustrations; no prices, amounts or numbers anywhere.
Usage:
  python3 output/build_reel_ek_app.py stills 1.5,5,9,13,18,22,27,31   -> output/stills_ek_app.jpg
  python3 output/build_reel_ek_app.py                                  -> output/reel-ek-app-poori-dukaan.mp4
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
VO_DIR = os.path.join(HERE, "..", "assets", "vo", "ek-app")
def vo_len(i):
    import soundfile as sf
    fp = os.path.join(VO_DIR, i + ".wav")
    return sf.info(fp).duration if os.path.exists(fp) else 2.5

# ======================= timeline =======================
# beat: (id, clock label, sun position 0 dawn .. 1 dusk, >1 night)
BEATS = [("h", "7 AM", 0.02), ("b1", "8 AM", 0.12), ("b2", "11 AM", 0.38), ("b3", "2 PM", 0.6), ("b4", "6 PM", 0.92),
         ("b5", "8 PM", 1.25), ("b6", "9 PM", 1.45), ("b7", "10 PM", 1.7)]
VO_AT = 0.1
MIN_D = [2.4, 2.6, 2.9, 2.8, 2.5, 2.5, 2.1, 2.3]   # shortest each beat can be and still finish its phone animation
DURS = [max(MIN_D[i], vo_len(b[0]) + VO_AT + 0.12) for i, b in enumerate(BEATS)]   # lines run back to back, no dead air
END_D = max(2.4, vo_len("e") + 0.5)
STARTS = [0.0]
for d in DURS: STARTS.append(STARTS[-1] + d)
END_T0 = STARTS[-1]
MAIN_END = END_T0 + END_D
LOGO_IN = 1.0
LOGO_FR = L.LOGO[int(LOGO_IN * 30):]
LOGO_DUR = len(LOGO_FR) / 30
DUR = MAIN_END + LOGO_DUR + 0.5

def sunpos(T):
    """continuous time-of-day value interpolated between beats"""
    for i in range(len(BEATS)):
        if T < STARTS[i + 1]:
            a = BEATS[i][2]; b = BEATS[i + 1][2] if i + 1 < len(BEATS) else 1.9
            return a + (b - a) * eio((T - STARTS[i]) / DURS[i])
    return 1.9

# ======================= new look: bright mint-and-peach corner shop =======================
PEACH = (255, 226, 200); MINTW = (214, 238, 226); WOOD = (176, 112, 64); WOOD_L = (204, 140, 86); WOOD_D = (140, 84, 46)
def shop_draw(d, S):
    rnd = random.Random(8)
    d.rectangle((0, 0, W * S, 1700 * S), fill=MINTW)
    for x in range(0, W, 90): d.rectangle((x * S, 640 * S, (x + 45) * S, 1700 * S), fill=(206, 232, 219))   # wall stripes
    # window frame showing the sky band at the top
    d.rectangle((0, 600 * S, W * S, 660 * S), fill=(255, 255, 255))
    d.rectangle((0, 655 * S, W * S, 668 * S), fill=(190, 214, 204))
    # bunting
    for k in range(13):
        x = k * 90
        d.polygon([(x * S, 680 * S), ((x + 80) * S, 680 * S), ((x + 40) * S, 740 * S)], fill=[MUST, NAVY, (240, 120, 90), GREEN][k % 4])
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (130, 70, 140), (60, 160, 200), (250, 250, 240)]
    for sy in (980, 1250, 1520):
        x = 30
        while x < W - 60:
            c = rnd.choice(cols); w, h = rnd.randint(58, 88), rnd.randint(90, 150)
            if rnd.random() < 0.55:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 8) * S, (sy - h * 0.7) * S, (x + w - 8) * S, (sy - h * 0.45) * S), fill=(252, 246, 230))
            else:
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=20 * S, fill=(236, 240, 236))
                d.rounded_rectangle(((x + 6) * S, (sy - h * 0.7) * S, (x + w - 6) * S, (sy - 6) * S), radius=14 * S,
                                    fill=rnd.choice([(232, 180, 60), (200, 110, 50), (150, 170, 60), (240, 220, 170)]))
                d.rounded_rectangle(((x + 10) * S, (sy - h - 12) * S, (x + w - 10) * S, (sy - h + 4) * S), radius=6 * S, fill=c)
            x += w + rnd.randint(10, 22)
        d.rectangle((0, sy * S, W * S, (sy + 22) * S), fill=WOOD_L)
        d.rectangle((0, (sy + 22) * S, W * S, (sy + 32) * S), fill=WOOD)
    d.rectangle((0, 1700 * S, W * S, H * S), fill=WOOD)
    d.rectangle((0, 1700 * S, W * S, 1736 * S), fill=WOOD_L)
    for x in range(0, W, 180): d.line((x * S, 1736 * S, x * S, H * S), fill=WOOD_D, width=4 * S)

BG_DAY = L.pil_bg(shop_draw, MINTW)
BG_NIGHT = (BG_DAY.astype(np.float32) * np.array([0.62, 0.62, 0.78]) + np.array([10, 8, 30])).clip(0, 255).astype(np.uint8)

SKY_Y = 600
def sky_cols(p):
    keys = [(0.0, (255, 190, 150), (255, 236, 200)), (0.3, (120, 190, 240), (200, 232, 250)), (0.9, (250, 140, 90), (255, 200, 140)),
            (1.2, (40, 50, 110), (120, 90, 140)), (1.9, (10, 20, 50), (30, 40, 80))]
    for (a, t1, b1), (b, t2, b2) in zip(keys, keys[1:]):
        if p <= b:
            k = cl((p - a) / (b - a))
            return tuple(t1[i] * (1 - k) + t2[i] * k for i in range(3)), tuple(b1[i] * (1 - k) + b2[i] * k for i in range(3))
    return keys[-1][1], keys[-1][2]
_g = np.linspace(0, 1, SKY_Y)[:, None, None]
STARS = [(random.Random(k).randint(0, W), random.Random(k + 99).randint(20, 520)) for k in range(50)]
def draw_sky(img, p, t):
    top, bot = sky_cols(p)
    img[:SKY_Y] = (np.array(top) * (1 - _g) + np.array(bot) * _g).astype(np.uint8)
    if p > 1.1:
        a = cl((p - 1.1) / 0.3)
        for k, (x, y) in enumerate(STARS):
            tw = 0.6 + 0.4 * math.sin(t * 3 + k)
            c = tuple(int(img[y, x, i] * (1 - a * tw) + 240 * a * tw) for i in range(3))
            cv2.circle(img, (x, y), 2 + k % 2, c, -1, cv2.LINE_AA)
    # sun (0..1) then moon (1.1..)
    if p < 1.05:
        ang = math.pi * (1 - p); x = 540 + 440 * math.cos(ang); y = 560 - 420 * math.sin(ang)
        cv2.circle(img, P(x, y), 78, (255, 230, 150), -1, cv2.LINE_AA); cv2.circle(img, P(x, y), 60, (255, 200, 60), -1, cv2.LINE_AA)
    if p > 1.1:
        q = (p - 1.1) / 0.8; ang = math.pi * (1 - q); x = 540 + 420 * math.cos(ang); y = 540 - 380 * math.sin(ang)
        cv2.circle(img, P(x, y), 56, (250, 240, 210), -1, cv2.LINE_AA)
        cv2.circle(img, P(x + 24, y - 14), 50, tuple(int(c) for c in img[min(SKY_Y - 1, int(y)), min(W - 1, int(x + 90))]), -1, cv2.LINE_AA)
    # rooftops
    for x0, w, h in ((0, 200, 90), (180, 150, 140), (320, 220, 70), (560, 170, 120), (720, 160, 80), (860, 220, 130)):
        cv2.rectangle(img, (x0, SKY_Y - h), (x0 + w, SKY_Y), tuple(int(c * 0.55) for c in sky_cols(p)[0]), -1)
        if p > 1.0:
            for wy in range(SKY_Y - h + 20, SKY_Y - 20, 40):
                for wx in range(x0 + 20, x0 + w - 30, 50):
                    if (wx * 7 + wy) % 3: cv2.rectangle(img, (wx, wy), (wx + 18, wy + 18), (255, 214, 120), -1)

def bg_at(T, t):
    p = sunpos(T); n = cl((p - 0.85) / 0.45)
    img = cv2.addWeighted(BG_DAY, 1 - n, BG_NIGHT, n, 0) if 0 < n < 1 else (BG_NIGHT.copy() if n >= 1 else BG_DAY.copy())
    draw_sky(img, p, t)
    if n > 0.3:   # tube light on at night
        cv2.rectangle(img, (330, 700), (750, 718), (255, 255, 245), -1)
    return img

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
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), x, y, lt, t0, 0.34, rot, out_t)
def blinkf(t, seed=0): return ((t + seed) % 3.1) < 0.12

# ======================= character: Kavita didi =======================
SK = (200, 140, 100); SK_D = (168, 110, 76); HAIR = (30, 22, 22)
KUR = (120, 70, 150); KUR_D = (96, 52, 124); DUP = (250, 196, 60)
def kavita(img, cx, cy, s=1.0, t=0, mouth="smile", blink=False, look=0.0, mood="neutral", rhand=None, lhand=None, wave_=0.0):
    """Kavita didi, ~40: purple kurta with a mustard dupatta, side braid, small bindi, bangles"""
    S = s; X = lambda dx: cx + dx * S; Y = lambda dy: cy + dy * S
    body = np.array([P(X(-165), Y(200)), P(X(165), Y(200)), P(X(215), Y(620)), P(X(-215), Y(620))], np.int32)
    cv2.fillPoly(img, [body], KUR, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(165 * S), int(60 * S)), 0, 180, 360, KUR, -1, cv2.LINE_AA)
    for k in range(4): cv2.circle(img, P(X(0), Y(250 + k * 40)), int(6 * S), MUST, -1, cv2.LINE_AA)   # kurta buttons
    cv2.rectangle(img, P(X(-36), Y(110)), P(X(36), Y(180)), SK_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(178)), (int(60 * S), int(40 * S)), 0, 0, 180, SK_D, -1, cv2.LINE_AA)   # neckline
    # dupatta over both shoulders
    for sd in (-1, 1):
        pts = np.array([P(X(sd * 70), Y(170)), P(X(sd * 165), Y(190)), P(X(sd * 150), Y(620)), P(X(sd * 90), Y(620))], np.int32)
        cv2.fillPoly(img, [pts], DUP, cv2.LINE_AA)
        cv2.line(img, P(X(sd * 90), Y(260)), P(X(sd * 100), Y(620)), (220, 160, 40), int(6 * S), cv2.LINE_AA)
    def arm(sd, hand):
        sh = (X(sd * 150), Y(240))
        if hand is None: hand = (X(sd * 190), Y(560))
        el = ((sh[0] + hand[0]) / 2 + sd * 40 * S, (sh[1] + hand[1]) / 2 + 30 * S)
        limb(img, sh, el, hand, 66 * S, KUR)
        cv2.circle(img, P(*hand), int(32 * S), SK, -1, cv2.LINE_AA)
        for k in range(2):   # bangles
            bx, by = el[0] + (hand[0] - el[0]) * (0.72 + 0.08 * k), el[1] + (hand[1] - el[1]) * (0.72 + 0.08 * k)
            cv2.circle(img, P(bx, by), int(30 * S), (RED, GREEN)[k], int(6 * S), cv2.LINE_AA)
        return hand
    arm(-1, lhand); arm(1, rhand)
    hx = lambda dx: X(dx + look * 16)
    # braid over the shoulder
    for k in range(6):
        cv2.ellipse(img, P(X(-110 - k * 4), Y(60 + k * 46)), (int(30 * S), int(30 * S)), 0, 0, 360, HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(0)), (int(114 * S), int(136 * S)), 0, 0, 360, SK, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex, ey = hx(sd * 44), Y(-6)
        tl = (8 if mood == "worried" else 0) * sd
        cv2.line(img, P(ex - 22 * S, ey - 38 * S + tl * S), P(ex + 22 * S, ey - 40 * S - tl * S), (40, 30, 30), int(8 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        elif mood == "happy": cv2.ellipse(img, P(ex, ey + 6 * S), (int(15 * S), int(11 * S)), 0, 180, 360, INK, int(6 * S), cv2.LINE_AA)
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
    else:
        cv2.line(img, P(hx(-26), my), P(hx(26), my + 3 * S), (140, 40, 50), int(7 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(hx(0), Y(-62)), (int(122 * S), int(90 * S)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)
    cv2.line(img, P(hx(10), Y(-150)), P(hx(10), Y(-96)), (90, 60, 50), int(4 * S), cv2.LINE_AA)
    cv2.circle(img, P(hx(0), Y(-46)), int(9 * S), RED, -1, cv2.LINE_AA)
    for sd in (-1, 1): cv2.circle(img, P(hx(sd * 116), Y(40)), int(10 * S), MUST, -1, cv2.LINE_AA)
    if mood == "worried": L.teardrop(img, hx(110), Y(-60 + 40 * ((t * 1.2) % 1)), 12 * S, (120, 190, 240))

# ======================= phone + illustrative screens (no amounts, no numbers) =======================
PCX, PCY, PSC = 700, 1150, 0.78
PW, PH = 640, 1240
SW, SH = int((PW - 40) * PSC), int((PH - 40) * PSC)
def phone_body(img):
    w, h = PW * PSC, PH * PSC
    sh = img.copy(); rr(sh, PCX - w / 2 + 22, PCY - h / 2 + 36, PCX + w / 2 + 22, PCY + h / 2 + 36, 70 * PSC, (0, 0, 0))
    cv2.addWeighted(sh, 0.22, img, 0.78, 0, img)
    rr(img, PCX - w / 2, PCY - h / 2, PCX + w / 2, PCY + h / 2, 74 * PSC, (20, 22, 30))
    return int(PCX - SW / 2), int(PCY - SH / 2)
MASK = np.zeros((SH, SW), np.uint8); rr(MASK, 0, 0, SW - 1, SH - 1, 56 * PSC, 255)

def T(txt, f, size, col): return text_spr(txt, f, size, col)
def lt_(s, txt, f, size, col, x, y, a=1.0):   # left-aligned text
    sp = T(txt, f, size, col); blit(s, sp, x + sp.shape[1] / 2, y, 1, a)
def header(s, title, col=NAVY):
    rr(s, 20, 60, SW - 20, 140, 22, col); blit(s, T(title, FB, 32, WHITE), SW / 2, 100)
def row(s, y, txt, q, right=None, rcol=GREEN, sub=None):
    if q <= 0: return
    xo = (1 - eo(q)) * 160; a = cl(q * 2)
    rr(s, 24 + xo, y, SW - 24 + xo, y + 78, 18, WHITE)
    lt_(s, txt, FB, 26, NAVY, 46 + xo, y + (28 if sub else 39), a)
    if sub: lt_(s, sub, FM, 20, (120, 120, 135), 46 + xo, y + 56, a)
    if right == "tick": tick(s, SW - 62 + xo, y + 39, 18, q - 0.4)
    elif right:
        sp = T(right, FB, 20, WHITE); rr(s, SW - 50 - sp.shape[1] + xo, y + 22, SW - 34 + xo, y + 56, 14, rcol)
        blit(s, sp, SW - 42 - sp.shape[1] / 2 + xo, y + 39, 1, a)
def button(s, txt, lt, t_press, col=NAVY, done=None):
    by = SH - 110; press = t_press - 0.08 < lt < t_press + 0.12
    c = GREEN if done is not None and lt > done else col
    rr(s, 34, by - 44 + (5 if press else 0), SW - 34, by + 44, 26, c)
    blit(s, T(txt, FB, 30, WHITE), SW / 2, by + (3 if press else 0))
    if t_press - 0.55 < lt < t_press + 0.15:
        q = eo((lt - t_press + 0.55) / 0.45); cv2.circle(s, P(SW / 2 + 60, by + 200 - 180 * q), 36, SK, -1, cv2.LINE_AA)

def scr_home(s, lt):
    header(s, "SayKart")
    for i, (lab, c) in enumerate((("Billing", MUST), ("Khata", (240, 120, 90)), ("Stock", GREEN), ("Din ka hisaab", NAVY))):
        q = (lt - 0.3 - i * 0.12) / 0.3
        if q <= 0: continue
        x0 = 30 + (i % 2) * (SW - 60) / 2; y0 = 180 + (i // 2) * 200
        rr(s, x0 + 8, y0, x0 + (SW - 60) / 2 - 8, y0 + 180, 24, c)
        blit(s, T(lab, FB, 24 if len(lab) > 8 else 30, WHITE), x0 + (SW - 60) / 4, y0 + 90, 0.6 + 0.4 * back(q), cl(q * 2))
    for i in range(3): row(s, 600 + i * 92, ("Bill", "Khata", "Stock")[i] + " · today", (lt - 0.8 - i * 0.15) / 0.3)

KH_ROWS = ["Ramesh · udhaar", "Sunita · udhaar", "Pappu · udhaar", "Stock · aata, dal"]
def scr_import(s, lt):
    header(s, "Import your books")
    flash = 1.1
    if lt < flash + 0.3:   # camera viewfinder over a khata page
        rr(s, 40, 170, SW - 40, 720, 18, (40, 40, 46))
        rr(s, 70, 200, SW - 70, 690, 8, (252, 246, 228))
        rnd = random.Random(2)
        for k in range(10):
            y = 230 + k * 45; cv2.line(s, P(90, y + 18), P(SW - 90, y + 18), (190, 205, 225), 2, cv2.LINE_AA)
            pts = [P(100 + j * 14, y + 6 * math.sin(j * 1.7 + rnd.random() * 6)) for j in range(rnd.randint(10, 20))]
            cv2.polylines(s, [np.array(pts, np.int32)], False, (60, 70, 140), 3, cv2.LINE_AA)
        for (cx, cy) in ((60, 190), (SW - 60, 190), (60, 700), (SW - 60, 700)):
            cv2.circle(s, P(cx, cy), 10, MUST, -1, cv2.LINE_AA)
        cv2.circle(s, P(SW / 2, SH - 110), 46, WHITE, 8, cv2.LINE_AA); cv2.circle(s, P(SW / 2, SH - 110), 32, WHITE, -1, cv2.LINE_AA)
        if flash < lt: s[:] = cv2.addWeighted(s, 1 - cl(1 - (lt - flash) / 0.3), np.full_like(s, 255), cl(1 - (lt - flash) / 0.3), 0)
    else:
        lt_(s, "Records ready", FB, 28, GREEN, 40, 190)
        for i, r in enumerate(KH_ROWS): row(s, 230 + i * 92, r, (lt - flash - 0.4 - i * 0.18) / 0.3, "tick")

def scr_search(s, lt):
    header(s, "New bill")
    rr(s, 24, 170, SW - 24, 240, 30, WHITE)
    words = ["cheeni", "shakkar", "sakhar"]; k = min(2, int(max(0, lt - 0.4) / 1.0))
    w = words[k]; typed = w[:int(cl((lt - 0.4 - k * 1.0) / 0.45) * len(w))]
    lt_(s, "🔍" if False else typed + ("|" if int(lt * 3) % 2 else ""), FB, 28, NAVY, 54, 205)
    for i in range(3):
        if lt > 0.4 + i * 1.0 + 0.5:
            sp = sticker_spr([words[i]], 22, FB, WHITE, (240, 120, 90), None, (18, 8), 16, False)
            blit(s, sp, 90 + i * 150, 290)
    if lt > 0.95:
        q = (lt - 0.95) / 0.3
        row(s, 340, "Sugar", q, "tick", sub="found")
        cv2.arrowedLine(s, P(SW / 2, 440), P(SW / 2, 490), NAVY, 5, cv2.LINE_AA, tipLength=0.4) if q > 0.5 else None
        lt_(s, "Same item, any name", FM, 22, (110, 110, 125), 60, 520, cl(q))

def scr_staff(s, lt):
    header(s, "Counter phone")
    lt_(s, "Staff PIN", FB, 28, NAVY, 40, 190)
    nd = int(cl((lt - 0.4) / 1.0) * 4)
    for k in range(4):
        cv2.circle(s, P(SW / 2 - 105 + k * 70, 260), 18, NAVY if k < nd else (210, 214, 224), -1, cv2.LINE_AA)
    for r in range(3):
        for c in range(3):
            x, y = SW / 2 - 130 + c * 130, 360 + r * 96
            if lt > 1.5: continue
            press = (r * 3 + c) == min(8, int(max(0, lt - 0.4) / 0.25)) and lt < 1.4
            cv2.circle(s, P(x, y), 38, (220, 226, 236) if not press else MUST, -1, cv2.LINE_AA)
    if lt > 1.5:
        q = (lt - 1.5) / 0.3
        row(s, 360, "Staff logged in", q, "tick")
        lt_(s, "Shop language", FB, 26, NAVY, 40, 500, cl(q - 0.5))
        for i, lab in enumerate(("हिंदी", "मराठी", "English")):
            on = i == (int((lt - 2.0) / 0.6) % 3) if lt > 2.0 else i == 0
            sp = sticker_spr([lab], 24, FB, WHITE if on else NAVY, NAVY if on else WHITE, None, (20, 10), 18, False)
            blit(s, sp, 90 + i * 150, 560, 1, cl(q - 0.6))

def scr_rush(s, lt):
    header(s, "Bills open")
    for i in range(4):
        q = (lt - 0.2 - i * 0.25) / 0.3
        row(s, 170 + i * 92, f"Customer {'ABCD'[i]}", q, "Saved" if lt > 2.1 else "Open", GREEN if lt > 2.1 else MUST)
    button(s, "Save all", lt, 1.9, NAVY, done=2.05)

def scr_offline(s, lt):
    header(s, "Billing")
    on = lt > 2.0
    pill = sticker_spr(["Online · synced" if on else "Offline"], 22, FB, WHITE, GREEN if on else RED, None, (18, 8), 16, False)
    blit(s, pill, SW / 2, 190)
    for i in range(4): row(s, 240 + i * 92, f"Bill {'ABCD'[i]}", (lt - 0.3 - i * 0.3) / 0.3, "tick" if on else "Saved", MUST)
    if on: tick(s, SW / 2 + pill.shape[1] / 2 + 26, 190, 18, (lt - 2.0) / 0.25)

def scr_limit(s, lt):
    header(s, "Khata · Pappu")
    for i, r in enumerate(("Monday", "Wednesday", "Friday")):
        row(s, 170 + i * 92, r, (lt - 0.1 - i * 0.15) / 0.3, "Udhaar", RED)
    lt_(s, "Udhaar limit", FB, 26, NAVY, 40, 480)
    rr(s, 40, 510, SW - 40, 550, 20, (225, 225, 230))
    f = cl((lt - 0.5) / 1.0); full = lt > 1.5
    if f > 0.05: rr(s, 40, 510, 40 + (SW - 80) * f, 550, 20, RED if full else MUST)
    if full:
        q = (lt - 1.5) / 0.3
        sp = sticker_spr(["Limit reached"], 28, FB, WHITE, RED, None, (22, 12), 18)
        blit(s, sp, SW / 2 + math.sin((lt - 1.5) * 50) * 10 * math.exp(-(lt - 1.5) * 6), 640, 0.5 + 0.5 * back(q), cl(q * 3))

def scr_close(s, lt):
    header(s, "Din ka hisaab")
    base, hmax = 700, 420
    for i, (lab, col, t0) in enumerate((("Bills", MUST, 0.2), ("Cash", (60, 170, 200), 0.8))):
        x = SW / 2 - 90 + i * 180; p = eo(cl((lt - t0) / 0.8))
        rr(s, x - 50, base - hmax, x + 50, base, 22, (225, 228, 234))
        if p > 0.05: rr(s, x - 50, base - hmax * p, x + 50, base, 22, col)
        blit(s, T(lab, FB, 26, NAVY), x, base + 34)
        if lt > t0 + 0.8: tick(s, x, base - hmax - 40, 24, (lt - t0 - 0.8) / 0.25)
    if lt > 1.7:
        q = (lt - 1.7) / 0.3
        rr(s, 34, SH - 160, SW - 34, SH - 70, 26, GREEN)
        blit(s, T("Closing matched", FB, 30, WHITE), SW / 2, SH - 115, 0.6 + 0.4 * back(q), cl(q * 3))

SCREENS = [scr_home, scr_import, scr_search, scr_staff, scr_rush, scr_offline, scr_limit, scr_close]
def screen(i, lt):
    s = np.full((SH + 200, SW + 400, 3), CREAM, np.uint8); SCREENS[i](s, lt)   # padded so sliding rows can run off the edge
    return np.ascontiguousarray(s[:SH, :SW])

# ======================= per-beat staging =======================
CAPS = [(["Your whole shop day…", "in one app?"], {"one", "app?"}),
        (["Old khata?", "Snap it. Records ready."], {"Snap", "it."}),
        (["Cheeni, shakkar, sakhar", "= Sugar"], {"=", "Sugar"}),
        (["Staff PIN +", "your shop's language"], {"PIN", "language"}),
        (["Evening rush?", "Keep bills open. Save all."], {"Save", "all."}),
        (["Net gone?", "Billing goes on."], {"goes", "on."}),
        (["Udhaar limit, set."], {"limit,"}),
        (["Day closed.", "It matches!"], {"matches!"})]
BUBBLES = {2: ["\"Ek kilo sakhar dena!\""], 4: ["\"Didi, mera bill!\""], 6: ["\"Likh lo, kal dunga!\""]}
MOODS = ["neutral", "neutral", "neutral", "neutral", "worried", "worried", "neutral", "happy"]
TD = 0.22
def clock_chip(img, lab, lt):
    sp = sticker_spr([lab], 40, FB, WHITE, NAVY, None, (26, 12), 22, False)
    a = eo(lt / 0.25)
    x = 200; y = 540
    cv2.circle(img, P(x - sp.shape[1] / 2 - 22, y), 30, WHITE, -1, cv2.LINE_AA)
    cv2.circle(img, P(x - sp.shape[1] / 2 - 22, y), 30, NAVY, 4, cv2.LINE_AA)
    ang = lt * 4
    cv2.line(img, P(x - sp.shape[1] / 2 - 22, y), P(x - sp.shape[1] / 2 - 22 + 18 * math.cos(ang), y + 18 * math.sin(ang)), NAVY, 4, cv2.LINE_AA)
    blit(img, sp, x, y, 0.7 + 0.3 * back(lt / 0.3), 1)

def beat_frame(T):
    i = max(k for k in range(len(BEATS)) if STARTS[k] <= T)
    lt = T - STARTS[i]
    img = bg_at(T, T)
    if i == 5 and lt < 2.0:   # power cut: dim + candle glow
        img = (img * 0.55).astype(np.uint8)
    mood = MOODS[i] if not (i in (4, 5) and lt > 2.0) else "happy"
    talk = i in BUBBLES and 0.3 < lt < 1.4
    kavita(img, 250, 1250, 0.78, T, mouth="o" if talk and i == 4 else ("big" if mood == "happy" else "smile"), mood=mood,
           blink=blinkf(T), look=0.6, rhand=(470, 1420), lhand=(140, 1680))
    img[1700:] = (bg_at(T, T)[1700:] * (0.55 if i == 5 and lt < 2.0 else 1)).astype(np.uint8)
    # phone with sliding screens
    x0, y0 = phone_body(img)
    cur = screen(i, lt)
    if i > 0 and lt < TD:
        prev = screen(i - 1, DURS[i - 1]); off = int(eio(lt / TD) * SW)
        comb = np.concatenate([prev, cur], 1)[:, off:off + SW]
    else: comb = cur
    roi = img[y0:y0 + SH, x0:x0 + SW]; roi[MASK > 0] = comb[MASK > 0]
    rr(img, PCX - 70 * PSC, y0 + 14 * PSC, PCX + 70 * PSC, y0 + 44 * PSC, 15 * PSC, (20, 22, 30))
    clock_chip(img, BEATS[i][1], lt)
    lines, hl = CAPS[i]
    capf(img, lines, lt, 0.12, 330 if i else 300, 66 if i else 76, hl=hl, bg=MUST if i == 0 else WHITE, rot=(-2, 2)[i % 2])
    if i in BUBBLES:
        pop(img, sticker_spr(BUBBLES[i], 34, FB, INK, WHITE, None, (22, 12), 20), 210, 930, lt, 0.3, 0.3, -3, out_t=2.2)
    if i == 7 and lt > 1.8: particles_conf(img, lt, 1.8, 40, 9)
    return img

def end_frame(lt):
    img = L.rays(L.RAYS_M, lt, 8)
    kavita(img, 300, 1220, 0.9, lt, mouth="big", mood="happy", rhand=(500, 1000 - 30 * math.sin(lt * 10)), lhand=(120, 1680))
    pop(img, sticker_spr(["One app."], 96, FB, NAVY, WHITE, None, (56, 28), 36), W / 2, 420, lt, 0.15, 0.36, -3)
    pop(img, sticker_spr(["The whole dukaan."], 80, FB, WHITE, NAVY, {"dukaan."}, (50, 26), 34), W / 2, 600, lt, 0.6, 0.36, 2)
    for k, lab in enumerate(("Khata", "Billing", "Staff", "Offline", "Udhaar", "Hisaab")):
        sp = sticker_spr([lab], 34, FB, NAVY, WHITE, None, (22, 10), 18, False)
        pop(img, sp, 760 + (k % 2) * 170 - 60, 1000 + (k // 2) * 110, lt, 0.9 + k * 0.1, 0.25, (-4, 3)[k % 2])
    return img

def scene_at(T):
    if T < END_T0: return beat_frame(T)
    return end_frame(min(T, MAIN_END - 1e-3) - END_T0)

URL = text_spr("saykart.in", FB, 50, NAVY)
def frame(n):
    T = n / FPS
    if T >= MAIN_END:
        lt = T - MAIN_END
        f = LOGO_FR[min(int(lt * 30), len(LOGO_FR) - 1)].copy()
        if lt < 0.25: f = cv2.addWeighted(f, eio(lt / 0.25), scene_at(MAIN_END - 1e-3), 1 - eio(lt / 0.25), 0)
        p = (lt - (LOGO_DUR - 0.3)) / 0.35
        if p > 0: blit(f, URL, W / 2, 1540 + 20 * (1 - eo(p)), 1, cl(p))
        return f
    tc = END_T0; td = 0.14
    if tc - td <= T < tc + td:   # zoom-flash into the end card
        p = (T - (tc - td)) / (2 * td)
        a = scene_at(min(T, tc - 1e-3)); bb = scene_at(max(T, tc))
        out = zoom_img(a, 1 + 0.6 * eio(p * 2)) if p < 0.5 else zoom_img(bb, 1.6 - 0.6 * eio((p - 0.5) * 2))
        k = int(1 + 30 * math.sin(math.pi * p)) | 1
        out = cv2.GaussianBlur(out, (k, k), 0); fl = 0.5 * math.sin(math.pi * p)
        return cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0)
    return scene_at(T)

# ======================= audio: bright marimba-pop groove, claps, SFX, voice with ducking =======================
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
    def marimba(f, dur=0.5):
        n = int(dur * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x / 0.02)) * env(n, 0.001, 0.18)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def kick():
        n = int(0.4 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(55 * (1 + 2.5 * np.exp(-x / 0.03))) / SR) * env(n, 0.001, 0.16)
    def whoosh(dur=0.3):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    BPM = 112; B = 60 / BPM
    prog = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]   # C Am F G
    mel = [0, 2, 4, 2, 5, 4, 2, 1]
    scale = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    t = 0.0; beat = 0
    while t < MAIN_END:
        bar = (beat // 4) % 4; pb = beat % 4; ch = prog[bar]
        night = t >= STARTS[5]
        add(music, kick(), t, 0.5 if pb in (0, 2) else 0.0)
        if pb in (1, 3): add(music, noise(0.12, 0.05), t, 0.22)          # clap
        add(music, noise(0.03, 0.008), t + B / 2, 0.06)                   # hat
        add(music, tone(ch[0] / 2, B * 0.9, 0.005, 0.25, (1, .3)), t, 0.22)   # bass
        for k in range(2):
            add(music, marimba(ch[(beat * 2 + k) % 3] * 2), t + k * B / 2, 0.10)
        if t > STARTS[1] and pb in (0, 2):
            add(music, marimba(scale[mel[(beat // 2) % 8]] * (0.5 if night else 1), 0.6), t + B * 0.25, 0.07)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    S = STARTS
    for b in range(1, len(BEATS)): add(sfx, whoosh(0.3), S[b] - 0.15, 0.13)
    add(sfx, whoosh(0.4), END_T0 - 0.2, 0.18)
    add(sfx, noise(0.25, 0.04), S[1] + 1.1, 0.25)                                       # camera shutter
    for k in range(6): add(sfx, tone(1500, 0.04, 0.001, 0.012, (1,)), S[2] + 0.45 + k * 0.08, 0.06)  # typing
    for k in range(4): add(sfx, tone(1300, 0.06, 0.001, 0.02, (1, .2)), S[3] + 0.45 + k * 0.25, 0.08)  # PIN taps
    add(sfx, tone(1300, 0.08, 0.001, 0.02, (1, .2)), S[4] + 1.9, 0.14)                  # Save all tap
    n = int(0.5 * SR); x = np.arange(n) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(400 - 300 * x) / SR) * env(n, 0.002, 0.2), S[5] + 0.05, 0.18)   # power-down
    add(sfx, np.sign(np.sin(2 * np.pi * 110 * x)) * env(n, 0.005, 0.2), S[6] + 1.5, 0.1)   # limit buzz
    for b, t0 in ((1, 1.7), (2, 1.0), (3, 1.6), (4, 2.1), (5, 2.0), (7, 1.7)):         # success dings
        for i, fq in enumerate((988, 1319)): add(sfx, tone(fq, 0.5, 0.002, 0.2), S[b] + t0 + i * 0.07, 0.06)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(HERE, "..", "assets", "logo.mp4"),
                         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    if len(la): la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); add(sfx, la, MAIN_END, 0.45)
    vo = np.zeros(Ln)
    for k, (vid, _, _) in enumerate(BEATS + [("e", "", 0)]):
        fp = os.path.join(VO_DIR, vid + ".wav")
        if not os.path.exists(fp): continue
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fp, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                           capture_output=True).stdout, np.float32).astype(np.float64)
        raw /= np.max(np.abs(raw)) / 0.95; fd = int(0.015 * SR)
        raw[:fd] *= np.linspace(0, 1, fd); raw[-fd:] *= np.linspace(1, 0, fd)
        add(vo, raw, (S[k] if k < len(BEATS) else END_T0) + (VO_AT if k < len(BEATS) else 0.15))
    e = np.convolve(np.abs(vo), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
    if np.any(e > 1e-4): e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.clip(np.convolve(e, k_, "full")[:Ln], 0, 1)
    bed = np.tanh(music * 1.3 * (1 - 0.62 * e)) * 0.55 + sfx * (1 - 0.4 * e) * 0.75
    mix = np.tanh((vo * 1.05 + bed * 0.85) * 1.1); mix /= np.max(np.abs(mix)) / 0.89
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
        sheet.save(os.path.join(HERE, "stills_ek_app.jpg")); print("DUR", round(DUR, 2), [round(s, 2) for s in STARTS]); sys.exit()
    from multiprocessing import Pool
    wav = os.path.join(HERE, "mix_ek_app.wav"); out = os.path.join(HERE, "reel-ek-app-poori-dukaan.mp4")
    make_audio(wav)
    N = int(DUR * FPS); K = os.cpu_count() or 2
    cuts = [N * i // K for i in range(K + 1)]
    parts = [(cuts[i], cuts[i + 1], os.path.join(HERE, f"_part_ek_{i}.mp4")) for i in range(K)]
    with Pool(K) as pool: files = pool.map(render_part, parts)
    lst = os.path.join(HERE, "_parts_ek.txt")
    with open(lst, "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in files + [lst, wav]: os.remove(x)
    print("done", N, out)
