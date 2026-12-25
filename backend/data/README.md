# RAG Knowledge Base

The CalmAid backend uses this directory (`backend/data/`) as its knowledge base to ground the AI's first-aid instructions. 

## How to Add Your Own Data

1. Place any plain text files (`.txt`) containing emergency medical guidelines, instruction manuals, or custom rules directly into this directory.
2. For best results, format your text files with clear paragraphs and line breaks (e.g., standard Markdown or plain text), as the backend automatically chunks the data based on paragraph breaks (`\n\n`).
3. Restart the backend server. Upon startup, `main.py` will automatically read all `.txt` files in this directory, generate vector embeddings using Gemini, and load them into the ChromaDB vector database.
4. When users ask questions, the system will automatically search this database and provide the relevant context to the AI before it answers.

> Note: To reset the database, simply delete the `chroma_db` folder created in the root directory and restart the server.
