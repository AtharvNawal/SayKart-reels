import sys, math, wave, subprocess, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import reel_lib as L
from reel_lib import (W, H, CREAM, NAVY, MUST, INK, WHITE, RED, GREEN, FB, FBI, FM, font, text_spr, sticker_spr, blit, pop,
                eo, eio, back, cl, P, zoom_img, rays, RAYS_M, RAYS_N, uncle, shake_img, particles_conf)

FPS = 60
AMBER = (255, 160, 30)

# ---------- emoji ----------
_em = {}
def emoji(ch, size):
    if (ch, size) not in _em:
        f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
        im = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        _em[(ch, size)] = np.array(im.crop(im.getbbox()).resize((size, size), Image.LANCZOS))
    return _em[(ch, size)]
def emoji_pil(ch, size):
    return Image.fromarray(emoji(ch, size))

# ---------- customer bubble: their real example ----------
L.SP_ORDER = sticker_spr(["\"Do Maggi aur ek kilo cheeni,", "aur Parle-G ke paanch", "packet bhejna.\""], 46, FB, INK, WHITE)

# ---------- order card (their written-up flow) ----------
def wrap(txt, f, maxw):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def order_card(biz, kind, emo, quote, items, confirm, num, total=8, Wc=1010):
    """returns RGBA numpy card, plus y-offsets of rows (for animated reveal we render stages)"""
    S = 2
    fq = font(FM, 44 * S); fi = font(FB, 46 * S); fs = font(FM, 34 * S)
    qlines = wrap(quote, fq, (Wc - 170) * S)
    qh = len(qlines) * 60 + 44
    Hc = 190 + qh + 84 + len(items) * 104 + (150 if confirm else 40)
    im = Image.new("RGBA", ((Wc + 30) * S, (Hc + 34) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12 * S, 20 * S, (Wc + 12) * S, (Hc + 20) * S), radius=44 * S, fill=(0, 0, 0, 60))
    d.rounded_rectangle((4 * S, 4 * S, (Wc + 4) * S, (Hc + 4) * S), radius=44 * S, fill=WHITE + (255,))
    # header
    e = emoji_pil(emo, 88 * S); im.paste(e, (40 * S, 38 * S), e)
    d.text((148 * S, 40 * S), biz, font=font(FB, 62 * S), fill=NAVY + (255,), anchor="lt")
    kw = font(FB, 32 * S).getlength(kind) + 40 * S
    d.rounded_rectangle((148 * S, 120 * S, 148 * S + kw, 166 * S), radius=23 * S, fill=MUST + (255,))
    d.text((148 * S + kw / 2, 143 * S), kind, font=font(FB, 32 * S), fill=NAVY + (255,), anchor="mm")
    d.text(((Wc - 36) * S, 70 * S), f"{num:02d} / {total:02d}", font=font(FB, 36 * S), fill=(150, 150, 165, 255), anchor="rm")
    # quote bubble with mic
    y = 200
    d.rounded_rectangle((36 * S, y * S, (Wc - 28) * S, (y + qh) * S), radius=28 * S, fill=(238, 242, 252, 255))
    d.ellipse((58 * S, (y + 22) * S, 126 * S, (y + 90) * S), fill=NAVY + (255,))
    d.rounded_rectangle((83 * S, (y + 36) * S, 101 * S, (y + 64) * S), radius=9 * S, fill=WHITE + (255,))
    d.arc((76 * S, (y + 44) * S, 108 * S, (y + 74) * S), 0, 180, fill=WHITE + (255,), width=3 * S)
    for i, l in enumerate(qlines):
        d.text((150 * S, (y + 24 + i * 60) * S), l, font=fq, fill=INK + (255,), anchor="lt")
    y += qh + 26
    # written up label
    d.ellipse((40 * S, y * S, 84 * S, (y + 44) * S), fill=GREEN + (255,))
    d.line([(52 * S, (y + 22) * S), (60 * S, (y + 31) * S), (74 * S, (y + 13) * S)], fill=WHITE + (255,), width=4 * S)
    d.text((98 * S, (y + 22) * S), "Written up", font=font(FB, 40 * S), fill=GREEN + (255,), anchor="lm")
    aw = font(FB, 32 * S).getlength("Awaiting customer") + 44 * S
    d.rounded_rectangle(((Wc - 28) * S - aw, (y - 2) * S, (Wc - 28) * S, (y + 46) * S), radius=24 * S, fill=(255, 236, 200, 255))
    d.text(((Wc - 28) * S - aw / 2, (y + 22) * S), "Awaiting customer", font=font(FB, 32 * S), fill=(190, 110, 0, 255), anchor="mm")
    y += 74
    rows = []
    for name, qty in items:
        rows.append(y)
        d.rounded_rectangle((36 * S, y * S, (Wc - 28) * S, (y + 88) * S), radius=22 * S, fill=(248, 246, 240, 255))
        d.text((64 * S, (y + 44) * S), name, font=fi, fill=NAVY + (255,), anchor="lm")
        d.text(((Wc - 56) * S, (y + 44) * S), qty, font=font(FB, 50 * S), fill=INK + (255,), anchor="rm")
        y += 104
    if confirm:
        y += 10
        d.rounded_rectangle((36 * S, y * S, (Wc - 28) * S, (y + 100) * S), radius=28 * S, fill=NAVY + (255,))
        d.text((66 * S, (y + 50) * S), confirm, font=font(FB, 42 * S), fill=WHITE + (255,), anchor="lm")
        cw = font(FB, 36 * S).getlength("Confirm") + 50 * S
        d.rounded_rectangle(((Wc - 50) * S - cw, (y + 20) * S, (Wc - 50) * S, (y + 80) * S), radius=30 * S, fill=MUST + (255,))
        d.text(((Wc - 50) * S - cw / 2, (y + 50) * S), "Confirm", font=font(FB, 36 * S), fill=NAVY + (255,), anchor="mm")
    out = im.resize(((Wc + 30), (Hc + 34)), Image.LANCZOS)
    return np.array(out)

