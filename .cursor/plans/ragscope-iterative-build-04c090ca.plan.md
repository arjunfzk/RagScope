<!-- 04c090ca-8759-4d6d-8b91-18714c8e411c a62a189f-8f66-4ccb-b2bf-b0af3772f2e0 -->
# RAGScope: Iterative Implementation Plan

## Project Structure (Optimized for Clarity)

```
/RagScope/
├── data/
│   ├── raw/                    # Source documents (PDFs, repos)
│   ├── processed/              # Chunked documents (JSON)
│   └── golden/                 # Test questions + golden answers
├── src/
│   ├── chunking.py            # All chunking strategies
│   ├── embeddings.py          # Embedding generation
│   ├── retrieval.py           # Vector, keyword, hybrid search
│   ├── generation.py          # LLM integration
│   ├── evaluation.py          # All evaluation metrics
│   ├── pipeline.py            # Main RAG orchestration
│   └── utils.py               # Helpers, cost tracking, logging
├── frontend/
│   ├── index.html             # Main UI
│   ├── styles.css             # Modern, professional styling
│   ├── app.js                 # Frontend logic & state management
│   └── components.js          # Reusable UI components
├── api.py                     # FastAPI backend
├── config.py                  # Configuration management
├── requirements.txt           # Dependencies
├── .env.example               # API keys template
└── docs/
    ├── PROGRESS.md            # Iteration tracking
    ├── ARCHITECTURE.md        # System design docs
    └── iteration_X.md         # Per-iteration notes
```

---

## Iteration 1: Vanilla RAG Foundation (MVP)

**Goal:** Working end-to-end RAG with professional UI

**Time Estimate:** 6-8 hours (leveraging LangChain)

**Deliverable:** Query → Retrieve → Generate → Display Answer with Glass Box visibility

### Technology Stack

- **Python:** 3.11.x (avoid 3.13 compatibility issues)
- **RAG Framework:** LangChain 0.3+ with LCEL (LangChain Expression Language)
- **Document Loading:** LangChain Community `PyMuPDFLoader` (already handles Nvidia PDF)
- **Chunking:** LangChain Text Splitters `RecursiveCharacterTextSplitter` (better default than fixed-size)
- **Embeddings:** OpenAI 1.50+ `text-embedding-3-small` via LangChain OpenAI
- **Vector Store:** ChromaDB 0.5+ via LangChain Community integration
- **LLM:** OpenAI 1.50+ `gpt-4o-mini` via LangChain OpenAI with organization support
- **Backend:** FastAPI 0.115+ with modern async patterns
- **Frontend:** Vanilla HTML/CSS/JS with modern design system

### Features

- **Dataset:** Nvidia Annual Report (already in `data/raw/`)
- **Chunking:** Recursive (chunk_size=1000, overlap=200) - LangChain default
- **Retrieval:** Semantic search (top-5)
- **Glass Box UI:** 
  - Real-time pipeline status (Loading → Chunking → Embedding → Retrieving → Generating)
  - Display retrieved chunks with scores
  - Show final answer with sources
  - Professional dark theme with smooth animations

### Implementation

1. **Setup (30 min):**

   - Create `requirements.txt` with latest LangChain 0.3+, ChromaDB 0.5+, OpenAI 1.50+, FastAPI 0.115+
   - Setup Python 3.11 venv
   - Create `.env.example` for API keys and organization ID
   - Initialize project structure with modern imports

2. **Backend RAG Pipeline (2 hours):**

   - Use LangChain Community `PyMuPDFLoader` for PDF (already handles text extraction)
   - Use LangChain Text Splitters `RecursiveCharacterTextSplitter` (no custom code needed)
   - Use LangChain OpenAI `OpenAIEmbeddings` with organization support
   - Use LangChain Community `Chroma` vector store integration
   - **Use Modern LCEL Chain** instead of deprecated `RetrievalQA`:
     ```python
     from langchain_core.runnables import RunnablePassthrough
     from langchain_core.output_parsers import StrOutputParser
     
     qa_chain = (
         {"context": retriever | format_docs, "question": RunnablePassthrough()}
         | PROMPT
         | llm
         | StrOutputParser()
     )
     ```
   - Add caching: Check if ChromaDB collection exists, skip ingestion if cached

