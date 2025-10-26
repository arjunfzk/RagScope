# RAGScope Architecture

## System Overview

RAGScope is a full-stack RAG (Retrieval-Augmented Generation) analysis framework built with transparency and education as core principles. The architecture follows a modern three-tier pattern:

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend Tier                        │
│              (HTML/CSS/JavaScript)                       │
│  - User Interface                                        │
│  - Visualization Components                              │
│  - Real-time Updates                                     │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/JSON
┌────────────────────▼────────────────────────────────────┐
│                   Backend Tier                           │
│                  (FastAPI/Python)                        │
│  - REST API Endpoints                                    │
│  - Request Validation                                    │
│  - Error Handling                                        │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                   RAG Pipeline                           │
│                  (LangChain/Python)                      │
│  - Document Processing                                   │
│  - Embedding Generation                                  │
│  - Vector Storage                                        │
│  - Retrieval & Generation                                │
└─────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Configuration Layer (`config.py`)

**Purpose**: Centralized configuration management

**Key Responsibilities**:
- Load environment variables from `.env`
- Define model configurations
- Manage file paths and directories
- Validate API keys

**Design Pattern**: Singleton configuration module

```python
# Usage throughout the codebase
import config

embedding_model = config.EMBEDDING_MODEL
chunk_size = config.CHUNK_SIZE
```

**Benefits**:
- Single source of truth
- Easy to modify behavior
- Type-safe (Python constants)
- Environment-aware

### 2. Utility Layer (`src/utils.py`)

**Purpose**: Reusable helper functions and classes

**Components**:

#### Timer Context Manager
```python
class Timer:
    """Measures execution time of code blocks"""
```
- Used for performance tracking
- Context manager pattern for clean syntax
- Captures start/end times
- Returns elapsed milliseconds

#### CostTracker Class
```python
class CostTracker:
    """Tracks token usage and calculates API costs"""
```
- Maintains pricing for all models
- Tracks multiple operations
- Calculates total cost
- Returns detailed breakdown

#### Token Counting
```python
def count_tokens(text: str, model: str) -> int:
    """Uses tiktoken to count tokens accurately"""
```
- Model-specific tokenization
- Handles unknown models gracefully
- Used for cost estimation

### 3. RAG Pipeline (`src/pipeline.py`)

**Purpose**: Core RAG orchestration logic using modern LangChain LCEL

**Class Structure**:

```python
class RAGPipeline:
    def __init__(self):
        """Initialize embeddings and LLM with organization support"""
    
    def ingest_document(self, force_reingest: bool) -> Dict:
        """Load, chunk, embed, and store document"""
    
    def query(self, question: str) -> Dict:
        """Execute RAG query with full metadata using LCEL"""
    
    def get_all_chunks(self) -> Dict:
        """Return all chunks for inspection"""
    
    # Private helpers
    def _check_existing_collection(self) -> bool:
        """Check if ChromaDB collection exists"""
    
    def _initialize_qa_chain(self):
        """Setup LCEL chain with modern LangChain patterns"""
```

**Pipeline Flow**:

```
ingest_document()
├─ Check cache (_check_existing_collection)
│  ├─ IF exists: Load from ChromaDB
│  └─ ELSE: Process document
│      ├─ Load PDF (PyMuPDFLoader)
│      ├─ Chunk (RecursiveCharacterTextSplitter)
│      ├─ Embed (OpenAIEmbeddings)
│      └─ Store (ChromaDB)
└─ Initialize QA Chain (_initialize_qa_chain)

query(question)
├─ Embed query (with timing)
├─ Retrieve chunks (with similarity scores)
├─ Generate answer (LangChain RetrievalQA)
└─ Return {answer, sources, scores, metadata}
```

**Key Design Decisions**:

1. **Modern LangChain LCEL Integration**
   - Uses LangChain Expression Language (LCEL) for composable chains
   - Leverages `RunnablePassthrough` and `StrOutputParser`
   - Custom prompt via `PromptTemplate` with clear data flow
   - Direct string output (no more `result["result"]`)