CARDS = [
    ("Medical store", "Voice note", "💊", "Dolo 650 ke 50 strips, Azithral 500 ki 10 peti, long expiry bhejna.",
     [("Dolo 650 · strips", "50"), ("Azithral 500 · boxes", "10")], "Expiry / scheme"),
    ("Distributor", "Sales call", "🚚", "Parle-G ke paanch carton, Surf Excel do carton, kal subah dispatch kar dena.",
     [("Parle-G · cartons", "5"), ("Surf Excel · cartons", "2")], "Dispatch slot"),
    ("Dairy & sweets", "Voice note", "🥛", "Ek litre doodh roz subah, aadha kilo paneer aur kaju katli ka dabba.",
     [("Milk · daily", "1 L"), ("Paneer · fresh", "500 g"), ("Kaju katli · box", "1")], "Delivery time"),
    ("Cosmetics", "Voice note", "💄", "Ek lipstick shade red wala, do face wash aur sunscreen SPF 50 dena.",
     [("Lipstick · red", "1"), ("Face wash", "2"), ("Sunscreen · SPF 50", "1")], "Brand / shade"),
    ("Hardware", "Contractor call", "🔨", "Das kilo keel, do paint brush aur ek hathoda, site pe bhej dena.",
     [("Nails · loose", "10 kg"), ("Paint brush", "2"), ("Hammer", "1")], "Delivery site"),
    ("Electricals", "Electrician call", "💡", "Paanch LED bulb 9 watt, do switch aur ek extension board chahiye.",
     [("LED bulb · 9 W", "5"), ("Modular switch", "2"), ("Extension board", "1")], "Brand / rating"),
    ("Metal & steel", "Site voice note", "🏗️", "Das MS rod 12 mm aur paanch angle, kal tak site pe chahiye.",
     [("MS rod · 12 mm", "10"), ("Angle", "5")], None),
]
CARD_SPR = [order_card(b, k, e, q, it, c, i + 2) for i, (b, k, e, q, it, c) in enumerate(CARDS)]
KIRANA_CARD = order_card("Kirana store", "Voice note", "🛒", "Do Maggi aur ek kilo cheeni, aur Parle-G ke paanch packet bhejna.",
                         [("Maggi 70 g · packs", "2"), ("Sugar · loose", "1 kg"), ("Parle-G · packets", "5")], "Brand / pack size", 1)