3. **FastAPI Backend (1 hour):**

   - `POST /query` - Run RAG pipeline, return answer + sources + metadata
   - `GET /health` - Check if embeddings are initialized
   - `POST /ingest` - Force re-ingestion (for testing)
   - Return detailed JSON: `{answer, sources, retrieval_scores, latency_ms}`

4. **Professional Frontend (2-3 hours):**

   - **Design System:** CSS variables for theming (inspired by Vercel/Linear)
   - **Layout:** 
     - Top: Query input bar (large, prominent)
     - Left sidebar: Configuration panel (minimal in Iteration 1)
     - Main: Answer display with source citations
     - Right drawer: Retrieved chunks inspector (collapsible)
   - **Components:**
     - Loading states with skeleton screens
     - Animated pipeline progress tracker
     - Source cards with hover effects
     - Smooth transitions and micro-interactions
   - **Responsive:** Works on mobile (stack layout)

5. **Glass Box Features (1 hour):**

   - Pipeline status tracker: Shows current stage with animated progress
   - Retrieved chunks panel: Expandable cards showing content + score
   - Source attribution: Click source number to jump to chunk
   - Metadata display: Latency, chunk count, model used

6. **Documentation (30 min):**

   - `README.md` with quick start
   - `docs/iteration_1.md` with architecture decisions
   - Inline code comments explaining LangChain chain construction

### Key LangChain Usage (Modern LCEL)

```python
# Document loading (LangChain Community handles PDF parsing)
from langchain_community.document_loaders import PyMuPDFLoader
loader = PyMuPDFLoader("data/raw/NVIDIA-2025-Annual-Report.pdf")
docs = loader.load()

# Chunking (LangChain Text Splitters best-practice splitter)
from langchain_text_splitters import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""]
)
chunks = splitter.split_documents(docs)

# Embeddings + Vector Store (one line with LangChain Community)
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=OpenAIEmbeddings(
        model="text-embedding-3-small",
        organization=os.getenv("OPENAI_ORGANIZATION_ID")  # Enterprise support
    ),
    persist_directory="data/chroma_db"
)

# Modern LCEL Chain (replaces deprecated RetrievalQA)
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM with organization support
llm = ChatOpenAI(
    model="gpt-4o-mini",
    organization=os.getenv("OPENAI_ORGANIZATION_ID")
)

# Create prompt template
prompt = PromptTemplate(
    template="Answer based on context: {context}\nQuestion: {question}\nAnswer:",
    input_variables=["context", "question"]
)

# Create retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

# Helper function to format docs
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# Modern LCEL chain
qa_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# Usage (direct string output, no nested access)
result = qa_chain.invoke(user_query)
```

### Success Criteria

✅ User can ask "What was Nvidia's revenue in 2025?" and get accurate answer with sources

✅ UI shows real-time pipeline progress (not just loading spinner)

✅ Retrieved chunks are visible with similarity scores

✅ Professional design that looks portfolio-worthy

✅ Code is clean with comments explaining LangChain usage

✅ Runs with `python api.py` (auto-ingests on first run)

---

## Modern LangChain & OpenAI Best Practices

### Key Lessons Learned from LCEL Migration

1. **Always Use Latest Versions**: 
   - LangChain 0.3+ with LCEL support
   - OpenAI 1.50+ with organization support
   - ChromaDB 0.5+ for better performance

2. **Modern Import Structure**:
   ```python
   # ✅ Correct (Modern)
   from langchain_community.document_loaders import PyMuPDFLoader
   from langchain_text_splitters import RecursiveCharacterTextSplitter
   from langchain_core.prompts import PromptTemplate
   from langchain_core.runnables import RunnablePassthrough
   from langchain_core.output_parsers import StrOutputParser
   from langchain_openai import ChatOpenAI, OpenAIEmbeddings
   
   # ❌ Deprecated (Avoid)
   from langchain.document_loaders import PyMuPDFLoader
   from langchain.text_splitter import RecursiveCharacterTextSplitter
   from langchain.prompts import PromptTemplate
   from langchain.chains import RetrievalQA
   ```

