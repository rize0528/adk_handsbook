# RAG Agent Detailed Guide

> Complete implementation guide for Retrieval-Augmented Generation (RAG) Agent

## 📑 Table of Contents

1. [Example Overview](#-example-overview)
2. [Core Concepts](#-core-concepts)
3. [Architecture Analysis](#-architecture-analysis)
4. [Code Walkthrough](#-code-walkthrough)
5. [Setup and Execution](#-setup-and-execution)
6. [Custom Extensions](#-custom-extensions)
7. [Troubleshooting](#-troubleshooting)

---

## 🎯 Example Overview

### Basic Information
- **Complexity**: ⭐⭐ (Simple)
- **Main Function**: Knowledge base-driven intelligent Q&A
- **Use Cases**: Enterprise knowledge management, customer support, educational Q&A
- **Learning Focus**: RAG fundamentals, vector retrieval, ADK introduction

### Feature Highlights
- ✅ Document vectorization and indexing
- ✅ Semantic similarity retrieval
- ✅ Context-aware answer generation
- ✅ Multi-format document support
- ✅ Configurable retrieval parameters

### Technology Stack
- **Model**: Gemini Pro
- **Vector Database**: Chroma/Pinecone
- **Embedding Model**: text-embedding-004
- **Document Processing**: LangChain Document Loaders
- **Deployment**: Google Cloud Run

---

## 🧠 Core Concepts

### What is RAG?

**Retrieval-Augmented Generation (RAG)** is a technique that combines information retrieval with generative AI, following this workflow:

```mermaid
graph LR
    A[User Question] --> B[Vectorize Query]
    B --> C[Retrieve Relevant Documents]
    C --> D[Generate Augmented Prompt]
    D --> E[LLM Generate Answer]
    E --> F[Respond to User]
```

### RAG vs Pure LLM

| Feature | Pure LLM | RAG |
|---------|----------|-----|
| **Knowledge Source** | Training data | External knowledge base |
| **Knowledge Updates** | Requires retraining | Real-time updates |
| **Accuracy** | May hallucinate | Based on factual documents |
| **Explainability** | Lower | Traceable sources |
| **Cost** | High (large models) | Relatively lower |

### RAG Key Components

1. **Document Loaders**: Support various formats (PDF, Word, HTML, etc.)
2. **Text Splitters**: Split long documents into appropriate chunks
3. **Embedding Models**: Convert text to vector representations
4. **Vector Database**: Store and retrieve document vectors
5. **Retrievers**: Find relevant documents based on queries
6. **Generators**: Generate answers based on retrieval results

---

## 🏗️ Architecture Analysis

### System Architecture Diagram

```mermaid
graph TB
    subgraph "RAG Agent Architecture"
        A[User Query] --> B[Query Handler]
        B --> C[Embedding Service]
        C --> D[Vector Database]
        D --> E[Document Retriever]
        E --> F[Context Builder]
        F --> G[LLM Generator]
        G --> H[Response Handler]
        H --> I[User Response]
    end
    
    subgraph "Data Preparation Flow"
        J[Document Collection] --> K[Document Loader]
        K --> L[Text Splitter]
        L --> M[Embedding Service]
        M --> D
    end
```

### File Structure

```
rag/
├── __init__.py
├── agent.py                    # Main Agent class
├── prompts.py                  # Prompt templates
├── shared_libraries/
│   └── prepare_corpus_and_data.py  # Document preparation tools
├── deployment/
│   ├── deploy.py              # Deployment script
│   └── run.py                 # Run script
├── eval/
│   ├── data/
│   │   ├── conversation.test.json  # Test conversations
│   │   └── test_config.json        # Test configuration
│   └── test_eval.py           # Evaluation script
├── tests/
│   └── __init__.py
├── pyproject.toml             # Project configuration
└── README.md                  # Documentation
```

---

## 💻 Code Walkthrough

### Main Agent Class

```python
# rag/agent.py
import os
from typing import List, Dict, Any, Optional
from google.adk import Agent, Model
from google.cloud import aiplatform
import chromadb
from chromadb.utils import embedding_functions

class RAGAgent(Agent):
    """RAG (Retrieval-Augmented Generation) Agent
    
    Provides knowledge base-driven intelligent Q&A functionality
    """
    
    def __init__(self, collection_name: str = "default"):
        super().__init__()
        self.collection_name = collection_name
        self.setup_components()
    
    def setup_components(self):
        """Initialize all components"""
        # Setup model
        self.model = Model(
            model_name="gemini-pro",
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        )
        
        # Setup embedding function
        self.embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model_name="models/text-embedding-004"
        )
        
        # Setup vector database
        self.setup_vector_database()
        
        # Load prompts
        self.prompts = self.load_prompts()
    
    def setup_vector_database(self):
        """Setup Chroma vector database"""
        self.chroma_client = chromadb.PersistentClient(
            path=os.getenv("CHROMA_DB_PATH", "./chroma_db")
        )
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
        except ValueError:
            # Collection doesn't exist, create new one
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
    
    def load_prompts(self) -> Dict[str, str]:
        """Load prompt templates"""
        from .prompts import Prompts
        return {
            "system": Prompts.SYSTEM_PROMPT,
            "query": Prompts.QUERY_PROMPT_TEMPLATE,
            "no_results": Prompts.NO_RESULTS_PROMPT
        }
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to knowledge base
        
        Args:
            documents: List of documents, each containing 'content', 'metadata'
        """
        texts = [doc["content"] for doc in documents]
        metadatas = [doc.get("metadata", {}) for doc in documents]
        ids = [f"doc_{i}" for i in range(len(documents))]
        
        # Add to vector database
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"Successfully added {len(documents)} documents to knowledge base")
    
    def retrieve_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant documents
        
        Args:
            query: User query
            top_k: Number of most relevant documents to return
            
        Returns:
            List of relevant documents
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        documents = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                documents.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                    "distance": results["distances"][0][i] if results["distances"][0] else 0
                })
        
        return documents
    
    def build_context(self, documents: List[Dict[str, Any]]) -> str:
        """Build context string"""
        if not documents:
            return "No relevant documents found."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"Document {i}:\n{doc['content']}\n")
        
        return "\n".join(context_parts)
    
    def generate_response(self, query: str, context: str) -> str:
        """Generate response"""
        if context == "No relevant documents found.":
            prompt = self.prompts["no_results"].format(query=query)
        else:
            prompt = self.prompts["query"].format(
                context=context,
                query=query
            )
        
        response = self.model.generate(
            prompt=prompt,
            temperature=0.1,
            max_output_tokens=1024
        )
        
        return response.text
    
    def handle_request(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Handle user query
        
        Args:
            query: User question
            top_k: Number of documents to retrieve
            
        Returns:
            Dictionary containing answer and metadata
        """
        # Retrieve relevant documents
        documents = self.retrieve_documents(query, top_k)
        
        # Build context
        context = self.build_context(documents)
        
        # Generate answer
        answer = self.generate_response(query, context)
        
        return {
            "answer": answer,
            "sources": documents,
            "query": query,
            "context_length": len(context)
        }

# Create global instance
rag_agent = RAGAgent()

def main():
    """Main function for testing"""
    # Example query
    query = "What is machine learning?"
    result = rag_agent.handle_request(query)
    
    print(f"Question: {result['query']}")
    print(f"Answer: {result['answer']}")
    print(f"Number of sources: {len(result['sources'])}")

if __name__ == "__main__":
    main()
```

### Prompt Templates

```python
# rag/prompts.py
class Prompts:
    """RAG Agent prompt templates"""
    
    SYSTEM_PROMPT = """
    You are a professional knowledge assistant that specializes in answering user questions based on provided document content.
    
    Important instructions:
    1. Answer questions only based on the provided document content
    2. If the documents don't contain relevant information, clearly state this
    3. Answers should be accurate, concise, and helpful
    4. You may quote specific content from the documents
    5. Maintain a professional and friendly tone
    """
    
    QUERY_PROMPT_TEMPLATE = """
    Based on the following document content, please answer the user's question.
    
    Relevant documents:
    {context}
    
    User question: {query}
    
    Please provide an accurate and helpful answer. If the documents don't contain relevant information, please state this honestly.
    """
    
    NO_RESULTS_PROMPT = """
    User question: {query}
    
    Sorry, I couldn't find any information related to your question in the knowledge base.
    Please try:
    1. Rephrasing your question
    2. Using different keywords
    3. Providing more background information
    
    If the problem persists, please contact the system administrator to update the knowledge base.
    """
```

### Document Preparation Tools

```python
# rag/shared_libraries/prepare_corpus_and_data.py
import os
import json
from typing import List, Dict, Any
from pathlib import Path
import pandas as pd
from langchain.document_loaders import (
    TextLoader, PDFLoader, 
    UnstructuredWordDocumentLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter

class DocumentProcessor:
    """Document processor responsible for loading, splitting and preparing documents"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
    
    def load_document(self, file_path: str) -> List[Dict[str, Any]]:
        """Load a single document"""
        file_extension = Path(file_path).suffix.lower()
        
        # Choose loader based on file type
        if file_extension == '.txt':
            loader = TextLoader(file_path, encoding='utf-8')
        elif file_extension == '.pdf':
            loader = PDFLoader(file_path)
        elif file_extension in ['.doc', '.docx']:
            loader = UnstructuredWordDocumentLoader(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        # Load document
        documents = loader.load()
        
        # Split document
        chunks = self.text_splitter.split_documents(documents)
        
        # Convert to dictionary format
        processed_docs = []
        for i, chunk in enumerate(chunks):
            processed_docs.append({
                "content": chunk.page_content,
                "metadata": {
                    "source": file_path,
                    "chunk_id": i,
                    "chunk_size": len(chunk.page_content),
                    **chunk.metadata
                }
            })
        
        return processed_docs
    
    def load_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """Load all supported documents in a directory"""
        supported_extensions = ['.txt', '.pdf', '.doc', '.docx']
        all_documents = []
        
        directory = Path(directory_path)
        for file_path in directory.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    docs = self.load_document(str(file_path))
                    all_documents.extend(docs)
                    print(f"Processed: {file_path} ({len(docs)} chunks)")
                except Exception as e:
                    print(f"Failed to process file {file_path}: {e}")
        
        return all_documents
    
    def save_processed_documents(self, documents: List[Dict[str, Any]], 
                               output_path: str):
        """Save processed documents"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)
        
        print(f"Saved {len(documents)} document chunks to {output_path}")
    
    def load_processed_documents(self, input_path: str) -> List[Dict[str, Any]]:
        """Load processed documents"""
        with open(input_path, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        
        print(f"Loaded {len(documents)} document chunks")
        return documents

def prepare_sample_data():
    """Prepare sample data"""
    sample_documents = [
        {
            "content": """
            Machine learning is a branch of artificial intelligence that enables computers to learn without explicit programming.
            Machine learning algorithms build mathematical models based on training data to make predictions or decisions on new data.
            Common types of machine learning include supervised learning, unsupervised learning, and reinforcement learning.
            """,
            "metadata": {
                "source": "ml_basics.txt",
                "topic": "Machine Learning Basics",
                "category": "AI"
            }
        },
        {
            "content": """
            Deep learning is a subset of machine learning that mimics how the human brain's neural networks work.
            Deep learning uses multi-layer neural networks to learn complex patterns in data.
            In fields such as image recognition, natural language processing, and speech recognition, deep learning has achieved breakthrough progress.
            """,
            "metadata": {
                "source": "deep_learning.txt",
                "topic": "Deep Learning",
                "category": "AI"
            }
        },
        {
            "content": """
            Natural Language Processing (NLP) is a field of computer science and artificial intelligence
            that focuses on the interaction between computers and human language.
            The goal of NLP is to enable computers to understand, interpret, and generate human language.
            Common NLP tasks include text classification, sentiment analysis, machine translation, and question-answering systems.
            """,
            "metadata": {
                "source": "nlp_intro.txt",
                "topic": "Natural Language Processing",
                "category": "AI"
            }
        }
    ]
    
    return sample_documents

if __name__ == "__main__":
    # Example usage
    processor = DocumentProcessor()
    
    # Prepare sample data
    sample_docs = prepare_sample_data()
    
    # Save sample data
    processor.save_processed_documents(
        sample_docs, 
        "sample_knowledge_base.json"
    )
    
    print("Sample knowledge base preparation complete!")
```

---

## ⚙️ Setup and Execution

### 1. Environment Setup

```bash
# 1. Clone the example repository
git clone https://github.com/google/adk-samples.git
cd adk-samples/python/agents/RAG

# 2. Create virtual environment
python -m venv rag-env
source rag-env/bin/activate  # Linux/macOS
# rag-env\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt
# or use Poetry
poetry install
```

### 2. Configure Environment Variables

Copy and edit the `.env` file:

```bash
# Copy environment variable template
cp .env.example .env

# Edit environment variables
nano .env
```

`.env` file content:
```bash
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_API_KEY=your-google-api-key

# Chroma Settings
CHROMA_DB_PATH=./chroma_db

# Model Settings
MODEL_NAME=gemini-pro
EMBEDDING_MODEL=models/text-embedding-004

# Other configurations
DEBUG=true
LOG_LEVEL=INFO
```

### 3. Prepare Knowledge Base

```python
# Run document preparation script
python -c "
from rag.shared_libraries.prepare_corpus_and_data import prepare_sample_data, DocumentProcessor

# Prepare sample data
processor = DocumentProcessor()
docs = prepare_sample_data()
processor.save_processed_documents(docs, 'knowledge_base.json')
print('Knowledge base preparation complete!')
"
```

### 4. Initialize Agent

```python
# initialize_rag.py
from rag.agent import RAGAgent
import json

def initialize_knowledge_base():
    """Initialize knowledge base"""
    # Create RAG Agent
    agent = RAGAgent("my_knowledge_base")
    
    # Load prepared documents
    with open('knowledge_base.json', 'r', encoding='utf-8') as f:
        documents = json.load(f)
    
    # Add documents to vector database
    agent.add_documents(documents)
    
    print(f"Successfully initialized knowledge base with {len(documents)} document chunks")
    return agent

if __name__ == "__main__":
    agent = initialize_knowledge_base()
    
    # Test queries
    test_queries = [
        "What is machine learning?",
        "What's the difference between deep learning and machine learning?",
        "What are common applications of NLP?"
    ]
    
    for query in test_queries:
        print(f"\nQuestion: {query}")
        result = agent.handle_request(query)
        print(f"Answer: {result['answer']}")
        print(f"Number of sources: {len(result['sources'])}")
        print("-" * 50)
```

### 5. Run Tests

```bash
# Initialize knowledge base
python initialize_rag.py

# Run evaluation tests
python -m pytest eval/test_eval.py -v

# Local test run
python deployment/run.py
```

---

## 🛠️ Custom Extensions

### 1. Add Custom Document Loaders

```python
# custom_loaders.py
import requests
from typing import List, Dict, Any
from bs4 import BeautifulSoup

class WebPageLoader:
    """Web page content loader"""
    
    def load_url(self, url: str) -> Dict[str, Any]:
        """Load web page content"""
        response = requests.get(url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title and content
        title = soup.title.string if soup.title else ""
        
        # Remove scripts and styles
        for script in soup(["script", "style"]):
            script.extract()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return {
            "content": text,
            "metadata": {
                "source": url,
                "title": title,
                "type": "webpage"
            }
        }

class APIDataLoader:
    """API data loader"""
    
    def load_from_api(self, api_url: str, headers: Dict = None) -> List[Dict[str, Any]]:
        """Load data from API"""
        response = requests.get(api_url, headers=headers or {})
        response.raise_for_status()
        
        data = response.json()
        documents = []
        
        # Assume API returns a list of documents
        for item in data:
            documents.append({
                "content": item.get("content", ""),
                "metadata": {
                    "source": api_url,
                    "id": item.get("id"),
                    "timestamp": item.get("timestamp"),
                    "type": "api_data"
                }
            })
        
        return documents
```

### 2. Implement Advanced Retrieval Strategies

```python
# advanced_retrieval.py
from typing import List, Dict, Any
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class HybridRetriever:
    """Hybrid retriever combining vector and keyword retrieval"""
    
    def __init__(self, rag_agent, vector_weight: float = 0.7):
        self.rag_agent = rag_agent
        self.vector_weight = vector_weight
        self.keyword_weight = 1 - vector_weight
    
    def keyword_search(self, query: str, documents: List[Dict], top_k: int = 10) -> List[Dict]:
        """Keyword retrieval"""
        query_words = set(query.lower().split())
        
        scored_docs = []
        for doc in documents:
            content_words = set(doc["content"].lower().split())
            # Calculate keyword overlap score
            overlap = len(query_words.intersection(content_words))
            score = overlap / len(query_words) if query_words else 0
            
            scored_docs.append({
                "document": doc,
                "keyword_score": score
            })
        
        # Sort by score
        scored_docs.sort(key=lambda x: x["keyword_score"], reverse=True)
        return scored_docs[:top_k]
    
    def hybrid_retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Hybrid retrieval"""
        # Vector retrieval
        vector_results = self.rag_agent.retrieve_documents(query, top_k * 2)
        
        # Keyword retrieval (requires all documents, simplified here)
        # In actual implementation, you might need to maintain a separate keyword index
        keyword_results = self.keyword_search(query, vector_results, top_k * 2)
        
        # Merge scores
        final_results = []
        for i, vector_doc in enumerate(vector_results):
            # Find corresponding keyword score
            keyword_score = 0
            for keyword_result in keyword_results:
                if keyword_result["document"]["content"] == vector_doc["content"]:
                    keyword_score = keyword_result["keyword_score"]
                    break
            
            # Calculate hybrid score
            vector_score = 1 / (1 + vector_doc["distance"])  # Convert distance to similarity
            hybrid_score = (self.vector_weight * vector_score + 
                          self.keyword_weight * keyword_score)
            
            final_results.append({
                **vector_doc,
                "hybrid_score": hybrid_score,
                "vector_score": vector_score,
                "keyword_score": keyword_score
            })
        
        # Sort by hybrid score
        final_results.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return final_results[:top_k]
```

### 3. Add Conversation Memory Functionality

```python
# conversation_memory.py
from typing import List, Dict, Any
from collections import deque
from datetime import datetime

class ConversationMemory:
    """Conversation memory manager"""
    
    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.conversations = deque(maxlen=max_turns)
    
    def add_turn(self, user_query: str, agent_response: str, sources: List[Dict] = None):
        """Add conversation turn"""
        turn = {
            "user_query": user_query,
            "agent_response": agent_response,
            "sources": sources or [],
            "timestamp": str(datetime.now())
        }
        self.conversations.append(turn)
    
    def get_context_for_query(self, current_query: str) -> str:
        """Generate context for current query"""
        if not self.conversations:
            return ""
        
        context_parts = ["Recent conversation history:"]
        
        for i, turn in enumerate(self.conversations, 1):
            context_parts.append(f"Turn {i}:")
            context_parts.append(f"User: {turn['user_query']}")
            context_parts.append(f"Assistant: {turn['agent_response']}")
            context_parts.append("")
        
        context_parts.append(f"Current question: {current_query}")
        return "\n".join(context_parts)
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.conversations.clear()

class ContextAwareRAGAgent(RAGAgent):
    """RAG Agent with conversation context support"""
    
    def __init__(self, collection_name: str = "default"):
        super().__init__(collection_name)
        self.memory = ConversationMemory()
    
    def handle_conversational_request(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Handle conversational request with context"""
        # Get conversation context
        conversation_context = self.memory.get_context_for_query(query)
        
        # If there's conversation history, modify query to include context
        if conversation_context:
            enhanced_query = f"""
            Answer the question based on the following conversation history:
            
            {conversation_context}
            
            Please consider the continuity of the conversation and provide a relevant answer.
            """
        else:
            enhanced_query = query
        
        # Use enhanced query for retrieval
        result = self.handle_request(enhanced_query, top_k)
        
        # Add to conversation memory
        self.memory.add_turn(
            user_query=query,
            agent_response=result["answer"],
            sources=result["sources"]
        )
        
        return result
```

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Vector Database Connection Failure

**Error Message**:
```
chromadb.errors.InvalidDimensionException: Embedding dimension mismatch
```

**Solution**:
```python
# Check embedding model configuration
embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
    api_key=os.getenv("GOOGLE_API_KEY"),
    model_name="models/text-embedding-004"  # Confirm model name is correct
)

# If you need to reset collection
chroma_client.delete_collection("collection_name")
collection = chroma_client.create_collection(
    name="collection_name",
    embedding_function=embedding_function
)
```

#### 2. Document Loading Failure

**Error Message**:
```
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**Solution**:
```python
# Improved document loader to handle encoding issues
def load_text_file(file_path: str) -> str:
    encodings = ['utf-8', 'gbk', 'utf-16', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    
    raise ValueError(f"Cannot read file {file_path}, tried all encodings")
```

#### 3. Poor Retrieval Quality

**Issue**: Retrieved documents are not relevant to the query

**Solution**:
```python
# Improved text preprocessing
def preprocess_text(text: str) -> str:
    """Improved text preprocessing"""
    import re
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters (keep Chinese, English, numbers)
    text = re.sub(r'[^\w\s\u4e00-\u9fff]', '', text)
    
    # Remove paragraphs that are too short
    if len(text.strip()) < 50:
        return ""
    
    return text.strip()

# Adjust chunking strategy
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,        # Reduce chunk size
    chunk_overlap=100,     # Increase overlap
    separators=["\n\n", "\n", ".", "!", "?", ".", "!", "?", " "]
)
```

#### 4. API Call Limits

**Error Message**:
```
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**Solution**:
```python
import time
from functools import wraps

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0):
    """Retry decorator with exponential backoff"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if "429" in str(e) and attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        print(f"API limit reached, waiting {delay} seconds before retry...")
                        time.sleep(delay)
                        continue
                    raise e
            return None
        return wrapper
    return decorator

# Use in Agent
@retry_with_backoff(max_retries=3)
def generate_response(self, query: str, context: str) -> str:
    # Original generation logic
    pass
```

---

## 📊 Performance Optimization

### 1. Batch Processing

```python
def add_documents_batch(self, documents: List[Dict[str, Any]], batch_size: int = 100):
    """Add documents in batches to improve performance"""
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        self.collection.add(
            documents=[doc["content"] for doc in batch],
            metadatas=[doc.get("metadata", {}) for doc in batch],
            ids=[f"doc_{i + j}" for j in range(len(batch))]
        )
        print(f"Processed {i + len(batch)}/{len(documents)} documents")
```

### 2. Caching Mechanism

```python
from functools import lru_cache
import hashlib

class CachedRAGAgent(RAGAgent):
    """RAG Agent with caching support"""
    
    @lru_cache(maxsize=100)
    def cached_retrieve(self, query_hash: str, top_k: int) -> str:
        """Cache retrieval results"""
        # Need to serialize results here, actual implementation would be more complex
        return self.retrieve_documents(query, top_k)
    
    def retrieve_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Document retrieval with caching"""
        query_hash = hashlib.md5(query.encode()).hexdigest()
        cache_key = f"{query_hash}_{top_k}"
        
        # Try to get from cache
        # In actual implementation, you might need to use Redis or other caching systems
        return super().retrieve_documents(query, top_k)
```

---

## 🎯 Next Steps

After completing RAG Agent learning, we recommend:

1. **Deep dive into vector retrieval**: Learn more embedding models and retrieval strategies
2. **Explore other examples**: Try [Image Scoring Agent](./image-scoring.md)
3. **Learn complex architectures**: Move to [Complex Agent Examples](../02-complex-agents/README.md)
4. **Production deployment**: Read [Deployment Guide](../../05-deployment/README.md)

---

## 🔗 Related Resources

- **[ChromaDB Official Documentation](https://docs.trychroma.com/)**
- **[LangChain Document Loaders](https://python.langchain.com/docs/modules/data_connection/document_loaders/)**
- **[Google Embedding API](https://ai.google.dev/tutorials/get_started_with_embeddings)**
- **[RAG Best Practices](../../07-best-practices/README.md)**