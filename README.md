# SayKart reels: engine + daily automation

This repo produces the @saykart.in Instagram reel series. A scheduled Claude run reads it every morning at 06:39 IST and delivers that day's work by 7 AM.

## Folders

| Path | What it is |
|---|---|
| `plan.json` | The 12-reel plan: post date, hook, language, characters, place, feature, status (Live / Coming soon). |
| `engine/reel_lib.py` | Drawing library: brand colours, Poppins/Devanagari text, stickers, pop animations, backgrounds (shop, room, rays), characters (`uncle`, `girl`), props (`khata`, `phone_ui`), transitions, logo frames, music/SFX helpers. |
| `assets/logo.mp4` | SayKart logo animation. Use it trimmed from 1.0 s as the last ~1.7 s of every reel, then "saykart.in". |
| `examples/` | Finished reels to copy from: `every_dukaan_v5.py` (latest: scenes in local time, cards, grid, voice sync, ducking), `ugc_founder_v3.py` (founder at night, UGC captions, REC overlay; its code-footage scene needs footage that isn't in the repo), `voice_sync_v4.py` (fitting scenes to a voice-over). |
| `scripts/` | One `reel-NN.md` per reel: scene list, voice-over lines (HeyGen), on-screen text, caption. Written on script day, used on build day. |
| `output/` | Rendered reels: `reel-NN-<slug>.mp4` (not committed if over 50 MB). |

## Daily flow (dates come from `plan.json`, times are IST)

| Day relative to post | Task the 7 AM run does |
|---|---|
| post − 3 | Write `scripts/reel-NN.md`, commit it, send it to Atharv for approval. |
| post − 2 | Send the final voice-over lines for HeyGen and, for Live features, a reminder to screen-record the app (15–20 s, portrait). |
| post − 1 | Build the reel (music + captions, no voice), commit and send the MP4, plus caption, 5 hashtags, alt text and cover title. |
| post day | Send the posting checklist (7–9 PM, Story share, reply for 1 hr) and the caption again. |
| post + 2 | Remind to check Insights; note what to try next. |

## Rules for every reel

- 1080×1920, 9:16, 60 fps, H.264 High, CRF 20, AAC 48 kHz 192 kbps, `+faststart`; 30–45 s.
- Illustrated style of Reel 1: cream #FBF7EB, navy #002261, mustard #E4AB10, Poppins; new characters, town and look each reel, as `plan.json` says.
- Captions in the reel's language (Hindi or Marathi in Devanagari where the hook is; Hinglish allowed for Hindi reels).
- Status "Coming soon" → a "Coming soon" tag on screen and a clearly labelled mock-up. Status "Live" → no "Coming soon" tag.
- Never invent prices, stats, cities or claims beyond the feature named in the plan.
- Check 5–6 stills before rendering; render once.
