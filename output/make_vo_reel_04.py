"""Hinglish voice-over for Reel 04, made locally with Kokoro TTS (kokoro-onnx, model files from its GitHub release).
  python3 output/make_vo_reel_04.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin
Writes assets/vo/reel-04/<id>.wav (24 kHz mono). The build places one line per scene and ducks the music under it."""
import os, sys, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "vo", "reel-04")
NAR, SON, BABA = "hm_omega", "hm_psi", "hm_omega"
LINES = [  # id, text, voice, speed
    ("s1", "दुकान बंद करने का टाइम… गल्ला मैच हुआ क्या?", NAR, 1.05),
    ("s2", "रोज़ रात वही हिसाब… नोट गिनो, बही देखो।", NAR, 1.0),
    ("s3", "कहाँ गलती हुई? फिर से गिनो!", NAR, 1.05),
    ("s4", "बाबा, ये देखो। सेकार्ट में, पूरे दिन के सारे बिल्स, एक जगह।", SON, 1.1),
    ("s5a", "दिन का हिसाब खोलो। सारे बिल्स… चेक।", NAR, 1.05),
    ("s5b", "गल्ले का कैश डालो… चेक। हिसाब मैच!", NAR, 1.05),
    ("s6", "आज जल्दी घर!", BABA, 0.95),
    ("s7", "रोज़ का हिसाब, अब आसान। सेकार्ट!", NAR, 1.0),
]
if __name__ == "__main__":
    k = Kokoro(sys.argv[1], sys.argv[2]); os.makedirs(OUT, exist_ok=True)
    for i, t, v, s in LINES:
        a, sr = k.create(t, voice=v, speed=s, lang="hi"); sf.write(os.path.join(OUT, i + ".wav"), a, sr); print(i, round(len(a) / sr, 2))
