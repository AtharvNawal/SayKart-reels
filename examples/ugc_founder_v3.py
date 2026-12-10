import sys, math, random, wave, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, FB, FBI, FM, font, eo, eio, back, P, cl,
                text_spr, sticker_spr, blit, pop, uncle, girl, khata, phone_ui, counter, rays, RAYS_M, RAYS_N,
                BG_SHOP, BG_ROOM, shake_img, zoom_img, particles_conf, pil_bg)

FPS = 60

# ---------------- emoji ----------------
_em = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _em:
        f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
        _em[k] = np.array(im)
    return _em[k]

# ---------------- UGC captions (word by word) ----------------
def ugc_caption(img, text, lt, start, end, y=1330, wps=3.4, size=76, chunk=3):
    if lt < start or lt > end: return
    words = text.split()
    i = min(len(words) - 1, int((lt - start) * wps))
    c0 = (i // chunk) * chunk
    group = words[c0:c0 + chunk]
    sprs = []
    for j, w in enumerate(group):
        on = (c0 + j) == i
        sprs.append(text_spr(w.upper(), FB, size, MUST if on else WHITE, 9, (0, 0, 0)))
    gap = 22
    widths = [s.shape[1] - 46 for s in sprs]
    tot = sum(widths) + gap * (len(sprs) - 1)
    sc = min(1.0, 980 / tot)
    x = W / 2 - tot * sc / 2
    for j, (s, wd) in enumerate(zip(sprs, widths)):
        on = (c0 + j) == i
        wt = (lt - start) * wps - (c0 + j)
        bump = 1 + 0.12 * math.exp(-max(0, wt) * 6) if on else 1
        blit(img, s, x + wd * sc / 2, y, sc * bump)
        x += (wd + gap) * sc

# ---------------- night room ----------------
NIGHT = (12, 20, 44)
def night_draw(d, S):
    rnd = random.Random(9)
    # window
    d.rounded_rectangle((600 * S, 240 * S, 1010 * S, 760 * S), radius=18 * S, fill=(30, 40, 75))
    d.rounded_rectangle((620 * S, 260 * S, 990 * S, 740 * S), radius=10 * S, fill=(18, 30, 70))
    for k in range(40):
        x, y = rnd.uniform(630, 980), rnd.uniform(270, 600); r = rnd.choice((2, 2, 3))
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(230, 235, 255))
    d.ellipse((860 * S, 300 * S, 950 * S, 390 * S), fill=(255, 240, 200))
    d.ellipse((890 * S, 290 * S, 975 * S, 375 * S), fill=(18, 30, 70))
    x = 620
    while x < 990:
        w = rnd.randint(40, 80); h = rnd.randint(90, 220)
        d.rectangle((x * S, (740 - h) * S, min(990, x + w) * S, 740 * S), fill=(10, 16, 40))
        for wy in range(740 - h + 14, 730, 26):
            for wx in range(x + 8, min(990, x + w) - 10, 18):
                if rnd.random() < 0.35: d.rectangle((wx * S, wy * S, (wx + 8) * S, (wy + 10) * S), fill=(255, 200, 90))
        x += w + 4
    d.rectangle((800 * S, 260 * S, 810 * S, 740 * S), fill=(30, 40, 75))
    # sticky notes
    notes = [("MVP", MUST, -6, 120, 300), ("Kirana", (255, 140, 170), 5, 330, 270), ("Ship it!", (110, 220, 230), -3, 200, 470)]
    for txt, c, rot, x, y in notes:
        im = Image.new("RGBA", (220 * S, 200 * S), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rectangle((10 * S, 10 * S, 210 * S, 190 * S), fill=c + (255,))
        dd.text((110 * S, 100 * S), txt, font=font(FBI, 40 * S), fill=(30, 30, 40, 255), anchor="mm")
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        d._image.paste(im, (int((x - 110) * S), int((y - 100) * S)), im)
    # shelf + plant silhouette
    d.rectangle((40 * S, 640 * S, 520 * S, 656 * S), fill=(40, 52, 90))
    d.rounded_rectangle((80 * S, 560 * S, 150 * S, 640 * S), radius=10 * S, fill=(60, 72, 110))
    for a in (-40, 0, 40):
        r = math.radians(a - 90)
        d.ellipse(((115 + 60 * math.cos(r) - 20) * S, (560 + 60 * math.sin(r) - 34) * S, (115 + 60 * math.cos(r) + 20) * S, (560 + 60 * math.sin(r) + 34) * S), fill=(40, 110, 80))
    for k in range(4):
        d.rectangle(((240 + k * 46) * S, (540 - k * 6) * S, (276 + k * 46) * S, 640 * S), fill=[(200, 80, 70), NAVY, MUST, (90, 160, 150)][k])

BG_NIGHT_BASE = pil_bg(night_draw, NIGHT)
# warm lamp + cool laptop glow
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
lamp = np.exp(-(((xx - 120) / 520) ** 2 + ((yy - 1200) / 700) ** 2))
glow = np.exp(-(((xx - 540) / 600) ** 2 + ((yy - 1350) / 520) ** 2))
GLOW_ADD = np.clip(np.stack([lamp * 90 + glow * 30, lamp * 55 + glow * 60, lamp * 10 + glow * 110], 2), 0, 255).astype(np.uint8)
del yy, xx, lamp, glow
BG_NIGHT = cv2.add(BG_NIGHT_BASE, GLOW_ADD // 2)

LIGHTS = [(40 + i * 52, 150 + 40 * math.sin(i / 19 * math.pi) ** 1 * 1.0 + 18 * (1 - math.cos(i / 19 * 2 * math.pi))) for i in range(20)]

def founder(img, cx, cy, s, t, talking=False, blink=False, mood="tired", wave_=0.0):
    S = s
    def X(d): return cx + d * S
    def Y(d): return cy + d * S
    HOOD = (64, 70, 92); SK = (198, 140, 102); SKD = (170, 115, 82); HAIR = (28, 22, 22)
    # body hoodie
    body = np.array([P(X(-200), Y(190)), P(X(200), Y(190)), P(X(270), Y(700)), P(X(-270), Y(700))], np.int32)
    cv2.fillPoly(img, [body], HOOD, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(200 * S), int(70 * S)), 0, 180, 360, HOOD, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(165)), (int(120 * S), int(50 * S)), 0, 0, 360, (50, 55, 75), -1, cv2.LINE_AA)  # hood
    for sd in (-1, 1):
        cv2.line(img, P(X(sd * 35), Y(200)), P(X(sd * 40), Y(330)), (230, 230, 235), int(6 * S), cv2.LINE_AA)
        cv2.circle(img, P(X(sd * 40), Y(334)), int(7 * S), (230, 230, 235), -1, cv2.LINE_AA)
    # neck
    cv2.rectangle(img, P(X(-40), Y(100)), P(X(40), Y(175)), SKD, -1, cv2.LINE_AA)
    # headphones around neck
    cv2.ellipse(img, P(X(0), Y(170)), (int(115 * S), int(48 * S)), 0, 0, 180, (20, 22, 30), int(16 * S), cv2.LINE_AA)
    for sd in (-1, 1):
        cv2.ellipse(img, P(X(sd * 112), Y(170)), (int(30 * S), int(40 * S)), 0, 0, 360, (20, 22, 30), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(X(sd * 112), Y(170)), (int(16 * S), int(24 * S)), 0, 0, 360, MUST, -1, cv2.LINE_AA)
    # waving hand
    if wave_ > 0:
        sh = (X(190), Y(260))
        hand = (X(300 + 20 * math.sin(t * 9)), Y(20 - 30 * wave_))
        L.limb(img, sh, (X(310), Y(200)), hand, 74 * S, HOOD)
        cv2.circle(img, P(*hand), int(42 * S), SK, -1, cv2.LINE_AA)
    # head
    for sd in (-1, 1): cv2.ellipse(img, P(X(sd * 122), Y(10)), (int(24 * S), int(36 * S)), 0, 0, 360, SKD, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(0)), (int(122 * S), int(148 * S)), 0, 0, 360, SK, -1, cv2.LINE_AA)
    # beard
    cv2.ellipse(img, P(X(0), Y(70)), (int(118 * S), int(88 * S)), 0, 10, 170, (70, 52, 46), int(30 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(78)), (int(56 * S), int(18 * S)), 0, 180, 360, (70, 52, 46), int(14 * S), cv2.LINE_AA)
    # hair (messy)
    rnd = random.Random(2)
    cv2.ellipse(img, P(X(0), Y(-110)), (int(132 * S), int(70 * S)), 0, 180, 360, HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(-100)), (int(130 * S), int(40 * S)), 0, 0, 360, HAIR, -1, cv2.LINE_AA)
    for k in range(9):
        a = math.radians(200 + k * 17)
        bx, by = X(115 * math.cos(a)), Y(-95 + 70 * math.sin(a))
        tipx = bx + 40 * S * math.cos(a + 0.4) + 6 * S * math.sin(t * 2 + k)
        tipy = by + 46 * S * math.sin(a + 0.4) - 10 * S
        pts = np.array([P(bx - 26 * S, by), P(tipx, tipy), P(bx + 26 * S, by + 8 * S)], np.int32)
        cv2.fillPoly(img, [pts], HAIR, cv2.LINE_AA)
    for sd in (-1, 1): cv2.ellipse(img, P(X(sd * 118), Y(-50)), (int(22 * S), int(50 * S)), 0, 0, 360, HAIR, -1, cv2.LINE_AA)
    # brows / eyes
    ey = Y(-12)
    for sd in (-1, 1):
        ex = X(sd * 50)
        lift = -8 if mood == "happy" else 0
        cv2.line(img, P(ex - 26 * S, ey - 44 * S + lift * S), P(ex + 26 * S, ey - 46 * S + lift * S - (6 * S if sd > 0 and mood == "smug" else 0)), HAIR, int(12 * S), cv2.LINE_AA)
        if blink:
            cv2.line(img, P(ex - 16 * S, ey), P(ex + 16 * S, ey), (30, 25, 25), int(6 * S), cv2.LINE_AA)
        elif mood == "happy":
            cv2.ellipse(img, P(ex, ey + 8 * S), (int(17 * S), int(12 * S)), 0, 180, 360, (30, 25, 25), int(6 * S), cv2.LINE_AA)
        else:
            cv2.ellipse(img, P(ex, ey), (int(20 * S), int(15 * S)), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 2 * S, ey + 1 * S), int(10 * S), (30, 25, 25), -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 5 * S, ey - 3 * S), int(3 * S), WHITE, -1, cv2.LINE_AA)
            if mood == "tired":
                cv2.ellipse(img, P(ex, ey - 2 * S), (int(21 * S), int(16 * S)), 0, 190, 350, SK, int(8 * S), cv2.LINE_AA)
        cv2.ellipse(img, P(ex, ey + 24 * S), (int(18 * S), int(7 * S)), 0, 0, 180, (160, 105, 80), int(4 * S), cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(34)), (int(17 * S), int(24 * S)), 0, 0, 360, SKD, -1, cv2.LINE_AA)
    my = Y(88)
    if talking:
        o = abs(math.sin(t * 15)) * 20 + 4
        cv2.ellipse(img, P(X(0), my), (int(28 * S), int(o * S)), 0, 0, 360, (120, 35, 40), -1, cv2.LINE_AA)
    elif mood == "happy":
        cv2.ellipse(img, P(X(0), my - 4 * S), (int(42 * S), int(30 * S)), 0, 0, 180, (120, 35, 40), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(X(0), my - 2 * S), (int(32 * S), int(9 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(img, P(X(6), my - 6 * S), (int(30 * S), int(14 * S)), -8, 10, 160, (120, 35, 40), int(7 * S), cv2.LINE_AA)

def desk_fg(img, t, sticker=True):
    # desk
    cv2.rectangle(img, (0, 1560), (W, H), (48, 34, 30), -1)
    cv2.rectangle(img, (0, 1560), (W, 1590), (70, 50, 42), -1)
    # laptop back (facing viewer)
    pts = np.array([P(250, 1250), P(830, 1250), P(860, 1600), P(220, 1600)], np.int32)
    cv2.fillPoly(img, [pts], (175, 182, 196), cv2.LINE_AA)
    cv2.polylines(img, [pts], True, (140, 200, 255), 5, cv2.LINE_AA)
    if sticker:
        cv2.circle(img, P(540, 1420), 70, MUST, -1, cv2.LINE_AA)
        blit(img, text_spr("SK", FBI, 64, NAVY), 540, 1420)
    cv2.rectangle(img, (180, 1595), (900, 1625), (150, 156, 170), -1)
    # mug
    cv2.rectangle(img, (890, 1440), (1000, 1580), (230, 90, 70), -1, cv2.LINE_AA)
    cv2.ellipse(img, (1005, 1505), (30, 40), 0, -90, 90, (230, 90, 70), 14, cv2.LINE_AA)
    cv2.ellipse(img, (945, 1440), (55, 12), 0, 0, 360, (90, 55, 40), -1, cv2.LINE_AA)
    for k in range(2):
        pts = [P(925 + k * 40 + 10 * math.sin(t * 3 + j * 0.6 + k), 1420 - j * 16) for j in range(7)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, (200, 205, 220), 5, cv2.LINE_AA)

def night_bg(t):
    img = BG_NIGHT.copy()
    # fairy lights twinkle
    cv2.line(img, (20, 150), (1060, 150), (60, 60, 80), 2, cv2.LINE_AA)
    for i, (x, y) in enumerate(LIGHTS):
        b = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7)
        c = (int(255 * b), int(200 * b), int(90 * b))
        cv2.circle(img, P(x, y), 16, (c[0] // 3, c[1] // 3, c[2] // 3), -1, cv2.LINE_AA)
        cv2.circle(img, P(x, y), 8, c, -1, cv2.LINE_AA)
    return img

def rec_overlay(img, lt, clock="2:14 AM"):
    if int(lt * 2) % 2 == 0: cv2.circle(img, (86, 120), 16, (235, 50, 50), -1, cv2.LINE_AA)
    blit(img, text_spr("REC", FB, 40, WHITE, 3, (0, 0, 0)), 160, 120)
    blit(img, text_spr(clock, FB, 40, WHITE, 3, (0, 0, 0)), 930, 120)
    for (x, y, sx, sy) in ((50, 190, 1, 1), (W - 50, 190, -1, 1), (50, H - 230, 1, -1), (W - 50, H - 230, -1, -1)):
        cv2.line(img, (x, y), (x + sx * 70, y), WHITE, 6, cv2.LINE_AA); cv2.line(img, (x, y), (x, y + sy * 70), WHITE, 6, cv2.LINE_AA)

def blinkf(t, seed=0): return ((t + seed) % 2.9) < 0.12

# ---------------- footage ----------------
FR_DIR = "/home/claude/reel/frames"
_fc = {}
def footage(st):
    i = max(1, min(344, int(st * 59.94) + 1))
    if i not in _fc:
        if len(_fc) > 60: _fc.pop(next(iter(_fc)))
        _fc[i] = cv2.cvtColor(cv2.imread(f"{FR_DIR}/{i:04d}.jpg"), cv2.COLOR_BGR2RGB)
    return _fc[i]

# ================= scenes (local time) =================
def sc_hook(lt, d):
    img = night_bg(lt)
    founder(img, 540, 860, 1.12, lt, talking=lt < 3.4, blink=blinkf(lt), mood="tired")
    desk_fg(img, lt)
    rec_overlay(img, lt)
    blit(img, emoji("😮‍💨", 90) if False else emoji("☕", 80), 945, 1330, 1, cl(lt * 3))
    ugc_caption(img, "Raat ke 2 baje… aur hum abhi bhi build kar rahe hain", lt, 0.15, d, wps=3.3, y=1160)
    return img

def sc_code(lt, d):
    f = footage(0.4 + lt * 1.6).copy()
    z = 1.08 + 0.06 * lt
    f = zoom_img(f, z)
    f = cv2.addWeighted(f, 0.85, np.full_like(f, (10, 20, 60)), 0.15, 0)
    rec_overlay(f, lt + 4, "2:16 AM")
    ugc_caption(f, "Kyunki kuch bada aa raha hai", lt, 0.1, d, wps=3.0, y=1250)
    p = (lt - 1.2) / 0.3
    if p > 0: blit(f, emoji("👀", 130), W / 2, 1450, 0.5 + 0.5 * back(p), cl(p * 3))
    return f

B1 = sticker_spr(["Bhaiya, 2 kilo aata!"], 46, FB, INK, WHITE)
B2 = sticker_spr(["Uncle, Maggi bhejo!"], 46, FB, INK, WHITE)
B3 = sticker_spr(["Kal ka udhaar", "likh lena!"], 46, FB, INK, WHITE)
B4 = sticker_spr(["Doodh khatam?!"], 46, FB, INK, WHITE)
def tagf(img, txt, lt, t0, y=250, bg=NAVY, col=WHITE, size=40):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), W / 2, y, lt, t0, 0.3, 0)
def capf(img, lines, lt, t0, y=380, size=66, hl=None, rot=-2.0, bg=WHITE, col=NAVY):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), W / 2, y, lt, t0, 0.36, rot)

