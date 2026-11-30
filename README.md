# 🌾 KisanVoice – The Farming Companion

A mobile-first, voice-first assistant that helps farmers talk through rice (paddy) crop problems in **Telugu or English**.

## 1. What it does
Speak or type a crop problem → the assistant asks follow-up questions (crop stage, symptoms, duration, how widespread) → gives cautious, plain-language guidance → reads it aloud. It never gives pesticide/fertilizer dosages and refers to the local RBK/KVK instead.

## 2. Problem and solution
Farmers work in the field, with limited time for typing or navigating portals, and technical advice is hard to follow. KisanVoice offers one screen, one big microphone, regional language, and spoken answers.

## 3. Architecture
```
Browser (HTML/CSS/JS)  ── Web Speech API: speech-to-text & text-to-speech
   │  /api/*
nginx (frontend container) ──proxy──▶ Python backend (stdlib HTTP server)
                                         ├─ chat.py        validation + orchestration
                                         ├─ demo/          scripted sample conversations (no AI)
                                         ├─ knowledge/     retrievable, citable crop notes
                                         ├─ prompts.py     role + context + constraints + few-shot + workflow
                                         ├─ providers/     adapters: openai_compatible, anthropic
                                         ├─ verify.py      removes unsupported dosage claims
                                         └─ voice/, vision/  extension points (server STT/TTS, crop images)
```
Live request flow: retrieve notes → build system prompt → provider adapter → **verify** → reply (+ cited notes).
**Verification:** any sentence with a dose/quantity/per-area rate is removed unless a *verified* knowledge entry was retrieved; a referral to the local expert is added. (It does not rely on model self-confidence.)

## 4. Technology stack (and why)
- **Backend:** Python 3.12, standard library only: no dependencies to install, easy to read and test.
- **Frontend:** plain HTML/CSS/JS (no build step), served by nginx, which also proxies `/api` to the backend.
- **Voice:** browser Web Speech API (no extra service or key).
- **Docker Compose:** two services (frontend, backend).

## 5. Folder structure
```
docker-compose.yml  .env.example  README.md
backend/  Dockerfile  app/{server,chat,config,prompts,verify}.py
          app/providers/  app/knowledge/rice_ap.json  app/demo/scenarios.json  app/voice/  app/vision/
          tests/test_core.py
frontend/ Dockerfile  nginx.conf  index.html  styles.css  app.js
```

## 6. Configuring API credentials
Copy `.env.example` to `.env` (never commit it):

| Variable | Meaning |
|---|---|
| `AI_PROVIDER` | `openai_compatible` (default; OpenAI, Gemini's OpenAI endpoint, Groq…) or `anthropic` |
| `AI_API_KEY` | Your key. Stays in the backend; never sent to the browser. |
| `AI_MODEL` / `AI_BASE_URL` | Optional overrides. Defaults are in `backend/app/config.py` (Gemini OpenAI-compatible endpoint, chosen for Telugu support). **Check the model name against your provider's current docs.** |
| `DEFAULT_MODE` | `auto` (live if key set, else demo), `demo`, or `live` |

## 7. Demo mode
No setup needed. Use the **Demo** toggle and tap a sample question. Replies are scripted, in Telugu and English, with follow-up questions, and every one carries a **"DEMO – sample reply, not live AI"** badge.

## 8. Live AI mode
Set `AI_API_KEY` in `.env`, restart, and select **Live AI**. Without a key, a live request shows: *"AI service is not configured. Please add your API key to enable live AI responses. You can continue exploring demo mode."* (with a one-tap switch to demo).

## 9. Run with Docker Compose
```
docker compose up --build
```
Open http://localhost:8080 (change with `APP_PORT`). Works with no `.env`. Voice input needs HTTPS or `localhost`.

Without Docker: `cd backend && FRONTEND_DIR=../frontend python3 -m app.server`, then open http://localhost:8000.
Tests: `cd backend && python3 -m unittest discover -s tests -v`

## 10. Known limitations
- **Docker Compose was not run during development** (no Docker available); the config was only syntax-checked. Run `docker compose up --build` once before demoing.
- **Live AI was not tested against a real provider** (no network or key); adapters are covered by tests using a fake provider.
- Voice depends on the browser: speech recognition works best in Chrome; Telugu recognition and **Telugu text-to-speech voices are often missing** (especially iOS Safari and many desktops). The app shows a message and text chat keeps working. The UI was tested only with a simulated DOM, not in real browsers or phones, and responsive layout has not been visually verified.
- **Knowledge entries are generic placeholders (`verified: false`)**, not reviewed ICAR/ANGRAU/KVK content. Replace them before real use.
- **Telugu text (UI, demo, prompts, notes) was drafted by an AI and needs native-speaker review.**
- Retrieval is simple keyword matching. Chat history lives in the browser tab only.
- Prototype only; not a substitute for an agricultural expert.

## 11. Future improvements
Real cited ANGRAU/ICAR content with verified flags; server-side Telugu STT/TTS adapters (`backend/app/voice`); crop-photo analysis (`backend/app/vision`); more crops and languages (Hindi, Kannada, Tamil); embeddings-based retrieval; offline/low-bandwidth mode.
