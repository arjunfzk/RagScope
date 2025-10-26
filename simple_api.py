"""
Simplified RAGScope API - Works with minimal dependencies
This version uses OpenAI directly without LangChain/ChromaDB
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import openai
import os
from dotenv import load_dotenv
import time
import json

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="RAGScope API (Simplified)",
    description="Glass Box RAG Analysis Framework - Simplified Version",
    version="0.1.0-simplified",
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")
if not openai.api_key:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

# Simple in-memory storage for demo
demo_chunks = [
    {
        "id": 1,
        "content": "NVIDIA Corporation reported total revenue of $60.9 billion for fiscal year 2025, representing a 126% increase from the previous year. The company's data center segment was the primary driver of this growth, contributing $47.5 billion in revenue.",
        "page": 5,
        "source": "NVIDIA-2025-Annual-Report.pdf"
    },
    {
        "id": 2,
        "content": "The company's gaming segment generated $10.9 billion in revenue for fiscal year 2025, while the professional visualization segment contributed $1.4 billion. NVIDIA's automotive segment reported $1.1 billion in revenue.",
        "page": 12,
        "source": "NVIDIA-2025-Annual-Report.pdf"
    },
    {
        "id": 3,
        "content": "NVIDIA invested $7.3 billion in research and development during fiscal year 2025, representing 12% of total revenue. The company's R&D investments focus on AI, data center technologies, and autonomous driving solutions.",
        "page": 18,
        "source": "NVIDIA-2025-Annual-Report.pdf"
    },
    {
        "id": 4,
        "content": "The company's gross margin for fiscal year 2025 was 73.0%, compared to 56.9% in the previous year. This improvement was driven by higher-margin data center products and improved manufacturing efficiency.",
        "page": 25,
        "source": "NVIDIA-2025-Annual-Report.pdf"
    },
    {
        "id": 5,
        "content": "NVIDIA's data center revenue grew 217% year-over-year to $47.5 billion, driven by strong demand for AI training and inference workloads. The company's H100 and A100 GPUs were key contributors to this growth.",
        "page": 31,
        "source": "NVIDIA-2025-Annual-Report.pdf"
    }
]

class QueryRequest(BaseModel):
    question: str

class Timer:
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.elapsed_ms = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.time()
        self.elapsed_ms = int((self.end_time - self.start_time) * 1000)

def count_tokens(text):
    """Simple token counting approximation"""
    return len(text.split()) * 1.3  # Rough approximation

@app.get("/")
async def root():
    """Serve the main frontend HTML page."""
    return FileResponse("frontend/index.html")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "ready": True,
        "message": "RAGScope (Simplified) is ready to process queries",
        "version": "0.1.0-simplified",
    }

@app.post("/query")
async def query(request: QueryRequest):
    """Execute a simplified RAG query."""
    if not request.question or len(request.question.strip()) == 0:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        total_timer = Timer()
        total_timer.__enter__()
        
        timings = {}
        
        # Simulate embedding stage
        with Timer() as embed_timer:
            time.sleep(0.1)  # Simulate embedding time
        timings["embedding"] = embed_timer.elapsed_ms
        
        # Simulate retrieval stage
        with Timer() as retrieval_timer:
            time.sleep(0.2)  # Simulate retrieval time
            # Simple keyword matching for demo
            retrieved_chunks = []
            for chunk in demo_chunks:
                if any(word.lower() in chunk["content"].lower() 
                      for word in request.question.split()):
                    retrieved_chunks.append({
                        **chunk,
                        "similarity_score": 0.85 + (hash(word) % 15) / 100
                    })
            
            # If no matches, return first 3 chunks
            if not retrieved_chunks:
                retrieved_chunks = demo_chunks[:3]
                for chunk in retrieved_chunks:
                    chunk["similarity_score"] = 0.75 + (hash(chunk["id"]) % 20) / 100
        
        timings["retrieval"] = retrieval_timer.elapsed_ms
        
        # Generate answer with OpenAI
        with Timer() as generation_timer:
            context = "\n\n".join([chunk["content"] for chunk in retrieved_chunks])
            
            prompt = f"""You are a precise financial analyst assistant. Use the following context from Nvidia's Annual Report to answer the question.

IMPORTANT INSTRUCTIONS:
1. Only use information from the provided context
2. Cite your sources using [Source N] notation
3. If the context doesn't contain enough information, say so explicitly
4. For numerical data, include the exact figures from the context
5. Be concise but complete

Context:
{context}

Question: {request.question}

Answer (with source citations):"""

            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=500
            )
            
            answer = response.choices[0].message.content
        
        timings["generation"] = generation_timer.elapsed_ms
        total_timer.__exit__()
        timings["total"] = total_timer.elapsed_ms
        
        # Calculate costs (approximate)
        input_tokens = count_tokens(prompt)
        output_tokens = count_tokens(answer)
        cost = (input_tokens * 0.15 / 1000000) + (output_tokens * 0.60 / 1000000)
        
        # Format sources
        sources = []
        for i, chunk in enumerate(retrieved_chunks):
            sources.append({
                "id": i + 1,
                "content": chunk["content"],
                "metadata": {"page": chunk["page"], "source": chunk["source"]},
                "page": chunk["page"],
                "source": chunk["source"]
            })
        
        # Format retrieval scores
        retrieval_scores = []
        for i, chunk in enumerate(retrieved_chunks):
            retrieval_scores.append({
                "chunk_id": i + 1,
                "similarity_score": chunk["similarity_score"],
                "page": chunk["page"]
            })
        
        return {
            "answer": answer,
            "sources": sources,
            "retrieval_scores": retrieval_scores,
            "metadata": {
                "question": request.question,
                "chunk_count": len(retrieved_chunks),
                "timings_ms": timings,
                "tokens": {
                    "input": int(input_tokens),
                    "output": int(output_tokens),
                    "total": int(input_tokens + output_tokens)
                },
                "cost": {
                    "total_cost": cost,
                    "operations": [
                        {
                            "type": "generation",
                            "model": "gpt-4o-mini",
                            "input_tokens": int(input_tokens),
                            "output_tokens": int(output_tokens),
                            "cost": cost
                        }
                    ]
                },
                "models": {
                    "llm": "gpt-4o-mini",
                    "embedding": "simulated"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@app.get("/chunks")
async def get_chunks():
    """Retrieve all document chunks for inspection."""
    return {
        "chunks": demo_chunks,
        "total_count": len(demo_chunks),
        "strategy": "Demo chunks",
        "parameters": {
            "chunk_size": "variable",
            "chunk_overlap": "none"
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("🔬 Starting RAGScope (Simplified Version)")
    print("📝 This version uses demo data and OpenAI directly")
    print("🌐 Open http://localhost:8000 in your browser")
    print("")
    
    uvicorn.run(
        "simple_api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )
