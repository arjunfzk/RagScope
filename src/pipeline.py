"""
Main RAG pipeline orchestration for RAGScope.

This module handles the end-to-end RAG pipeline including document loading,
chunking, embedding, retrieval, and generation.
"""

import os
from typing import Dict, Any, Optional
from pathlib import Path

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

import config
from src.utils import Timer, CostTracker, count_tokens, format_source_documents, log_pipeline_step


class RAGPipeline:
    """
    Main RAG pipeline class handling document ingestion and query processing.
    
    This class implements the "glass box" philosophy by tracking and exposing
    all intermediate steps and metadata.
    """
    
    def __init__(self):
        """Initialize the RAG pipeline with configuration from config.py."""
        self.vectorstore: Optional[Chroma] = None
        self.qa_chain: Optional[RetrievalQA] = None
        self.is_initialized = False
        
        # Initialize embeddings model
        self.embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            openai_api_key=config.OPENAI_API_KEY,
            organization=config.OPENAI_ORGANIZATION_ID,
        )
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=0,  # Deterministic for evaluation
            openai_api_key=config.OPENAI_API_KEY,
            organization=config.OPENAI_ORGANIZATION_ID,
        )
        
        log_pipeline_step("Pipeline initialized", f"LLM: {config.LLM_MODEL}, Embeddings: {config.EMBEDDING_MODEL}")
    
    def ingest_document(self, force_reingest: bool = False) -> Dict[str, Any]:
        """
        Load, chunk, and embed the Nvidia Annual Report.
        
        This method implements caching: if the ChromaDB collection already exists,
        it will load from disk instead of re-processing. Use force_reingest=True
        to override this behavior.
        
        Args:
            force_reingest: If True, re-process even if cached data exists
        
        Returns:
            Dictionary containing ingestion metadata and statistics
        """
        ingestion_timer = Timer()
        ingestion_timer.__enter__()
        
        cost_tracker = CostTracker()
        metadata = {
            "document": str(config.NVIDIA_PDF_PATH),
            "chunk_size": config.CHUNK_SIZE,
            "chunk_overlap": config.CHUNK_OVERLAP,
            "embedding_model": config.EMBEDDING_MODEL,
        }
        
        # Check if collection already exists (caching)
        if not force_reingest and self._check_existing_collection():
            log_pipeline_step("Loading cached embeddings", f"Collection: {config.CHROMA_COLLECTION_NAME}")
            
            self.vectorstore = Chroma(
                collection_name=config.CHROMA_COLLECTION_NAME,
                embedding_function=self.embeddings,
                persist_directory=config.CHROMA_PERSIST_DIRECTORY,
            )
            
            ingestion_timer.__exit__()
            
            metadata.update({
                "status": "loaded_from_cache",
                "chunk_count": self.vectorstore._collection.count(),
                "ingestion_time_ms": ingestion_timer.elapsed_ms,
                "cost_usd": 0.0,  # No cost for cached data
            })
            
            self._initialize_qa_chain()
            self.is_initialized = True
            
            return metadata
        
        # Step 1: Load PDF document
        log_pipeline_step("Loading PDF", str(config.NVIDIA_PDF_PATH))
        
        if not config.NVIDIA_PDF_PATH.exists():
            raise FileNotFoundError(
                f"Nvidia PDF not found at {config.NVIDIA_PDF_PATH}. "
                "Please ensure the PDF is in the data/raw/ directory."
            )
        
        loader = PyMuPDFLoader(str(config.NVIDIA_PDF_PATH))
        documents = loader.load()
        
        log_pipeline_step("PDF loaded", f"{len(documents)} pages extracted")
        
        # Step 2: Chunk documents
        log_pipeline_step("Chunking documents", f"Size: {config.CHUNK_SIZE}, Overlap: {config.CHUNK_OVERLAP}")
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],  # Try semantic boundaries first
            length_function=len,
        )
        
        chunks = text_splitter.split_documents(documents)
        log_pipeline_step("Chunking complete", f"{len(chunks)} chunks created")
        
        # Step 3: Calculate embedding cost (before API call)
        total_tokens = sum(count_tokens(chunk.page_content) for chunk in chunks)
        log_pipeline_step("Embedding preparation", f"{total_tokens:,} tokens to embed")
        
        # Step 4: Create vector store and embed chunks
        log_pipeline_step("Generating embeddings", "This may take 30-60 seconds...")
        
        with Timer() as embed_timer:
            self.vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                collection_name=config.CHROMA_COLLECTION_NAME,
                persist_directory=config.CHROMA_PERSIST_DIRECTORY,
            )
        
        log_pipeline_step("Embeddings complete", f"Took {embed_timer.elapsed_ms}ms")
        
        # Track embedding cost
        cost_tracker.add_operation(
            operation_type="embedding",
            model=config.EMBEDDING_MODEL,
            input_tokens=total_tokens,
        )
        
        ingestion_timer.__exit__()
        
        metadata.update({
            "status": "ingested",
            "page_count": len(documents),
            "chunk_count": len(chunks),
            "total_tokens": total_tokens,
            "embedding_time_ms": embed_timer.elapsed_ms,
            "ingestion_time_ms": ingestion_timer.elapsed_ms,
            "cost_usd": cost_tracker.total_cost,
        })
        
        self._initialize_qa_chain()
        self.is_initialized = True
        
        log_pipeline_step("Ingestion complete", f"Cost: ${cost_tracker.total_cost:.4f}")
        
        return metadata
    
    def _check_existing_collection(self) -> bool:
        """
        Check if a ChromaDB collection already exists.
        
        Returns:
            True if collection exists, False otherwise
        """
        try:
            # Try to load existing collection
            test_vectorstore = Chroma(
                collection_name=config.CHROMA_COLLECTION_NAME,
                embedding_function=self.embeddings,
                persist_directory=config.CHROMA_PERSIST_DIRECTORY,
            )
            # Check if it has any documents
            return test_vectorstore._collection.count() > 0
        except Exception:
            return False
    
    def _initialize_qa_chain(self):
        """
        Initialize the RAG chain using LCEL (LangChain Expression Language).
        
        The prompt template emphasizes faithful, grounded responses with citations.
        This modern approach provides better transparency and composability.
        """
        # Custom prompt template for faithful, cited responses
        prompt_template = """You are a precise financial analyst assistant. Use the following context from Nvidia's Annual Report to answer the question.

IMPORTANT INSTRUCTIONS:
1. Only use information from the provided context
2. If the context doesn't contain enough information, say so explicitly
3. For numerical data, include the exact figures from the context
4. Be concise but complete

Context:
{context}

Question: {question}

Answer:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # Get retriever
        retriever = self.vectorstore.as_retriever(
            search_kwargs={"k": config.RETRIEVAL_K}
        )
        
        # Helper function to format retrieved documents into a single string
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        # Define the RAG chain using LCEL
        # This defines the data flow:
        # 1. The retriever fetches documents based on the question
        # 2. The documents are formatted into a single context string
        # 3. The context and question are passed into the prompt template
        # 4. The formatted prompt is sent to the LLM
        # 5. The LLM's response is parsed as a string
        self.qa_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | PROMPT
            | self.llm
            | StrOutputParser()
        )
        
        # Store prompt template for token counting
        self.prompt_template = prompt_template
        
        log_pipeline_step("RAG chain initialized", "Using modern LCEL approach")
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Execute a query against the RAG pipeline using LCEL.
        
        This method implements comprehensive tracking of all pipeline stages
        for the "glass box" visualization.
        
        Args:
            question: User's question
        
        Returns:
            Dictionary containing answer, sources, and detailed metadata
        """
        if not self.is_initialized:
            raise RuntimeError(
                "Pipeline not initialized. Call ingest_document() first."
            )
        
        log_pipeline_step("Query received", question[:100])
        
        total_timer = Timer()
        total_timer.__enter__()
        
        cost_tracker = CostTracker()
        timings = {}
        
        # Stage 1: Embed query (for metadata/cost tracking)
        with Timer() as embed_timer:
            # This is now just for metrics, as the retriever handles embedding internally
            self.embeddings.embed_query(question)
        timings["embedding"] = embed_timer.elapsed_ms
        
        query_tokens = count_tokens(question)
        cost_tracker.add_operation(
            operation_type="query_embedding",
            model=config.EMBEDDING_MODEL,
            input_tokens=query_tokens,
        )
        log_pipeline_step("Query embedded", f"{embed_timer.elapsed_ms}ms")
        
        # Stage 2: Retrieve relevant chunks (for metadata and source tracking)
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": config.RETRIEVAL_K})
        with Timer() as retrieval_timer:
            # Get documents for source tracking and to calculate context tokens
            retrieved_docs = retriever.invoke(question)
            # Also get scores for metadata
            docs_with_scores = self.vectorstore.similarity_search_with_score(
                question, k=config.RETRIEVAL_K
            )
        timings["retrieval"] = retrieval_timer.elapsed_ms
        log_pipeline_step("Retrieval complete", f"{len(retrieved_docs)} chunks, {retrieval_timer.elapsed_ms}ms")

        # Stage 3: Generate answer with the full LCEL RAG chain
        with Timer() as generation_timer:
            # The LCEL chain now takes the question string directly as input
            answer = self.qa_chain.invoke(question)
        timings["generation"] = generation_timer.elapsed_ms
        log_pipeline_step("Answer generated", f"{generation_timer.elapsed_ms}ms")

        # Calculate LLM token usage
        context_text = "\n\n".join([doc.page_content for doc in retrieved_docs])
        input_tokens = count_tokens(context_text + question + self.prompt_template)
        output_tokens = count_tokens(answer)
        
        cost_tracker.add_operation(
            operation_type="generation",
            model=config.LLM_MODEL,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        
        total_timer.__exit__()
        timings["total"] = total_timer.elapsed_ms
        
        # Format response with glass box metadata
        response = {
            "answer": answer,  # The chain now directly outputs the answer string
            "sources": format_source_documents(retrieved_docs),  # Use the explicitly retrieved docs
            "retrieval_scores": [
                {
                    "chunk_id": i + 1,
                    "similarity_score": float(score),
                    "page": doc.metadata.get("page", 0) + 1,  # Adding 1 to page as it's 0-indexed
                }
                for i, (doc, score) in enumerate(docs_with_scores)
            ],
            "metadata": {
                "question": question,
                "chunk_count": len(retrieved_docs),
                "timings_ms": timings,
                "tokens": {
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": input_tokens + output_tokens,
                },
                "cost": cost_tracker.get_summary(),
                "models": {
                    "llm": config.LLM_MODEL,
                    "embedding": config.EMBEDDING_MODEL,
                },
            },
        }
        
        log_pipeline_step("Query complete", f"Total: {timings['total']}ms, Cost: ${cost_tracker.total_cost:.4f}")
        
        return response
    
    def get_all_chunks(self) -> Dict[str, Any]:
        """
        Retrieve all chunks for chunk inspector UI.
        
        Returns:
            Dictionary containing all chunks with metadata
        """
        if not self.is_initialized:
            raise RuntimeError("Pipeline not initialized. Call ingest_document() first.")
        
        # Get all documents from vectorstore
        collection = self.vectorstore._collection
        results = collection.get(
            include=["documents", "metadatas"]
        )
        
        chunks = []
        for i, (doc, metadata) in enumerate(zip(results["documents"], results["metadatas"])):
            chunks.append({
                "id": i + 1,
                "content": doc,
                "metadata": metadata,
                "token_count": count_tokens(doc),
                "page": metadata.get("page", "unknown"),
            })
        
        return {
            "chunks": chunks,
            "total_count": len(chunks),
            "strategy": "RecursiveCharacterTextSplitter",
            "parameters": {
                "chunk_size": config.CHUNK_SIZE,
                "chunk_overlap": config.CHUNK_OVERLAP,
            },
        }
