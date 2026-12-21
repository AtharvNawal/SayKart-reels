"""Hinglish voice-over for the "One app, the whole dukaan" brand reel, made locally with Kokoro TTS (kokoro-onnx).
  python3 output/make_vo_ek_app.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin
Writes assets/vo/ek-app/<id>.wav (24 kHz mono), one line per beat."""
import os, sys, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "vo", "ek-app")
LINES = [  # id, text, speed
    ("h", "दुकान का पूरा दिन… एक ऐप में?", 1.0),
    ("b1", "सुबह, पुरानी बही की फोटो लो… रिकॉर्ड्स तैयार।", 1.08),
    ("b2", "ग्राहक बोले चीनी, शक्कर या साखर… आइटम तुरंत मिले।", 1.12),
    ("b3", "दोपहर, स्टाफ का अपना पिन, दुकान की अपनी भाषा।", 1.1),
    ("b4", "शाम की भीड़? सारे बिल खुले रखो… फिर सेव ऑल।", 1.1),
    ("b5", "नेट गया? बिलिंग चालू। नेट आते ही सिंक।", 1.08),
    ("b6", "उधार की लिमिट सेट… हिसाब पक्का।", 1.05),
    ("b7", "रात को दिन का हिसाब… मैच!", 1.02),
    ("e", "सेकार्ट। एक ऐप, पूरी दुकान।", 0.98),
]
if __name__ == "__main__":
    k = Kokoro(sys.argv[1], sys.argv[2]); os.makedirs(OUT, exist_ok=True)
    for i, t, s in LINES:
        a, sr = k.create(t, voice="hm_omega", speed=s, lang="hi"); sf.write(os.path.join(OUT, i + ".wav"), a, sr); print(i, round(len(a) / sr, 2))
