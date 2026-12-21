"""Hinglish voice-over for the "One app, the whole dukaan" brand reel, made locally with Kokoro TTS (kokoro-onnx).
  python3 output/make_vo_ek_app.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin
Writes assets/vo/ek-app/<id>.wav (24 kHz mono), one line per beat."""
import os, sys, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "vo", "ek-app")
LINES = [  # id, text, speed  (one energetic female narrator; silences trimmed so lines run back to back)
    ("h", "दुकान का पूरा दिन… एक ऐप में?", 1.12),
    ("b1", "सुबह! पुरानी बही की फोटो लो, रिकॉर्ड्स तैयार।", 1.15),
    ("b2", "चीनी बोलो, शक्कर बोलो, या साखर… आइटम तुरंत मिलेगा!", 1.18),
    ("b3", "दोपहर, स्टाफ का अपना पिन, और दुकान की अपनी भाषा।", 1.18),
    ("b4", "शाम की भीड़? सारे बिल खुले रखो, फिर सेव ऑल!", 1.18),
    ("b5", "नेट गया? बिलिंग चालू! नेट आते ही सिंक।", 1.15),
    ("b6", "उधार की लिमिट सेट, हिसाब पक्का।", 1.12),
    ("b7", "और रात को, दिन का हिसाब… मैच!", 1.1),
    ("e", "सेकार्ट! एक ऐप, पूरी दुकान।", 1.02),
]
VOICE = "hf_alpha"

def trim(a, sr, thr=0.02, pad=0.04):
    import numpy as np
    idx = np.where(np.abs(a) > thr * np.max(np.abs(a)))[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(pad * sr)):min(len(a), idx[-1] + int(pad * sr))]

if __name__ == "__main__":
    k = Kokoro(sys.argv[1], sys.argv[2]); os.makedirs(OUT, exist_ok=True)
    for i, t, s in LINES:
        a, sr = k.create(t, voice=VOICE, speed=s, lang="hi"); a = trim(a, sr)
        sf.write(os.path.join(OUT, i + ".wav"), a, sr); print(i, round(len(a) / sr, 2))