def bg_cream():
    bg = np.full((H, W, 3), CREAM, np.uint8)
    for y in range(40, H, 54):
        for x in range(40 + (27 if (y // 54) % 2 else 0), W, 54):
            cv2.circle(bg, (x, y), 2, (232, 224, 204), -1, cv2.LINE_AA)
    return bg
BG_CR = bg_cream()

def capf(img, lines, lt, t0, y=380, size=66, hl=None, rot=-2.0, bg=WHITE, col=NAVY):
    pop(img, sticker_spr(lines, size, FB, col, bg, hl), W / 2, y, lt, t0, 0.36, rot)
def tagf(img, txt, lt, t0, y=250, bg=NAVY, col=WHITE, size=40):
    pop(img, sticker_spr([txt], size, FB, col, bg, None, (30, 14), 26, False), W / 2, y, lt, t0, 0.3, 0)

# ---------- new scenes (local time) ----------
def sc_order(lt, d):
    img = rays(RAYS_M, lt, 12)
    p = eo(lt / 0.35)
    spr = KIRANA_CARD
    blit(img, spr, W / 2 + (1 - p) * 800, 1080, 0.99 + 0.01 * math.sin(lt * 2), cl(p * 2), -1.5 * (1 - p))
    # shimmer "writing up" highlight sweep across card
    if 0.35 < lt < 1.1:
        q = (lt - 0.35) / 0.75
        x = int(120 + q * 840)
        ov = img.copy(); cv2.rectangle(ov, (x - 40, 640), (x + 40, 1520), (255, 255, 255), -1)
        cv2.addWeighted(ov, 0.25, img, 0.75, 0, img)
    if lt > 1.7:
        q = eo((lt - 1.7) / 0.35)
        uncle(img, 160, 1980 - 300 * q, 0.7, lt, mood="happy", mouth="big", look=0.6)
    capf(img, ["Order seedha", "dukaan tak."], lt, 0.08, 330, 66, hl={"dukaan"})
    tagf(img, "SNEAK PEEK", lt, 0.45, 1720, RED, WHITE, 38)
    return img

HDR = sticker_spr(["Sirf kirana nahi…"], 70, FBI, NAVY, MUST, None, (44, 18), 34)
SUB = sticker_spr(["Har dukaan. Har trade."], 44, FB, WHITE, NAVY, None, (30, 12), 26, False)
ALL = [("Kirana store", "Voice note", "🛒", [("Maggi 70 g", "2"), ("Sugar · loose", "1 kg"), ("Parle-G", "5")])] + \
      [(b, k, e, it) for (b, k, e, q, it, c) in CARDS]
TW, TH = 492, 292
def tile(biz, kind, emo, items):
    S = 2
    im = Image.new("RGBA", ((TW + 16) * S, (TH + 18) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 12 * S, (TW + 8) * S, (TH + 12) * S), radius=34 * S, fill=(0, 0, 0, 45))
    d.rounded_rectangle((2 * S, 2 * S, (TW + 2) * S, (TH + 2) * S), radius=34 * S, fill=WHITE + (255,))
    e = emoji_pil(emo, 58 * S); im.paste(e, (24 * S, 22 * S), e)
    fn = font(FB, 40 * S)
    name = biz
    while fn.getlength(name) > (TW - 120) * S: fn = font(FB, int(fn.size / S) * S - 2 * S)
    d.text((96 * S, 26 * S), name, font=fn, fill=NAVY + (255,), anchor="lt")
    kw = font(FB, 24 * S).getlength(kind) + 30 * S
    d.rounded_rectangle((96 * S, 82 * S, 96 * S + kw, 116 * S), radius=17 * S, fill=MUST + (255,))
    d.text((96 * S + kw / 2, 99 * S), kind, font=font(FB, 24 * S), fill=NAVY + (255,), anchor="mm")
    y = 136
    for nm, q in items[:3]:
        d.rounded_rectangle((20 * S, y * S, (TW - 16) * S, (y + 44) * S), radius=14 * S, fill=(247, 244, 236, 255))
        d.text((38 * S, (y + 22) * S), nm, font=font(FM, 29 * S), fill=INK + (255,), anchor="lm")
        d.text(((TW - 36) * S, (y + 22) * S), q, font=font(FB, 31 * S), fill=NAVY + (255,), anchor="rm")
        y += 50
    return np.array(im.resize((TW + 16, TH + 18), Image.LANCZOS))
TILES = [tile(*a) for a in ALL]
TICK = None
MONT_HEAD = 0.35
TILE_GAP = 0.13
MONT_DUR = 5.2
COLS = (W / 2 - TW / 2 - 12, W / 2 + TW / 2 + 12)
ROWS = [600 + r * (TH + 20) for r in range(4)]
def sc_montage(lt, d):
    img = BG_CR.copy()
    blit(img, HDR, W / 2, 250 + 40 * (1 - eo(lt / 0.3)), 0.5 + 0.5 * back(lt / 0.32), cl(lt * 4), -2)
    pop(img, SUB, W / 2, 370, lt, 0.2, 0.3, 0)
    for k, spr in enumerate(TILES):
        t0 = MONT_HEAD + k * TILE_GAP
        p = (lt - t0) / 0.32
        if p <= 0: continue
        cx, cy = COLS[k % 2], ROWS[k // 2] + 4 * math.sin(lt * 2.5 + k)
        blit(img, spr, cx, cy, 0.4 + 0.6 * back(p), cl(p * 3), (6 if k % 2 else -6) * (1 - eo(p)))
        # green "written up" tick badge
        q = (lt - t0 - 0.35) / 0.25
        if q > 0:
            bx, by = int(cx + TW / 2 - 34), int(cy - TH / 2 + 38)
            r = int(24 * (0.5 + 0.5 * back(q)))
            cv2.circle(img, (bx, by), r, GREEN, -1, cv2.LINE_AA)
            if q > 0.5:
                cv2.polylines(img, [np.array([(bx - 10, by), (bx - 3, by + 8), (bx + 11, by - 8)], np.int32)], False, WHITE, 5, cv2.LINE_AA)
    # gentle spotlight cycling across tiles after all are in
    t_all = MONT_HEAD + 8 * TILE_GAP + 0.4
    if lt > t_all:
        k = int((lt - t_all) / 0.42) % 8
        cx, cy = COLS[k % 2], ROWS[k // 2]
        u = ((lt - t_all) % 0.42) / 0.42
        blit(img, TILES[k], cx, cy, 1 + 0.06 * math.sin(math.pi * u), 1)
    return img

def sc_shades(lt, d, land=1.5):
    img = rays(RAYS_M if lt < land else RAYS_N, lt, 14 if lt < land else 30)
    sy_final = 1040 - 14 * 1.7
    sy = None if lt < land - 0.45 else (-100 + (sy_final + 100) * eio(cl((lt - (land - 0.45)) / 0.45)))
    uncle(img, 540, 1040, 1.7, lt, mood="neutral" if lt < land else "smug", mouth="smile" if lt < land else "smirk",
          shades_y=sy, blink=((lt + 0.3) % 2.9) < 0.12)
    if lt < land: capf(img, ["Mall waalon ke paas", "tech tha…"], lt, 0.05, 330, 62)
    else:
        capf(img, ["Ab har dukaan", "ke paas bhi."], lt, land + 0.03, 330, 72, hl={"dukaan"})
        if lt < land + 0.08: img = cv2.addWeighted(img, 0.5, np.full_like(img, 255), 0.5, 0)
        tagf(img, "deal with it.", lt, land + 0.4, 1700, MUST, NAVY)
    if land <= lt < land + 0.3: img = shake_img(img, 20 * (1 - (lt - land) / 0.3), lt)
    return img

KR_DEV = text_spr("क्रांति", FB, 120, (255, 220, 120))
EMOS = ["🛒", "💊", "🚚", "🥛", "💄", "🔨", "💡", "🏗️"]
def sc_kranti(lt, d):
    img = rays(RAYS_N, lt, 8)
    particles_conf(img, lt, 1.0, 70, 4)
    blit(img, text_spr("Yeh hai", FB, 90, WHITE), W / 2, 560, 0.4 + 0.6 * back((lt - 0.05) / 0.3), cl((lt - 0.05) * 4))
    blit(img, text_spr("HAR DUKAAN KI", FBI, 130, WHITE), W / 2, 720, 0.4 + 0.6 * back((lt - 0.7) / 0.3), cl((lt - 0.7) * 4))
    z = 0.4 + 0.6 * back((lt - 1.0) / 0.32) + 0.03 * math.sin(lt * 6)
    blit(img, text_spr("KRANTI.", FBI, 230, MUST, 8, NAVY), W / 2, 920, z, cl((lt - 1.0) * 4))
    blit(img, KR_DEV, W / 2, 1120, 0.5 + 0.5 * back((lt - 1.35) / 0.3), cl((lt - 1.35) * 3) * 0.9)
    for i, e in enumerate(EMOS):
        q = (lt - 1.6 - i * 0.07) / 0.25
        if q > 0:
            x = W / 2 + (i - 3.5) * 118
            blit(img, emoji(e, 90), x, 1310 + 10 * math.sin(lt * 4 + i), 0.4 + 0.6 * back(q), cl(q * 3))
    blit(img, text_spr("Speak. Shop. Simplified.", FB, 56, WHITE), W / 2, 1480, 1, cl((lt - 2.6) * 3))
    return img

# ---------- timeline ----------
SC = L.SC   # v2: chaos, khata, freeze, customer, order, digital, chai, shades, kranti
def warped(i):
    t0, t1, fn = SC[i]
    return lambda lt, d: fn(t0 + cl(lt / d, 0, 0.99999) * (t1 - t0))
# (renderer, duration, [(vo_a, vo_b, offset_in_scene)])
TL = [
    (warped(0), 5.9, [(0.0, 5.82, 0.0)]),
    (warped(1), 4.2, [(5.82, 10.16, 0.0)]),
    (warped(2), 2.5, [(10.16, 12.72, 0.0)]),
    (warped(3), 4.5, [(12.72, 17.24, 0.0)]),
    (sc_order, 3.6, [(17.24, 19.67, 0.0)]),
    (sc_montage, MONT_DUR, []),
    (warped(5), 3.4, [(19.67, 22.75, 0.0)]),
    (warped(6), 3.4, [(22.75, 26.08, 0.0)]),
    (sc_shades, 3.1, [(26.08, 27.50, 0.0)]),
    (sc_kranti, 5.3, [(29.0, 29.78, 0.0), (30.95, 34.32, 1.9)]),
]
STARTS = [0.0]
for _, d, _ in TL: STARTS.append(STARTS[-1] + d)
MAIN_END = STARTS[-1]
KINDS = ["whip", "cut", "whip", "zoom", "whip", "whip", "whip", "zoom", "whip"]
LOGO_IN = 1.0
LOGO_FR = L.LOGO[int(LOGO_IN * 30):]
LOGO_DUR = len(LOGO_FR) / 30
DUR = MAIN_END + LOGO_DUR + 0.9
VO_LOGO = (34.32, 36.2)

def scene_at(T):
    for i, (fn, d, _) in enumerate(TL):
        if STARTS[i] <= T < STARTS[i + 1]: return fn(T - STARTS[i], d)
    fn, d, _ = TL[-1]; return fn(d - 1e-3, d)

URL = text_spr("saykart.in", FB, 50, NAVY)
SOON = sticker_spr(["Coming soon"], 44, FBI, WHITE, NAVY, None, (30, 12), 26, False)
TD = 0.14
def frame(n):
    T = n / FPS
    if T >= MAIN_END:
        lt = T - MAIN_END
        f = LOGO_FR[min(int(lt * 30), len(LOGO_FR) - 1)].copy()
        if lt < 0.15: f = cv2.addWeighted(f, lt / 0.15, np.full_like(f, NAVY), 1 - lt / 0.15, 0)
        p = (lt - (LOGO_DUR - 0.3)) / 0.35
        if p > 0:
            blit(f, URL, W / 2, 1540 + 20 * (1 - eo(p)), 1, cl(p))
            pop(f, SOON, W / 2, 1640, lt, LOGO_DUR - 0.1, 0.3, -2)
        return f
    for b in range(1, len(TL)):
        tc = STARTS[b]; kind = KINDS[b - 1]
        if kind == "cut" or not (tc - TD <= T < tc + TD): continue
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

# ---------- audio ----------
def make_audio(path):
    SR = 48000; Ln = int(DUR * SR); tt = np.arange(Ln) / SR
    rng = np.random.default_rng(3)
    music = np.zeros(Ln); sfx = np.zeros(Ln); vo = np.zeros(Ln)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * SR); j = min(Ln, i + len(sig))
        if 0 <= i < Ln: buf[i:j] += g * sig[:j - i]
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
        return np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * np.sin(np.pi * x) ** 2
    raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "src/vo.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                       capture_output=True).stdout, np.float32).astype(np.float64)
    raw /= np.max(np.abs(raw)) / 0.95
    def place(a, b, at):
        seg = raw[int(a * SR):int(b * SR)].copy(); fd = int(0.015 * SR)
        seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
        add(vo, seg, at)
    for i, (_, _, chunks) in enumerate(TL):
        for a, b, off in chunks: place(a, b, STARTS[i] + off)
    place(*VO_LOGO, MAIN_END)
    S = STARTS
    land = S[8] + 1.5
    BPM = 105; B = 60 / BPM
    prog = [[146.8, 185.0, 220.0], [123.5, 146.8, 185.0], [98.0, 123.5, 146.8], [110.0, 138.6, 164.8]]
    bass = [73.4, 61.7, 49.0, 55.0]
    def sec(t):
        if t < S[2]: return "chaos"
        if t < S[3]: return "stop"
        if t < land: return "groove"
        return "drop"
    t = 0.0; beat = 0
    while t < MAIN_END:
        s_ = sec(t); bar = (beat // 4) % 4; pb = beat % 4
        if s_ == "chaos":
            if pb in (0, 2): add(music, kick(0.85), t)
            add(music, noise(0.05, 0.015), t, 0.09); add(music, noise(0.05, 0.015), t + B / 2, 0.06)
            add(music, tabla(220 + 40 * (beat % 3)), t + B / 4, 0.09); add(music, tabla(300), t + 3 * B / 4, 0.07)
            if pb == 0:
                for f in prog[bar]: add(music, tone(f * 2, 0.25, 0.002, 0.08), t, 0.05)
            add(music, tone(prog[bar][beat % 3] * 4, 0.15, 0.002, 0.05), t + B / 2, 0.04)
        elif s_ in ("groove", "drop"):
            if pb in (0, 2) or (s_ == "drop" and pb == 3): add(music, kick(0.95), t)
            if pb in (1, 3): add(music, noise(0.2, 0.05, False), t, 0.13)
            add(music, noise(0.05, 0.015), t, 0.08); add(music, noise(0.05, 0.015), t + B / 2, 0.06)
            add(music, tabla(200), t, 0.08); add(music, tabla(280), t + B * 0.75, 0.07)
            if pb == 0:
                for f in prog[bar]: add(music, tone(f, 2.2, 0.01, 0.8), t, 0.06)
                n = int(4 * B * SR); x = np.arange(n) / SR
                add(music, np.sin(2 * np.pi * bass[bar] * x) * np.minimum(1, x / 0.02) * np.exp(-x / 1.4), t, 0.24)
            ch = prog[bar]
            add(music, tone(ch[beat % 3] * 2, 0.4, 0.002, 0.12), t, 0.05)
            add(music, tone(ch[(beat + 1) % 3] * 2, 0.4, 0.002, 0.12), t + B / 2, 0.04)
            if s_ == "drop":
                mel = [587.3, 740.0, 880.0, 740.0, 659.3, 587.3, 659.3, 740.0]
                add(music, tone(mel[beat % 8], 0.45, 0.004, 0.18), t, 0.06)
        t += B; beat += 1
    music *= np.clip((MAIN_END + 0.15 - tt) / 0.35, 0, 1)
    def W2(tv, i):   # v2 time in v2 scene i -> output time (for warped scenes)
        t0, t1, _ = SC[i]; idx = {0: 0, 1: 1, 2: 2, 3: 3, 5: 6, 6: 7}[i]
        return S[idx] + (tv - t0) / (t1 - t0) * TL[idx][1]
    for k in (0.45, 1.45, 2.45, 3.45):
        n = int(0.7 * SR); x = np.arange(n) / SR
        add(sfx, (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > 0) * np.minimum(1, x / 0.01) * np.exp(-x / 0.6), W2(k, 0), 0.05)
    pops = [W2(k, 0) for k in (0.6, 1.25, 1.9, 2.5)] + [W2(7.5, 2), W2(9.4, 3), W2(10.4, 3), W2(10.6, 3), W2(10.78, 3), W2(10.96, 3),
            S[4] + 0.08, W2(17.7, 5), W2(21.7, 6), W2(22.9, 6), S[8] + 0.05, S[5] + 0.05, S[5] + 0.3]
    for k in pops: add(sfx, tone(900, 0.12, 0.001, 0.03, (1, .3)), k, 0.11)
    for b in range(1, len(TL)):
        if KINDS[b - 1] != "cut": add(sfx, whoosh(0.36), S[b] - 0.2, 0.2)
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 900 * np.exp(-x / 0.12) + 80
    add(sfx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 * env(n, 0.001, 0.2) + noise(0.45, 0.12) * 0.6, S[2], 0.26)
    for k in np.arange(4.3, 7.3, 0.45): add(sfx, noise(0.12, 0.04), W2(k, 1), 0.09)
    # order card: write-up shimmer + confirm chime
    add(sfx, whoosh(0.6), S[4] + 0.35, 0.12)
    for i, fq in enumerate((784, 988, 1175)): add(sfx, tone(fq, 0.6, 0.002, 0.25), S[4] + 1.1 + i * 0.07, 0.08)
    # montage: swoosh + tick per card
    for k in range(8):
        tc = S[5] + MONT_HEAD + k * TILE_GAP
        add(sfx, tone(700 + 90 * k, 0.12, 0.001, 0.035, (1, .3)), tc, 0.1)
        add(sfx, tone(1568, 0.2, 0.002, 0.06), tc + 0.4, 0.05)
    add(sfx, whoosh(0.5), S[5] - 0.1, 0.1)
    add(sfx, noise(0.08, 0.01, False), W2(18.9, 5), 0.3); add(sfx, noise(0.1, 0.02, False), W2(18.9, 5) + 0.08, 0.2)
    for i in range(6): add(sfx, tone(2093, 0.3, 0.001, 0.08, (1, .5, .3)), W2(22.4 + i * 0.32, 6), 0.06)
    nn = int(0.45 * SR); x = np.arange(nn) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(1400 - 1800 * x) / SR) * np.minimum(1, x / 0.02), land - 0.45, 0.05)
    add(sfx, kick(1.6, 0.6), land); add(sfx, noise(0.6, 0.18, False), land, 0.1)
    add(sfx, kick(1.2, 0.4), S[9])
    add(sfx, kick(1.6, 0.6), S[9] + 1.0); add(sfx, noise(1.0, 0.35, False), S[9] + 1.0, 0.09)
    for i, fq in enumerate((587.3, 740, 880, 1175)): add(sfx, tone(fq, 1.2, 0.003, 0.5), S[9] + 1.0 + i * 0.06, 0.06)
    for i in range(8): add(sfx, tone(1500 + i * 90, 0.15, 0.001, 0.04), S[9] + 1.6 + i * 0.07, 0.05)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.mp4"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64); la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
    add(sfx, la, MAIN_END, 0.45)
    e = np.abs(vo); win = int(0.02 * SR)
    e = np.convolve(e, np.ones(win) / win, "same")
    e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.convolve(e, k_, "full")[:Ln]
    duck = 1 - 0.62 * np.clip(e, 0, 1)
    bed = np.tanh((music * 1.3) * duck) * 0.55 + sfx * (1 - 0.35 * np.clip(e, 0, 1)) * 0.8
    mix = np.tanh((vo * 0.92 + bed) * 1.1); mix /= np.max(np.abs(mix)) / 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ts) + 5) // 6)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        sheet.save("stills5.jpg"); print("DUR", DUR, [round(s, 2) for s in STARTS]); sys.exit()
    make_audio("mix5.wav")
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "mix5.wav", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", "SayKart_Reel1_Every_Dukaan_v2.mp4"], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print("done", N)
