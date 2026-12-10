import os
import numpy as np, cv2, subprocess, math, random, wave, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
CREAM = (251, 247, 235); NAVY = (0, 34, 97); MUST = (228, 171, 16); INK = (25, 30, 45)
WHITE = (255, 255, 255); RED = (205, 52, 45); GREEN = (34, 170, 90); SKIN = (196, 136, 96)
SKIN_D = (168, 108, 72); GREY = (205, 205, 205); KURTA = (250, 250, 246)
GF = "/usr/share/fonts/truetype/google-fonts/"
FB, FBI, FM = GF + "Poppins-Bold.ttf", GF + "Poppins-BoldItalic.ttf", GF + "Poppins-Medium.ttf"
_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]

def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def eio(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def back(x, c=1.9):
    x = min(1, max(0, x)); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def P(x, y): return (int(round(x)), int(round(y)))
def cl(x, a=0, b=1): return max(a, min(b, x))

# ======================= sprites & compositing =======================
_ts = {}
def text_spr(txt, fp, size, col, stroke=0, scol=NAVY, shadow=False):
    k = (txt, fp, size, col, stroke, scol, shadow)
    if k in _ts: return _ts[k]
    f = font(fp, size); asc, desc = f.getmetrics()
    w = int(f.getlength(txt)) + int(size * 0.2) + 2 * stroke
    pad = 14 + stroke
    im = Image.new("RGBA", (w + 2 * pad, asc + desc + 2 * pad + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow:
        d.text((pad + 6, pad + asc + 8), txt, font=f, fill=(0, 0, 0, 90), anchor="ls", stroke_width=stroke, stroke_fill=(0, 0, 0, 90))
    d.text((pad, pad + asc), txt, font=f, fill=col + (255,), anchor="ls", stroke_width=stroke, stroke_fill=scol + (255,))
    _ts[k] = np.array(im); return _ts[k]

def sticker_spr(lines, size=64, fp=FB, col=NAVY, bg=WHITE, hl=None, pad=(46, 26), rad=34, shadow=True):
    """multi-line rounded sticker card; hl = set of words to highlight mustard"""
    k = ("st", tuple(lines), size, fp, col, bg, tuple(hl or ()))
    if k in _ts: return _ts[k]
    f = font(fp, size); asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.02)
    tw = max(int(f.getlength(l)) for l in lines)
    w, h = tw + 2 * pad[0], lh * len(lines) + 2 * pad[1]
    S = 2
    im = Image.new("RGBA", ((w + 24) * S, (h + 28) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.rounded_rectangle((10 * S, 16 * S, (w + 10) * S, (h + 16) * S), radius=rad * S, fill=(0, 0, 0, 55))
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, (h + 4) * S), radius=rad * S, fill=bg + (255,))
    f2 = font(fp, size * S)
    for i, l in enumerate(lines):
        y = (4 + pad[1] + i * lh + asc) * S
        x = (4 + w / 2) * S - f2.getlength(l) / 2
        for wd in l.split(" "):
            ww = f2.getlength(wd)
            if hl and wd.strip(".,!?…") in hl:
                d.rounded_rectangle((x - 10 * S, y - asc * S * 0.82, x + ww + 10 * S, y + desc * S * 0.55), radius=12 * S, fill=MUST + (255,))
            d.text((x, y), wd, font=f2, fill=col + (255,), anchor="ls")
            x += ww + f2.getlength(" ")
    _ts[k] = np.array(im.resize((w + 24, h + 28), Image.LANCZOS)); return _ts[k]

def blit(dst, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.02: return
    s = spr
    if abs(scale - 1) > 1e-3 or abs(rot) > 0.05:
        h, w = s.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        nw, nh = int(w * scale * 1.25) + 4, int(h * scale * 1.25) + 4
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        s = cv2.warpAffine(s, M, (nw, nh), flags=cv2.INTER_LINEAR)
    h, w = s.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    sp = s[ya - y0:yb - y0, xa - x0:xb - x0]
    a = (sp[:, :, 3:4].astype(np.uint16) * int(alpha * 255)) // 255
    roi = dst[ya:yb, xa:xb]
    roi[:] = ((sp[:, :, :3].astype(np.uint16) * a + roi.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

def pop(dst, spr, cx, cy, t, t0, dur=0.34, rot=0.0, out_t=None):
    p = (t - t0) / dur
    if p <= 0: return
    a = cl(p * 2.5)
    if out_t is not None and t > out_t: a *= cl(1 - (t - out_t) / 0.18)
    blit(dst, spr, cx, cy + 26 * (1 - eo(p)), 0.4 + 0.6 * back(p), a, rot * (1 - eo(p)) + rot * 0.3)

# ======================= backgrounds =======================
def pil_bg(draw_fn, base):
    S = 2
    im = Image.new("RGB", (W * S, H * S), base); d = ImageDraw.Draw(im)
    draw_fn(d, S)
    return np.array(im.resize((W, H), Image.LANCZOS))

def shop_draw(d, S):
    rnd = random.Random(3)
    # wall pattern
    for y in range(0, H, 60):
        for x in range(0 if (y // 60) % 2 else 30, W, 60):
            d.ellipse(((x - 2) * S, (y - 2) * S, (x + 2) * S, (y + 2) * S), fill=(240, 226, 198))
    # shelves
    cols = [MUST, NAVY, RED, GREEN, (240, 120, 40), (60, 150, 170), (150, 70, 140), (230, 200, 60)]
    for sy in (520, 790):
        x = 40
        while x < W - 80:
            kind = rnd.random(); c = rnd.choice(cols)
            if kind < 0.45:  # box
                w, h = rnd.randint(70, 110), rnd.randint(110, 180)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=8 * S, fill=c)
                d.rectangle(((x + 10) * S, (sy - h * 0.62) * S, (x + w - 10) * S, (sy - h * 0.38) * S), fill=(255, 250, 240))
                d.rectangle(((x + 18) * S, (sy - h * 0.55) * S, (x + w - 18) * S, (sy - h * 0.47) * S), fill=c)
            elif kind < 0.75:  # jar
                w, h = rnd.randint(70, 90), rnd.randint(100, 130)
                d.rounded_rectangle((x * S, (sy - h) * S, (x + w) * S, sy * S), radius=22 * S, fill=(220, 232, 235))
                for k in range(7):
                    cx_, cy_ = x + rnd.randint(14, w - 14), sy - rnd.randint(14, h - 30)
                    d.ellipse(((cx_ - 10) * S, (cy_ - 10) * S, (cx_ + 10) * S, (cy_ + 10) * S), fill=rnd.choice(cols))
                d.rounded_rectangle(((x + 8) * S, (sy - h - 16) * S, (x + w - 8) * S, (sy - h + 6) * S), radius=6 * S, fill=c)
            else:  # bottle
                w, h = rnd.randint(46, 60), rnd.randint(140, 190)
                d.rounded_rectangle((x * S, (sy - h * 0.72) * S, (x + w) * S, sy * S), radius=16 * S, fill=c)
                d.rectangle(((x + w * 0.3) * S, (sy - h) * S, (x + w * 0.7) * S, (sy - h * 0.7) * S), fill=c)
                d.rectangle(((x + 6) * S, (sy - h * 0.45) * S, (x + w - 6) * S, (sy - h * 0.25) * S), fill=(255, 250, 240))
            x += w + rnd.randint(8, 20)
        d.rectangle((0, sy * S, W * S, (sy + 26) * S), fill=(150, 92, 52))
        d.rectangle((0, (sy + 26) * S, W * S, (sy + 34) * S), fill=(120, 70, 40))
    # awning
    for i in range(10):
        c = NAVY if i % 2 == 0 else MUST
        x0 = i * W / 10
        d.rectangle((x0 * S, 0, (x0 + W / 10) * S, 200 * S), fill=c)
        d.pieslice((x0 * S, 160 * S, (x0 + W / 10) * S, 240 * S), 0, 180, fill=c)
    # counter
    d.rectangle((0, 1380 * S, W * S, H * S), fill=(150, 92, 52))
    d.rectangle((0, 1380 * S, W * S, 1420 * S), fill=(178, 116, 70))
    for x in range(0, W, 180): d.line(((x) * S, 1420 * S, x * S, H * S), fill=(130, 78, 44), width=4 * S)
    d.rounded_rectangle((120 * S, 1500 * S, (W - 120) * S, 1610 * S), radius=20 * S, fill=NAVY)
    f = font(FBI, 64 * S)
    d.text((W / 2 * S, 1556 * S), "KIRANA STORE", font=f, fill=MUST, anchor="mm")

def room_draw(d, S):
    # customer's room: warm mustard wall, window, plant, sofa
    for y in range(0, H, 70):
        d.rectangle((0, y * S, W * S, (y + 35) * S), fill=(255, 226, 160))
    d.rounded_rectangle((640 * S, 360 * S, 1000 * S, 820 * S), radius=20 * S, fill=(255, 250, 240))
    d.rounded_rectangle((660 * S, 380 * S, 980 * S, 800 * S), radius=12 * S, fill=(150, 205, 235))
    d.ellipse((860 * S, 420 * S, 940 * S, 500 * S), fill=(255, 240, 180))
    d.rectangle((815 * S, 380 * S, 825 * S, 800 * S), fill=(255, 250, 240))
    d.rectangle((660 * S, 585 * S, 980 * S, 595 * S), fill=(255, 250, 240))
    # plant
    d.rounded_rectangle((70 * S, 1000 * S, 190 * S, 1140 * S), radius=14 * S, fill=RED)
    for a in range(-60, 61, 30):
        r = math.radians(a - 90)
        d.ellipse(((130 + 120 * math.cos(r) - 34) * S, (1000 + 120 * math.sin(r) - 60) * S,
                   (130 + 120 * math.cos(r) + 34) * S, (1000 + 120 * math.sin(r) + 60) * S), fill=(46, 150, 90))
    # sofa
    d.rounded_rectangle((40 * S, 1250 * S, 1040 * S, 1700 * S), radius=70 * S, fill=NAVY)
    d.rounded_rectangle((90 * S, 1420 * S, 990 * S, 1700 * S), radius=40 * S, fill=(20, 60, 140))
    d.rectangle((0, 1700 * S, W * S, H * S), fill=(200, 150, 100))

BG_SHOP = pil_bg(shop_draw, (250, 238, 214))
BG_ROOM = pil_bg(room_draw, (255, 236, 190))

def rays_img(c1, c2, n=24):
    S = 1; R = 2300
    im = Image.new("RGB", (R, R), c1); d = ImageDraw.Draw(im)
    for i in range(n):
        if i % 2: continue
        a0 = i * 360 / n; a1 = (i + 1) * 360 / n
        d.pieslice((0, 0, R, R), a0, a1, fill=c2)
    return np.array(im)
def counter(img): img[1380:] = BG_SHOP[1380:]
RAYS_M = rays_img((240, 186, 40), MUST)
RAYS_N = rays_img(NAVY, (10, 48, 120))
def rays(img, t, spd=12):
    R = img.shape[0]
    M = cv2.getRotationMatrix2D((R / 2, R / 2), t * spd, 1.0)
    M[0, 2] += W / 2 - R / 2; M[1, 2] += H / 2 - R / 2
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)

# ======================= characters =======================
def teardrop(img, x, y, r, col):
    cv2.circle(img, P(x, y), int(r), col, -1, cv2.LINE_AA)
    pts = np.array([P(x - r * 0.9, y - r * 0.3), P(x, y - r * 2.4), P(x + r * 0.9, y - r * 0.3)], np.int32)
    cv2.fillPoly(img, [pts], col, cv2.LINE_AA)

def limb(img, a, b, c, w, col):
    cv2.line(img, P(*a), P(*b), col, int(w), cv2.LINE_AA)
    cv2.line(img, P(*b), P(*c), col, int(w), cv2.LINE_AA)
    for p in (a, b, c): cv2.circle(img, P(*p), int(w / 2), col, -1, cv2.LINE_AA)

def uncle(img, cx, cy, s=1.0, t=0, mood="neutral", look=0.0, mouth="smile", blink=False,
          lhand=None, rhand=None, phone_hand=None, sweat=0.0, glasses_off=False, shades_y=None, tilt=0.0, chai=None):
    """cx,cy = head centre. mood: neutral/worried/chaos/happy/relaxed/smug"""
    S = s
    def X(dx): return cx + dx * S
    def Y(dy): return cy + dy * S
    # body
    sh_y = 175
    body = np.array([P(X(-170), Y(sh_y + 10)), P(X(170), Y(sh_y + 10)), P(X(230), Y(560)), P(X(-230), Y(560))], np.int32)
    cv2.fillPoly(img, [body], KURTA, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(sh_y + 10)), (int(170 * S), int(60 * S)), 0, 180, 360, KURTA, -1, cv2.LINE_AA)
    cv2.polylines(img, [body], True, (225, 225, 220), int(4 * S), cv2.LINE_AA)
    # collar / placket
    cv2.line(img, P(X(0), Y(sh_y - 20)), P(X(0), Y(sh_y + 160)), (215, 215, 210), int(5 * S), cv2.LINE_AA)
    for k in range(3): cv2.circle(img, P(X(0), Y(sh_y + 40 + k * 45)), int(7 * S), MUST, -1, cv2.LINE_AA)
    # neck
    cv2.rectangle(img, P(X(-42), Y(100)), P(X(42), Y(sh_y - 10)), SKIN_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(sh_y - 22)), (int(60 * S), int(26 * S)), 0, 0, 180, KURTA, -1, cv2.LINE_AA)
    # arms
    shL, shR = (X(-165), Y(sh_y + 40)), (X(165), Y(sh_y + 40))
    def arm(sh, hand, side):
        if hand is None: hand = (sh[0] + side * 40 * S, sh[1] + 300 * S)
        mx, my = (sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2
        el = (mx + side * 70 * S, my + 40 * S)
        limb(img, sh, el, hand, 78 * S, KURTA)
        cv2.circle(img, P(*hand), int(40 * S), SKIN, -1, cv2.LINE_AA)
        return hand
    hl = arm(shL, lhand, -1)
    hr = arm(shR, rhand if phone_hand is None else phone_hand, 1)
    if phone_hand is not None:
        px, py = phone_hand
        pts = cv2.boxPoints(((px - 10 * S, py - 50 * S), (70 * S, 130 * S), -12))
        cv2.fillPoly(img, [pts.astype(np.int32)], NAVY, cv2.LINE_AA)
        cv2.circle(img, P(px + 10 * S, py), int(34 * S), SKIN, -1, cv2.LINE_AA)
    if chai is not None:
        hx, hy = hr
        cup = np.array([P(hx - 34 * S, hy - 90 * S), P(hx + 34 * S, hy - 90 * S), P(hx + 26 * S, hy - 10 * S), P(hx - 26 * S, hy - 10 * S)], np.int32)
        cv2.fillPoly(img, [cup], (235, 240, 245), cv2.LINE_AA)
        cv2.ellipse(img, P(hx, hy - 90 * S), (int(34 * S), int(9 * S)), 0, 0, 360, (150, 90, 50), -1, cv2.LINE_AA)
        for k in range(3):
            ph = chai * 3 + k * 2.1
            pts = [P(hx - 20 * S + k * 20 * S + 10 * S * math.sin(ph + j * 0.6), hy - 110 * S - j * 14 * S) for j in range(7)]
            cv2.polylines(img, [np.array(pts, np.int32)], False, (255, 255, 255), int(5 * S), cv2.LINE_AA)
        cv2.circle(img, P(hx + 6 * S, hy + 4 * S), int(36 * S), SKIN, -1, cv2.LINE_AA)
    # head (with tilt via offsets)
    hx = X(0) + tilt * 20 * S
    def HX(dx): return hx + (dx + look * 18) * S
    # ears
    for sd in (-1, 1):
        cv2.ellipse(img, P(hx + sd * 128 * S, Y(10)), (int(26 * S), int(38 * S)), 0, 0, 360, SKIN_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, P(hx, Y(0)), (int(130 * S), int(150 * S)), tilt * 4, 0, 360, SKIN, -1, cv2.LINE_AA)
    # bald shine & side hair
    cv2.ellipse(img, P(hx - 40 * S, Y(-105)), (int(36 * S), int(16 * S)), -20, 0, 360, (222, 170, 130), -1, cv2.LINE_AA)
    for sd in (-1, 1):
        cv2.ellipse(img, P(hx + sd * 118 * S, Y(-40)), (int(34 * S), int(62 * S)), sd * 15, 0, 360, GREY, -1, cv2.LINE_AA)
    # eyebrows
    by = Y(-58)
    for sd in (-1, 1):
        inner = hx + sd * 20 * S; outer = hx + sd * 88 * S
        if mood in ("worried", "chaos"): yi, yo = by - 16 * S, by + 6 * S
        elif mood == "smug": yi, yo = (by + 6 * S, by - 12 * S) if sd < 0 else (by - 4 * S, by - 4 * S)
        elif mood == "happy": yi, yo = by - 10 * S, by - 10 * S
        else: yi, yo = by, by - 4 * S
        cv2.line(img, P(inner + look * 18 * S, yi), P(outer + look * 18 * S, yo), (150, 150, 150), int(16 * S), cv2.LINE_AA)
    # eyes
    ey = Y(-14)
    for sd in (-1, 1):
        ex = HX(sd * 52)
        if mood == "chaos":
            pts = [P(ex + (2 + k * 0.9) * S * math.cos(t * 14 + k * 0.5), ey + (2 + k * 0.9) * S * math.sin(t * 14 + k * 0.5)) for k in range(28)]
            cv2.polylines(img, [np.array(pts, np.int32)], False, INK, int(4 * S), cv2.LINE_AA)
        elif blink or mood == "relaxed":
            cv2.ellipse(img, P(ex, ey + 4 * S), (int(16 * S), int(9 * S)), 0, 180 if mood == "relaxed" else 0, 360 if mood == "relaxed" else 180, INK, int(5 * S), cv2.LINE_AA)
        elif mood == "happy":
            cv2.ellipse(img, P(ex, ey + 8 * S), (int(16 * S), int(12 * S)), 0, 180, 360, INK, int(6 * S), cv2.LINE_AA)
        else:
            r = 13 if mood != "worried" else 11
            cv2.circle(img, P(ex, ey), int(r * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
    # glasses
    if not glasses_off:
        for sd in (-1, 1):
            cv2.circle(img, P(HX(sd * 52), ey), int(38 * S), (45, 40, 40), int(6 * S), cv2.LINE_AA)
        cv2.line(img, P(HX(-14), ey - 4 * S), P(HX(14), ey - 4 * S), (45, 40, 40), int(6 * S), cv2.LINE_AA)
    # nose
    cv2.ellipse(img, P(HX(0), Y(34)), (int(20 * S), int(26 * S)), 0, 0, 360, SKIN_D, -1, cv2.LINE_AA)
    # mouth
    my = Y(92)
    if mouth == "smile":
        cv2.ellipse(img, P(HX(0), my - 6 * S), (int(40 * S), int(22 * S)), 0, 10, 170, (110, 40, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "big":
        cv2.ellipse(img, P(HX(0), my), (int(46 * S), int(34 * S)), 0, 0, 180, (110, 30, 35), -1, cv2.LINE_AA)
        cv2.ellipse(img, P(HX(0), my + 2 * S), (int(36 * S), int(10 * S)), 0, 0, 180, WHITE, -1, cv2.LINE_AA)
    elif mouth == "o":
        cv2.ellipse(img, P(HX(0), my + 6 * S), (int(20 * S), int(26 * S)), 0, 0, 360, (110, 30, 35), -1, cv2.LINE_AA)
    elif mouth == "wavy":
        pts = [P(HX(-36 + k * 6), my + 6 * S * math.sin(k * 1.3 + t * 10)) for k in range(13)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, (110, 40, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "smirk":
        cv2.ellipse(img, P(HX(14), my - 6 * S), (int(34 * S), int(16 * S)), -12, 10, 150, (110, 40, 40), int(7 * S), cv2.LINE_AA)
    elif mouth == "talk":
        o = abs(math.sin(t * 16)) * 22 + 4
        cv2.ellipse(img, P(HX(0), my + 4 * S), (int(30 * S), int(o * S)), 0, 0, 360, (110, 30, 35), -1, cv2.LINE_AA)
    # moustache
    for sd in (-1, 1):
        cv2.ellipse(img, P(HX(sd * 30), Y(64)), (int(40 * S), int(17 * S)), sd * -14, 0, 360, (235, 235, 235), -1, cv2.LINE_AA)
    # sunglasses
    if shades_y is not None:
        sy = shades_y
        for sd in (-1, 1):
            pts = np.array([P(HX(sd * 52) - 48 * S, sy - 26 * S), P(HX(sd * 52) + 48 * S, sy - 26 * S),
                            P(HX(sd * 52) + 40 * S, sy + 26 * S), P(HX(sd * 52) - 40 * S, sy + 26 * S)], np.int32)
            cv2.fillPoly(img, [pts], (15, 15, 20), cv2.LINE_AA)
            cv2.line(img, P(HX(sd * 52) - 30 * S, sy - 14 * S), P(HX(sd * 52) - 10 * S, sy - 14 * S), (120, 120, 130), int(5 * S), cv2.LINE_AA)
        cv2.rectangle(img, P(HX(-110), sy - 30 * S), P(HX(110), sy - 18 * S), (15, 15, 20), -1, cv2.LINE_AA)
    # sweat
    if sweat > 0:
        for k, (dx, ph) in enumerate(((-118, 0.0), (112, 0.45), (-80, 0.8))):
            pp = ((t * 1.3 + ph) % 1.0)
            teardrop(img, hx + dx * S, Y(-90 + 120 * pp), 12 * S * sweat, (120, 190, 240))

def girl(img, cx, cy, s=1.0, t=0, talking=True, blink=False):
    S = s
    def X(dx): return cx + dx * S
    def Y(dy): return cy + dy * S
    TOP = (230, 90, 70)
    # hair back
    cv2.ellipse(img, P(X(0), Y(-10)), (int(150 * S), int(170 * S)), 0, 0, 360, (35, 25, 25), -1, cv2.LINE_AA)
    cv2.circle(img, P(X(40), Y(-170)), int(66 * S), (35, 25, 25), -1, cv2.LINE_AA)
    # body
    body = np.array([P(X(-160), Y(200)), P(X(160), Y(200)), P(X(210), Y(560)), P(X(-210), Y(560))], np.int32)
    cv2.fillPoly(img, [body], TOP, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(200)), (int(160 * S), int(60 * S)), 0, 180, 360, TOP, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(X(-38), Y(110)), P(X(38), Y(185)), (205, 150, 112), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(178)), (int(50 * S), int(24 * S)), 0, 0, 180, (205, 150, 112), -1, cv2.LINE_AA)
    # face
    cv2.ellipse(img, P(X(0), Y(0)), (int(118 * S), int(140 * S)), 0, 0, 360, (224, 172, 132), -1, cv2.LINE_AA)
    # fringe
    cv2.ellipse(img, P(X(-30), Y(-110)), (int(110 * S), int(56 * S)), 18, 180, 360, (35, 25, 25), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(60), Y(-110)), (int(80 * S), int(50 * S)), -24, 180, 360, (35, 25, 25), -1, cv2.LINE_AA)
    # bindi, eyes, brows
    cv2.circle(img, P(X(0), Y(-48)), int(7 * S), RED, -1, cv2.LINE_AA)
    for sd in (-1, 1):
        ex = X(sd * 46); ey = Y(-8)
        cv2.line(img, P(ex - 22 * S, ey - 38 * S), P(ex + 22 * S, ey - 42 * S), (40, 30, 30), int(8 * S), cv2.LINE_AA)
        if blink: cv2.line(img, P(ex - 14 * S, ey), P(ex + 14 * S, ey), INK, int(5 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(ex, ey), int(13 * S), INK, -1, cv2.LINE_AA)
            cv2.circle(img, P(ex + 4 * S, ey - 4 * S), int(4 * S), WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, P(X(sd * 70), Y(40)), int(16 * S), (240, 150, 140), -1, cv2.LINE_AA)
    cv2.ellipse(img, P(X(0), Y(30)), (int(10 * S), int(14 * S)), 0, 0, 360, (200, 145, 108), -1, cv2.LINE_AA)
    if talking:
        o = abs(math.sin(t * 15)) * 20 + 5
        cv2.ellipse(img, P(X(0), Y(78)), (int(26 * S), int(o * S)), 0, 0, 360, (150, 40, 50), -1, cv2.LINE_AA)
    else:
        cv2.ellipse(img, P(X(0), Y(70)), (int(32 * S), int(18 * S)), 0, 10, 170, (150, 40, 50), int(7 * S), cv2.LINE_AA)
    # earrings
    for sd in (-1, 1): cv2.circle(img, P(X(sd * 118), Y(40)), int(12 * S), MUST, -1, cv2.LINE_AA)
    # arm + phone at mouth-ish (right side)
    hand = (X(150), Y(120))
    limb(img, (X(150), Y(240)), (X(230), Y(330)), hand, 72 * S, TOP)
    pts = cv2.boxPoints(((X(160), Y(60)), (66 * S, 124 * S), 18))
    cv2.fillPoly(img, [pts.astype(np.int32)], NAVY, cv2.LINE_AA)
    cv2.circle(img, P(*hand), int(36 * S), (224, 172, 132), -1, cv2.LINE_AA)

# ======================= props =======================
def khata(img, cx, cy, s=1.0, flip=0.0, open_=True):
    S = s
    # closed cover bottom
    cv2.rectangle(img, P(cx - 260 * S, cy - 170 * S), P(cx + 260 * S, cy + 170 * S), (150, 28, 28), -1, cv2.LINE_AA)
    for sd in (-1, 1):
        x0 = cx + (0 if sd > 0 else -245 * S)
        cv2.rectangle(img, P(x0, cy - 155 * S), P(x0 + 245 * S, cy + 155 * S), (252, 246, 228), -1, cv2.LINE_AA)
        for k in range(8):
            yy = cy - 120 * S + k * 34 * S
            cv2.line(img, P(x0 + 20 * S, yy), P(x0 + 225 * S, yy), (180, 200, 225), int(3 * S), cv2.LINE_AA)
        rnd = random.Random(sd)
        for k in range(7):
            yy = cy - 130 * S + k * 34 * S
            pts = [P(x0 + 26 * S + j * 12 * S, yy + 14 * S + 5 * S * math.sin(j * 1.7 + rnd.random() * 6)) for j in range(rnd.randint(8, 16))]
            cv2.polylines(img, [np.array(pts, np.int32)], False, (60, 70, 140), int(3 * S), cv2.LINE_AA)
    cv2.line(img, P(cx, cy - 160 * S), P(cx, cy + 160 * S), (200, 180, 150), int(4 * S), cv2.LINE_AA)
    if flip > 0:  # a page flipping over spine
        ang = math.pi * flip
        w = 245 * S * math.cos(ang)
        lift = 40 * S * math.sin(ang)
        pts = np.array([P(cx, cy - 155 * S), P(cx + w, cy - 155 * S - lift), P(cx + w, cy + 155 * S - lift), P(cx, cy + 155 * S)], np.int32)
        cv2.fillPoly(img, [pts], (245, 238, 215), cv2.LINE_AA)
        cv2.polylines(img, [pts], True, (200, 185, 150), int(3 * S), cv2.LINE_AA)

def phone_ui(img, cx, cy, s, t, t0, items, title="Naya order", tick_t=None):
    """illustrative phone (not a real app screen)"""
    S = s
    w, h = 470 * S, 900 * S
    sh = img.copy()
    cv2.rectangle(sh, P(cx - w / 2 + 18, cy - h / 2 + 30), P(cx + w / 2 + 18, cy + h / 2 + 30), (0, 0, 0), -1)
    cv2.addWeighted(sh, 0.25, img, 0.75, 0, img)
    def rr(x0, y0, x1, y1, r, col):
        r = int(r)
        cv2.rectangle(img, P(x0 + r, y0), P(x1 - r, y1), col, -1, cv2.LINE_AA)
        cv2.rectangle(img, P(x0, y0 + r), P(x1, y1 - r), col, -1, cv2.LINE_AA)
        for (a, b) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(img, P(a, b), r, col, -1, cv2.LINE_AA)
    rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 60 * S, (20, 22, 30))
    rr(cx - w / 2 + 18 * S, cy - h / 2 + 18 * S, cx + w / 2 - 18 * S, cy + h / 2 - 18 * S, 46 * S, CREAM)
    rr(cx - 60 * S, cy - h / 2 + 30 * S, cx + 60 * S, cy - h / 2 + 56 * S, 13 * S, (20, 22, 30))
    # header
    rr(cx - w / 2 + 40 * S, cy - h / 2 + 90 * S, cx + w / 2 - 40 * S, cy - h / 2 + 200 * S, 26 * S, NAVY)
    spr = text_spr(title, FB, int(40 * S), WHITE)
    blit(img, spr, cx - 30 * S, cy - h / 2 + 145 * S)
    # bell bounce
    bb = math.sin((t - t0) * 18) * 12 * math.exp(-max(0, t - t0) * 2)
    cv2.circle(img, P(cx + w / 2 - 92 * S, cy - h / 2 + 145 * S), int(26 * S), MUST, -1, cv2.LINE_AA)
    blit(img, text_spr("!", FB, int(38 * S), NAVY), cx + w / 2 - 92 * S, cy - h / 2 + 147 * S, 1, 1, bb)
    # items
    for i, (name, qty) in enumerate(items):
        ti = t0 + 0.35 + i * 0.45
        p = (t - ti) / 0.35
        if p <= 0: continue
        y = cy - h / 2 + 280 * S + i * 132 * S
        x_off = (1 - eo(p)) * 200 * S
        a = cl(p * 2)
        ov = img.copy()
        rr(cx - w / 2 + 40 * S + x_off, y - 52 * S, cx + w / 2 - 40 * S + x_off, y + 52 * S, 24 * S, WHITE)
        cv2.addWeighted(ov, 1 - a, img, a, 0, img)
        blit(img, text_spr(name, FB, int(38 * S), NAVY), cx - 40 * S + x_off, y - 14 * S, 1, a)
        blit(img, text_spr(qty, FM, int(30 * S), (110, 110, 120)), cx - 40 * S + x_off, y + 24 * S, 1, a)
        # tick box
        bx = cx + w / 2 - 95 * S + x_off
        tp = (t - ti - 0.3) / 0.2
        if tp > 0:
            cv2.circle(img, P(bx, y), int(28 * S * back(tp)), GREEN, -1, cv2.LINE_AA)
            if tp > 0.5:
                cv2.polylines(img, [np.array([P(bx - 12 * S, y), P(bx - 3 * S, y + 10 * S), P(bx + 14 * S, y - 10 * S)], np.int32)], False, WHITE, int(6 * S), cv2.LINE_AA)
        else:
            cv2.circle(img, P(bx, y), int(26 * S), (200, 200, 205), int(4 * S), cv2.LINE_AA)
    if tick_t is not None and t > tick_t:
        p = (t - tick_t) / 0.35
        rr(cx - w / 2 + 40 * S, cy + h / 2 - 200 * S, cx + w / 2 - 40 * S, cy + h / 2 - 90 * S, 30 * S, GREEN)
        blit(img, text_spr("Order mil gaya!", FB, int(40 * S), WHITE), cx, cy + h / 2 - 145 * S, back(p) if p < 1 else 1, cl(p * 3))

def bubble(img, spr, cx, cy, t, t0, tail=(0, 1), rot=0):
    pop(img, spr, cx, cy, t, t0, 0.3, rot)

def particles_conf(img, t, t0, n=60, seed=1, cols=None):
    if t < t0: return
    rnd = random.Random(seed)
    cols = cols or [MUST, (240, 120, 30), (250, 200, 60), RED, WHITE]
    for i in range(n):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(250, 520); ph = rnd.uniform(0, 6)
        y = -60 + (t - t0) * sp + rnd.uniform(-400, 0)
        if y < -60 or y > H + 60: continue
        x = x0 + 40 * math.sin((t - t0) * 2 + ph)
        ang = (t - t0) * 200 + ph * 57
        cv2.ellipse(img, P(x, y), (16, 9), ang, 0, 360, rnd.choice(cols), -1, cv2.LINE_AA)

def shake_img(img, amt, t):
    if amt <= 0.5: return img
    dx = amt * math.sin(t * 71); dy = amt * math.cos(t * 53)
    M = np.float32([[1.03, 0, dx - W * 0.015], [0, 1.03, dy - H * 0.015]])
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def zoom_img(img, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return img
    M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def blinkf(t, seed=0):
    return ((t + seed) % 2.7) < 0.12

# ======================= caption helper =======================
def cap(img, lines, t, t0, y=380, size=66, hl=None, out_t=None, rot=-2.0, bg=WHITE, col=NAVY):
    spr = sticker_spr(lines, size, FB, col, bg, hl)
    pop(img, spr, W / 2, y, t, t0, 0.36, rot, out_t)

def tag(img, txt, t, t0, y=250, bg=NAVY, col=WHITE):
    spr = sticker_spr([txt], 40, FB, col, bg, None, (30, 14), 26, False)
    pop(img, spr, W / 2, y, t, t0, 0.3, 0)

# ======================= scenes =======================
SC = []
def scene(t0, t1):
    def deco(fn): SC.append((t0, t1, fn)); return fn
    return deco

B1 = sticker_spr(["Bhaiya, 2 kilo aata!"], 46, FB, INK, WHITE)
B2 = sticker_spr(["Uncle, Maggi bhejo!"], 46, FB, INK, WHITE)
B3 = sticker_spr(["Kal ka udhaar", "likh lena!"], 46, FB, INK, WHITE)
B4 = sticker_spr(["Doodh khatam?!"], 46, FB, INK, WHITE)

@scene(0.0, 4.2)
def s_chaos(t):
    img = BG_SHOP.copy()
    lt = t
    look = math.sin(t * (3 + t * 2.5)) * cl(t / 1.5)
    mood = "worried" if t < 2.8 else "chaos"
    ring_hand = (540 + 200, 1000 + 40) if t > 0.4 else None
    uncle(img, 540, 1010, 1.0, t, mood=mood, look=look, mouth="wavy" if t > 1.2 else "o",
          blink=blinkf(t), phone_hand=ring_hand, sweat=cl((t - 1.0) / 0.6), tilt=look * 0.6)
    if t > 0.4:
        for k in range(3):
            ph = ((t * 3 + k / 3) % 1)
            cv2.ellipse(img, P(760, 980), (int(40 + ph * 90), int(40 + ph * 90)), 0, -50, 50, MUST, 6, cv2.LINE_AA)
    counter(img)
    bubble(img, B1, 300, 690, t, 0.6, rot=4)
    bubble(img, B2, 790, 770, t, 1.25, rot=-5)
    bubble(img, B3, 280, 1250, t, 1.9, rot=3)
    bubble(img, B4, 820, 1270, t, 2.5, rot=-4)
    tag(img, "POV: shaam ke 7 baje", t, 0.05, 250)
    cap(img, ["Kirana uncle ki dukaan…"], t, 0.25, 370, 60)
    img = shake_img(img, cl((t - 2.0) / 2) * 16, t)
    return img

QM = text_spr("?", FBI, 150, NAVY, 6, WHITE)
@scene(4.2, 7.4)
def s_khata(t):
    lt = t - 4.2
    img = BG_SHOP.copy()
    uncle(img, 540, 900, 0.85, t, mood="worried", look=math.sin(t * 2) * 0.6, mouth="wavy",
          lhand=(540 - 110, 900 - 150), blink=blinkf(t, 1), sweat=1.0)
    counter(img)
    khata(img, 540, 1440, 1.0, flip=(lt * 2.2) % 1.0)
    for i, (x, y, ph) in enumerate(((220, 760, 0), (860, 700, 1.3), (180, 1080, 2.4), (900, 1040, 3.1))):
        tt = lt - i * 0.25
        if tt > 0:
            blit(img, QM, x + 10 * math.sin(t * 3 + ph), y - 20 * math.sin(t * 2.4 + ph), 0.6 + 0.4 * back(tt / 0.3) + 0.06 * math.sin(t * 5 + ph), cl(tt * 3), 12 * math.sin(t * 2 + ph))
    cap(img, ["Kisne kya liya tha??"], t, 4.3, 330, 68, hl={"kya"})
    cap(img, ["Udhaar. Hisaab. Sab yaad se."], t, 5.3, 480, 44, rot=1.5, bg=NAVY, col=WHITE)
    return img

FREEZE = {}
@scene(7.4, 9.0)
def s_freeze(t):
    if "f" not in FREEZE:
        f = s_khata(7.38)
        g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        FREEZE["f"] = cv2.addWeighted(g, 0.75, np.full_like(g, NAVY), 0.25, 0)
    lt = t - 7.4
    img = zoom_img(FREEZE["f"], 1.0 + 0.04 * lt)
    if lt < 0.08: img = cv2.addWeighted(img, 0.4, np.full_like(img, 255), 0.6, 0)
    spr = sticker_spr(["Ruko zara…", "sabar karo."], 92, FBI, NAVY, MUST, None, (60, 34), 40)
    pop(img, spr, W / 2, 900, t, 7.5, 0.3, -4)
    tag(img, "SayKart hai na.", t, 8.2, 1180, WHITE, NAVY)
    return img

SP_ORDER = sticker_spr(["\"2 kilo aata,", "1 doodh aur Maggi!\""], 54, FB, INK, WHITE)
CHIP = [sticker_spr([c], 42, FB, WHITE, NAVY, None, (28, 12), 26, False) for c in ("Hindi", "Marathi", "English")]
@scene(9.0, 13.6)
def s_customer(t):
    lt = t - 9.0
    img = BG_ROOM.copy()
    girl(img, 430, 1050, 1.0, t, talking=(0.4 < lt < 2.4), blink=blinkf(t, 0.5))
    # voice wave from phone flowing right
    if lt > 0.5:
        amp = 40 * cl((lt - 0.5) / 0.3)
        for k, col in enumerate((MUST, NAVY)):
            pts = []
            x0 = 610
            xe = x0 + min(W - x0 + 40, (lt - 0.5) * 700)
            for x in np.arange(x0, xe, 8):
                env = math.sin(math.pi * cl((x - x0) / (W - x0 + 40)))
                pts.append(P(x, 1110 + amp * env * math.sin(x * 0.045 - t * 14 + k * 1.4)))
            if len(pts) > 1: cv2.polylines(img, [np.array(pts, np.int32)], False, col, 8 - k * 3, cv2.LINE_AA)
    pop(img, SP_ORDER, 560, 690, t, 9.4, 0.32, -3)
    cap(img, ["Customer bas bolega…"], t, 9.1, 330, 62)
    for i, c in enumerate(CHIP):
        pop(img, c, 300 + i * 240, 1480, t, 10.6 + i * 0.18, 0.28)
    cap(img, ["apni bhasha mein."], t, 10.4, 1360, 58, hl={"bhasha"}, rot=2)
    return img

ITEMS = [("Aata", "2 kg"), ("Doodh", "1 packet"), ("Maggi", "1 pack")]
@scene(13.6, 17.6)
def s_order(t):
    lt = t - 13.6
    img = rays(RAYS_M, t, 10)
    p = eo(lt / 0.45)
    phone_ui(img, 540 + (1 - p) * 700, 1020, 1.05, t, 13.8, ITEMS, tick_t=15.9)
    # uncle peeking happy bottom-left
    if lt > 1.8:
        q = eo((lt - 1.8) / 0.4)
        uncle(img, 170, 1960 - 330 * q, 0.75, t, mood="happy", mouth="big", look=0.6, glasses_off=False)
    cap(img, ["Order seedha", "dukaan tak."], t, 13.75, 330, 70, hl={"dukaan"})
    return img

CARDS = [("Ramesh", "₹240 udhaar"), ("Sunita", "₹120 udhaar"), ("Pappu", "₹75 udhaar")]
CARD_SPR = [sticker_spr([a + "  ·  " + b], 44, FB, NAVY, WHITE, None, (34, 20), 24) for a, b in CARDS]
@scene(17.6, 21.6)
def s_digital(t):
    lt = t - 17.6
    img = BG_SHOP.copy()
    flash = 18.9
    if t < flash + 0.15:
        khata(img, 540, 1100, 1.25)
        # camera brackets
        q = eo((lt - 0.3) / 0.35)
        if q > 0:
            m = 60 + (1 - q) * 120
            x0, y0, x1, y1 = 540 - 330 + m, 1100 - 230 + m, 540 + 330 - m, 1100 + 230 - m
            dim = (img.astype(np.uint16) * int(255 - 120 * q) // 255).astype(np.uint8)
            dim[int(y0):int(y1), int(x0):int(x1)] = img[int(y0):int(y1), int(x0):int(x1)]
            img[:] = dim
            for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                cv2.line(img, P(x, y), P(x + sx * 70, y), WHITE, 12, cv2.LINE_AA)
                cv2.line(img, P(x, y), P(x, y + sy * 70), WHITE, 12, cv2.LINE_AA)
            cv2.circle(img, P(540, 1520), 62, WHITE, 10, cv2.LINE_AA)
            cv2.circle(img, P(540, 1520), int(46 - 8 * cl((t - flash + 0.15) / 0.15)), WHITE, -1, cv2.LINE_AA)
    else:
        for i, spr in enumerate(CARD_SPR):
            ti = flash + 0.25 + i * 0.28
            pp = eo((t - ti) / 0.4)
            if pp <= 0: continue
            y = 1100 + (1 - pp) * 120 + (i - 1) * 170
            blit(img, spr, 540, y, 0.6 + 0.4 * pp, cl(pp * 2), (1 - pp) * 20 * (1 if i % 2 else -1))
        cap(img, ["Click. Sab digital."], t, flash + 0.2, 500, 74, hl={"digital"}, rot=2)
    if flash <= t < flash + 0.18:
        a = 1 - (t - flash) / 0.18
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    cap(img, ["Purana khata?"], t, 17.7, 330, 70)
    return img

COIN = None
@scene(21.6, 25.4)
def s_chai(t):
    lt = t - 21.6
    img = BG_SHOP.copy()
    # chart panel on wall
    px, py = 820, 760
    cv2.rectangle(img, P(px - 210, py - 230), P(px + 210, py + 180), WHITE, -1, cv2.LINE_AA)
    cv2.rectangle(img, P(px - 210, py - 230), P(px + 210, py + 180), NAVY, 6, cv2.LINE_AA)
    for i, hgt in enumerate((90, 150, 120, 220, 300)):
        hh = hgt * eo((lt - 0.3 - i * 0.18) / 0.5)
        cv2.rectangle(img, P(px - 170 + i * 72, py + 150 - hh), P(px - 120 + i * 72, py + 150), MUST if i == 4 else NAVY, -1, cv2.LINE_AA)
    uncle(img, 400, 1000, 0.95, t, mood="relaxed", mouth="smile", chai=t, rhand=(400 + 150, 1000 + 120), tilt=math.sin(t * 1.5) * 0.5)
    counter(img)
    # coins popping
    for i in range(6):
        ti = 22.4 + i * 0.32
        if t > ti:
            pp = (t - ti) / 0.8
            if pp < 1:
                x = px - 120 + i * 50 + pp * 30; y = py - 260 - math.sin(pp * math.pi) * 160
                cv2.circle(img, P(x, y), 26, MUST, -1, cv2.LINE_AA); cv2.circle(img, P(x, y), 26, (180, 120, 0), 4, cv2.LINE_AA)
                blit(img, text_spr("₹", FB, 30, (150, 95, 0)), x, y + 2)
    cap(img, ["Orders. Sales. Hisaab."], t, 21.7, 330, 62)
    cap(img, ["Ek hi jagah."], t, 22.9, 1290, 80, hl={"jagah"}, rot=3)
    return img

@scene(25.4, 29.6)
def s_shades(t):
    lt = t - 25.4
    img = rays(RAYS_M if t < 27.4 else RAYS_N, t, 14 if t < 27.4 else 30)
    land = 27.4
    sy_final = 1040 - 14 * 1.7
    if t < land - 0.5: sy = None
    else:
        q = cl((t - (land - 0.5)) / 0.5)
        sy = -100 + (sy_final + 100) * eio(q) if t < land else sy_final
    uncle(img, 540, 1040, 1.7, t, mood="neutral" if t < land else "smug", mouth="smile" if t < land else "smirk",
          shades_y=sy, blink=blinkf(t, 0.3))
    if t < land:
        cap(img, ["Mall waalon ke paas", "tech tha…"], t, 25.5, 330, 62)
    else:
        cap(img, ["Ab apne kirana", "ke paas bhi."], t, land + 0.05, 330, 72, hl={"kirana"})
        if t < land + 0.1: img = cv2.addWeighted(img, 0.5, np.full_like(img, 255), 0.5, 0)
        tag(img, "deal with it.", t, land + 0.5, 1700, MUST, NAVY)
    if land <= t < land + 0.3: img = shake_img(img, 20 * (1 - (t - land) / 0.3), t)
    return img

KR_DEV = text_spr("क्रांति", FB, 120, (255, 220, 120))
@scene(29.6, 33.0)
def s_kranti(t):
    lt = t - 29.6
    img = rays(RAYS_N, t, 8)
    particles_conf(img, t, 29.7, 70, 4)
    blit(img, text_spr("Yeh hai", FB, 90, WHITE), W / 2, 640, 0.4 + 0.6 * back((lt - 0.05) / 0.3), cl((lt - 0.05) * 4))
    blit(img, text_spr("KIRANA KI", FBI, 140, WHITE, 0), W / 2, 800, 0.4 + 0.6 * back((lt - 0.35) / 0.3), cl((lt - 0.35) * 4))
    z = 0.4 + 0.6 * back((lt - 0.7) / 0.32) + 0.03 * math.sin(t * 6)
    blit(img, text_spr("KRANTI.", FBI, 230, MUST, 8, NAVY), W / 2, 1000, z, cl((lt - 0.7) * 4))
    blit(img, KR_DEV, W / 2, 1200, 0.5 + 0.5 * back((lt - 1.1) / 0.3), cl((lt - 1.1) * 3) * 0.9)
    blit(img, text_spr("Speak. Shop. Simplified.", FB, 56, WHITE), W / 2, 1420, 1, cl((lt - 1.5) * 3))
    return img

# ======================= logo =======================
LOGO_T0 = 33.0
cap_ = cv2.VideoCapture(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.mp4")); LOGO = []
while True:
    ok, fr = cap_.read()
    if not ok: break
    fr = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB), (1080, 1919), interpolation=cv2.INTER_AREA)
    c = np.full((H, W, 3), CREAM, np.uint8); c[:1919] = fr; LOGO.append(c)
LOGO_DUR = len(LOGO) / 30
DUR = LOGO_T0 + LOGO_DUR + 0.8
URL = text_spr("saykart.in", FB, 50, NAVY)

def raw_scene(t):
    for (t0, t1, fn) in SC:
        if t0 <= t < t1: return fn(t)
    return SC[-1][2](SC[-1][1] - 1e-3)

# transitions: (time, kind)
TRANS = {4.2: "whip", 9.0: "whip", 13.6: "zoom", 17.6: "whip", 21.6: "whip", 25.4: "zoom", 29.6: "whip"}
TD = 0.16
def frame(n):
    t = n / FPS
    if t >= LOGO_T0:
        f = LOGO[min(int((t - LOGO_T0) * 30), len(LOGO) - 1)].copy()
        if t < LOGO_T0 + 0.2:
            a = (t - LOGO_T0) / 0.2
            f = cv2.addWeighted(f, a, np.full_like(f, NAVY), 1 - a, 0)
        if t > LOGO_T0 + LOGO_DUR - 0.5:
            p = (t - (LOGO_T0 + LOGO_DUR - 0.5)) / 0.4
            blit(f, URL, W / 2, 1560 + 20 * (1 - eo(p)), 1, cl(p))
        return f
    for tc, kind in TRANS.items():
        if tc - TD <= t < tc + TD:
            p = (t - (tc - TD)) / (2 * TD)
            a = raw_scene(min(t, tc - 1e-3)); b = raw_scene(max(t, tc))
            if kind == "whip":
                e = eio(p); off = int(e * W)
                M1 = np.float32([[1, 0, -off], [0, 1, 0]]); M2 = np.float32([[1, 0, W - off], [0, 1, 0]])
                out = cv2.warpAffine(a, M1, (W, H)); bb = cv2.warpAffine(b, M2, (W, H))
                mask = np.zeros((H, W, 1), np.uint8); mask[:, max(0, W - off):] = 1
                out = np.where(mask == 1, bb, out)
                k = int(1 + 90 * math.sin(math.pi * p))
                return cv2.blur(out, (k, 1))
            else:
                if p < 0.5: out = zoom_img(a, 1 + 0.6 * eio(p * 2))
                else: out = zoom_img(b, 1.6 - 0.6 * eio((p - 0.5) * 2))
                k = int(1 + 30 * math.sin(math.pi * p))
                out = cv2.GaussianBlur(out, (k | 1, k | 1), 0)
                fl = 0.6 * math.sin(math.pi * p)
                return cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0)
    return raw_scene(t)

# ======================= audio =======================
def make_audio(path):
    SR = 48000; L = int(DUR * SR); tt = np.arange(L) / SR
    out = np.zeros(L); rng = np.random.default_rng(5)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(L, i + len(sig))
        if 0 <= i < L: out[i:j] += g * sig[:j - i]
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
        s = rng.standard_normal(n); s = np.convolve(s, np.ones(8) / 8, "same")
        return s * np.sin(np.pi * x) ** 2
    BPM = 105; B = 60 / BPM
    prog = [[146.8, 185.0, 220.0], [123.5, 146.8, 185.0], [98.0, 123.5, 146.8], [110.0, 138.6, 164.8]]
    bass = [73.4, 61.7, 49.0, 55.0]
    def section(t):
        if t < 4.2: return "chaos"
        if t < 7.4: return "chaos2"
        if t < 9.0: return "stop"
        if t < 25.4: return "groove"
        if t < 27.4: return "build"
        if t < LOGO_T0: return "drop"
        return "end"
    t = 0.0; beat = 0
    while t < LOGO_T0:
        sec = section(t); bar = (beat // 4) % 4; pb = beat % 4
        if sec == "stop": t += B; beat += 1; continue
        if sec in ("chaos", "chaos2"):
            add(kick(0.8), t) if pb in (0, 2) else None
            add(noise(0.05, 0.015), t, 0.09); add(noise(0.05, 0.015), t + B / 2, 0.06)
            add(tabla(220 + 40 * (beat % 3)), t + B / 4, 0.09); add(tabla(300), t + 3 * B / 4, 0.07)
            if pb == 0:
                for f in prog[bar]: add(tone(f * 2, 0.25, 0.002, 0.08), t, 0.05)
            add(tone(prog[bar][beat % 3] * 4 * (1.06 if sec == "chaos2" else 1), 0.15, 0.002, 0.05), t + B / 2, 0.04)
        elif sec in ("groove", "build", "drop"):
            g = 1.0 if sec != "build" else 0.6
            if pb in (0, 2) or (sec == "drop" and pb == 3): add(kick(0.95 * g), t)
            if pb in (1, 3): add(noise(0.2, 0.05, False), t, 0.13 * g)
            add(noise(0.05, 0.015), t, 0.08); add(noise(0.05, 0.015), t + B / 2, 0.06)
            add(tabla(200), t, 0.08); add(tabla(280), t + B * 0.75, 0.07)
            if pb == 0:
                for f in prog[bar]: add(tone(f, 2.2, 0.01, 0.8), t, 0.06 * g)
                n = int(4 * B * SR); x = np.arange(n) / SR
                add(np.sin(2 * np.pi * bass[bar] * x) * np.minimum(1, x / 0.02) * np.exp(-x / 1.4), t, 0.24 * g)
            ch = prog[bar]
            add(tone(ch[beat % 3] * 2, 0.4, 0.002, 0.12), t, 0.05); add(tone(ch[(beat + 1) % 3] * 2, 0.4, 0.002, 0.12), t + B / 2, 0.04)
            if sec == "drop":
                mel = [587.3, 740.0, 880.0, 740.0, 659.3, 587.3, 659.3, 740.0]
                add(tone(mel[beat % 8], 0.45, 0.004, 0.18), t, 0.07)
        t += B; beat += 1
    # ---- SFX ----
    for k in (0.45, 1.45, 2.45, 3.45):           # phone ring
        n = int(0.7 * SR); x = np.arange(n) / SR
        r = (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > 0) * np.minimum(1, x / 0.01) * np.exp(-x / 0.6)
        add(r, k, 0.06)
    for k in (0.6, 1.25, 1.9, 2.5, 7.5, 9.4, 10.4, 10.6, 10.78, 10.96, 13.75, 17.7, 21.7, 22.9, 25.5): add(tone(900, 0.12, 0.001, 0.03, (1, .3)), k, 0.12)  # pops
    for k in TRANS: add(whoosh(0.4), k - 0.22, 0.22)
    # record scratch at 7.4
    n = int(0.45 * SR); x = np.arange(n) / SR
    f = 900 * np.exp(-x / 0.12) + 80
    add(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 * env(n, 0.001, 0.2) + noise(0.45, 0.12) * 0.6, 7.4, 0.28)
    # page flips
    for k in np.arange(4.3, 7.3, 0.45): add(noise(0.12, 0.04), k, 0.10)
    # order ticks + success
    for i in range(3): add(tone(1320 + i * 220, 0.3, 0.002, 0.1), 13.8 + 0.35 + i * 0.45 + 0.3, 0.12)
    for i, fq in enumerate((784, 988, 1175)): add(tone(fq, 0.6, 0.002, 0.25), 15.9 + i * 0.07, 0.1)
    # camera shutter
    add(noise(0.08, 0.01, False), 18.9, 0.35); add(noise(0.1, 0.02, False), 18.98, 0.25)
    for i in range(3): add(whoosh(0.25), 19.15 + i * 0.28, 0.12)
    # coins
    for i in range(6): add(tone(2093, 0.3, 0.001, 0.08, (1, .5, .3)), 22.4 + i * 0.32, 0.07); add(tone(2637, 0.3, 0.001, 0.06), 22.43 + i * 0.32, 0.05)
    # shades: falling whistle then bass drop
    n = int(0.5 * SR); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * np.cumsum(1400 - 1800 * x) / SR) * np.minimum(1, x / 0.02), 26.9, 0.06)
    add(kick(1.6, 0.6), 27.4); add(noise(0.6, 0.18, False), 27.4, 0.12)
    # finale hit
    add(kick(1.4, 0.5), 29.6); add(noise(1.2, 0.4, False), 29.6, 0.08)
    for i, fq in enumerate((587.3, 740, 880, 1175)): add(tone(fq, 1.5, 0.003, 0.6), 30.3 + i * 0.06, 0.06)
    # duck/fade music before logo
    out *= np.clip((LOGO_T0 + 0.2 - tt) / 0.4, 0, 1)
    la = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.mp4"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    add(np.frombuffer(la, np.float32).astype(np.float64), LOGO_T0, 0.9)
    out = np.tanh(out * 1.4); out /= np.max(np.abs(out)) / 0.85
    st = np.stack([out, np.roll(out, 240) * 0.97], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [2.6, 6.0, 8.6, 11.5, 16.4, 18.5, 20.6, 24.0, 26.8, 28.4, 31.5, 35.5]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ts) + 5) // 6)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        sheet.save("stills2.jpg"); sys.exit()
    make_audio("music2.wav")
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "music2.wav", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", "SayKart_Reel1_v2.mp4"], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print("done", N)