3. **LCEL Chain Benefits**:
   - **Composable**: Easy to add/remove pipeline stages
   - **Transparent**: Clear data flow with pipe operator
   - **Debuggable**: Can inspect intermediate results
   - **Future-proof**: Aligns with LangChain's direction
   - **Direct Output**: No more `result["result"]` nested access

4. **OpenAI Organization Support**:
   ```python
   # Enterprise account support
   embeddings = OpenAIEmbeddings(
       model="text-embedding-3-small",
       openai_api_key=api_key,
       organization=organization_id  # New!
   )
   
   llm = ChatOpenAI(
       model="gpt-4o-mini",
       openai_api_key=api_key,
       organization=organization_id  # New!
   )
   ```

5. **Async Support** (Future Iterations):
   ```python
   # Async chain execution
   result = await qa_chain.ainvoke(user_query)
   
   # Async streaming
   async for chunk in qa_chain.astream(user_query):
       yield chunk
   ```

6. **Streaming Support** (Future Iterations):
   ```python
   # Enable streaming
   llm = ChatOpenAI(streaming=True)
   
   # Stream results
   for chunk in qa_chain.stream(user_query):
       print(chunk, end="")
   ```

### Requirements.txt Template
```txt
# RAGScope Dependencies - Latest Versions
# Python 3.11.x required (avoid 3.13 for compatibility)

# Core RAG Framework (Latest stable versions with LCEL support)
langchain>=0.3.0
langchain-community>=0.3.0
langchain-openai>=0.2.0
langchain-core>=0.3.0
langchain-text-splitters>=0.3.0

# Document Processing
pymupdf>=1.24.0
pypdf>=4.0.0

# Vector Store
chromadb>=0.5.0

# LLM & Embeddings (Latest)
openai>=1.50.0

# Backend
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
python-dotenv>=1.0.0
pydantic>=2.9.0

# Utilities
tiktoken>=0.8.0
python-multipart>=0.0.9
```

---

## Iteration 2: Glass Box - Chunk Inspector

**Goal:** Make chunking visible and add alternative strategy

**Time Estimate:** 6-8 hours

**Deliverable:** Inspect how documents were chunked + compare strategies

### New Features

- **Chunking:** Add Recursive Character Splitting
- **UI Enhancement:** Chunk Inspector view
  - Display all chunks from a document
  - Highlight chunk boundaries in original text
  - Show metadata (token count, source page)
  - Toggle between Fixed vs Recursive chunking

### Implementation

1. **Use Modern LangChain Text Splitters**:
   ```python
   from langchain_text_splitters import RecursiveCharacterTextSplitter
   from langchain_text_splitters import CharacterTextSplitter  # Fixed-size alternative
   ```

2. Add chunking strategy selector to UI
3. Create `/chunks` endpoint (returns all chunks + metadata)
4. Build interactive Chunk Inspector panel
5. Add side-by-side original document viewer
6. Store chunk metadata (strategy used, parameters)
7. Update `docs/PROGRESS.md` with learnings

### Success Criteria

✅ User can see exactly how document was split

✅ Can compare Fixed vs Recursive visually

✅ Chunk boundaries make sense (not cutting mid-sentence)

---

## Iteration 3: Query Transformation Layer

**Goal:** Add intelligence before retrieval

**Time Estimate:** 8-10 hours

**Deliverable:** Multi-Query Expansion + HyDE + Adaptive RAG with execution log

### New Features

- **Query Transformation:** Multi-Query Expansion, HyDE, Adaptive RAG
- **Adaptive RAG:** Dynamic retrieval strategy based on query complexity
- **Glass Box:** Query Execution Log
  - Show original query
  - Show generated variants/hypothetical answer
  - Show retrieval strategy selection (Adaptive RAG)
  - Show retrieval results per variant
  - Show merged results

### Implementation

