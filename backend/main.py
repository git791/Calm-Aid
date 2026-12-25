from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from google import genai
from google.genai import types
import base64, os, json, glob
from PIL import Image
import io

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import chromadb

limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Setup ChromaDB for RAG
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="first_aid_kb")

# Load data into RAG on startup
def load_rag_data():
    data_dir = "backend/data"
    os.makedirs(data_dir, exist_ok=True)
    files = glob.glob(f"{data_dir}/*.txt")
    
    existing = collection.count()
    if existing == 0 and files:
        print("Ingesting RAG data...")
        for i, filepath in enumerate(files):
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
                # Simple chunking by paragraphs for demonstration
                chunks = [c.strip() for c in text.split("\n\n") if len(c.strip()) > 20]
                for j, chunk in enumerate(chunks):
                    # Embed using Gemini
                    res = client.models.embed_content(
                        model="text-embedding-004",
                        contents=chunk
                    )
                    embedding = res.embeddings[0].values
                    collection.add(
                        embeddings=[embedding],
                        documents=[chunk],
                        ids=[f"doc_{i}_chunk_{j}"]
                    )
        print("RAG ingestion complete.")

load_rag_data()

SYSTEM_PROMPT = """You are CalmAid, an emergency first aid voice assistant.
Rules:
- Give numbered, step-by-step first aid instructions. Be concise.
- Never diagnose. Never prescribe medication.
- Keep total response under 130 words — it will be read aloud.
- If an image is provided, describe what you observe and tailor advice to it.
- Use the provided context if relevant."""

class FirstAidResponse(BaseModel):
    reassurance: str
    steps: list[str]
    warning: str

class AidRequest(BaseModel):
    text: str = ""
    image_b64: str = ""

def stream_gemini(parts):
    try:
        response = client.models.generate_content_stream(
            model="gemini-2.5-flash",
            contents=parts,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=300,
                response_mime_type="application/json",
                response_schema=FirstAidResponse,
            )
        )
        for chunk in response:
            if chunk.text:
                data = json.dumps({"chunk": chunk.text})
                yield f"data: {data}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

@app.post("/api/aid/stream")
@limiter.limit("5/minute")
def stream_aid(request: Request, req: AidRequest):
    if not req.text.strip() and not req.image_b64:
        raise HTTPException(status_code=400, detail="Provide text or image")

    parts = []
    
    # RAG Retrieval
    context = ""
    if req.text.strip() and collection.count() > 0:
        res = client.models.embed_content(model="text-embedding-004", contents=req.text.strip())
        query_emb = res.embeddings[0].values
        results = collection.query(query_embeddings=[query_emb], n_results=2)
        if results and results["documents"] and results["documents"][0]:
            context = "\n".join(results["documents"][0])
    
    # Build prompt
    prompt = req.text.strip()
    if context:
        prompt = f"Context from medical guidelines:\n{context}\n\nUser situation:\n{prompt}"
        
    if prompt:
        parts.append(prompt)
        
    if req.image_b64:
        img_bytes = base64.b64decode(req.image_b64)
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        img_part = types.Part.from_bytes(data=buf.getvalue(), mime_type="image/jpeg")
        parts.append(img_part)

    return StreamingResponse(
        stream_gemini(parts),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )

@app.get("/health")
def health():
    return {"status": "ok"}

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")