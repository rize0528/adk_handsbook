# RAG Agent 詳解

> 檢索增強生成 (Retrieval-Augmented Generation) Agent 完整實作指南

## 📑 目錄

1. [範例概覽](#-範例概覽)
2. [核心概念](#-核心概念)
3. [架構分析](#-架構分析)
4. [程式碼詳解](#-程式碼詳解)
5. [設置與運行](#-設置與運行)
6. [自定義擴展](#-自定義擴展)
7. [故障排除](#-故障排除)

---

## 🎯 範例概覽

### 基本資訊
- **複雜度**：⭐⭐ (簡單)
- **主要功能**：基於知識庫的智能問答
- **適用場景**：企業知識管理、客戶支援、教育問答
- **學習重點**：RAG 基礎、向量檢索、ADK 入門

### 功能特色
- ✅ 文檔向量化與索引
- ✅ 語義相似度檢索
- ✅ 上下文感知回答生成
- ✅ 多格式文檔支援
- ✅ 可配置的檢索參數

### 技術棧
- **模型**：Gemini Pro
- **向量資料庫**：Chroma/Pinecone
- **嵌入模型**：text-embedding-004
- **文檔處理**：LangChain Document Loaders
- **部署**：Google Cloud Run

---

## 🧠 核心概念

### 什麼是 RAG？

**檢索增強生成 (RAG)** 是一種結合資訊檢索和生成式 AI 的技術，流程如下：

```mermaid
graph LR
    A[用戶問題] --> B[向量化查詢]
    B --> C[檢索相關文檔]
    C --> D[生成增強提示]
    D --> E[LLM 生成回答]
    E --> F[回答用戶]
```

### RAG vs 純 LLM

| 特性 | 純 LLM | RAG |
|------|---------|-----|
| **知識來源** | 訓練數據 | 外部知識庫 |
| **知識更新** | 需要重新訓練 | 即時更新 |
| **準確性** | 可能產生幻覺 | 基於事實文檔 |
| **可解釋性** | 較低 | 可追溯來源 |
| **成本** | 高（大模型） | 相對較低 |

### RAG 關鍵組件

1. **文檔載入器**：支援各種格式（PDF、Word、HTML 等）
2. **文本分割器**：將長文檔分割成適當段落
3. **嵌入模型**：將文本轉換為向量表示
4. **向量資料庫**：儲存和檢索文檔向量
5. **檢索器**：根據查詢找到相關文檔
6. **生成器**：基於檢索結果生成回答

---

## 🏗️ 架構分析

### 系統架構圖

```mermaid
graph TB
    subgraph "RAG Agent 架構"
        A[用戶查詢] --> B[Query Handler]
        B --> C[Embedding Service]
        C --> D[Vector Database]
        D --> E[Document Retriever]
        E --> F[Context Builder]
        F --> G[LLM Generator]
        G --> H[Response Handler]
        H --> I[用戶回答]
    end
    
    subgraph "資料流準備"
        J[文檔集合] --> K[Document Loader]
        K --> L[Text Splitter]
        L --> M[Embedding Service]
        M --> D
    end
```

### 檔案結構

```
rag/
├── __init__.py
├── agent.py                    # 主要 Agent 類別
├── prompts.py                  # 提示詞範本
├── shared_libraries/
│   └── prepare_corpus_and_data.py  # 文檔準備工具
├── deployment/
│   ├── deploy.py              # 部署腳本
│   └── run.py                 # 運行腳本
├── eval/
│   ├── data/
│   │   ├── conversation.test.json  # 測試對話
│   │   └── test_config.json        # 測試配置
│   └── test_eval.py           # 評估腳本
├── tests/
│   └── __init__.py
├── pyproject.toml             # 專案配置
└── README.md                  # 說明文檔
```

---

## 💻 程式碼詳解

### 主要 Agent 類別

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
    
    提供基於知識庫的智能問答功能
    """
    
    def __init__(self, collection_name: str = "default"):
        super().__init__()
        self.collection_name = collection_name
        self.setup_components()
    
    def setup_components(self):
        """初始化所有組件"""
        # 設置模型
        self.model = Model(
            model_name="gemini-pro",
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        )
        
        # 設置嵌入函數
        self.embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model_name="models/text-embedding-004"
        )
        
        # 設置向量資料庫
        self.setup_vector_database()
        
        # 載入提示詞
        self.prompts = self.load_prompts()
    
    def setup_vector_database(self):
        """設置 Chroma 向量資料庫"""
        self.chroma_client = chromadb.PersistentClient(
            path=os.getenv("CHROMA_DB_PATH", "./chroma_db")
        )
        
        # 獲取或創建集合
        try:
            self.collection = self.chroma_client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
        except ValueError:
            # 集合不存在，創建新的
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
    
    def load_prompts(self) -> Dict[str, str]:
        """載入提示詞範本"""
        from .prompts import Prompts
        return {
            "system": Prompts.SYSTEM_PROMPT,
            "query": Prompts.QUERY_PROMPT_TEMPLATE,
            "no_results": Prompts.NO_RESULTS_PROMPT
        }
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """添加文檔到知識庫
        
        Args:
            documents: 文檔列表，每個文檔包含 'content', 'metadata'
        """
        texts = [doc["content"] for doc in documents]
        metadatas = [doc.get("metadata", {}) for doc in documents]
        ids = [f"doc_{i}" for i in range(len(documents))]
        
        # 添加到向量資料庫
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"成功添加 {len(documents)} 個文檔到知識庫")
    
    def retrieve_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """檢索相關文檔
        
        Args:
            query: 用戶查詢
            top_k: 返回最相關的文檔數量
            
        Returns:
            相關文檔列表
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
        """構建上下文字符串"""
        if not documents:
            return "無相關文檔找到。"
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"文檔 {i}:\n{doc['content']}\n")
        
        return "\n".join(context_parts)
    
    def generate_response(self, query: str, context: str) -> str:
        """生成回答"""
        if context == "無相關文檔找到。":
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
        """處理用戶查詢
        
        Args:
            query: 用戶問題
            top_k: 檢索文檔數量
            
        Returns:
            包含回答和元數據的字典
        """
        # 檢索相關文檔
        documents = self.retrieve_documents(query, top_k)
        
        # 構建上下文
        context = self.build_context(documents)
        
        # 生成回答
        answer = self.generate_response(query, context)
        
        return {
            "answer": answer,
            "sources": documents,
            "query": query,
            "context_length": len(context)
        }

# 創建全局實例
rag_agent = RAGAgent()

def main():
    """主函數，用於測試"""
    # 示例查詢
    query = "什麼是機器學習？"
    result = rag_agent.handle_request(query)
    
    print(f"問題：{result['query']}")
    print(f"回答：{result['answer']}")
    print(f"參考來源數量：{len(result['sources'])}")

if __name__ == "__main__":
    main()
```

### 提示詞範本

```python
# rag/prompts.py
class Prompts:
    """RAG Agent 提示詞範本"""
    
    SYSTEM_PROMPT = """
    你是一個專業的知識助手，專門根據提供的文檔內容回答用戶問題。
    
    重要指示：
    1. 僅基於提供的文檔內容回答問題
    2. 如果文檔中沒有相關資訊，明確說明
    3. 回答要準確、簡潔且有幫助
    4. 可以引用文檔中的具體內容
    5. 保持專業和友善的語調
    """
    
    QUERY_PROMPT_TEMPLATE = """
    基於以下文檔內容，請回答用戶的問題。
    
    相關文檔：
    {context}
    
    用戶問題：{query}
    
    請提供準確、有幫助的回答。如果文檔中沒有相關信息，請誠實說明。
    """
    
    NO_RESULTS_PROMPT = """
    用戶問題：{query}
    
    抱歉，我在知識庫中沒有找到與您問題相關的資訊。
    請嘗試：
    1. 重新表述您的問題
    2. 使用不同的關鍵詞
    3. 提供更多背景資訊
    
    如果問題持續存在，請聯繫系統管理員更新知識庫。
    """
```

### 文檔準備工具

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
    """文檔處理器，負責載入、分割和準備文檔"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
    
    def load_document(self, file_path: str) -> List[Dict[str, Any]]:
        """載入單個文檔"""
        file_extension = Path(file_path).suffix.lower()
        
        # 根據文件類型選擇載入器
        if file_extension == '.txt':
            loader = TextLoader(file_path, encoding='utf-8')
        elif file_extension == '.pdf':
            loader = PDFLoader(file_path)
        elif file_extension in ['.doc', '.docx']:
            loader = UnstructuredWordDocumentLoader(file_path)
        else:
            raise ValueError(f"不支援的文件格式：{file_extension}")
        
        # 載入文檔
        documents = loader.load()
        
        # 分割文檔
        chunks = self.text_splitter.split_documents(documents)
        
        # 轉換為字典格式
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
        """載入目錄中的所有支援文檔"""
        supported_extensions = ['.txt', '.pdf', '.doc', '.docx']
        all_documents = []
        
        directory = Path(directory_path)
        for file_path in directory.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    docs = self.load_document(str(file_path))
                    all_documents.extend(docs)
                    print(f"已處理：{file_path} ({len(docs)} 個段落)")
                except Exception as e:
                    print(f"處理文件失敗 {file_path}: {e}")
        
        return all_documents
    
    def save_processed_documents(self, documents: List[Dict[str, Any]], 
                               output_path: str):
        """保存處理後的文檔"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)
        
        print(f"已保存 {len(documents)} 個文檔段落到 {output_path}")
    
    def load_processed_documents(self, input_path: str) -> List[Dict[str, Any]]:
        """載入已處理的文檔"""
        with open(input_path, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        
        print(f"已載入 {len(documents)} 個文檔段落")
        return documents

def prepare_sample_data():
    """準備示例數據"""
    sample_documents = [
        {
            "content": """
            機器學習是人工智能的一個分支，它使電腦能夠在沒有明確程式設計的情況下學習。
            機器學習演算法建立基於訓練數據的數學模型，以便對新數據進行預測或決策。
            常見的機器學習類型包括監督學習、無監督學習和強化學習。
            """,
            "metadata": {
                "source": "ml_basics.txt",
                "topic": "機器學習基礎",
                "category": "AI"
            }
        },
        {
            "content": """
            深度學習是機器學習的一個子集，它模仿人腦神經網路的工作方式。
            深度學習使用多層神經網路來學習數據的複雜模式。
            在圖像識別、自然語言處理和語音識別等領域，深度學習取得了突破性進展。
            """,
            "metadata": {
                "source": "deep_learning.txt",
                "topic": "深度學習",
                "category": "AI"
            }
        },
        {
            "content": """
            自然語言處理（NLP）是電腦科學和人工智能的一個領域，
            專注於電腦和人類語言之間的互動。
            NLP 的目標是讓電腦能夠理解、解釋和生成人類語言。
            常見的 NLP 任務包括文本分類、情感分析、機器翻譯和問答系統。
            """,
            "metadata": {
                "source": "nlp_intro.txt",
                "topic": "自然語言處理",
                "category": "AI"
            }
        }
    ]
    
    return sample_documents

if __name__ == "__main__":
    # 示例使用
    processor = DocumentProcessor()
    
    # 準備示例數據
    sample_docs = prepare_sample_data()
    
    # 保存示例數據
    processor.save_processed_documents(
        sample_docs, 
        "sample_knowledge_base.json"
    )
    
    print("示例知識庫已準備完成！")
```

---

## ⚙️ 設置與運行

### 1. 環境準備

```bash
# 1. 克隆範例程式庫
git clone https://github.com/google/adk-samples.git
cd adk-samples/python/agents/RAG

# 2. 創建虛擬環境
python -m venv rag-env
source rag-env/bin/activate  # Linux/macOS
# rag-env\Scripts\activate   # Windows

# 3. 安裝依賴
pip install -r requirements.txt
# 或使用 Poetry
poetry install
```

### 2. 配置環境變數

複製並編輯 `.env` 文件：

```bash
# 複製環境變數範例
cp .env.example .env

# 編輯環境變數
nano .env
```

`.env` 文件內容：
```bash
# Google Cloud 配置
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_API_KEY=your-google-api-key

# Chroma 設定
CHROMA_DB_PATH=./chroma_db

# 模型設定
MODEL_NAME=gemini-pro
EMBEDDING_MODEL=models/text-embedding-004

# 其他配置
DEBUG=true
LOG_LEVEL=INFO
```

### 3. 準備知識庫

```python
# 運行文檔準備腳本
python -c "
from rag.shared_libraries.prepare_corpus_and_data import prepare_sample_data, DocumentProcessor

# 準備示例數據
processor = DocumentProcessor()
docs = prepare_sample_data()
processor.save_processed_documents(docs, 'knowledge_base.json')
print('知識庫準備完成！')
"
```

### 4. 初始化 Agent

```python
# initialize_rag.py
from rag.agent import RAGAgent
import json

def initialize_knowledge_base():
    """初始化知識庫"""
    # 創建 RAG Agent
    agent = RAGAgent("my_knowledge_base")
    
    # 載入準備好的文檔
    with open('knowledge_base.json', 'r', encoding='utf-8') as f:
        documents = json.load(f)
    
    # 添加文檔到向量資料庫
    agent.add_documents(documents)
    
    print(f"成功初始化知識庫，包含 {len(documents)} 個文檔段落")
    return agent

if __name__ == "__main__":
    agent = initialize_knowledge_base()
    
    # 測試查詢
    test_queries = [
        "什麼是機器學習？",
        "深度學習和機器學習有什麼區別？",
        "NLP 的常見應用有哪些？"
    ]
    
    for query in test_queries:
        print(f"\n問題：{query}")
        result = agent.handle_request(query)
        print(f"回答：{result['answer']}")
        print(f"來源數量：{len(result['sources'])}")
        print("-" * 50)
```

### 5. 運行測試

```bash
# 初始化知識庫
python initialize_rag.py

# 運行評估測試
python -m pytest eval/test_eval.py -v

# 本地測試運行
python deployment/run.py
```

---

## 🛠️ 自定義擴展

### 1. 添加自定義文檔載入器

```python
# custom_loaders.py
import requests
from typing import List, Dict, Any
from bs4 import BeautifulSoup

class WebPageLoader:
    """網頁內容載入器"""
    
    def load_url(self, url: str) -> Dict[str, Any]:
        """載入網頁內容"""
        response = requests.get(url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 提取標題和內容
        title = soup.title.string if soup.title else ""
        
        # 移除腳本和樣式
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
    """API 數據載入器"""
    
    def load_from_api(self, api_url: str, headers: Dict = None) -> List[Dict[str, Any]]:
        """從 API 載入數據"""
        response = requests.get(api_url, headers=headers or {})
        response.raise_for_status()
        
        data = response.json()
        documents = []
        
        # 假設 API 返回的是文檔列表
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

### 2. 實作進階檢索策略

```python
# advanced_retrieval.py
from typing import List, Dict, Any
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class HybridRetriever:
    """混合檢索器，結合向量檢索和關鍵詞檢索"""
    
    def __init__(self, rag_agent, vector_weight: float = 0.7):
        self.rag_agent = rag_agent
        self.vector_weight = vector_weight
        self.keyword_weight = 1 - vector_weight
    
    def keyword_search(self, query: str, documents: List[Dict], top_k: int = 10) -> List[Dict]:
        """關鍵詞檢索"""
        query_words = set(query.lower().split())
        
        scored_docs = []
        for doc in documents:
            content_words = set(doc["content"].lower().split())
            # 計算關鍵詞重疊分數
            overlap = len(query_words.intersection(content_words))
            score = overlap / len(query_words) if query_words else 0
            
            scored_docs.append({
                "document": doc,
                "keyword_score": score
            })
        
        # 按分數排序
        scored_docs.sort(key=lambda x: x["keyword_score"], reverse=True)
        return scored_docs[:top_k]
    
    def hybrid_retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """混合檢索"""
        # 向量檢索
        vector_results = self.rag_agent.retrieve_documents(query, top_k * 2)
        
        # 關鍵詞檢索（需要獲取所有文檔，這裡簡化處理）
        # 在實際應用中，您可能需要維護一個單獨的關鍵詞索引
        keyword_results = self.keyword_search(query, vector_results, top_k * 2)
        
        # 合併分數
        final_results = []
        for i, vector_doc in enumerate(vector_results):
            # 找到對應的關鍵詞分數
            keyword_score = 0
            for keyword_result in keyword_results:
                if keyword_result["document"]["content"] == vector_doc["content"]:
                    keyword_score = keyword_result["keyword_score"]
                    break
            
            # 計算混合分數
            vector_score = 1 / (1 + vector_doc["distance"])  # 距離轉換為相似度
            hybrid_score = (self.vector_weight * vector_score + 
                          self.keyword_weight * keyword_score)
            
            final_results.append({
                **vector_doc,
                "hybrid_score": hybrid_score,
                "vector_score": vector_score,
                "keyword_score": keyword_score
            })
        
        # 按混合分數排序
        final_results.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return final_results[:top_k]
```

### 3. 添加對話記憶功能

```python
# conversation_memory.py
from typing import List, Dict, Any
from collections import deque

class ConversationMemory:
    """對話記憶管理器"""
    
    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.conversations = deque(maxlen=max_turns)
    
    def add_turn(self, user_query: str, agent_response: str, sources: List[Dict] = None):
        """添加對話輪次"""
        turn = {
            "user_query": user_query,
            "agent_response": agent_response,
            "sources": sources or [],
            "timestamp": str(datetime.now())
        }
        self.conversations.append(turn)
    
    def get_context_for_query(self, current_query: str) -> str:
        """為當前查詢生成上下文"""
        if not self.conversations:
            return ""
        
        context_parts = ["以下是最近的對話歷史："]
        
        for i, turn in enumerate(self.conversations, 1):
            context_parts.append(f"第 {i} 輪：")
            context_parts.append(f"用戶：{turn['user_query']}")
            context_parts.append(f"助手：{turn['agent_response']}")
            context_parts.append("")
        
        context_parts.append(f"當前問題：{current_query}")
        return "\n".join(context_parts)
    
    def clear_memory(self):
        """清空對話記憶"""
        self.conversations.clear()

class ContextAwareRAGAgent(RAGAgent):
    """支援對話上下文的 RAG Agent"""
    
    def __init__(self, collection_name: str = "default"):
        super().__init__(collection_name)
        self.memory = ConversationMemory()
    
    def handle_conversational_request(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """處理有上下文的對話請求"""
        # 獲取對話上下文
        conversation_context = self.memory.get_context_for_query(query)
        
        # 如果有對話歷史，修改查詢以包含上下文
        if conversation_context:
            enhanced_query = f"""
            基於以下對話歷史回答問題：
            
            {conversation_context}
            
            請考慮對話的連續性，提供相關的回答。
            """
        else:
            enhanced_query = query
        
        # 使用增強查詢進行檢索
        result = self.handle_request(enhanced_query, top_k)
        
        # 添加到對話記憶
        self.memory.add_turn(
            user_query=query,
            agent_response=result["answer"],
            sources=result["sources"]
        )
        
        return result
```

---

## 🔧 故障排除

### 常見問題與解決方案

#### 1. 向量資料庫連接失敗

**錯誤訊息**：
```
chromadb.errors.InvalidDimensionException: Embedding dimension mismatch
```

**解決方案**：
```python
# 檢查嵌入模型配置
embedding_function = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
    api_key=os.getenv("GOOGLE_API_KEY"),
    model_name="models/text-embedding-004"  # 確認模型名稱正確
)

# 如果需要重置集合
chroma_client.delete_collection("collection_name")
collection = chroma_client.create_collection(
    name="collection_name",
    embedding_function=embedding_function
)
```

#### 2. 文檔載入失敗

**錯誤訊息**：
```
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**解決方案**：
```python
# 改進文檔載入器以處理編碼問題
def load_text_file(file_path: str) -> str:
    encodings = ['utf-8', 'gbk', 'utf-16', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    
    raise ValueError(f"無法讀取文件 {file_path}，嘗試了所有編碼")
```

#### 3. 檢索結果品質差

**問題**：檢索到的文檔與查詢不相關

**解決方案**：
```python
# 改進文本預處理
def preprocess_text(text: str) -> str:
    """改進的文本預處理"""
    import re
    
    # 移除多餘的空白字符
    text = re.sub(r'\s+', ' ', text)
    
    # 移除特殊字符（保留中文、英文、數字）
    text = re.sub(r'[^\w\s\u4e00-\u9fff]', '', text)
    
    # 移除過短的段落
    if len(text.strip()) < 50:
        return ""
    
    return text.strip()

# 調整分塊策略
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,        # 減小分塊大小
    chunk_overlap=100,     # 增加重疊
    separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " "]
)
```

#### 4. API 調用限制

**錯誤訊息**：
```
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**解決方案**：
```python
import time
from functools import wraps

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0):
    """重試裝飾器，實作指數退避"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if "429" in str(e) and attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        print(f"API 限制，等待 {delay} 秒後重試...")
                        time.sleep(delay)
                        continue
                    raise e
            return None
        return wrapper
    return decorator

# 在 Agent 中使用
@retry_with_backoff(max_retries=3)
def generate_response(self, query: str, context: str) -> str:
    # 原有的生成邏輯
    pass
```

---

## 📊 性能優化

### 1. 批次處理

```python
def add_documents_batch(self, documents: List[Dict[str, Any]], batch_size: int = 100):
    """批次添加文檔以提高性能"""
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        self.collection.add(
            documents=[doc["content"] for doc in batch],
            metadatas=[doc.get("metadata", {}) for doc in batch],
            ids=[f"doc_{i + j}" for j in range(len(batch))]
        )
        print(f"已處理 {i + len(batch)}/{len(documents)} 個文檔")
```

### 2. 快取機制

```python
from functools import lru_cache
import hashlib

class CachedRAGAgent(RAGAgent):
    """支援快取的 RAG Agent"""
    
    @lru_cache(maxsize=100)
    def cached_retrieve(self, query_hash: str, top_k: int) -> str:
        """快取檢索結果"""
        # 這裡需要序列化結果，實際實作會更複雜
        return self.retrieve_documents(query, top_k)
    
    def retrieve_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """帶快取的文檔檢索"""
        query_hash = hashlib.md5(query.encode()).hexdigest()
        cache_key = f"{query_hash}_{top_k}"
        
        # 嘗試從快取獲取
        # 實際實作中您可能需要使用 Redis 或其他快取系統
        return super().retrieve_documents(query, top_k)
```

---

## 🎯 下一步建議

完成 RAG Agent 學習後，建議：

1. **深入理解向量檢索**：學習更多嵌入模型和檢索策略
2. **探索其他範例**：嘗試 [Image Scoring Agent](./image-scoring.md)
3. **學習複雜架構**：進入 [複雜 Agent 範例](../02-complex-agents/README.md)
4. **生產化部署**：閱讀 [部署指南](../../05-deployment/README.md)

---

## 🔗 相關資源

- **[ChromaDB 官方文檔](https://docs.trychroma.com/)**
- **[LangChain 文檔載入器](https://python.langchain.com/docs/modules/data_connection/document_loaders/)**
- **[Google Embedding API](https://ai.google.dev/tutorials/get_started_with_embeddings)**
- **[RAG 最佳實踐](../../07-best-practices/README.md)**