def sc_chaos(lt, d):
    img = BG_SHOP.copy()
    look = math.sin(lt * (3 + lt * 2.5)) * cl(lt / 1.2)
    uncle(img, 540, 1010, 1.0, lt, mood="worried" if lt < 2.4 else "chaos", look=look, mouth="wavy" if lt > 0.9 else "o",
          blink=blinkf(lt), phone_hand=(740, 1050) if lt > 0.2 else None, sweat=cl((lt - 0.8) / 0.5), tilt=look * 0.6)
    if lt > 0.2:
        for k in range(3):
            ph = ((lt * 3 + k / 3) % 1)
            cv2.ellipse(img, P(760, 980), (int(40 + ph * 90), int(40 + ph * 90)), 0, -50, 50, MUST, 6, cv2.LINE_AA)
    counter(img)
    pop(img, B1, 300, 690, lt, 0.35, 0.28, 4); pop(img, B2, 790, 770, lt, 0.9, 0.28, -5)
    pop(img, B3, 280, 1250, lt, 1.45, 0.28, 3); pop(img, B4, 820, 1270, lt, 2.0, 0.28, -4)
    tagf(img, "POV: har kirana uncle ki shaam", lt, 0.0, 250)
    capf(img, ["Phone pe phone…"], lt, 0.15, 370, 62)
    return shake_img(img, cl((lt - 1.6) / 1.6) * 16, lt)