1. **Use Modern LCEL for Query Transformation**:
   ```python
   # Multi-Query Expansion with LCEL
   def multi_query_chain(original_query):
       # Generate variants
       variants = llm.invoke(f"Generate 3 query variants for: {original_query}")
       # Process each variant
       results = []
       for variant in variants:
           result = qa_chain.invoke(variant)
           results.append(result)
       return merge_results(results)
   
   # HyDE with LCEL
   def hyde_chain(original_query):
       # Generate hypothetical answer
       hypothetical = llm.invoke(f"Generate hypothetical answer for: {original_query}")
       # Retrieve based on hypothetical answer
       return qa_chain.invoke(hypothetical)
   
   # Adaptive RAG with LCEL
   def adaptive_rag_chain(original_query):
       # Analyze query complexity
       complexity = analyze_query_complexity(original_query)
       
       if complexity == "simple":
           # Use standard retrieval
           return standard_retrieval_chain.invoke(original_query)
       elif complexity == "complex":
           # Use multi-query expansion
           return multi_query_chain(original_query)
       elif complexity == "analytical":
           # Use HyDE approach
           return hyde_chain(original_query)
       else:
           # Fallback to standard
           return standard_retrieval_chain.invoke(original_query)
   
   def analyze_query_complexity(query):
       # Use LLM to analyze query complexity
       analysis = llm.invoke(f"""
       Analyze this query and classify its complexity:
       - "simple": Direct factual questions
       - "complex": Multi-faceted questions requiring synthesis
       - "analytical": Questions requiring reasoning and analysis
       
       Query: {query}
       
       Classification:""")
       return analysis.strip().lower()
   ```

2. Implement Multi-Query Expansion (generate 3-5 variants)
3. Implement HyDE (generate hypothetical answer)
4. **Implement Adaptive RAG**:
   - Query complexity analysis using LLM
   - Dynamic strategy selection (simple/complex/analytical)
   - Strategy-specific retrieval approaches
   - Fallback mechanisms for edge cases
5. Add query transformation selector to UI (including Adaptive RAG option)
6. Create Query Execution Log component with strategy selection display
7. Track which chunks came from which query variant and strategy
8. Add deduplication logic for merged results
9. Document transformation strategies in `docs/iteration_3.md`

### Success Criteria

✅ User sees generated query variants

✅ Can toggle transformation on/off and see impact

✅ **Adaptive RAG automatically selects optimal strategy**

✅ **Query complexity analysis is visible in execution log**

✅ Execution log clearly shows pipeline steps

✅ **Strategy selection reasoning is transparent**

---

## Iteration 4: Hybrid Retrieval + Reranking + Advanced Vector Indexing

**Goal:** Production-grade retrieval with advanced indexing

**Time Estimate:** 10-12 hours

**Deliverable:** BM25, Hybrid Search, Cross-Encoder Reranking, HNSW/IVF Indexing

### New Features

- **Retrieval:** BM25 keyword search, Hybrid (Vector+BM25)
- **Reranking:** Sentence-Transformers Cross-Encoder
- **Advanced Vector Indexing:** HNSW and IVF indexing strategies
- **Glass Box:** Retrieved Chunks View with score breakdown
  - Show vector score, BM25 score, final score
  - Show reranking before/after comparison
  - Show indexing strategy and performance metrics

### Implementation

1. **Use Modern LangChain Retrieval Patterns**:
   ```python
   from langchain.retrievers import BM25Retriever
   from langchain.retrievers import EnsembleRetriever
   from langchain_community.retrievers import TFIDFRetriever
   
   # Hybrid retrieval with LCEL
   def hybrid_retrieval_chain(query):
       # Vector retrieval
       vector_results = vectorstore.similarity_search_with_score(query, k=10)
       # BM25 retrieval
       bm25_results = bm25_retriever.get_relevant_documents(query)
       # Combine and rerank
       combined = ensemble_retriever.get_relevant_documents(query)
       return combined
   ```