2. **OpenAI Organization Support**
   - Added `organization` parameter to both embeddings and LLM
   - Supports enterprise OpenAI accounts
   - Configurable via `OPENAI_ORGANIZATION_ID` environment variable

3. **Caching Strategy**
   - ChromaDB persists to disk automatically
   - Collection name encodes configuration
   - Check before re-ingesting

4. **Metadata Tracking**
   - Every stage wrapped in Timer
   - Token counts calculated for cost tracking
   - Similarity scores preserved from retrieval

### 4. API Layer (`api.py`)

**Purpose**: REST API for frontend communication

**Endpoints**:

| Endpoint | Method | Purpose | Returns |
|----------|--------|---------|---------|
| `/` | GET | Serve frontend | HTML page |
| `/health` | GET | System status | `{status, ready, message}` |
| `/query` | POST | RAG query | `{answer, sources, metadata}` |
| `/ingest` | POST | Re-process document | `{status, chunk_count, ...}` |
| `/chunks` | GET | All chunks | `{chunks, total_count, ...}` |

**Startup Sequence**:

```python
@app.on_event("startup")
async def startup_event():
    global pipeline
    pipeline = RAGPipeline()
    pipeline.ingest_document(force_reingest=False)
```

**Error Handling**:
- Validation errors → 400 Bad Request
- Uninitialized pipeline → 503 Service Unavailable
- Processing errors → 500 Internal Server Error
- Consistent error format: `{detail: string}`

**CORS Configuration**:
- Allows all origins (development)
- Should be restricted in production
- Enables frontend on different port

### 5. Frontend Layer

#### HTML Structure (`frontend/index.html`)

**Layout**:
```
<header>
├─ Logo
├─ Tagline
└─ Status Indicator

<container> (CSS Grid)
├─ <aside class="sidebar">
│  ├─ Dataset Info
│  └─ Sample Questions
│
├─ <main class="main-content">
│  ├─ Query Input
│  ├─ Pipeline Tracker
│  └─ Results
│     ├─ Answer Section
│     ├─ Sources Section
│     └─ Metrics Section
│
└─ <aside class="right-drawer">
   └─ Chunk Inspector

<footer>
```

**Semantic HTML**:
- Uses proper tags (`<header>`, `<main>`, `<aside>`)
- ARIA labels for accessibility
- Logical document flow

#### CSS Architecture (`frontend/styles.css`)

**Design System**:
```css
:root {
    /* Colors */
    --bg-primary: #0a0a0a;
    --accent-primary: #3b82f6;
    
    /* Spacing */
    --spacing-md: 1rem;
    
    /* Transitions */
    --transition-base: 250ms ease;
}
```

**Component Categories**:
1. **Layout Components**: Grid, flex containers
2. **Input Components**: Query input, buttons
3. **Display Components**: Cards, metrics, charts
4. **Feedback Components**: Loading states, animations

**Responsive Strategy**:
- Desktop (>1200px): 3-column grid
- Tablet (768-1200px): 2-column grid
- Mobile (<768px): Single column

#### JavaScript Architecture (`frontend/app.js`)

**State Management**:
```javascript
const state = {
    isInitialized: false,
    isQuerying: false,
    currentResult: null,
};
```

**Module Pattern**:
- Global `state` object
- `elements` object for DOM references
- Separate functions for each responsibility
- Event listeners at bottom

**Key Functions**:

| Function | Purpose |
|----------|---------|
| `checkHealth()` | Poll backend status |
| `submitQuery()` | Execute RAG query |
| `displayResults()` | Render all result sections |
| `animatePipeline()` | Sequential stage animation |
| `updateDrawer()` | Populate chunk inspector |

**API Communication**:
```javascript
// Simple fetch pattern
const response = await fetch('/query', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({question})
});
const result = await response.json();
```

## Data Flow

### Ingestion Flow

