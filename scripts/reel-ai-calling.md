# Bonus reel · "हर भाषा में, हर कॉल" · SayKart AI calling (Live)

Built: `output/build_reel_ai_calling.py` → `output/reel-ai-calling-har-bhasha.mp4` (music + SFX). Voice-over below, to be generated in Sarvam and synced.

## Voice-over (Sarvam)

Three voices. Generate each block separately, then send all the audio files.

**A · Narrator** (Hindi, hi-IN, warm, energetic male or female voice)
```
दुकान में भीड़, दोनों हाथ भरे… और फोन बजे जा रहा है!
कॉल छूटा, तो ऑर्डर भी छूटा।
अब नहीं! अब कॉल उठाएगा सेकार्ट एआई।
ग्राहक जिस भाषा में बोले, एआई उसी में जवाब दे।
हर कॉल बने एक साफ़ ऑर्डर।
हाथ भी फ्री, ऑर्डर भी पक्का। सेकार्ट!
```

**B · Callers** (one line per language; a different voice for each, if Sarvam allows)
```
हिंदी (hi-IN):    भैया, दो किलो चीनी और एक साबुन भेज दो।
मराठी (mr-IN):   दादा, एक लिटर तेल आणि अर्धा किलो पोहे पाठवा.
English (en-IN): Hi, can you send one bread and twelve eggs?
```

**C · SayKart AI** (calm, friendly voice, same speaker in all three languages)
```
हिंदी (hi-IN):    जी, दो किलो चीनी, एक साबुन। ऑर्डर नोट कर लिया!
मराठी (mr-IN):   हो, एक लिटर तेल, अर्धा किलो पोहे. ऑर्डर नोंदवली!
English (en-IN): Sure! One bread, twelve eggs. Order noted!
```

## Scene ↔ line map
| Scene | Line |
|---|---|
| 1 Hook | A1 |
| 2 Missed calls | A2 |
| 3 AI picks up | A3 |
| 4 Call 1 हिंदी | B हिंदी → C हिंदी |
| 5 Call 2 मराठी | B मराठी → C मराठी |
| 6 Call 3 English | B English → C English |
| 7 Languages | A4 |
| 8 Orders | A5 |
| 9 End | A6 |
