import sys, math, wave, subprocess
import numpy as np, cv2
from PIL import Image
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import reel_lib as L
from reel_lib import W, H, NAVY, MUST, WHITE, RED, FB, FBI, text_spr, sticker_spr, blit, pop, eo, eio, cl, zoom_img

FPS = 60
# v2 scenes (t0, t1, fn) and new durations fitted to the voice-over
NEW_DUR = [5.9, 4.2, 2.5, 4.5, 3.4, 3.4, 3.4, 3.1, 5.3]
# voice-over chunks (cut at silences), one per scene + logo
VO_CUTS = [0.0, 5.82, 10.16, 12.72, 17.24, 19.67, 22.75, 26.08, 29.0, 34.32, 36.2]
SC = L.SC
STARTS = [0.0]
for d in NEW_DUR: STARTS.append(STARTS[-1] + d)
MAIN_END = STARTS[-1]
KINDS = ["whip", "cut", "whip", "zoom", "whip", "whip", "zoom", "whip"]   # at boundaries 1..8
LOGO_IN = 1.0
LOGO_FR = L.LOGO[int(LOGO_IN * 30):]
LOGO_DUR = len(LOGO_FR) / 30
DUR = MAIN_END + LOGO_DUR + 0.9

def warp(T):
    """output time -> (scene index, v2 time)"""
    for i in range(len(NEW_DUR)):
        if STARTS[i] <= T < STARTS[i + 1] or i == len(NEW_DUR) - 1:
            u = cl((T - STARTS[i]) / NEW_DUR[i], 0, 0.99999)
            t0, t1, _ = SC[i]
            return i, t0 + u * (t1 - t0)

PEEK = sticker_spr(["SNEAK PEEK"], 38, FB, WHITE, RED, None, (30, 14), 26, False)
def scene_at(T):
    i, t = warp(T)
    img = SC[i][2](t)
    if i == 4:  # order scene: not live yet
        pop(img, PEEK, W / 2, 1720, T, STARTS[4] + 0.4, 0.3, -3)
    return img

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
    for b in range(1, len(NEW_DUR)):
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

# ---------------- audio ----------------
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
    # --- voice-over, placed per scene ---
    raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "src/vo.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                       capture_output=True).stdout, np.float32).astype(np.float64)
    raw /= np.max(np.abs(raw)) / 0.95
    places = STARTS[:-1] + [MAIN_END]
    for k in range(len(VO_CUTS) - 1):
        a, b = int(VO_CUTS[k] * SR), int(VO_CUTS[k + 1] * SR)
        seg = raw[a:b].copy(); fd = int(0.015 * SR)
        seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
        add(vo, seg, places[k])
    # --- music ---
    BPM = 105; B = 60 / BPM
    prog = [[146.8, 185.0, 220.0], [123.5, 146.8, 185.0], [98.0, 123.5, 146.8], [110.0, 138.6, 164.8]]
    bass = [73.4, 61.7, 49.0, 55.0]
    land = STARTS[7] + 2.0 / 4.2 * NEW_DUR[7]
    def sec(t):
        if t < STARTS[2]: return "chaos"
        if t < STARTS[3]: return "stop"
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
    # --- SFX at warped v2 event times ---
    def W2(tv):   # v2 time -> output time
        for i, (t0, t1, _) in enumerate(SC):
            if t0 <= tv < t1: return STARTS[i] + (tv - t0) / (t1 - t0) * NEW_DUR[i]
        return None
    for k in (0.45, 1.45, 2.45, 3.45):
        n = int(0.7 * SR); x = np.arange(n) / SR
        add(sfx, (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > 0) * np.minimum(1, x / 0.01) * np.exp(-x / 0.6), W2(k), 0.05)
    for k in (0.6, 1.25, 1.9, 2.5, 7.5, 9.4, 10.4, 10.6, 10.78, 10.96, 13.75, 17.7, 21.7, 22.9, 25.5):
        add(sfx, tone(900, 0.12, 0.001, 0.03, (1, .3)), W2(k), 0.11)
    for b in range(1, len(NEW_DUR)):
        if KINDS[b - 1] != "cut": add(sfx, whoosh(0.36), STARTS[b] - 0.2, 0.2)
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 900 * np.exp(-x / 0.12) + 80
    add(sfx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 * env(n, 0.001, 0.2) + noise(0.45, 0.12) * 0.6, STARTS[2], 0.26)
    for k in np.arange(4.3, 7.3, 0.45): add(sfx, noise(0.12, 0.04), W2(k), 0.09)
    for i in range(3): add(sfx, tone(1320 + i * 220, 0.3, 0.002, 0.1), W2(13.8 + 0.35 + i * 0.45 + 0.3), 0.11)
    for i, fq in enumerate((784, 988, 1175)): add(sfx, tone(fq, 0.6, 0.002, 0.25), W2(15.9) + i * 0.07, 0.09)
    add(sfx, noise(0.08, 0.01, False), W2(18.9), 0.3); add(sfx, noise(0.1, 0.02, False), W2(18.9) + 0.08, 0.2)
    for i in range(6): add(sfx, tone(2093, 0.3, 0.001, 0.08, (1, .5, .3)), W2(22.4 + i * 0.32), 0.06)
    nn = int(0.45 * SR); x = np.arange(nn) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(1400 - 1800 * x) / SR) * np.minimum(1, x / 0.02), land - 0.45, 0.05)
    add(sfx, kick(1.6, 0.6), land); add(sfx, noise(0.6, 0.18, False), land, 0.1)
    add(sfx, kick(1.4, 0.5), STARTS[8]); add(sfx, noise(1.0, 0.35, False), STARTS[8], 0.07)
    la = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LOGO_IN), "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.mp4"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    la = np.frombuffer(la, np.float32).astype(np.float64); la[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
    add(sfx, la, MAIN_END, 0.45)
    # --- ducking: music/sfx drop under the voice ---
    e = np.abs(vo); win = int(0.02 * SR)
    e = np.convolve(e, np.ones(win) / win, "same")
    e = np.minimum(1, e / (np.percentile(e[e > 1e-4], 60) + 1e-9))
    rel = int(0.25 * SR); k_ = np.exp(-np.arange(rel) / (0.08 * SR)); k_ /= k_.sum()
    e = np.convolve(e, k_, "full")[:Ln]
    duck = 1 - 0.62 * np.clip(e, 0, 1)
    bed = np.tanh((music * 1.3) * duck) * 0.55 + sfx * (1 - 0.35 * np.clip(e, 0, 1)) * 0.8
    mix = vo * 0.92 + bed
    mix = np.tanh(mix * 1.1); mix /= np.max(np.abs(mix)) / 0.89
    st = np.stack([mix, mix], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ts) + 5) // 6)))
        for i, x in enumerate(ts):
            sheet.paste(Image.fromarray(frame(int(x * FPS))).resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        sheet.save("stills4.jpg"); print("DUR", DUR, STARTS); sys.exit()
    make_audio("mix4.wav")
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "mix4.wav", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
                          "-shortest", "SayKart_Reel1_with_Voice.mp4"], stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print("done", N)