```
Nvidia PDF (data/raw/)
    ↓
PyMuPDFLoader.load()
    ↓ 
Document[] (LangChain format)
    ↓
RecursiveCharacterTextSplitter.split_documents()
    ↓
Document[] (chunked, ~200 chunks)
    ↓
OpenAIEmbeddings.embed_documents()
    ↓
float[][] (embeddings, 1536 dimensions each)
    ↓
Chroma.from_documents()
    ↓
ChromaDB Collection (persisted to disk)
    ↓
data/chroma_db/ (SQLite + vector index)
```

### Query Flow

```
User Question
    ↓
Frontend: submitQuery()
    ↓
POST /query {"question": "..."}
    ↓
Backend: query() method
    ├─ OpenAIEmbeddings.embed_query()
    │  └─ float[1536] (query vector)
    │
    ├─ ChromaDB.similarity_search_with_score()
    │  └─ List[(Document, float)] (top-5 chunks + scores)
    │
    ├─ LCEL Chain.invoke()
    │  ├─ Construct prompt with chunks
    │  ├─ ChatOpenAI.generate()
    │  └─ Parse response (StrOutputParser)
    │
    └─ Format response
       └─ {answer, sources, scores, metadata}
    ↓
Frontend: displayResults()
    ├─ Display answer
    ├─ Render source cards
    ├─ Show metrics
    └─ Update chunk inspector
```

## Storage Architecture

### File System Layout

```
/RagScope/
├── data/
│   ├── raw/
│   │   └── NVIDIA-2025-Annual-Report.pdf (input)
│   ├── chroma_db/
│   │   ├── chroma.sqlite3 (metadata)
│   │   └── [uuid]/ (vector indices)
│   ├── processed/ (future: chunk cache)
│   └── golden/ (future: test datasets)
```

### ChromaDB Schema

**Collection**: `nvidia_annual_report_iter1`

**Document Fields**:
- `id`: Auto-generated UUID
- `document`: Chunk text content
- `embedding`: 1536-dim vector (OpenAI)
- `metadata`:
  - `source`: Path to PDF
  - `page`: Page number
  - `chunk_index`: Position in sequence

**Index**: HNSW (Hierarchical Navigable Small World)
- Fast approximate nearest neighbor search
- Tuned for high recall

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Typical Time |
|-----------|-----------|--------------|
| Embed query | O(1) | ~85ms |
| Vector search | O(log N) | ~120ms |
| LLM generation | O(tokens) | ~2,500ms |

**Bottleneck**: LLM generation (93% of query time)

### Space Complexity

| Component | Size |
|-----------|------|
| Original PDF | 2.5 MB |
| Extracted text | ~500 KB |
| Chunks (JSON) | ~600 KB |
| ChromaDB | ~15 MB |
| Total | ~18 MB |

**Scaling**: Linear with document size

### Cost Analysis

| Operation | Cost | Frequency |
|-----------|------|-----------|
| Document embedding | $0.008 | Once |
| Query embedding | $0.0001 | Per query |
| Generation | $0.004 | Per query |
| **Per query total** | **$0.0041** | - |

**Annual Cost** (1000 queries/month):
- $0.0041 × 1000 × 12 = **$49.20/year**

## Security Considerations

### Current (Iteration 1)

- API key in `.env` (not committed)
- CORS allows all origins (development only)
- No rate limiting
- No authentication

### Future Improvements

1. **Authentication**
   - JWT tokens
   - API key rotation
   - User sessions

2. **Input Validation**
   - Query length limits
   - SQL injection prevention
   - XSS protection

3. **Rate Limiting**
   - Per-IP limits
   - Per-user quotas
   - Burst protection

4. **Deployment**
   - HTTPS only
   - Restricted CORS
   - Environment variable encryption

## Extensibility

### Adding New Chunking Strategies

