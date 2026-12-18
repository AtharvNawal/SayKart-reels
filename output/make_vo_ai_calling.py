"""Voice-over for the AI calling bonus reel, made locally with Kokoro TTS (kokoro-onnx, model files from its GitHub release).
  python3 output/make_vo_ai_calling.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin
Writes assets/vo/ai-calling/<id>.wav (24 kHz mono). Caller lines get a phone-line filter in the build."""
import os, sys, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "vo", "ai-calling")
LINES = [  # id, text, voice, lang, speed
    ("n1", "दुकान में भीड़, दोनों हाथ भरे… और फोन बजे जा रहा है!", "hm_omega", "hi", 1.1),
    ("n2", "कॉल छूटा? तो ऑर्डर भी छूटा!", "hm_omega", "hi", 1.05),
    ("n3", "अब नहीं! अब कॉल उठाएगा, सेकार्ट ए आई!", "hm_omega", "hi", 1.05),
    ("c1", "भैया, दो किलो चीनी और एक साबुन भेज दो।", "hm_psi", "hi", 1.2),
    ("a1", "जी, दो किलो चीनी, एक साबुन। ऑर्डर नोट कर लिया!", "hf_alpha", "hi", 1.2),
    ("c2", "दादा, एक लिटर तेल आणि अर्धा किलो पोहे पाठवा.", "hf_beta", "mr", 1.2),
    ("a2", "हो, एक लिटर तेल, अर्धा किलो पोहे. ऑर्डर नोंदवली!", "hf_alpha", "mr", 1.2),
    ("c3", "Hi, can you send one bread and twelve eggs?", "hm_psi", "en-us", 1.2),
    ("a3", "Sure! One bread, twelve eggs. Order noted!", "hf_alpha", "en-us", 1.2),
    ("n4", "ग्राहक जिस भाषा में बोले, ए आई उसी में जवाब दे।", "hm_omega", "hi", 1.12),
    ("n5", "हर कॉल बने, एक साफ़ ऑर्डर।", "hm_omega", "hi", 1.0),
    ("n6", "हाथ भी फ्री, ऑर्डर भी पक्का! सेकार्ट!", "hm_omega", "hi", 1.0),
]
if __name__ == "__main__":
    k = Kokoro(sys.argv[1], sys.argv[2]); os.makedirs(OUT, exist_ok=True)
    for i, t, v, l, s in LINES:
        a, sr = k.create(t, voice=v, speed=s, lang=l); sf.write(os.path.join(OUT, i + ".wav"), a, sr); print(i, round(len(a) / sr, 2))
