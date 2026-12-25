# 🩺 CalmAid: Emergency First Aid AI Agent

![CalmAid demo](docs/demo.gif)

*Demo preview (sample response).*

> Speak the emergency. Show the injury. Get calm, step-by-step instructions streamed in real time.

CalmAid streams **Gemini 3.8 Flash** responses over Server-Sent Events (SSE) and uses the **browser's Web Speech API** for voice input and spoken playback. It does **not** use the Gemini Live API.

**Gemini Live Agent Challenge · Live Agents category**

---

## 🎯 What It Does

CalmAid is a multimodal AI first aid assistant. In an emergency, you:

1. **Speak**: describe the situation using your mic (or type directly)
2. **Show**: take a photo of the injury with your camera or upload an image
3. **Hear**: CalmAid streams instructions back and reads them aloud sentence by sentence

---

## ✨ Features

- 🎙️ **Voice input**: Browser Web Speech API with hands-free silence detection, no setup required
- 👁️ **Vision**: Camera snap or image upload analyzed by Gemini 3.8 Flash
- 📚 **Guidelines lookup**: Local knowledge base (`backend/data/*.txt`) indexed in ChromaDB via `gemini-embedding-2`
- ⚡ **Streaming responses**: Response streams via Server-Sent Events (SSE)
- 🔊 **Auto voice output**: Speaks in sentence chunks as they arrive using browser `SpeechSynthesis`
- 🛡️ **Safety-first**: System prompt adds disclaimers and tells users to call local emergency services (e.g., 911 / 112 / 999)
- 🎨 **Smooth UI animations**: Staggered page load, response reveal, and particle background with GSAP

---

## 🏗️ Architecture

```
User (Chrome Browser, frontend/index.html)
    │
    ├── 🎙️ Web Speech API → text transcript
    ├── 📷 Camera / File Upload → base64 JPEG image
    └── 🔊 Web Speech Synthesis API → sentence-queued voice output
    │
    ▼  POST /api/aid/stream (SSE)
FastAPI Backend (backend/main.py, Google Cloud Run)
    │
    ├── ChromaDB + gemini-embedding-2 (searches backend/data/*.txt)
    ├── google-genai SDK → Gemini 3.8 Flash (Vision + SSE streaming)
    ├── slowapi rate limiter (5 requests/min per IP)
    └── Secret Manager (API key)
```

**Google Cloud services used:**
- Cloud Run: serverless hosting
- Secret Manager: secure API key storage
- Cloud Build: container builds
- Artifact Registry: Docker image storage

---

## 🚀 Local Setup

### Prerequisites
- Python 3.11 or 3.12
- Chrome browser
- Gemini API key → [aistudio.google.com](https://aistudio.google.com)

### Steps

```bash
# 1. Clone
git clone https://github.com/git791/Calm-Aid
cd Calm-Aid

# 2. Create and activate venv
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API key (see .env.example)
# Windows
$env:GEMINI_API_KEY = "your-key-here"
# Mac/Linux
export GEMINI_API_KEY="your-key-here"

# 5. Run
uvicorn backend.main:app --reload --port 8080
```

Open **http://127.0.0.1:8080** in Chrome.

---

## ☁️ Deploy to Cloud Run

### Prerequisites
- [gcloud CLI](https://cloud.google.com/sdk/docs/install) installed and authenticated
- GCP project with billing enabled
- APIs enabled: Cloud Run, Cloud Build, Secret Manager

```bash
# 1. Authenticate
gcloud auth login
gcloud auth configure-docker

# 2. Edit scripts/deploy.sh to set your PROJECT_ID
# 3. Run
$env:GEMINI_API_KEY = "your-key-here"
bash scripts/deploy.sh
```

The script automatically:
- Stores API key in Secret Manager
- Builds Docker image via Cloud Build
- Deploys to Cloud Run with secret injected

> **Note:** If you publish a public Cloud Run URL, set a GCP spending budget or API quota limit first to avoid unexpected API charges.

---

## 📦 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vanilla HTML/CSS/JS + GSAP 3 |
| Voice Input | Web Speech API (browser-native) |
| Voice Output | Web Speech Synthesis API (browser-native) |
| Backend | FastAPI + Uvicorn + SlowAPI |
| AI Model | Gemini 3.8 Flash (`google-genai` SDK) |
| RAG | ChromaDB + `gemini-embedding-2` |
| Streaming | Server-Sent Events (SSE) |
| Hosting | Google Cloud Run |
| Secrets | Google Secret Manager |
| Container | Docker via Cloud Build |

---

## 🗂️ Project Structure

```
Calm-Aid/
├── backend/
│   ├── data/            # RAG knowledge base (.txt guidelines)
│   └── main.py          # FastAPI app, RAG, SSE streaming endpoint
├── docs/
│   └── demo.gif         # Demo animation
├── frontend/
│   └── index.html       # Full UI (HTML, CSS, JS, GSAP)
├── scripts/
│   └── deploy.sh        # One-command Cloud Run deployment
├── Dockerfile           # Python 3.11-slim container
├── LICENSE              # MIT License
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧪 Reproducible Testing

Judges can verify the project works in two ways:

### Option A: Live URL (fastest)
The deployed Cloud Run URL is submitted via the submission portal to save API credits. Open it in Chrome:
1. Type a description e.g. `"I burned my hand, skin is red and blistering"`
2. Optionally upload any image
3. Click **Get First Aid Instructions**
4. Text streams in and audio plays automatically

### Option B: Run locally
Follow the [Local Setup](#-local-setup) steps above. Requires a Gemini API key from [aistudio.google.com](https://aistudio.google.com).

### Verify streaming works
Open Chrome DevTools → Network tab → submit a query → click the `stream` request → Response tab should show:
```
data: {"chunk": "..."}
...
data: {"done": true}
```

### Verify GCP deployment
```bash
gcloud run services describe calmaid-agent --region us-central1
```

---

## Safety

- For general guidance only, not a substitute for professional medical advice
- System prompt prohibits diagnosis or medication advice
- Always advises calling local emergency services (e.g., **911** in the US, **112** in India/EU, **999** in the UK) for life-threatening emergencies
- Responses are capped at ~130 words for clarity under stress
- Gemini safety filters active
- API key stored in Secret Manager, never hardcoded

---

## 🏆 Hackathon

- **Challenge:** Gemini Live Agent Challenge 2025
- **Category:** Live Agents 🗣️
- **Mandatory tech:** Google GenAI SDK, Google Cloud Run

---

## 👥 Team: Context Coders

| Name | GitHub | LinkedIn |
|------|--------|----------|
| Mohammed Ayaan Adil Ahmed | [@git791](https://github.com/git791) | [LinkedIn](https://www.linkedin.com/in/mohammed-ayaan-adil-ahmed-540868311/) |
| Bibi Sufiya Shariff | [@Suf78](https://github.com/Suf78) | [LinkedIn](https://www.linkedin.com/in/sufiya-shariff-b8a398337/) |