2. **Implement Advanced Vector Indexing (HNSW/IVF)**:
   ```python
   # HNSW Indexing for fast approximate nearest neighbor search
   import chromadb
   from chromadb.config import Settings
   
   # HNSW Configuration for ChromaDB
   hnsw_settings = Settings(
       chroma_db_impl="duckdb+parquet",
       persist_directory="./data/chroma_db_hnsw",
       anonymized_telemetry=False
   )
   
   # Create HNSW-indexed collection
   hnsw_client = chromadb.Client(hnsw_settings)
   hnsw_collection = hnsw_client.create_collection(
       name="nvidia_hnsw_collection",
       metadata={"hnsw:space": "cosine", "hnsw:construction_ef": 200}
   )
   
   # IVF Indexing for large-scale vector search
   ivf_settings = Settings(
       chroma_db_impl="duckdb+parquet",
       persist_directory="./data/chroma_db_ivf",
       anonymized_telemetry=False
   )
   
   # Create IVF-indexed collection
   ivf_client = chromadb.Client(ivf_settings)
   ivf_collection = ivf_client.create_collection(
       name="nvidia_ivf_collection",
       metadata={"ivf:nlist": 1000, "ivf:nprobe": 10}
   )
   ```

3. Implement BM25 search with rank-bm25
3. Implement hybrid search with score normalization (RRF)
4. Add retrieval method selector (Vector/BM25/Hybrid)
5. Implement cross-encoder reranking
6. Create Retrieved Chunks visualization panel
7. Show score breakdown (vector: 0.85, bm25: 0.93, final: 0.89)
8. Add reranking impact visualization (rank changes)
9. Document retrieval strategies in `docs/iteration_4.md`

### Success Criteria

✅ Hybrid search outperforms single methods on test queries

✅ Reranking visibly improves result ordering

✅ User understands score calculations

---

## Iteration 5: Core Evaluation Metrics (5a)

**Goal:** Objective measurement of quality

**Time Estimate:** 10-12 hours

**Deliverable:** Latency, Cost, Faithfulness tracking

### New Features

- **Golden Dataset:** 10 test questions for Nvidia 10-K with golden answers
- **Metrics:** 
  - Total Latency + Component Breakdown
  - Token Usage + Cost Calculation
  - Faithfulness (claim extraction + verification)
- **UI:** Metrics Dashboard with charts

### Implementation

1. **Use Modern LangChain Evaluation Patterns**:
   ```python
   from langchain.evaluation import load_evaluator
   from langchain.evaluation import EvaluatorType
   
   # Load evaluators
   faithfulness_evaluator = load_evaluator("faithfulness")
   relevance_evaluator = load_evaluator("relevance")
   
   # Evaluate with LCEL
   def evaluate_chain(question, answer, context):
       faithfulness_score = faithfulness_evaluator.evaluate_strings(
           prediction=answer, 
           reference=context
       )
       relevance_score = relevance_evaluator.evaluate_strings(
           prediction=answer, 
           reference=question
       )
       return {"faithfulness": faithfulness_score, "relevance": relevance_score}
   ```

2. Create golden dataset (10 questions + expected answers)
3. Implement latency tracking per pipeline stage
4. Implement token counting + cost calculator
5. Implement Faithfulness metric:

   - Extract claims from answer (LLM call)
   - Verify each claim against context (LLM call)
   - Calculate % supported

6. Create Metrics Dashboard with Chart.js
7. Add bar chart for latency breakdown
8. Add cost breakdown visualization
9. Add Golden Dataset Mode toggle
10. Document metrics in `docs/iteration_5.md`

### Success Criteria

✅ Can run batch evaluation on 10 golden questions

✅ Latency breakdown identifies bottlenecks

✅ Faithfulness score detects hallucinations

✅ Cost tracking accurate to ±$0.001

---

## Iteration 6: Extended Evaluation Suite (5b)

**Goal:** Comprehensive quality measurement

**Time Estimate:** 12-15 hours

**Deliverable:** Ground truth metrics + comparative analysis

### New Features

- **Metrics Added:**
  - Context Precision (requires labeled relevant chunks)
  - Context Recall (requires labeled relevant chunks)
  - Answer Relevance (LLM-as-judge)
  - Citation Accuracy
- **Glass Box:** Fact-Checker's Report
  - Claim-by-claim verification
  - Hallucination type classification