QM = text_spr("?", FBI, 150, NAVY, 6, WHITE)
def sc_khata(lt, d):
    img = BG_SHOP.copy()
    uncle(img, 540, 900, 0.85, lt, mood="worried", look=math.sin(lt * 2) * 0.6, mouth="wavy", lhand=(430, 750), blink=blinkf(lt, 1), sweat=1.0)
    counter(img)
    khata(img, 540, 1440, 1.0, flip=(lt * 2.4) % 1.0)
    for i, (x, y, ph) in enumerate(((220, 760, 0), (860, 700, 1.3), (180, 1080, 2.4), (900, 1040, 3.1))):
        tt = lt - i * 0.18
        if tt > 0:
            blit(img, QM, x + 10 * math.sin(lt * 3 + ph), y - 20 * math.sin(lt * 2.4 + ph), 0.6 + 0.4 * back(tt / 0.3), cl(tt * 3), 12 * math.sin(lt * 2 + ph))
    capf(img, ["Kisne kya liya tha??"], lt, 0.05, 330, 68, hl={"kya"})
    capf(img, ["Udhaar. Hisaab. Sab yaad se."], lt, 0.7, 480, 44, rot=1.5, bg=NAVY, col=WHITE)
    return img

_frz = {}
def sc_freeze(lt, d):
    if "f" not in _frz:
        f = sc_khata(2.38, 2.4)
        g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        _frz["f"] = cv2.addWeighted(g, 0.75, np.full_like(g, NAVY), 0.25, 0)
    img = zoom_img(_frz["f"], 1.0 + 0.05 * lt)
    if lt < 0.06: img = cv2.addWeighted(img, 0.4, np.full_like(img, 255), 0.6, 0)
    pop(img, sticker_spr(["Ruko zara…", "sabar karo."], 92, FBI, NAVY, MUST, None, (60, 34), 40), W / 2, 900, lt, 0.05, 0.28, -4)
    return img