```python
# In pipeline.py
def _chunk_documents(self, documents, strategy="recursive"):
    if strategy == "recursive":
        splitter = RecursiveCharacterTextSplitter(...)
    elif strategy == "fixed":
        splitter = FixedSizeTextSplitter(...)
    elif strategy == "semantic":
        splitter = SemanticChunker(...)
    
    return splitter.split_documents(documents)
```

### Adding New Embedding Models

```python
# In config.py
EMBEDDING_PROVIDERS = {
    "openai": OpenAIEmbeddings,
    "sentence-transformers": SentenceTransformerEmbeddings,
    "cohere": CohereEmbeddings,
}

# In pipeline.py
embedding_class = EMBEDDING_PROVIDERS[config.EMBEDDING_PROVIDER]
self.embeddings = embedding_class(...)
```

### Adding New Retrieval Methods

```python
# In pipeline.py
def _retrieve(self, query, method="vector"):
    if method == "vector":
        return self.vectorstore.similarity_search(query)
    elif method == "bm25":
        return self.bm25_retriever.get_relevant_documents(query)
    elif method == "hybrid":
        return self._hybrid_retrieve(query)
```

## Testing Strategy

### Unit Tests
- Utility functions (Timer, CostTracker, count_tokens)
- Chunking logic
- Token counting accuracy

### Integration Tests
- Full pipeline (ingestion → query)
- API endpoints
- Error handling

### End-to-End Tests
- Frontend interaction flows
- Real API calls (with test key)
- Performance benchmarks

## Monitoring & Observability

### Current Logging

```python
from src.utils import log_pipeline_step

log_pipeline_step("Stage name", "Details")
# Output: [14:23:45.123] Stage name - Details
```

### Future Enhancements

1. **Structured Logging**
   - JSON format
   - Log levels (DEBUG, INFO, WARN, ERROR)
   - Correlation IDs

2. **Metrics**
   - Query latency histogram
   - Error rate
   - Cost per query

3. **Tracing**
   - OpenTelemetry integration
   - Distributed tracing
   - Span visualization

## Deployment Architecture

### Local Development

```
User Browser
    ↓ http://localhost:8000
FastAPI Server (Uvicorn)
    ↓
RAG Pipeline (in-process)
    ↓
ChromaDB (embedded, file-based)
    ↓
OpenAI API (over internet)
```

### Production (Future: Render)

```
User Browser
    ↓ https://ragscope.onrender.com
Render Web Service
    ├─ Docker Container
    │  ├─ FastAPI + Uvicorn
    │  ├─ RAG Pipeline
    │  └─ ChromaDB (persistent volume)
    └─ Static file serving
    ↓
OpenAI API
```

## Modern LangChain Features (v0.3+)

### LCEL (LangChain Expression Language)
- **Composable Chains**: Build complex pipelines using the pipe (`|`) operator
- **Transparent Data Flow**: Easy to debug and understand pipeline steps
- **Async Support**: Built-in async/await patterns for better performance
- **Streaming**: Real-time response streaming capabilities

### Advanced Retrieval Patterns
- **Hybrid Search**: Combine vector and keyword search
- **Reranking**: Sophisticated result refinement
- **Multi-Query Expansion**: Generate multiple query variants
- **Parent-Child Retrieval**: Precise retrieval with broader context

### Enterprise Features
- **OpenAI Organization Support**: Enterprise account integration
- **Advanced Caching**: Multi-level caching strategies
- **Cost Tracking**: Detailed token and cost monitoring
- **Performance Metrics**: Comprehensive timing and quality metrics

## Future Architecture Evolution

### Iteration 2-4
- Multiple chunking strategies
- Hybrid retrieval
- Reranking module

### Iteration 5-6
- Evaluation framework
- A/B testing infrastructure
- Metrics dashboard

### Iteration 7-8
- Advanced document processing
- Multi-modal support
- Open-source model integration

### Long-term
- Multi-user support
- Dataset management UI
- Custom model fine-tuning
- Real-time collaboration

---

**Document Version**: 1.0  
**Last Updated**: October 25, 2025  
**Maintainer**: Arjun

