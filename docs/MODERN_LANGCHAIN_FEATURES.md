# Modern LangChain Features (v0.3+)

## Overview

This document outlines the modern LangChain features used in RAGScope and how they improve upon legacy patterns. We've migrated to the latest LangChain 0.3+ with LCEL (LangChain Expression Language) for better composability, transparency, and future-proofing.

## Key Modernizations

### 1. LangChain Expression Language (LCEL)

**What Changed**: Migrated from `RetrievalQA` chains to composable LCEL patterns.

**Before (Legacy)**:
```python
from langchain.chains import RetrievalQA

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True
)
result = qa_chain({"query": question})
answer = result["result"]  # Nested access
```

**After (Modern LCEL)**:
```python
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

qa_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | PROMPT
    | llm
    | StrOutputParser()
)
answer = qa_chain.invoke(question)  # Direct string output
```

**Benefits**:
- **Composable**: Easy to add/remove pipeline stages
- **Transparent**: Clear data flow with pipe operator
- **Debuggable**: Can inspect intermediate results
- **Future-proof**: Aligns with LangChain's direction

### 2. Updated Import Structure

**What Changed**: LangChain split into focused packages for better organization.

**Before (Monolithic)**:
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.prompts import PromptTemplate
from langchain.document_loaders import PyMuPDFLoader
```

**After (Modular)**:
```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_community.document_loaders import PyMuPDFLoader
```

**Benefits**:
- **Smaller Dependencies**: Install only what you need
- **Better Organization**: Related functionality grouped together
- **Faster Imports**: Reduced startup time
- **Clear Boundaries**: Core vs. community vs. experimental features

### 3. OpenAI Organization Support

**What Changed**: Added enterprise OpenAI account support.

**Before (Basic)**:
```python
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=api_key
)
```

**After (Enterprise)**:
```python
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=api_key,
    organization=organization_id  # New!
)
```

**Benefits**:
- **Enterprise Support**: Works with OpenAI organization accounts
- **Usage Tracking**: Better cost attribution
- **Rate Limiting**: Organization-level limits
- **Security**: Centralized API key management

## Advanced LCEL Patterns

### 1. Composable Chains

**Basic Pattern**:
```python
chain = retriever | formatter | prompt | llm | parser
```

**Advanced Pattern**:
```python
# Multi-step processing
chain = (
    {"context": retriever | formatter, "question": RunnablePassthrough()}
    | prompt
    | llm
    | parser
)
```

### 2. Conditional Logic

**Example**: Different prompts based on query type
```python
def route_query(inputs):
    if "technical" in inputs["question"].lower():
        return technical_prompt
    else:
        return general_prompt

conditional_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | route_query
    | llm
    | parser
)
```

### 3. Parallel Processing

**Example**: Multiple retrievers in parallel
```python
def combine_retrievers(inputs):
    # Run multiple retrievers
    docs1 = retriever1.invoke(inputs["question"])
    docs2 = retriever2.invoke(inputs["question"])
    return {"context": docs1 + docs2, "question": inputs["question"]}

parallel_chain = (
    combine_retrievers
    | prompt
    | llm
    | parser
)
```

## Streaming Support

### Basic Streaming

```python
from langchain_core.output_parsers import StrOutputParser

# Enable streaming
llm = ChatOpenAI(streaming=True)

# Chain automatically supports streaming
for chunk in chain.stream({"question": question}):
    print(chunk, end="")
```

### Advanced Streaming with Metadata

```python
def stream_with_metadata(inputs):
    # Stream with intermediate results
    for chunk in chain.stream(inputs):
        if "context" in chunk:
            yield {"type": "context", "data": chunk["context"]}
        elif "answer" in chunk:
            yield {"type": "answer", "data": chunk["answer"]}
```

## Async Support

### Async Chain Execution

```python
import asyncio

async def async_query(question):
    result = await chain.ainvoke({"question": question})
    return result