- **UI:** Side-by-Side Configuration Comparison

### Implementation

1. Label relevant chunks for each golden question (manual work, 4-6 hours)
2. Implement Context Precision/Recall calculation
3. Implement Answer Relevance (GPT-4o as judge)
4. Implement Citation Accuracy checker
5. Build Fact-Checker's Report UI component
6. Create Configuration Comparison view
7. Add A/B testing capability (run 2 configs, compare results)
8. Generate comparison report with recommendations
9. Document in `docs/iteration_6.md`

### Success Criteria

✅ All 8 core metrics implemented and validated

✅ Can compare two configurations side-by-side

✅ Fact-Checker identifies specific hallucinations

✅ Ground truth metrics match manual inspection

---

## Iteration 7: Advanced Chunking + Final Prompt Inspector

**Goal:** Handle complex documents + full transparency

**Time Estimate:** 10-12 hours

**Deliverable:** Layout-aware chunking for PDFs + complete prompt visibility

### New Features

- **Chunking:** Layout-Aware with Docling (preserves tables)
- **Glass Box:** Final Prompt Inspector
  - Show complete prompt sent to LLM
  - Token count + estimated cost
  - System message + context + query
- **Enhancement:** Improved table handling for 10-K

### Implementation

1. Install and configure Docling/unstructured.io
2. Implement layout-aware chunking (keep tables intact)
3. Add table detection and special handling
4. Create Final Prompt Inspector UI panel
5. Display full prompt with syntax highlighting
6. Add "Export Prompt" button
7. Re-process Nvidia 10-K with layout-aware chunking
8. Compare table retrieval quality vs previous methods
9. Document in `docs/iteration_7.md`

### Success Criteria

✅ Tables remain intact across chunks

✅ Financial data queries more accurate

✅ User can see exact prompt sent to LLM

✅ Layout-aware chunking improves precision on table queries

---

## Iteration 8: Open Source Models + Polish

**Goal:** Add local model support + production readiness

**Time Estimate:** 8-10 hours

**Deliverable:** Sentence-Transformers embeddings + final polish

### New Features

- **Embeddings:** Sentence-Transformers (all-mpnet-base-v2)
- **Model Toggle:** Switch between OpenAI and local embeddings
- **Performance:** Embedding caching for faster re-runs
- **Polish:**
  - Loading states and error handling
  - Mobile-responsive CSS
  - Export results as JSON/CSV
  - Deployment guide for Render

### Implementation

1. Implement Sentence-Transformers embedding generation
2. Add model selector (OpenAI vs Local)
3. Implement embedding caching (pickle/disk storage)
4. Add progress bars for long operations
5. Improve error messages and validation
6. Make UI mobile-responsive
7. Add export functionality (results, prompts, metrics)
8. Write deployment documentation
9. Create comprehensive README.md
10. Final documentation in `docs/iteration_8.md`

### Success Criteria

✅ Can run fully offline with local embeddings

✅ UI works on mobile devices

✅ Ready for Render deployment

✅ Complete documentation for portfolio presentation

---

## Modern Features for Future Iterations

### Streaming & Async Support

**Streaming Responses** (Iteration 9+):
```python
# Enable streaming in LLM
llm = ChatOpenAI(streaming=True)

# Stream results to frontend
async def stream_query(question):
    async for chunk in qa_chain.astream(question):
        yield {"type": "chunk", "content": chunk}
```

**Async Pipeline** (Iteration 10+):
```python
# Async chain execution
async def async_query(question):
    result = await qa_chain.ainvoke(question)
    return result

# Parallel processing
async def parallel_queries(questions):
    tasks = [qa_chain.ainvoke(q) for q in questions]
    return await asyncio.gather(*tasks)
```

**Advanced LCEL Patterns** (Iteration 11+):
```python
# Conditional chains
def route_query(inputs):
    if "technical" in inputs["question"].lower():
        return technical_chain
    else:
        return general_chain

# Parallel retrieval
def parallel_retrieval(inputs):
    vector_results = vector_retriever.invoke(inputs["question"])
    bm25_results = bm25_retriever.invoke(inputs["question"])
    return {"context": vector_results + bm25_results, "question": inputs["question"]}
```

