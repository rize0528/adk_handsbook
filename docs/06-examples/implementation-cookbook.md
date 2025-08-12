# ADK Agent 實作指南書

> 基於真實範例程式庫的完整 Agent 實作流程

## 📑 目錄

1. [RAG Agent 從零實作](#-rag-agent-從零實作)
2. [客戶服務 Agent 實作](#-客戶服務-agent-實作)
3. [數據分析 Agent 實作](#-數據分析-agent-實作)
4. [多 Agent 協作系統實作](#-多-agent-協作系統實作)
5. [全端研究 Agent 實作](#-全端研究-agent-實作)

---

## 📚 RAG Agent 從零實作

### 第一步：專案設置

```bash
# 1. 創建專案目錄
mkdir my-rag-agent
cd my-rag-agent

# 2. 初始化 Python 專案
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安裝依賴
pip install google-adk google-cloud-aiplatform chromadb python-dotenv

# 4. 創建專案結構
mkdir -p rag_agent/{tools,shared_libraries}
mkdir -p {deployment,eval,tests}
touch rag_agent/__init__.py
touch rag_agent/agent.py
touch rag_agent/prompt.py
touch rag_agent/config.py
```

### 第二步：核心配置

```python
# rag_agent/config.py
import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional

class RAGConfig(BaseSettings):
    """RAG Agent 配置"""
    
    # Google Cloud 設定
    project_id: str = Field(default_factory=lambda: os.getenv("GOOGLE_CLOUD_PROJECT"))
    location: str = Field(default="us-central1")
    api_key: Optional[str] = Field(default_factory=lambda: os.getenv("GOOGLE_API_KEY"))
    
    # 模型設定
    model_name: str = Field(default="gemini-2.5-flash")
    embedding_model: str = Field(default="text-embedding-004")
    temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8192)
    
    # RAG 設定
    chunk_size: int = Field(default=1000)
    chunk_overlap: int = Field(default=200)
    retrieval_k: int = Field(default=5)
    similarity_threshold: float = Field(default=0.6)
    
    # 向量資料庫設定
    vector_db_path: str = Field(default="./chroma_db")
    collection_name: str = Field(default="rag_knowledge_base")
    
    class Config:
        env_file = ".env"
        env_prefix = "RAG_"

config = RAGConfig()
```

### 第三步：Prompt 設計

```python
# rag_agent/prompt.py

class RAGPrompts:
    """RAG Agent Prompt 範本"""
    
    SYSTEM_PROMPT = """
    你是一個專業的知識助手，專門基於提供的文檔回答問題。
    
    # 你的能力
    - 使用檢索工具找到相關文檔
    - 基於文檔內容提供準確回答  
    - 引用具體的文檔來源
    - 承認知識的限制
    
    # 工作原則
    1. 僅基於檢索到的文檔內容回答
    2. 如果文檔中沒有相關資訊，明確說明
    3. 提供具體的引用和來源編號
    4. 保持回答簡潔且有幫助
    5. 區分確定性資訊和推測性內容
    
    # 回答格式
    - 直接回答用戶問題
    - 引用相關文檔片段
    - 標註來源：[文檔1], [文檔2] 等
    - 如果需要，提供額外說明或警告
    """
    
    QUERY_WITH_CONTEXT_TEMPLATE = """
    基於以下檢索到的文檔，回答用戶問題。
    
    檢索到的相關文檔：
    {context}
    
    用戶問題：{query}
    
    請根據上述文檔提供準確回答。如果文檔中沒有足夠資訊，請明確說明。
    記得引用相關文檔來源。
    """
    
    NO_CONTEXT_TEMPLATE = """
    用戶問題：{query}
    
    抱歉，我在知識庫中沒有找到與您問題相關的資訊。
    
    建議您：
    1. 重新表述問題，使用不同的關鍵詞
    2. 提供更多背景資訊
    3. 檢查問題是否在我的知識範圍內
    
    如果這是新主題，可能需要更新知識庫。
    """
    
    @staticmethod
    def format_context(documents: List[Dict[str, Any]]) -> str:
        """格式化文檔上下文"""
        if not documents:
            return "未找到相關文檔。"
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            content = doc.get("content", "").strip()
            metadata = doc.get("metadata", {})
            source = metadata.get("source", "未知來源")
            
            context_parts.append(f"""
文檔 {i} (來源: {source}):
{content}
""")
        
        return "\n".join(context_parts)
```

### 第四步：向量資料庫工具

```python
# rag_agent/tools/vector_store.py
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional
import logging
from ..config import config

logger = logging.getLogger(__name__)

class VectorStore:
    """向量資料庫管理器"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_function = None
        self._initialize()
    
    def _initialize(self):
        """初始化向量資料庫"""
        try:
            # 設置嵌入函數
            self.embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
                api_key=config.api_key,
                model_name=f"models/{config.embedding_model}"
            )
            
            # 初始化 Chroma 客戶端
            self.client = chromadb.PersistentClient(path=config.vector_db_path)
            
            # 獲取或創建集合
            try:
                self.collection = self.client.get_collection(
                    name=config.collection_name,
                    embedding_function=self.embedding_function
                )
                logger.info(f"載入現有集合: {config.collection_name}")
            except ValueError:
                self.collection = self.client.create_collection(
                    name=config.collection_name,
                    embedding_function=self.embedding_function
                )
                logger.info(f"創建新集合: {config.collection_name}")
                
        except Exception as e:
            logger.error(f"向量資料庫初始化失敗: {e}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """添加文檔到向量資料庫"""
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
            
            logger.info(f"成功添加 {len(documents)} 個文檔到向量資料庫")
            
        except Exception as e:
            logger.error(f"添加文檔失敗: {e}")
            raise
    
    def query(
        self, 
        query_text: str, 
        n_results: int = None,
        where: Dict = None
    ) -> List[Dict[str, Any]]:
        """查詢相關文檔"""
        
        n_results = n_results or config.retrieval_k
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where
            )
            
            # 轉換結果格式
            documents = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    # 檢查相似度閾值
                    distance = results["distances"][0][i] if results["distances"][0] else 0
                    similarity = 1 - distance  # 距離轉相似度
                    
                    if similarity >= config.similarity_threshold:
                        documents.append({
                            "content": doc,
                            "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                            "similarity": similarity,
                            "distance": distance
                        })
            
            logger.info(f"查詢返回 {len(documents)} 個相關文檔")
            return documents
            
        except Exception as e:
            logger.error(f"查詢失敗: {e}")
            return []
    
    def delete_collection(self) -> None:
        """刪除集合（重置資料庫）"""
        try:
            self.client.delete_collection(name=config.collection_name)
            logger.info(f"已刪除集合: {config.collection_name}")
        except Exception as e:
            logger.error(f"刪除集合失敗: {e}")
    
    def get_collection_info(self) -> Dict[str, Any]:
        """獲取集合資訊"""
        try:
            count = self.collection.count()
            return {
                "name": config.collection_name,
                "document_count": count,
                "embedding_model": config.embedding_model
            }
        except Exception as e:
            logger.error(f"獲取集合資訊失敗: {e}")
            return {}

# 全域向量資料庫實例
vector_store = VectorStore()
```

### 第五步：RAG 工具實作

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
    """搜尋知識庫工具
    
    Args:
        query: 搜尋查詢文字
        max_results: 最大返回結果數量
        tool_context: ADK 工具上下文
        
    Returns:
        包含搜尋結果的字典
    """
    
    try:
        # 輸入驗證
        if not query or not query.strip():
            return {
                "status": "error",
                "error": "查詢內容不能為空"
            }
        
        query = query.strip()
        
        if max_results <= 0 or max_results > 20:
            max_results = 5
        
        # 執行向量檢索
        documents = vector_store.query(query, n_results=max_results)
        
        # 記錄到會話狀態
        tool_context.state["last_search"] = {
            "query": query,
            "results_count": len(documents),
            "timestamp": time.time()
        }
        
        # 格式化結果
        if documents:
            formatted_docs = []
            for i, doc in enumerate(documents, 1):
                formatted_docs.append({
                    "index": i,
                    "content": doc["content"],
                    "source": doc["metadata"].get("source", "未知"),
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
                "message": "未找到相關文檔",
                "query": query
            }
            
    except Exception as e:
        logger.error(f"知識庫搜尋失敗: {e}")
        return {
            "status": "error",
            "error": f"搜尋過程中發生錯誤: {str(e)}"
        }

def add_document_to_knowledge_base(
    content: str,
    title: str = None,
    source: str = None,
    category: str = None,
    tool_context: ToolContext
) -> Dict[str, str]:
    """添加文檔到知識庫工具
    
    Args:
        content: 文檔內容
        title: 文檔標題
        source: 文檔來源
        category: 文檔類別
        tool_context: ADK 工具上下文
        
    Returns:
        添加結果
    """
    
    try:
        # 輸入驗證
        if not content or not content.strip():
            return {
                "status": "error", 
                "error": "文檔內容不能為空"
            }
        
        content = content.strip()
        
        if len(content) < 50:
            return {
                "status": "error",
                "error": "文檔內容太短，至少需要50個字符"
            }
        
        # 準備文檔數據
        document = {
            "content": content,
            "metadata": {
                "title": title or "未命名文檔",
                "source": source or "手動添加",
                "category": category or "一般",
                "added_at": datetime.now().isoformat(),
                "length": len(content)
            }
        }
        
        # 添加到向量資料庫
        vector_store.add_documents([document])
        
        # 更新統計
        if "documents_added" not in tool_context.state:
            tool_context.state["documents_added"] = 0
        tool_context.state["documents_added"] += 1
        
        return {
            "status": "success",
            "message": f"成功添加文檔: {document['metadata']['title']}"
        }
        
    except Exception as e:
        logger.error(f"添加文檔失敗: {e}")
        return {
            "status": "error", 
            "error": f"添加文檔時發生錯誤: {str(e)}"
        }

def get_knowledge_base_stats(tool_context: ToolContext) -> Dict[str, Any]:
    """獲取知識庫統計資訊工具"""
    
    try:
        # 獲取向量資料庫統計
        collection_info = vector_store.get_collection_info()
        
        # 獲取會話統計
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
        logger.error(f"獲取統計失敗: {e}")
        return {
            "status": "error",
            "error": f"獲取統計時發生錯誤: {str(e)}"
        }

# 文檔處理工具
def process_uploaded_file(
    file_path: str,
    file_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """處理上傳的文件工具"""
    
    try:
        from .document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        
        # 根據文件類型處理
        if file_type.lower() == "pdf":
            documents = processor.process_pdf(file_path)
        elif file_type.lower() in ["txt", "text"]:
            documents = processor.process_text_file(file_path)
        elif file_type.lower() in ["docx", "doc"]:
            documents = processor.process_word_document(file_path)
        else:
            return {
                "status": "error",
                "error": f"不支援的文件類型: {file_type}"
            }
        
        # 添加到知識庫
        if documents:
            vector_store.add_documents(documents)
            
            # 更新統計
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
                "message": "文件處理完成，但未提取到有效內容"
            }
            
    except Exception as e:
        logger.error(f"文件處理失敗: {e}")
        return {
            "status": "error",
            "error": f"文件處理時發生錯誤: {str(e)}"
        }
```

### 第六步：主 Agent 實作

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
    """創建 RAG Agent"""
    
    # 工具列表
    tools = [
        search_knowledge_base,
        add_document_to_knowledge_base,
        get_knowledge_base_stats,
        process_uploaded_file,
    ]
    
    # 創建 Agent
    agent = Agent(
        model=config.model_name,
        name="rag_knowledge_assistant",
        description="基於知識庫的問答助手，能夠檢索相關文檔並提供準確回答",
        instruction=RAGPrompts.SYSTEM_PROMPT,
        tools=tools,
        
        # 生成配置
        generate_content_config=types.GenerateContentConfig(
            temperature=config.temperature,
            max_output_tokens=config.max_tokens,
            top_p=0.8,
            top_k=40,
        ),
        
        # 回調函數
        before_agent_callback=initialize_rag_session,
        after_agent_callback=process_rag_response,
    )
    
    return agent

def initialize_rag_session(callback_context):
    """初始化 RAG 會話"""
    
    if "rag_session_initialized" not in callback_context.state:
        # 設置會話狀態
        callback_context.state.update({
            "rag_session_initialized": True,
            "session_start_time": time.time(),
            "search_history": [],
            "documents_added": 0,
            "total_queries": 0
        })
        
        logger.info("RAG 會話已初始化")

def process_rag_response(callback_context, agent_response):
    """處理 RAG 回應"""
    
    # 增加查詢計數
    callback_context.state["total_queries"] += 1
    
    # 記錄響應時間
    session_start = callback_context.state.get("session_start_time", time.time())
    session_duration = time.time() - session_start
    
    # 添加會話統計到回應
    stats_footer = f"""

---
*會話統計: 查詢次數 {callback_context.state['total_queries']} | 會話時長 {session_duration:.1f}秒*
"""
    
    return agent_response + stats_footer

# 創建全域 Agent 實例
rag_agent = create_rag_agent()

def query_rag_agent(question: str, context: Dict = None) -> str:
    """查詢 RAG Agent 的便捷函數"""
    
    try:
        # 這裡需要根據實際 ADK API 調整
        response = rag_agent.run(question, context=context or {})
        return response
        
    except Exception as e:
        logger.error(f"RAG Agent 查詢失敗: {e}")
        return f"抱歉，查詢過程中發生錯誤: {str(e)}"

if __name__ == "__main__":
    # 測試 Agent
    test_question = "什麼是機器學習？"
    response = query_rag_agent(test_question)
    print(f"問題: {test_question}")
    print(f"回答: {response}")
```

### 第七步：文檔處理器

```python
# rag_agent/tools/document_processor.py
import os
from typing import List, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """文檔處理器"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process_text_file(self, file_path: str) -> List[Dict[str, Any]]:
        """處理純文字文件"""
        
        try:
            # 嘗試多種編碼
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
                raise ValueError("無法讀取文件，嘗試了所有編碼")
            
            # 分塊處理
            chunks = self._chunk_text(content)
            
            # 創建文檔對象
            documents = []
            file_name = Path(file_path).name
            
            for i, chunk in enumerate(chunks):
                if chunk.strip():  # 跳過空塊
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
            
            logger.info(f"處理文字文件: {file_name}, 生成 {len(documents)} 個文檔塊")
            return documents
            
        except Exception as e:
            logger.error(f"處理文字文件失敗: {e}")
            return []
    
    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """處理 PDF 文件"""
        
        try:
            import PyPDF2
            
            documents = []
            file_name = Path(file_path).name
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    
                    if text.strip():
                        # 分塊處理頁面內容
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
            
            logger.info(f"處理 PDF 文件: {file_name}, 生成 {len(documents)} 個文檔塊")
            return documents
            
        except ImportError:
            logger.error("需要安裝 PyPDF2: pip install PyPDF2")
            return []
        except Exception as e:
            logger.error(f"處理 PDF 文件失敗: {e}")
            return []
    
    def process_word_document(self, file_path: str) -> List[Dict[str, Any]]:
        """處理 Word 文檔"""
        
        try:
            import docx
            
            doc = docx.Document(file_path)
            
            # 提取所有段落
            full_text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    full_text.append(paragraph.text.strip())
            
            content = "\n".join(full_text)
            
            # 分塊處理
            chunks = self._chunk_text(content)
            
            # 創建文檔對象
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
            
            logger.info(f"處理 Word 文檔: {file_name}, 生成 {len(documents)} 個文檔塊")
            return documents
            
        except ImportError:
            logger.error("需要安裝 python-docx: pip install python-docx")
            return []
        except Exception as e:
            logger.error(f"處理 Word 文檔失敗: {e}")
            return []
    
    def _chunk_text(self, text: str) -> List[str]:
        """將文本分塊"""
        
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # 如果不是最後一塊，嘗試在句號、換行符等處分割
            if end < len(text):
                # 尋找合適的分割點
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
            
            # 設置下一塊的開始位置（考慮重疊）
            if end < len(text):
                start = max(start + 1, best_split - self.chunk_overlap)
            else:
                break
        
        return chunks

    def process_batch_files(self, directory_path: str) -> List[Dict[str, Any]]:
        """批次處理目錄中的文件"""
        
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
                    logger.error(f"處理文件失敗 {file_path}: {e}")
        
        logger.info(f"批次處理完成: 處理 {len(all_documents)} 個文檔塊")
        return all_documents
```

### 第八步：測試與評估

```python
# tests/test_rag_agent.py
import pytest
import tempfile
import os
from rag_agent.agent import rag_agent
from rag_agent.tools.vector_store import vector_store

class TestRAGAgent:
    """RAG Agent 測試類別"""
    
    def setup_method(self):
        """測試前設置"""
        # 添加測試文檔
        test_documents = [
            {
                "content": "機器學習是人工智能的一個分支，它使電腦能夠在沒有明確程式設計的情況下學習。",
                "metadata": {"source": "test_ml.txt", "category": "AI"}
            },
            {
                "content": "深度學習是機器學習的一個子集，使用多層神經網路來學習數據的複雜模式。",
                "metadata": {"source": "test_dl.txt", "category": "AI"}
            }
        ]
        
        vector_store.add_documents(test_documents)
    
    def test_knowledge_search(self):
        """測試知識搜尋功能"""
        # 模擬工具上下文
        from unittest.mock import Mock
        tool_context = Mock()
        tool_context.state = {}
        
        # 測試搜尋
        from rag_agent.tools.rag_tools import search_knowledge_base
        result = search_knowledge_base("什麼是機器學習", tool_context=tool_context)
        
        assert result["status"] == "success"
        assert len(result["documents"]) > 0
        assert "機器學習" in result["documents"][0]["content"]
    
    def test_document_addition(self):
        """測試文檔添加功能"""
        from unittest.mock import Mock
        tool_context = Mock()
        tool_context.state = {}
        
        from rag_agent.tools.rag_tools import add_document_to_knowledge_base
        result = add_document_to_knowledge_base(
            content="這是一個測試文檔，包含了關於自然語言處理的資訊。",
            title="測試文檔",
            source="test",
            tool_context=tool_context
        )
        
        assert result["status"] == "success"
    
    def test_agent_response(self):
        """測試 Agent 完整回應"""
        # 這裡需要根據實際 ADK API 調整測試方法
        pass
    
    def teardown_method(self):
        """測試後清理"""
        # 清理測試數據
        try:
            vector_store.delete_collection()
        except:
            pass

# eval/test_eval.py
import json
from rag_agent.agent import query_rag_agent

def test_rag_evaluation():
    """RAG Agent 評估測試"""
    
    # 載入評估數據
    with open("eval/data/rag_test_data.json", "r") as f:
        test_data = json.load(f)
    
    results = []
    
    for test_case in test_data["test_cases"]:
        question = test_case["question"]
        expected_keywords = test_case["expected_keywords"]
        
        # 獲取 Agent 回應
        response = query_rag_agent(question)
        
        # 簡單的關鍵詞檢查
        keyword_matches = sum(1 for keyword in expected_keywords if keyword in response)
        score = keyword_matches / len(expected_keywords)
        
        results.append({
            "question": question,
            "response": response,
            "score": score,
            "keyword_matches": keyword_matches,
            "total_keywords": len(expected_keywords)
        })
    
    # 計算平均分數
    average_score = sum(r["score"] for r in results) / len(results)
    
    print(f"評估完成: 平均分數 {average_score:.2f}")
    print(f"測試案例數: {len(results)}")
    
    return results

if __name__ == "__main__":
    results = test_rag_evaluation()
```

### 第九步：部署配置

```python
# deployment/deploy.py
import os
from absl import app, flags
import vertexai
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp
from rag_agent.agent import rag_agent

FLAGS = flags.FLAGS
flags.DEFINE_string("project_id", None, "Google Cloud 專案 ID")
flags.DEFINE_string("location", "us-central1", "部署區域")
flags.DEFINE_bool("create", False, "創建 Agent")
flags.DEFINE_bool("delete", False, "刪除 Agent")
flags.DEFINE_string("agent_id", None, "Agent ID")

def deploy_rag_agent():
    """部署 RAG Agent 到 Vertex AI"""
    
    # 初始化 Vertex AI
    vertexai.init(
        project=FLAGS.project_id,
        location=FLAGS.location
    )
    
    # 創建 ADK 應用
    adk_app = AdkApp(
        agent=rag_agent,
        enable_tracing=True
    )
    
    # 部署到 Agent Engines
    remote_agent = agent_engines.create(
        adk_app,
        display_name="RAG Knowledge Assistant",
        description="基於知識庫的智能問答助手",
        requirements=[
            "google-adk>=1.0.0",
            "google-cloud-aiplatform[agent_engines]>=1.93.0",
            "chromadb>=0.4.0",
            "python-dotenv>=1.0.0",
        ],
        extra_packages=["./rag_agent"],
    )
    
    print(f"RAG Agent 部署成功!")
    print(f"Resource Name: {remote_agent.resource_name}")
    print(f"Agent ID: {remote_agent.name}")
    
    return remote_agent

def delete_rag_agent():
    """刪除已部署的 RAG Agent"""
    
    if not FLAGS.agent_id:
        print("請提供 --agent_id 參數")
        return
    
    vertexai.init(
        project=FLAGS.project_id,
        location=FLAGS.location
    )
    
    agent_engines.delete(name=FLAGS.agent_id)
    print(f"已刪除 Agent: {FLAGS.agent_id}")

def main(argv):
    """主函數"""
    
    if not FLAGS.project_id:
        FLAGS.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    if not FLAGS.project_id:
        print("請設置 GOOGLE_CLOUD_PROJECT 環境變數或使用 --project_id 參數")
        return
    
    if FLAGS.create:
        deploy_rag_agent()
    elif FLAGS.delete:
        delete_rag_agent()
    else:
        print("請使用 --create 或 --delete 參數")

if __name__ == "__main__":
    app.run(main)
```

## 結語

這個 RAG Agent 實作展示了：

1. **完整的專案結構**：從配置管理到工具實作
2. **向量資料庫整合**：使用 ChromaDB 進行文檔存儲和檢索
3. **文檔處理**：支援多種格式的文件處理
4. **錯誤處理**：完善的異常處理和日誌記錄
5. **測試與評估**：包含單元測試和性能評估
6. **部署準備**：可直接部署到 Vertex AI 的配置

透過這個實作指南，開發者可以：
- 理解 ADK 的完整開發流程
- 學習最佳實踐模式
- 快速建構自己的 RAG 系統
- 擴展到其他類型的 Agent

下一節將展示客戶服務 Agent 的完整實作，示範更複雜的多工具整合模式。