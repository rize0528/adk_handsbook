# ADK Agent Implementation Handbook

> Complete Agent implementation process based on real sample libraries

## 📑 Table of Contents

1. [RAG Agent From Scratch Implementation](#-rag-agent-from-scratch-implementation)
2. [Customer Service Agent Implementation](#-customer-service-agent-implementation)
3. [Data Analysis Agent Implementation](#-data-analysis-agent-implementation)
4. [Multi-Agent Collaborative System Implementation](#-multi-agent-collaborative-system-implementation)
5. [Full-Stack Research Agent Implementation](#-full-stack-research-agent-implementation)

---

## 📚 RAG Agent From Scratch Implementation

### Step 1: Project Setup

```bash
# 1. Create project directory
mkdir my-rag-agent
cd my-rag-agent

# 2. Initialize Python project
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install google-adk google-cloud-aiplatform chromadb python-dotenv

# 4. Create project structure
mkdir -p rag_agent/{tools,shared_libraries}
mkdir -p {deployment,eval,tests}
touch rag_agent/__init__.py
touch rag_agent/agent.py
touch rag_agent/prompt.py
touch rag_agent/config.py
```

### Step 2: Core Configuration

```python
# rag_agent/config.py
import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional

class RAGConfig(BaseSettings):
    """RAG Agent Configuration"""
    
    # Google Cloud settings
    project_id: str = Field(default_factory=lambda: os.getenv("GOOGLE_CLOUD_PROJECT"))
    location: str = Field(default="us-central1")
    api_key: Optional[str] = Field(default_factory=lambda: os.getenv("GOOGLE_API_KEY"))
    
    # Model settings
    model_name: str = Field(default="gemini-2.5-flash")
    embedding_model: str = Field(default="text-embedding-004")
    temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8192)
    
    # RAG settings
    chunk_size: int = Field(default=1000)
    chunk_overlap: int = Field(default=200)
    retrieval_k: int = Field(default=5)
    similarity_threshold: float = Field(default=0.6)
    
    # Vector database settings
    vector_db_path: str = Field(default="./chroma_db")
    collection_name: str = Field(default="rag_knowledge_base")
    
    class Config:
        env_file = ".env"
        env_prefix = "RAG_"

config = RAGConfig()
```

### Step 3: Prompt Design

```python
# rag_agent/prompt.py

class RAGPrompts:
    """RAG Agent Prompt Templates"""
    
    SYSTEM_PROMPT = """
    You are a professional knowledge assistant specialized in answering questions based on provided documents.
    
    # Your Capabilities
    - Use retrieval tools to find relevant documents
    - Provide accurate answers based on document content  
    - Cite specific document sources
    - Acknowledge knowledge limitations
    
    # Working Principles
    1. Only answer based on retrieved document content
    2. If no relevant information is found in documents, state clearly
    3. Provide specific citations and source numbers
    4. Keep answers concise and helpful
    5. Distinguish between definitive information and speculative content
    
    # Response Format
    - Directly answer user questions
    - Quote relevant document snippets
    - Mark sources: [Document1], [Document2] etc
    - Provide additional explanations or warnings if needed
    """
    
    QUERY_WITH_CONTEXT_TEMPLATE = """
    Based on the following retrieved documents, answer the user question.
    
    Retrieved relevant documents:
    {context}
    
    User question: {query}
    
    Please provide an accurate answer based on the above documents. If there's insufficient information in the documents, state clearly.
    Remember to cite relevant document sources.
    """
    
    NO_CONTEXT_TEMPLATE = """
    User question: {query}
    
    Sorry, I couldn't find information relevant to your question in the knowledge base.
    
    I suggest you:
    1. Rephrase the question using different keywords
    2. Provide more background information
    3. Check if the question is within my knowledge scope
    
    If this is a new topic, the knowledge base may need updating.
    """
    
    @staticmethod
    def format_context(documents: List[Dict[str, Any]]) -> str:
        """Format document context"""
        if not documents:
            return "No relevant documents found."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            content = doc.get("content", "").strip()
            metadata = doc.get("metadata", {})
            source = metadata.get("source", "Unknown source")
            
            context_parts.append(f"""
Document {i} (Source: {source}):
{content}
""")
        
        return "\n".join(context_parts)
```

### Step 4: Vector Database Tools

```python
# rag_agent/tools/vector_store.py
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional
import logging
from ..config import config

logger = logging.getLogger(__name__)

class VectorStore:
    """Vector database manager"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_function = None
        self._initialize()
    
    def _initialize(self):
        """Initialize vector database"""
        try:
            # Setup embedding function
            self.embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
                api_key=config.api_key,
                model_name=f"models/{config.embedding_model}"
            )
            
            # Initialize Chroma client
            self.client = chromadb.PersistentClient(path=config.vector_db_path)
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection(
                    name=config.collection_name,
                    embedding_function=self.embedding_function
                )
                logger.info(f"Loaded existing collection: {config.collection_name}")
            except ValueError:
                self.collection = self.client.create_collection(
                    name=config.collection_name,
                    embedding_function=self.embedding_function
                )
                logger.info(f"Created new collection: {config.collection_name}")
                
        except Exception as e:
            logger.error(f"Vector database initialization failed: {e}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """Add documents to vector database"""
        if not documents:
            return
        
        try:
            texts = [doc["content"] for doc in documents]
            metadatas = [doc.get("metadata", {}) for doc in documents]
            ids = [f"doc_{i}_{hash(doc['content'])}" for i, doc in enumerate(documents)]
            
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully added {len(documents)} documents to vector database")
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise
    
    def query(
        self, 
        query_text: str, 
        n_results: int = None,
        where: Dict = None
    ) -> List[Dict[str, Any]]:
        """Query relevant documents"""
        
        n_results = n_results or config.retrieval_k
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where
            )
            
            # Convert result format
            documents = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    # Check similarity threshold
                    distance = results["distances"][0][i] if results["distances"][0] else 0
                    similarity = 1 - distance  # Convert distance to similarity
                    
                    if similarity >= config.similarity_threshold:
                        documents.append({
                            "content": doc,
                            "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                            "similarity": similarity,
                            "distance": distance
                        })
            
            logger.info(f"Query returned {len(documents)} relevant documents")
            return documents
            
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []
    
    def delete_collection(self) -> None:
        """Delete collection (reset database)"""
        try:
            self.client.delete_collection(name=config.collection_name)
            logger.info(f"Deleted collection: {config.collection_name}")
        except Exception as e:
            logger.error(f"Failed to delete collection: {e}")
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection information"""
        try:
            count = self.collection.count()
            return {
                "name": config.collection_name,
                "document_count": count,
                "embedding_model": config.embedding_model
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            return {}

# Global vector database instance
vector_store = VectorStore()
```

### Step 5: RAG Tools Implementation

```python
# rag_agent/tools/rag_tools.py
from google.adk.tools import ToolContext
from typing import Dict, List, Any
from .vector_store import vector_store
from ..prompt import RAGPrompts
import logging

logger = logging.getLogger(__name__)

def search_knowledge_base(
    query: str,
    max_results: int = 5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Search knowledge base tool
    
    Args:
        query: Search query text
        max_results: Maximum number of results to return
        tool_context: ADK tool context
        
    Returns:
        Dictionary containing search results
    """
    
    try:
        # Input validation
        if not query or not query.strip():
            return {
                "status": "error",
                "error": "Query content cannot be empty"
            }
        
        query = query.strip()
        
        if max_results <= 0 or max_results > 20:
            max_results = 5
        
        # Execute vector retrieval
        documents = vector_store.query(query, n_results=max_results)
        
        # Record to session state
        tool_context.state["last_search"] = {
            "query": query,
            "results_count": len(documents),
            "timestamp": time.time()
        }
        
        # Format results
        if documents:
            formatted_docs = []
            for i, doc in enumerate(documents, 1):
                formatted_docs.append({
                    "index": i,
                    "content": doc["content"],
                    "source": doc["metadata"].get("source", "Unknown"),
                    "similarity": round(doc["similarity"], 3)
                })
            
            return {
                "status": "success",
                "documents": formatted_docs,
                "query": query,
                "total_found": len(documents)
            }
        else:
            return {
                "status": "no_results",
                "message": "No relevant documents found",
                "query": query
            }
            
    except Exception as e:
        logger.error(f"Knowledge base search failed: {e}")
        return {
            "status": "error",
            "error": f"Error occurred during search: {str(e)}"
        }

def add_document_to_knowledge_base(
    content: str,
    title: str = None,
    source: str = None,
    category: str = None,
    tool_context: ToolContext
) -> Dict[str, str]:
    """Add document to knowledge base tool
    
    Args:
        content: Document content
        title: Document title
        source: Document source
        category: Document category
        tool_context: ADK tool context
        
    Returns:
        Addition result
    """
    
    try:
        # Input validation
        if not content or not content.strip():
            return {
                "status": "error", 
                "error": "Document content cannot be empty"
            }
        
        content = content.strip()
        
        if len(content) < 50:
            return {
                "status": "error",
                "error": "Document content too short, at least 50 characters required"
            }
        
        # Prepare document data
        document = {
            "content": content,
            "metadata": {
                "title": title or "Untitled document",
                "source": source or "Manual addition",
                "category": category or "General",
                "added_at": datetime.now().isoformat(),
                "length": len(content)
            }
        }
        
        # Add to vector database
        vector_store.add_documents([document])
        
        # Update statistics
        if "documents_added" not in tool_context.state:
            tool_context.state["documents_added"] = 0
        tool_context.state["documents_added"] += 1
        
        return {
            "status": "success",
            "message": f"Successfully added document: {document['metadata']['title']}"
        }
        
    except Exception as e:
        logger.error(f"Failed to add document: {e}")
        return {
            "status": "error", 
            "error": f"Error occurred when adding document: {str(e)}"
        }

def get_knowledge_base_stats(tool_context: ToolContext) -> Dict[str, Any]:
    """Get knowledge base statistics tool"""
    
    try:
        # Get vector database statistics
        collection_info = vector_store.get_collection_info()
        
        # Get session statistics
        session_stats = {
            "searches_performed": len(tool_context.state.get("search_history", [])),
            "documents_added": tool_context.state.get("documents_added", 0),
            "last_search": tool_context.state.get("last_search", {})
        }
        
        return {
            "status": "success",
            "database_info": collection_info,
            "session_stats": session_stats
        }
        
    except Exception as e:
        logger.error(f"Failed to get statistics: {e}")
        return {
            "status": "error",
            "error": f"Error occurred when getting statistics: {str(e)}"
        }

# Document processing tools
def process_uploaded_file(
    file_path: str,
    file_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Process uploaded file tool"""
    
    try:
        from .document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        
        # Process based on file type
        if file_type.lower() == "pdf":
            documents = processor.process_pdf(file_path)
        elif file_type.lower() in ["txt", "text"]:
            documents = processor.process_text_file(file_path)
        elif file_type.lower() in ["docx", "doc"]:
            documents = processor.process_word_document(file_path)
        else:
            return {
                "status": "error",
                "error": f"Unsupported file type: {file_type}"
            }
        
        # Add to knowledge base
        if documents:
            vector_store.add_documents(documents)
            
            # Update statistics
            docs_added = tool_context.state.get("documents_added", 0)
            tool_context.state["documents_added"] = docs_added + len(documents)
            
            return {
                "status": "success",
                "processed_documents": len(documents),
                "file_path": file_path,
                "file_type": file_type
            }
        else:
            return {
                "status": "warning",
                "message": "File processing completed, but no valid content extracted"
            }
            
    except Exception as e:
        logger.error(f"File processing failed: {e}")
        return {
            "status": "error",
            "error": f"Error occurred during file processing: {str(e)}"
        }
```

### Step 6: Main Agent Implementation

```python
# rag_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from google.genai import types
from .prompt import RAGPrompts
from .tools.rag_tools import (
    search_knowledge_base,
    add_document_to_knowledge_base,
    get_knowledge_base_stats,
    process_uploaded_file
)
from .config import config
import logging

logger = logging.getLogger(__name__)

def create_rag_agent() -> Agent:
    """Create RAG Agent"""
    
    # Tool list
    tools = [
        search_knowledge_base,
        add_document_to_knowledge_base,
        get_knowledge_base_stats,
        process_uploaded_file,
    ]
    
    # Create Agent
    agent = Agent(
        model=config.model_name,
        name="rag_knowledge_assistant",
        description="Knowledge base Q&A assistant that can retrieve relevant documents and provide accurate answers",
        instruction=RAGPrompts.SYSTEM_PROMPT,
        tools=tools,
        
        # Generation configuration
        generate_content_config=types.GenerateContentConfig(
            temperature=config.temperature,
            max_output_tokens=config.max_tokens,
            top_p=0.8,
            top_k=40,
        ),
        
        # Callback functions
        before_agent_callback=initialize_rag_session,
        after_agent_callback=process_rag_response,
    )
    
    return agent

def initialize_rag_session(callback_context):
    """Initialize RAG session"""
    
    if "rag_session_initialized" not in callback_context.state:
        # Setup session state
        callback_context.state.update({
            "rag_session_initialized": True,
            "session_start_time": time.time(),
            "search_history": [],
            "documents_added": 0,
            "total_queries": 0
        })
        
        logger.info("RAG session initialized")

def process_rag_response(callback_context, agent_response):
    """Process RAG response"""
    
    # Increment query count
    callback_context.state["total_queries"] += 1
    
    # Record response time
    session_start = callback_context.state.get("session_start_time", time.time())
    session_duration = time.time() - session_start
    
    # Add session statistics to response
    stats_footer = f"""

---
*Session Statistics: Queries {callback_context.state['total_queries']} | Session Duration {session_duration:.1f}s*
"""
    
    return agent_response + stats_footer

# Create global Agent instance
rag_agent = create_rag_agent()

def query_rag_agent(question: str, context: Dict = None) -> str:
    """Convenience function to query RAG Agent"""
    
    try:
        # This needs to be adjusted according to actual ADK API
        response = rag_agent.run(question, context=context or {})
        return response
        
    except Exception as e:
        logger.error(f"RAG Agent query failed: {e}")
        return f"Sorry, an error occurred during query: {str(e)}"

if __name__ == "__main__":
    # Test Agent
    test_question = "What is machine learning?"
    response = query_rag_agent(test_question)
    print(f"Question: {test_question}")
    print(f"Answer: {response}")
```

### Step 7: Document Processor

```python
# rag_agent/tools/document_processor.py
import os
from typing import List, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Document processor"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process_text_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Process plain text file"""
        
        try:
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'gbk', 'cp1252']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                raise ValueError("Unable to read file, tried all encodings")
            
            # Chunk processing
            chunks = self._chunk_text(content)
            
            # Create document objects
            documents = []
            file_name = Path(file_path).name
            
            for i, chunk in enumerate(chunks):
                if chunk.strip():  # Skip empty chunks
                    documents.append({
                        "content": chunk.strip(),
                        "metadata": {
                            "source": file_name,
                            "file_path": file_path,
                            "chunk_index": i,
                            "chunk_count": len(chunks),
                            "file_type": "text"
                        }
                    })
            
            logger.info(f"Processed text file: {file_name}, generated {len(documents)} document chunks")
            return documents
            
        except Exception as e:
            logger.error(f"Failed to process text file: {e}")
            return []
    
    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Process PDF file"""
        
        try:
            import PyPDF2
            
            documents = []
            file_name = Path(file_path).name
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    
                    if text.strip():
                        # Chunk process page content
                        chunks = self._chunk_text(text)
                        
                        for chunk_idx, chunk in enumerate(chunks):
                            if chunk.strip():
                                documents.append({
                                    "content": chunk.strip(),
                                    "metadata": {
                                        "source": file_name,
                                        "file_path": file_path,
                                        "page_number": page_num + 1,
                                        "chunk_index": chunk_idx,
                                        "file_type": "pdf"
                                    }
                                })
            
            logger.info(f"Processed PDF file: {file_name}, generated {len(documents)} document chunks")
            return documents
            
        except ImportError:
            logger.error("Need to install PyPDF2: pip install PyPDF2")
            return []
        except Exception as e:
            logger.error(f"Failed to process PDF file: {e}")
            return []
    
    def process_word_document(self, file_path: str) -> List[Dict[str, Any]]:
        """Process Word document"""
        
        try:
            import docx
            
            doc = docx.Document(file_path)
            
            # Extract all paragraphs
            full_text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    full_text.append(paragraph.text.strip())
            
            content = "\n".join(full_text)
            
            # Chunk processing
            chunks = self._chunk_text(content)
            
            # Create document objects
            documents = []
            file_name = Path(file_path).name
            
            for i, chunk in enumerate(chunks):
                if chunk.strip():
                    documents.append({
                        "content": chunk.strip(),
                        "metadata": {
                            "source": file_name,
                            "file_path": file_path,
                            "chunk_index": i,
                            "chunk_count": len(chunks),
                            "file_type": "docx"
                        }
                    })
            
            logger.info(f"Processed Word document: {file_name}, generated {len(documents)} document chunks")
            return documents
            
        except ImportError:
            logger.error("Need to install python-docx: pip install python-docx")
            return []
        except Exception as e:
            logger.error(f"Failed to process Word document: {e}")
            return []
    
    def _chunk_text(self, text: str) -> List[str]:
        """Chunk text"""
        
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # If not the last chunk, try to split at periods, line breaks, etc.
            if end < len(text):
                # Find suitable split point
                split_chars = ['\n\n', '\n', '。', '！', '？', '.', '!', '?']
                best_split = end
                
                for split_char in split_chars:
                    last_occurrence = text.rfind(split_char, start, end)
                    if last_occurrence > start:
                        best_split = last_occurrence + len(split_char)
                        break
                
                chunk = text[start:best_split].strip()
            else:
                chunk = text[start:].strip()
            
            if chunk:
                chunks.append(chunk)
            
            # Set start position for next chunk (considering overlap)
            if end < len(text):
                start = max(start + 1, best_split - self.chunk_overlap)
            else:
                break
        
        return chunks

    def process_batch_files(self, directory_path: str) -> List[Dict[str, Any]]:
        """Batch process files in directory"""
        
        supported_extensions = {'.txt', '.pdf', '.docx', '.doc'}
        all_documents = []
        
        directory = Path(directory_path)
        
        for file_path in directory.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    if file_path.suffix.lower() == '.pdf':
                        docs = self.process_pdf(str(file_path))
                    elif file_path.suffix.lower() in ['.docx', '.doc']:
                        docs = self.process_word_document(str(file_path))
                    else:
                        docs = self.process_text_file(str(file_path))
                    
                    all_documents.extend(docs)
                    
                except Exception as e:
                    logger.error(f"Failed to process file {file_path}: {e}")
        
        logger.info(f"Batch processing complete: processed {len(all_documents)} document chunks")
        return all_documents
```

### Step 8: Testing & Evaluation

```python
# tests/test_rag_agent.py
import pytest
import tempfile
import os
from rag_agent.agent import rag_agent
from rag_agent.tools.vector_store import vector_store

class TestRAGAgent:
    """RAG Agent test class"""
    
    def setup_method(self):
        """Setup before test"""
        # Add test documents
        test_documents = [
            {
                "content": "Machine learning is a branch of artificial intelligence that enables computers to learn without explicit programming.",
                "metadata": {"source": "test_ml.txt", "category": "AI"}
            },
            {
                "content": "Deep learning is a subset of machine learning that uses multi-layer neural networks to learn complex patterns in data.",
                "metadata": {"source": "test_dl.txt", "category": "AI"}
            }
        ]
        
        vector_store.add_documents(test_documents)
    
    def test_knowledge_search(self):
        """Test knowledge search functionality"""
        # Mock tool context
        from unittest.mock import Mock
        tool_context = Mock()
        tool_context.state = {}
        
        # Test search
        from rag_agent.tools.rag_tools import search_knowledge_base
        result = search_knowledge_base("What is machine learning", tool_context=tool_context)
        
        assert result["status"] == "success"
        assert len(result["documents"]) > 0
        assert "machine learning" in result["documents"][0]["content"].lower()
    
    def test_document_addition(self):
        """Test document addition functionality"""
        from unittest.mock import Mock
        tool_context = Mock()
        tool_context.state = {}
        
        from rag_agent.tools.rag_tools import add_document_to_knowledge_base
        result = add_document_to_knowledge_base(
            content="This is a test document containing information about natural language processing.",
            title="Test Document",
            source="test",
            tool_context=tool_context
        )
        
        assert result["status"] == "success"
    
    def test_agent_response(self):
        """Test Agent complete response"""
        # This needs to be adjusted according to actual ADK API
        pass
    
    def teardown_method(self):
        """Cleanup after test"""
        # Clean test data
        try:
            vector_store.delete_collection()
        except:
            pass

# eval/test_eval.py
import json
from rag_agent.agent import query_rag_agent

def test_rag_evaluation():
    """RAG Agent evaluation test"""
    
    # Load evaluation data
    with open("eval/data/rag_test_data.json", "r") as f:
        test_data = json.load(f)
    
    results = []
    
    for test_case in test_data["test_cases"]:
        question = test_case["question"]
        expected_keywords = test_case["expected_keywords"]
        
        # Get Agent response
        response = query_rag_agent(question)
        
        # Simple keyword checking
        keyword_matches = sum(1 for keyword in expected_keywords if keyword in response)
        score = keyword_matches / len(expected_keywords)
        
        results.append({
            "question": question,
            "response": response,
            "score": score,
            "keyword_matches": keyword_matches,
            "total_keywords": len(expected_keywords)
        })
    
    # Calculate average score
    average_score = sum(r["score"] for r in results) / len(results)
    
    print(f"Evaluation complete: Average score {average_score:.2f}")
    print(f"Test cases: {len(results)}")
    
    return results

if __name__ == "__main__":
    results = test_rag_evaluation()
```

### Step 9: Deployment Configuration

```python
# deployment/deploy.py
import os
from absl import app, flags
import vertexai
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp
from rag_agent.agent import rag_agent

FLAGS = flags.FLAGS
flags.DEFINE_string("project_id", None, "Google Cloud Project ID")
flags.DEFINE_string("location", "us-central1", "Deployment region")
flags.DEFINE_bool("create", False, "Create Agent")
flags.DEFINE_bool("delete", False, "Delete Agent")
flags.DEFINE_string("agent_id", None, "Agent ID")

def deploy_rag_agent():
    """Deploy RAG Agent to Vertex AI"""
    
    # Initialize Vertex AI
    vertexai.init(
        project=FLAGS.project_id,
        location=FLAGS.location
    )
    
    # Create ADK application
    adk_app = AdkApp(
        agent=rag_agent,
        enable_tracing=True
    )
    
    # Deploy to Agent Engines
    remote_agent = agent_engines.create(
        adk_app,
        display_name="RAG Knowledge Assistant",
        description="Intelligent Q&A assistant based on knowledge base",
        requirements=[
            "google-adk>=1.0.0",
            "google-cloud-aiplatform[agent_engines]>=1.93.0",
            "chromadb>=0.4.0",
            "python-dotenv>=1.0.0",
        ],
        extra_packages=["./rag_agent"],
    )
    
    print(f"RAG Agent deployed successfully!")
    print(f"Resource Name: {remote_agent.resource_name}")
    print(f"Agent ID: {remote_agent.name}")
    
    return remote_agent

def delete_rag_agent():
    """Delete deployed RAG Agent"""
    
    if not FLAGS.agent_id:
        print("Please provide --agent_id parameter")
        return
    
    vertexai.init(
        project=FLAGS.project_id,
        location=FLAGS.location
    )
    
    agent_engines.delete(name=FLAGS.agent_id)
    print(f"Deleted Agent: {FLAGS.agent_id}")

def main(argv):
    """Main function"""
    
    if not FLAGS.project_id:
        FLAGS.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    if not FLAGS.project_id:
        print("Please set GOOGLE_CLOUD_PROJECT environment variable or use --project_id parameter")
        return
    
    if FLAGS.create:
        deploy_rag_agent()
    elif FLAGS.delete:
        delete_rag_agent()
    else:
        print("Please use --create or --delete parameter")

if __name__ == "__main__":
    app.run(main)
```

## Conclusion

This RAG Agent implementation demonstrates:

1. **Complete project structure**: From configuration management to tool implementation
2. **Vector database integration**: Using ChromaDB for document storage and retrieval
3. **Document processing**: Supporting multiple file formats
4. **Error handling**: Complete exception handling and logging
5. **Testing & evaluation**: Including unit tests and performance evaluation
6. **Deployment readiness**: Configuration that can be directly deployed to Vertex AI

Through this implementation guide, developers can:
- Understand the complete ADK development process
- Learn best practice patterns
- Quickly build their own RAG systems
- Extend to other types of Agents

The next section will demonstrate complete implementation of a customer service Agent, showcasing more complex multi-tool integration patterns.