### Modern Deployment Patterns

**LangServe Integration** (Iteration 12+):
```python
from langserve import add_routes
from langserve import RemoteRunnable

# Deploy as API
add_routes(app, qa_chain, path="/rag")
```

**LangGraph for Complex Workflows** (Iteration 13+):
```python
from langgraph import StateGraph
from langgraph import END

# Stateful multi-step workflows
workflow = StateGraph(AgentState)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)
```

## Future Iterations (Post-MVP)

### Iteration 9: Second Dataset (Codebase Assistant)

- Add FastAPI + LangChain repos
- Code-aware chunking
- 10 code-specific test questions

### Iteration 10: Third Dataset (Scientific Papers)

- Add RAG research papers
- Semantic chunking optimized for academic text
- Citation tracking across papers

### Iteration 11: Advanced Features (5c)

- Multi-hop accuracy evaluation
- Detailed hallucination taxonomy
- Query decomposition
- Step-back prompting

### Iteration 12: Clarifying Questions (Agentic)

- Ambiguity detection
- Multi-turn conversation support
- Frontend state management for interruptions

---

## Development Principles

### For Every Iteration:

1. **Modern LangChain Practices:**

   - **Always use LCEL**: Replace deprecated chains with modern LCEL patterns
   - **Latest versions**: Use LangChain 0.3+, OpenAI 1.50+, ChromaDB 0.5+
   - **Proper imports**: Use `langchain_community`, `langchain_core`, `langchain_openai`
   - **Organization support**: Include OpenAI organization ID for enterprise accounts
   - **Async ready**: Design for future async/streaming capabilities

2. **Code Quality:**

   - Detailed docstrings (Google style) for every function
   - Inline comments explaining "why" not just "what"
   - Type hints throughout
   - Error handling with informative messages
   - **LCEL patterns**: Use composable chains with pipe operator

3. **Documentation:**

   - Update `docs/PROGRESS.md` after each iteration
   - Create `docs/iteration_X.md` with:
     - What was built
     - Key decisions made
     - Challenges encountered
     - Performance observations
     - **Modern patterns used**: Document LCEL usage and benefits
   - Keep `docs/ARCHITECTURE.md` updated with system design
   - **Version tracking**: Document library versions and migration steps

4. **Testing:**

   - Manual testing with 3-5 queries per iteration
   - Validate against expected behavior
   - Document edge cases
   - **LCEL testing**: Test individual chain components

5. **Git Workflow:**

   - Commit after each iteration
   - Descriptive commit messages
   - Tag releases: `v0.1-iteration-1`, etc.
   - **Migration commits**: Separate commits for LCEL refactors

---

## Success Metrics

**By Iteration 5:** Portfolio-ready MVP (can demo in interviews)

**By Iteration 8:** Production-grade tool (can deploy publicly)

**By Iteration 12:** Frontier-level showcase (distinguishes you as expert)

Each iteration is designed to be **demonstrable**, **incremental**, and **impressive**.

### To-dos

- [ ] Iteration 1: Setup project structure, install dependencies, download Nvidia 10-K
- [ ] Iteration 1: Implement fixed-size chunking and generate embeddings
- [ ] Iteration 1: Build basic RAG pipeline (retrieve + generate)
- [ ] Iteration 1: Create FastAPI backend and basic HTML/CSS/JS frontend
- [ ] Iteration 2: Implement recursive chunking and chunk inspector UI
- [ ] Iteration 3: Add Multi-Query Expansion, HyDE, and Adaptive RAG with execution log
- [ ] Iteration 4: Implement BM25, hybrid search, and cross-encoder reranking
- [ ] Iteration 5: Build golden dataset and implement core metrics (latency, cost, faithfulness)
- [ ] Iteration 6: Add precision/recall, answer relevance, and A/B comparison
- [ ] Iteration 7: Implement layout-aware chunking and prompt inspector
- [ ] Iteration 8: Add Sentence-Transformers, caching, and production polish