# Usage
result = await async_query("What is RAG?")
```

### Async Streaming

```python
async def async_stream_query(question):
    async for chunk in chain.astream({"question": question}):
        yield chunk
```

## Error Handling and Resilience

### Retry Logic

```python
from langchain_core.runnables import RunnableLambda

def retry_operation(func, max_retries=3):
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                time.sleep(2 ** attempt)  # Exponential backoff
        return wrapper

retry_chain = retry_operation(chain)
```

### Fallback Chains

```python
def fallback_chain(inputs):
    try:
        return primary_chain.invoke(inputs)
    except Exception:
        return fallback_chain.invoke(inputs)

resilient_chain = RunnableLambda(fallback_chain)
```

## Performance Optimizations

### 1. Batch Processing

```python
# Process multiple queries at once
def batch_query(questions):
    return chain.batch([{"question": q} for q in questions])

results = batch_query(["What is AI?", "What is ML?"])
```

### 2. Caching

```python
from langchain.cache import InMemoryCache
from langchain.globals import set_llm_cache

# Enable caching
set_llm_cache(InMemoryCache())

# Subsequent calls with same inputs will use cache
result1 = chain.invoke({"question": "What is RAG?"})
result2 = chain.invoke({"question": "What is RAG?"})  # Uses cache
```

### 3. Parallel Execution

```python
import asyncio

async def parallel_queries(questions):
    tasks = [chain.ainvoke({"question": q}) for q in questions]
    return await asyncio.gather(*tasks)
```

## Testing and Debugging

### 1. Chain Inspection

```python
# Inspect intermediate results
def debug_chain(inputs):
    print("Input:", inputs)
    context = retriever.invoke(inputs["question"])
    print("Context:", context)
    formatted = prompt.invoke({"context": context, "question": inputs["question"]})
    print("Prompt:", formatted)
    return chain.invoke(inputs)

debug_chain({"question": "What is RAG?"})
```

### 2. Unit Testing

```python
def test_chain():
    # Test individual components
    assert retriever.invoke("test") is not None
    assert prompt.invoke({"context": "test", "question": "test"}) is not None
    
    # Test full chain
    result = chain.invoke({"question": "What is RAG?"})
    assert isinstance(result, str)
    assert len(result) > 0
```

## Migration Guide

### From Legacy RetrievalQA

1. **Replace chain construction**:
   ```python
   # Old
   qa_chain = RetrievalQA.from_chain_type(...)
   
   # New
   qa_chain = (retriever | formatter | prompt | llm | parser)
   ```

2. **Update result access**:
   ```python
   # Old
   result = qa_chain({"query": question})
   answer = result["result"]
   
   # New
   answer = qa_chain.invoke(question)
   ```

3. **Add error handling**:
   ```python
   try:
       answer = qa_chain.invoke(question)
   except Exception as e:
       # Handle errors appropriately
       answer = "Sorry, I encountered an error."
   ```

## Best Practices

### 1. Chain Composition

- Keep chains focused and single-purpose
- Use descriptive variable names
- Document complex transformations
- Test individual components

### 2. Error Handling

- Always wrap chain calls in try/catch
- Provide meaningful error messages
- Implement fallback strategies
- Log errors for debugging

### 3. Performance

- Use streaming for long responses
- Implement caching for repeated queries
- Batch operations when possible
- Monitor token usage and costs

### 4. Testing

- Test individual chain components
- Test full pipeline integration
- Test error conditions
- Test performance under load

## Future Enhancements

### Planned Features

1. **Advanced Streaming**: Real-time pipeline visualization
2. **Multi-Modal Support**: Images, audio, video processing
3. **Custom Tools**: Integration with external APIs
4. **Agent Patterns**: Autonomous decision-making chains

### Experimental Features

1. **Chain Composition**: Visual chain builder
2. **Auto-Optimization**: Performance tuning
3. **A/B Testing**: Chain comparison framework
4. **Monitoring**: Real-time metrics and alerts

---

**Document Version**: 1.0  
**Last Updated**: October 25, 2025  
**Maintainer**: Arjun
