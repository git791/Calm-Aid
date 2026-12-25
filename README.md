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

## 💡 Approach & Why

CalmAid is built as a lightweight web app with a FastAPI backend and a single-page HTML/JS frontend.

1. **Stream text over SSE instead of waiting for a full reply**
   - *What*: The backend streams chunks from Gemini 3.8 Flash as Server-Sent Events (`POST /api/aid/stream`).
   - *Why*: In an emergency, waiting several seconds for a full answer feels slow. Streaming shows the first words right away.

2. **Use browser-native voice (Web Speech API) instead of server-side audio**
   - *What*: Voice input (`SpeechRecognition`) and voice output (`SpeechSynthesis`) run directly in the user's browser, with a sentence queue that starts speaking as soon as the first sentence finishes streaming.
   - *Why*: No audio files need to be uploaded or sent back over the network, keeping latency low and the backend stateless. It also avoids needing the Gemini Live API.

3. **Ground answers with local RAG (ChromaDB + `gemini-embedding-2`)**
   - *What*: Plain-text guidelines in `backend/data/*.txt` are split by paragraph, embedded with `gemini-embedding-2`, stored in ChromaDB, and retrieved on each query.
   - *Why*: Adding verified first-aid steps to the prompt helps keep instructions consistent and lets anyone update guidelines without changing code.

4. **Keep replies short and plain text**
   - *What*: The system prompt asks for plain-text numbered steps under 130 words, plus a reminder to call local emergency services.
   - *Why*: Short, clear steps are easier to read and listen to under stress, and plain text avoids JSON parsing issues during streaming.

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

## 🧩 Key Code Snippets

### 1. RAG lookup and multimodal prompt ([backend/main.py](backend/main.py))
Searches ChromaDB for the top 2 matching guideline paragraphs and attaches an optional JPEG image before calling Gemini:

```python
context = ""
if req.text.strip() and collection.count() > 0:
    res = client.models.embed_content(model="gemini-embedding-2", contents=req.text.strip())
    query_emb = res.embeddings[0].values
    results = collection.query(query_embeddings=[query_emb], n_results=2)
    if results and results["documents"] and results["documents"][0]:
        context = "\n".join(results["documents"][0])
```

### 2. Streaming Gemini 3.8 Flash over SSE ([backend/main.py](backend/main.py))
Streams plain-text chunks as Server-Sent Events with `max_output_tokens=4096`:

```python
def stream_gemini(parts):
    try:
        response = client.models.generate_content_stream(
            model="gemini-3.8-flash",
            contents=parts,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=4096,
            )
        )
        for chunk in response:
            if chunk.text:
                data = json.dumps({"chunk": chunk.text})
                yield f"data: {data}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
```

### 3. Sentence-queued voice output ([frontend/index.html](frontend/index.html))
Splits incoming streamed text on sentence boundaries so the browser starts speaking before the full reply finishes:

```javascript
function enqueueSentences(newText) {
  ttsBuffer += newText;
  const sentences = ttsBuffer.split(/(?<=[.!?])\s+/);
  ttsBuffer = sentences.pop() || "";
  sentences.forEach(s => { if (s.trim()) ttsQueue.push(s.trim()); });
  if (!ttsActive) drainTTSQueue();
}
```

---

## 📖 Technical Glossary

| Term | Meaning |
|---|---|
| **SSE (Server-Sent Events)** | A standard way for a server to push text updates to a browser over a single HTTP connection as they are generated. |
| **RAG (Retrieval-Augmented Generation)** | Fetching relevant reference text from a knowledge base and adding it to the AI prompt before generating an answer. |
| **Embeddings** | Numeric vectors that represent the meaning of text so similar passages can be matched by search. |
| **ChromaDB** | A lightweight vector database used here to store and search embedded first-aid guidelines locally. |
| **Web Speech API** | Built-in browser tools for converting speech to text (`SpeechRecognition`) and text to spoken audio (`SpeechSynthesis`). |
| **Base64** | A text encoding format used to send the captured or uploaded JPEG image inside a JSON request. |
| **Rate Limiting (`slowapi`)** | A cap on how many requests one IP address can make per minute (set to 5/minute) to prevent abuse and protect API quota. |
| **Secret Manager** | A Google Cloud service that stores sensitive keys (like `GEMINI_API_KEY`) outside the source code. |
| **Cloud Run** | A Google Cloud service that runs Docker containers on demand and scales automatically. |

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