def sc_why(lt, d):
    img = night_bg(lt + 10)
    founder(img, 540, 860, 1.12, lt, talking=lt < 1.6, blink=blinkf(lt, 0.7), mood="smug")
    desk_fg(img, lt, sticker=False)
    rec_overlay(img, lt, "2:31 AM")
    ugc_caption(img, "Isliye hum bana rahe hain", lt, 0.05, 1.3, wps=4.0, chunk=5, y=1160)
    p = (lt - 1.25) / 0.35
    if p > 0:
        spr = sticker_spr(["SayKart"], 120, FBI, NAVY, MUST, None, (60, 20), 40)
        blit(img, spr, W / 2, 1330, 0.4 + 0.6 * back(p), cl(p * 3), -3 * (1 - eo(p)))
        blit(img, emoji("🛒", 110), 850, 1220, 0.4 + 0.6 * back(p - 0.3), cl((p - 0.3) * 3), 12)
    return img

def use_badge(img, n, total, lt):
    spr = sticker_spr([f"0{n}"], 64, FBI, NAVY, MUST, None, (24, 8), 24, False)
    pop(img, spr, 120, 240, lt, 0.0, 0.25, -6)
    tagf(img, "SayKart se kya hoga?", lt, 0.05, 240, NAVY, WHITE, 38)
    # progress dots
    for k in range(total):
        c = MUST if k < n else (200, 200, 210)
        cv2.circle(img, (W // 2 - 45 + k * 30, 320), 9, c, -1, cv2.LINE_AA)

SP_ORDER = sticker_spr(["\"2 kilo aata,", "1 doodh aur Maggi!\""], 54, FB, INK, WHITE)
CHIP = [sticker_spr([c], 42, FB, WHITE, NAVY, None, (28, 12), 26, False) for c in ("Hindi", "Marathi", "English")]
def sc_use1(lt, d):
    img = BG_ROOM.copy()
    girl(img, 430, 1050, 1.0, lt, talking=(0.3 < lt < 2.0), blink=blinkf(lt, 0.5))
    if lt > 0.4:
        amp = 40 * cl((lt - 0.4) / 0.3)
        for k, col in enumerate((MUST, NAVY)):
            x0 = 610; xe = x0 + min(W - x0 + 40, (lt - 0.4) * 800); pts = []
            for x in np.arange(x0, xe, 8):
                env = math.sin(math.pi * cl((x - x0) / (W - x0 + 40)))
                pts.append(P(x, 1110 + amp * env * math.sin(x * 0.045 - lt * 14 + k * 1.4)))
            if len(pts) > 1: cv2.polylines(img, [np.array(pts, np.int32)], False, col, 8 - k * 3, cv2.LINE_AA)
    pop(img, SP_ORDER, 560, 720, lt, 0.3, 0.3, -3)
    capf(img, ["Customer bas bolega…"], lt, 0.12, 440, 60)
    capf(img, ["apni bhasha mein."], lt, 1.3, 1360, 58, hl={"bhasha"}, rot=2)
    for i, c in enumerate(CHIP): pop(img, c, 300 + i * 240, 1480, lt, 1.5 + i * 0.15, 0.26)
    use_badge(img, 1, 4, lt)
    return img

ITEMS = [("Aata", "2 kg"), ("Doodh", "1 packet"), ("Maggi", "1 pack")]
def sc_use2(lt, d):
    img = rays(RAYS_M, lt, 12)
    p = eo(lt / 0.35)
    phone_ui(img, 540 + (1 - p) * 700, 1060, 1.0, lt, 0.1, ITEMS, tick_t=1.75)
    if lt > 1.6:
        q = eo((lt - 1.6) / 0.35)
        uncle(img, 170, 1960 - 330 * q, 0.75, lt, mood="happy", mouth="big", look=0.6)
    capf(img, ["Order seedha", "dukaan tak."], lt, 0.1, 470, 64, hl={"dukaan"})
    tagf(img, "SNEAK PEEK", lt, 0.4, 1700, RED, WHITE, 38)
    use_badge(img, 2, 4, lt)
    return img

CARDS = [("Ramesh", "₹240 udhaar"), ("Sunita", "₹120 udhaar"), ("Pappu", "₹75 udhaar")]
CARD_SPR = [sticker_spr([a + "  ·  " + b], 44, FB, NAVY, WHITE, None, (34, 20), 24) for a, b in CARDS]
def sc_use3(lt, d):
    img = BG_SHOP.copy()
    flash = 1.15
    if lt < flash + 0.12:
        khata(img, 540, 1100, 1.25)
        q = eo((lt - 0.15) / 0.3)
        if q > 0:
            m = 60 + (1 - q) * 120
            x0, y0, x1, y1 = 540 - 330 + m, 1100 - 230 + m, 540 + 330 - m, 1100 + 230 - m
            dim = (img.astype(np.uint16) * int(255 - 120 * q) // 255).astype(np.uint8)
            dim[int(y0):int(y1), int(x0):int(x1)] = img[int(y0):int(y1), int(x0):int(x1)]; img[:] = dim
            for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                cv2.line(img, P(x, y), P(x + sx * 70, y), WHITE, 12, cv2.LINE_AA); cv2.line(img, P(x, y), P(x, y + sy * 70), WHITE, 12, cv2.LINE_AA)
            cv2.circle(img, P(540, 1520), 62, WHITE, 10, cv2.LINE_AA)
            cv2.circle(img, P(540, 1520), int(46 - 8 * cl((lt - flash + 0.12) / 0.12)), WHITE, -1, cv2.LINE_AA)
    else:
        for i, spr in enumerate(CARD_SPR):
            pp = eo((lt - flash - 0.15 - i * 0.22) / 0.35)
            if pp <= 0: continue
            blit(img, spr, 540, 1100 + (1 - pp) * 120 + (i - 1) * 170, 0.6 + 0.4 * pp, cl(pp * 2), (1 - pp) * 20 * (1 if i % 2 else -1))
        capf(img, ["Click. Sab digital."], lt, flash + 0.1, 600, 72, hl={"digital"}, rot=2)
    if flash <= lt < flash + 0.15:
        a = 1 - (lt - flash) / 0.15
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    capf(img, ["Purana khata?"], lt, 0.05, 440, 70)
    use_badge(img, 3, 4, lt)
    return img

def sc_use4(lt, d):
    img = BG_SHOP.copy()
    px, py = 820, 820
    cv2.rectangle(img, P(px - 210, py - 230), P(px + 210, py + 180), WHITE, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(px - 210, py - 230), P(px + 210, py + 180), NAVY, 6, cv2.LINE_AA)
    for i, hgt in enumerate((90, 150, 120, 220, 300)):
        hh = hgt * eo((lt - 0.15 - i * 0.12) / 0.4)
        cv2.rectangle(img, P(px - 170 + i * 72, py + 150 - hh), P(px - 120 + i * 72, py + 150), MUST if i == 4 else NAVY, -1, cv2.LINE_AA)
    uncle(img, 400, 1020, 0.95, lt, mood="relaxed", mouth="smile", chai=lt, rhand=(550, 1140), tilt=math.sin(lt * 1.5) * 0.5)
    counter(img)
    for i in range(5):
        ti = 0.5 + i * 0.28
        if lt > ti and (lt - ti) < 0.8:
            pp = (lt - ti) / 0.8
            x = px - 120 + i * 55 + pp * 30; y = py - 260 - math.sin(pp * math.pi) * 160
            cv2.circle(img, P(x, y), 26, MUST, -1, cv2.LINE_AA); cv2.circle(img, P(x, y), 26, (180, 120, 0), 4, cv2.LINE_AA)
            blit(img, text_spr("₹", FB, 30, (150, 95, 0)), x, y + 2)
    capf(img, ["Orders. Sales. Hisaab."], lt, 0.05, 440, 60)
    capf(img, ["Ek hi jagah."], lt, 0.9, 1290, 80, hl={"jagah"}, rot=3)
    use_badge(img, 4, 4, lt)
    return img

def sc_shades(lt, d):
    land = 1.6
    img = rays(RAYS_M if lt < land else RAYS_N, lt, 14 if lt < land else 30)
    sy_final = 1040 - 14 * 1.7
    sy = None if lt < land - 0.45 else (-100 + (sy_final + 100) * eio(cl((lt - (land - 0.45)) / 0.45)))
    uncle(img, 540, 1040, 1.7, lt, mood="neutral" if lt < land else "smug", mouth="smile" if lt < land else "smirk", shades_y=sy, blink=blinkf(lt, 0.3))
    if lt < land: capf(img, ["Mall waalon ke paas", "tech tha…"], lt, 0.05, 330, 62)
    else:
        capf(img, ["Ab apne kirana", "ke paas bhi."], lt, land + 0.03, 330, 72, hl={"kirana"})
        if lt < land + 0.08: img = cv2.addWeighted(img, 0.5, np.full_like(img, 255), 0.5, 0)
        tagf(img, "deal with it.", lt, land + 0.4, 1700, MUST, NAVY)
    if land <= lt < land + 0.3: img = shake_img(img, 20 * (1 - (lt - land) / 0.3), lt)
    return img

def sc_outro(lt, d):
    img = night_bg(lt + 20)
    founder(img, 540, 860, 1.12, lt, talking=lt < 1.3, blink=blinkf(lt, 0.2), mood="happy" if lt > 1.3 else "smug", wave_=cl((lt - 1.3) / 0.3))
    desk_fg(img, lt, sticker=False)
    rec_overlay(img, lt, "2:47 AM")
    ugc_caption(img, "Bas thoda sa intezaar…", lt, 0.05, 1.35, wps=3.6, chunk=4, y=1160)
    particles_conf(img, lt, 1.4, 50, 7)
    p = (lt - 1.4) / 0.3
    if p > 0:
        spr = sticker_spr(["COMING SOON"], 104, FBI, NAVY, MUST, None, (50, 22), 30)
        blit(img, spr, W / 2, 1180, (1.8 - 0.8 * eo(p)) if p < 1 else 1 + 0.02 * math.sin(lt * 6), cl(p * 3), -5)
        if p < 0.6: img = shake_img(img, 14 * (1 - p / 0.6), lt)
    p2 = (lt - 2.0) / 0.3
    if p2 > 0:
        pop(img, sticker_spr(["Stay tuned"], 60, FB, WHITE, NAVY, None, (36, 14), 30, False), 440, 1350, lt, 2.0, 0.28, 2)
        blit(img, emoji("👀", 90), 700, 1350, 0.5 + 0.5 * back(p2), cl(p2 * 3))
    pop(img, sticker_spr(["Follow @saykart.in"], 50, FB, NAVY, WHITE, None, (36, 14), 30, False), W / 2, 1490, lt, 2.4, 0.28, 0)
    return img

# ---------------- timeline ----------------
TL = [(sc_hook, 3.8), (sc_code, 2.4), (sc_chaos, 3.4), (sc_khata, 2.4), (sc_freeze, 1.2), (sc_why, 2.3),
      (sc_use1, 3.4), (sc_use2, 2.9), (sc_use3, 3.0), (sc_use4, 2.6), (sc_shades, 3.1), (sc_outro, 3.9)]
STARTS = []; acc = 0
for fn, d in TL: STARTS.append(acc); acc += d
MAIN_END = acc
TRANS = {}
kinds = ["whip", "zoom", "whip", "cut", "cut", "zoom", "whip", "whip", "whip", "zoom", "whip"]
for i in range(1, len(TL)): TRANS[STARTS[i]] = kinds[i - 1]

LOGO_IN = 1.0  # trim: start logo animation at 1.0s
LOGO_T0 = MAIN_END
LOGO_FR = L.LOGO[int(LOGO_IN * 30):]
LOGO_DUR = len(LOGO_FR) / 30
DUR = LOGO_T0 + LOGO_DUR + 0.5
URL = text_spr("saykart.in", FB, 50, NAVY)
SOON = text_spr("Coming soon", FBI, 46, (120, 120, 140))

def scene_at(t):
    for i, (fn, d) in enumerate(TL):
        if STARTS[i] <= t < STARTS[i] + d: return fn(t - STARTS[i], d)
    fn, d = TL[-1]; return fn(d - 1e-3, d)

def handheld(img, t):
    dx = 7 * math.sin(t * 1.3) + 3 * math.sin(t * 3.7 + 1)
    dy = 6 * math.sin(t * 1.1 + 2) + 3 * math.sin(t * 2.9)
    rot = 0.45 * math.sin(t * 0.9)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, 1.025); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

TD = 0.14
def frame(n):
    t = n / FPS
    if t >= LOGO_T0:
        f = LOGO_FR[min(int((t - LOGO_T0) * 30), len(LOGO_FR) - 1)].copy()
        if t < LOGO_T0 + 0.15:
            a = (t - LOGO_T0) / 0.15; f = cv2.addWeighted(f, a, np.full_like(f, 255), 1 - a, 0)
        if t > LOGO_T0 + LOGO_DUR - 0.45:
            p = (t - (LOGO_T0 + LOGO_DUR - 0.45)) / 0.35
            blit(f, URL, W / 2, 1560 + 20 * (1 - eo(p)), 1, cl(p))
            blit(f, SOON, W / 2, 1640 + 20 * (1 - eo(p)), 1, cl(p))
        return f
    for tc, kind in TRANS.items():
        if kind == "cut": continue
        if tc - TD <= t < tc + TD:
            p = (t - (tc - TD)) / (2 * TD)
            a = scene_at(min(t, tc - 1e-3)); b = scene_at(max(t, tc))
            if kind == "whip":
                e = eio(p); off = int(e * W)
                out = cv2.warpAffine(a, np.float32([[1, 0, -off], [0, 1, 0]]), (W, H))
                bb = cv2.warpAffine(b, np.float32([[1, 0, W - off], [0, 1, 0]]), (W, H))
                out[:, max(0, W - off):] = bb[:, max(0, W - off):]
                k = int(1 + 90 * math.sin(math.pi * p))
                return handheld(cv2.blur(out, (k, 1)), t)
            out = zoom_img(a, 1 + 0.6 * eio(p * 2)) if p < 0.5 else zoom_img(b, 1.6 - 0.6 * eio((p - 0.5) * 2))
            k = int(1 + 30 * math.sin(math.pi * p))
            out = cv2.GaussianBlur(out, (k | 1, k | 1), 0)
            fl = 0.5 * math.sin(math.pi * p)
            return handheld(cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0), t)
    return handheld(scene_at(t), t)

# ---------------- audio ----------------
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    out = np.zeros(Ln); rng = np.random.default_rng(5)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: out[i:j] += g * sig[:j - i]
    def env(n, a=0.003, d=0.3):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def tone(f, dur, a=0.003, d=0.3, harm=(1, .45, .2)):
        n = int(dur * SR); x = np.arange(n) / SR
        return sum(h * np.sin(2 * np.pi * f * (k + 1) * x) for k, h in enumerate(harm)) * env(n, a, d)
    def kick(g=1, d=0.16):
        n = int(0.5 * SR); x = np.arange(n) / SR
        f = 46 + 120 * np.exp(-x / 0.03); return g * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, d)
    def noise(dur, d, hp=True):
        n = int(dur * SR); s = rng.standard_normal(n)
        if hp: s = np.concatenate([[0], np.diff(s)])
        return s * env(n, 0.001, d)
    def tabla(f):
        n = int(0.32 * SR); x = np.arange(n) / SR
        ff = f * (1 + 0.7 * np.exp(-x / 0.018)); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.001, 0.1)
    def whoosh(dur=0.35):
        n = int(dur * SR); x = np.linspace(0, 1, n)
        s = np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same"); return s * np.sin(np.pi * x) ** 2
    S = dict(zip([fn.__name__ for fn, _ in TL], STARTS))
    E = {fn.__name__: s + d for (fn, d), s in zip(TL, STARTS)}
    BPM = 105; B = 60 / BPM
    prog = [[146.8, 185.0, 220.0], [123.5, 146.8, 185.0], [98.0, 123.5, 146.8], [110.0, 138.6, 164.8]]
    bass = [73.4, 61.7, 49.0, 55.0]
    def sec(t):
        if t < S["sc_chaos"]: return "lofi"
        if t < S["sc_freeze"]: return "chaos"
        if t < S["sc_why"]: return "stop"
        if t < S["sc_use1"]: return "lofi"
        if t < S["sc_shades"] + 1.6: return "groove"
        if t < S["sc_outro"]: return "drop"
        if t < S["sc_outro"] + 1.4: return "lofi"
        return "drop"
    t = 0.0; beat = 0
    while t < LOGO_T0:
        s_ = sec(t); bar = (beat // 4) % 4; pb = beat % 4
        if s_ == "lofi":
            if pb == 0:
                for f in prog[bar]: add(tone(f, 2.4, 0.03, 0.9, (1, .2)), t, 0.07)
                n = int(4 * B * SR); x = np.arange(n) / SR
                add(np.sin(2 * np.pi * bass[bar] * x) * np.minimum(1, x / 0.05) * np.exp(-x / 1.6), t, 0.16)
            if pb in (0, 2): add(kick(0.55, 0.12), t)
            if pb in (1, 3): add(noise(0.12, 0.03, False), t, 0.07)
            add(noise(0.04, 0.01), t + B / 2, 0.05)
        elif s_ == "chaos":
            if pb in (0, 2): add(kick(0.85), t)
            add(noise(0.05, 0.015), t, 0.09); add(noise(0.05, 0.015), t + B / 2, 0.06)
            add(tabla(220 + 40 * (beat % 3)), t + B / 4, 0.09); add(tabla(300), t + 3 * B / 4, 0.07)
            add(tone(prog[bar][beat % 3] * 4, 0.15, 0.002, 0.05), t + B / 2, 0.04)
        elif s_ in ("groove", "drop"):
            if pb in (0, 2) or (s_ == "drop" and pb == 3): add(kick(0.95), t)
            if pb in (1, 3): add(noise(0.2, 0.05, False), t, 0.13)
            add(noise(0.05, 0.015), t, 0.08); add(noise(0.05, 0.015), t + B / 2, 0.06)
            add(tabla(200), t, 0.08); add(tabla(280), t + B * 0.75, 0.07)
            if pb == 0:
                for f in prog[bar]: add(tone(f, 2.2, 0.01, 0.8), t, 0.06)
                n = int(4 * B * SR); x = np.arange(n) / SR
                add(np.sin(2 * np.pi * bass[bar] * x) * np.minimum(1, x / 0.02) * np.exp(-x / 1.4), t, 0.24)
            ch = prog[bar]
            add(tone(ch[beat % 3] * 2, 0.4, 0.002, 0.12), t, 0.05); add(tone(ch[(beat + 1) % 3] * 2, 0.4, 0.002, 0.12), t + B / 2, 0.04)
            if s_ == "drop":
                mel = [587.3, 740.0, 880.0, 740.0, 659.3, 587.3, 659.3, 740.0]
                add(tone(mel[beat % 8], 0.45, 0.004, 0.18), t, 0.07)
        t += B; beat += 1
    # vinyl crackle in night scenes
    for nm in ("sc_hook", "sc_code", "sc_why", "sc_outro"):
        for k in np.arange(S[nm], E[nm], 0.07):
            if rng.random() < 0.5: add(noise(0.01, 0.002), k + rng.random() * 0.05, 0.05)
    # keyboard typing in hook + code
    for k in np.arange(S["sc_hook"] + 0.2, E["sc_code"], 0.11):
        if rng.random() < 0.75: add(noise(0.02, 0.004, False), k + rng.random() * 0.03, 0.09)
    # transitions
    for tc, kd in TRANS.items():
        if kd != "cut": add(whoosh(0.36), tc - 0.2, 0.22)
    # chaos: phone ring + pops
    for k in (0.25, 1.25, 2.25):
        n = int(0.7 * SR); x = np.arange(n) / SR
        add((np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > 0) * np.minimum(1, x / 0.01) * np.exp(-x / 0.6), S["sc_chaos"] + k, 0.06)
    pops = [S["sc_chaos"] + k for k in (0.35, 0.9, 1.45, 2.0)] + [S["sc_khata"] + 0.05, S["sc_why"] + 1.25] + \
           [S[n] + 0.05 for n in ("sc_use1", "sc_use2", "sc_use3", "sc_use4")] + [S["sc_use1"] + 1.5 + i * 0.15 for i in range(3)]
    for k in pops: add(tone(900, 0.12, 0.001, 0.03, (1, .3)), k, 0.12)
    for k in np.arange(S["sc_khata"] + 0.1, E["sc_khata"], 0.42): add(noise(0.12, 0.04), k, 0.10)
    # record scratch
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 900 * np.exp(-x / 0.12) + 80
    add(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 * env(n, 0.001, 0.2) + noise(0.45, 0.12) * 0.6, S["sc_freeze"], 0.28)
    # SayKart reveal chime
    for i, fq in enumerate((784, 988, 1175, 1568)): add(tone(fq, 0.8, 0.002, 0.3), S["sc_why"] + 1.25 + i * 0.06, 0.08)
    # order ticks + success
    for i in range(3): add(tone(1320 + i * 220, 0.3, 0.002, 0.1), S["sc_use2"] + 0.1 + 0.35 + i * 0.45 + 0.3, 0.12)
    for i, fq in enumerate((784, 988, 1175)): add(tone(fq, 0.6, 0.002, 0.25), S["sc_use2"] + 1.75 + i * 0.07, 0.1)
    add(noise(0.08, 0.01, False), S["sc_use3"] + 1.15, 0.35); add(noise(0.1, 0.02, False), S["sc_use3"] + 1.23, 0.25)
    for i in range(5): add(tone(2093, 0.3, 0.001, 0.08, (1, .5, .3)), S["sc_use4"] + 0.5 + i * 0.28, 0.07)
    nn = int(0.45 * SR); x = np.arange(nn) / SR
    add(np.sin(2 * np.pi * np.cumsum(1400 - 1800 * x) / SR) * np.minimum(1, x / 0.02), S["sc_shades"] + 1.15, 0.06)
    add(kick(1.6, 0.6), S["sc_shades"] + 1.6); add(noise(0.6, 0.18, False), S["sc_shades"] + 1.6, 0.12)
    add(kick(1.5, 0.5), S["sc_outro"] + 1.4); add(noise(0.9, 0.3, False), S["sc_outro"] + 1.4, 0.1)
    out *= np.clip((LOGO_T0 + 0.15 - tt) / 0.3, 0, 1)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.mp4"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64)
    la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
    add(la, LOGO_T0, 0.9)
    out = np.tanh(out * 1.4); out /= np.max(np.abs(out)) / 0.8
    st = np.stack([out, np.roll(out, 240) * 0.97], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else \
             [STARTS[i] + d * 0.7 for i, (fn, d) in enumerate(TL)]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ts) + 5) // 6)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        sheet.save("stills3.jpg"); print("DUR", DUR, "MAIN_END", MAIN_END); sys.exit()
    make_audio("music3.wav")
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "music3.wav", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", "SayKart_Reel1_v3.mp4"], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print("done", N)
