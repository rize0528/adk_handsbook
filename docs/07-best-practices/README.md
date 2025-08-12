# ADK 最佳實踐指南

> 基於 Google ADK 範例程式庫整理的開發最佳實踐

## 📑 目錄

1. [程式碼規範](./01-coding-standards.md)
2. [性能優化](./02-performance.md)
3. [安全考慮](./03-security.md)

---

## 🎯 最佳實踐概覽

### 核心原則

#### 🏗️ 架構設計原則
- **單一職責**：每個 Agent 專注於特定領域
- **鬆散耦合**：組件間依賴最小化
- **高內聚**：相關功能組織在一起
- **可擴展性**：支援水平和垂直擴展

#### 🔧 開發實踐
- **測試驅動**：編寫測試先於實作
- **漸進式開發**：從簡單到複雜逐步構建
- **文檔化**：完整的程式碼和 API 文檔
- **版本控制**：語義化版本管理

#### 🛡️ 安全實踐
- **最小權限**：只授予必要的權限
- **資料保護**：敏感資訊加密存儲
- **輸入驗證**：嚴格驗證所有輸入
- **審計日誌**：記錄關鍵操作

---

## 📊 架構模式建議

### 依複雜度選擇架構

| 複雜度 | 推薦架構 | 適用場景 | 範例 |
|--------|----------|----------|------|
| **簡單** | 單一 Agent | 單一功能、直線流程 | RAG, Image Scoring |
| **中等** | 多工具 Agent | 多功能整合、條件分支 | Customer Service |
| **複雜** | 多 Agent 系統 | 複雜工作流程、專業分工 | Data Science |
| **企業級** | 微服務架構 | 大規模應用、高可用性 | Gemini Fullstack |

### 模組化設計建議

```python
# 推薦的專案結構
my_agent/
├── core/                   # 核心功能
│   ├── __init__.py
│   ├── agent.py           # 主要 Agent 類別
│   ├── models.py          # 數據模型
│   └── exceptions.py      # 自定義異常
├── tools/                 # 工具模組
│   ├── __init__.py
│   ├── base.py           # 工具基礎類別
│   ├── search.py         # 搜尋工具
│   └── database.py       # 資料庫工具
├── services/              # 外部服務
│   ├── __init__.py
│   ├── google_cloud.py   # Google Cloud 服務
│   └── third_party.py    # 第三方 API
├── utils/                 # 通用工具
│   ├── __init__.py
│   ├── config.py         # 配置管理
│   ├── logging.py        # 日誌工具
│   └── validation.py     # 驗證工具
├── tests/                 # 測試文件
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── deployment/            # 部署相關
│   ├── docker/
│   ├── kubernetes/
│   └── terraform/
├── docs/                  # 文檔
├── requirements.txt       # 依賴
├── pyproject.toml        # 專案配置
└── README.md             # 說明文檔
```

---

## 🔍 程式碼品質

### 編碼規範

#### Python 風格指南
```python
# 遵循 PEP 8 規範
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class AgentStatus(Enum):
    """Agent 狀態枚舉"""
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"

@dataclass
class AgentConfig:
    """Agent 配置類別"""
    name: str
    model_name: str = "gemini-pro"
    temperature: float = 0.1
    max_tokens: int = 1024
    
    def __post_init__(self):
        """後初始化驗證"""
        if not 0 <= self.temperature <= 1:
            raise ValueError("Temperature must be between 0 and 1")

class BaseAgent:
    """Agent 基礎類別"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.status = AgentStatus.IDLE
        self._initialize_components()
    
    def _initialize_components(self) -> None:
        """初始化組件（私有方法）"""
        pass
    
    def process_request(self, request: str) -> Dict[str, Any]:
        """處理請求（公開方法）"""
        try:
            self.status = AgentStatus.PROCESSING
            result = self._handle_request(request)
            self.status = AgentStatus.IDLE
            return result
        except Exception as e:
            self.status = AgentStatus.ERROR
            raise
    
    def _handle_request(self, request: str) -> Dict[str, Any]:
        """具體處理邏輯（子類別實作）"""
        raise NotImplementedError
```

#### 文檔字符串規範
```python
def retrieve_documents(self, query: str, top_k: int = 5, 
                      filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """檢索相關文檔
    
    Args:
        query: 檢索查詢字符串
        top_k: 返回文檔數量，預設為 5
        filters: 可選的過濾條件，格式為 {"field": "value"}
        
    Returns:
        包含文檔內容和元數據的字典列表
        
    Raises:
        ValueError: 當 top_k 小於 1 時
        ConnectionError: 當向量資料庫連接失敗時
        
    Example:
        >>> agent = RAGAgent()
        >>> docs = agent.retrieve_documents("機器學習", top_k=3)
        >>> len(docs)
        3
    """
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    
    # 實作邏輯...
```

### 錯誤處理

#### 自定義異常
```python
# exceptions.py
class ADKError(Exception):
    """ADK 基礎異常類別"""
    pass

class ConfigurationError(ADKError):
    """配置錯誤"""
    pass

class ModelError(ADKError):
    """模型相關錯誤"""
    pass

class ToolError(ADKError):
    """工具執行錯誤"""
    pass

class ValidationError(ADKError):
    """輸入驗證錯誤"""
    pass
```

#### 錯誤處理模式
```python
import logging
from typing import Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)

@contextmanager
def error_handler(operation: str):
    """錯誤處理上下文管理器"""
    try:
        logger.info(f"開始執行：{operation}")
        yield
        logger.info(f"成功完成：{operation}")
    except Exception as e:
        logger.error(f"執行失敗：{operation}, 錯誤：{str(e)}")
        raise

class RobustAgent(BaseAgent):
    """具備強健錯誤處理的 Agent"""
    
    def process_request(self, request: str) -> Dict[str, Any]:
        """帶有錯誤處理的請求處理"""
        with error_handler("處理用戶請求"):
            # 輸入驗證
            self._validate_input(request)
            
            # 執行處理
            return self._safe_handle_request(request)
    
    def _validate_input(self, request: str) -> None:
        """驗證輸入"""
        if not request or not request.strip():
            raise ValidationError("請求不能為空")
        
        if len(request) > 10000:
            raise ValidationError("請求長度不能超過 10000 字符")
    
    def _safe_handle_request(self, request: str) -> Dict[str, Any]:
        """安全的請求處理"""
        try:
            return self._handle_request(request)
        except ModelError as e:
            # 模型錯誤的特殊處理
            logger.warning(f"模型錯誤，使用備用策略：{e}")
            return self._fallback_response(request)
        except ToolError as e:
            # 工具錯誤的特殊處理
            logger.warning(f"工具錯誤，跳過該工具：{e}")
            return self._handle_without_tools(request)
    
    def _fallback_response(self, request: str) -> Dict[str, Any]:
        """備用響應策略"""
        return {
            "answer": "抱歉，系統暫時無法處理您的請求，請稍後再試。",
            "status": "fallback",
            "request": request
        }
```

---

## ⚡ 性能優化策略

### 基本優化原則

#### 1. 快取策略
```python
from functools import lru_cache
import redis
import pickle
from typing import Any

class CacheManager:
    """快取管理器"""
    
    def __init__(self, redis_url: Optional[str] = None):
        if redis_url:
            self.redis_client = redis.from_url(redis_url)
        else:
            self.redis_client = None
    
    @lru_cache(maxsize=100)
    def memory_cache(self, key: str) -> Any:
        """記憶體快取（適用於小型數據）"""
        pass
    
    def redis_cache(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Redis 快取（適用於大型數據或跨程序共享）"""
        if self.redis_client:
            self.redis_client.setex(
                key, 
                ttl, 
                pickle.dumps(value)
            )
    
    def get_from_redis(self, key: str) -> Optional[Any]:
        """從 Redis 獲取快取"""
        if self.redis_client:
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        return None
```

#### 2. 批次處理
```python
import asyncio
from typing import List, Callable

class BatchProcessor:
    """批次處理器"""
    
    def __init__(self, batch_size: int = 10, max_wait_time: float = 1.0):
        self.batch_size = batch_size
        self.max_wait_time = max_wait_time
        self.pending_requests = []
        self.processing = False
    
    async def add_request(self, request: Any, callback: Callable) -> None:
        """添加請求到批次"""
        self.pending_requests.append((request, callback))
        
        if len(self.pending_requests) >= self.batch_size:
            await self._process_batch()
        elif not self.processing:
            # 設置定時器
            asyncio.create_task(self._delayed_process())
    
    async def _delayed_process(self) -> None:
        """延遲處理（等待更多請求）"""
        await asyncio.sleep(self.max_wait_time)
        if self.pending_requests and not self.processing:
            await self._process_batch()
    
    async def _process_batch(self) -> None:
        """處理批次請求"""
        if not self.pending_requests or self.processing:
            return
        
        self.processing = True
        batch = self.pending_requests.copy()
        self.pending_requests.clear()
        
        try:
            # 批次處理邏輯
            results = await self._batch_process([req for req, _ in batch])
            
            # 回調處理
            for (_, callback), result in zip(batch, results):
                callback(result)
        finally:
            self.processing = False
```

#### 3. 連接池管理
```python
from google.cloud import aiplatform
import threading
from queue import Queue

class ModelPool:
    """模型連接池"""
    
    def __init__(self, model_name: str, pool_size: int = 5):
        self.model_name = model_name
        self.pool = Queue(maxsize=pool_size)
        self.lock = threading.Lock()
        
        # 初始化連接池
        for _ in range(pool_size):
            model = self._create_model()
            self.pool.put(model)
    
    def _create_model(self):
        """創建模型實例"""
        return aiplatform.gapic.PredictionServiceClient()
    
    def get_model(self):
        """獲取模型實例"""
        return self.pool.get()
    
    def return_model(self, model):
        """歸還模型實例"""
        self.pool.put(model)
    
    def __enter__(self):
        return self.get_model()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.return_model(self.get_model())
```

---

## 🔒 安全最佳實踐

### 環境變數管理

```python
# config.py
import os
from typing import Optional
from dataclasses import dataclass, field

@dataclass
class SecurityConfig:
    """安全配置"""
    api_key: str = field(repr=False)  # 不在日誌中顯示
    project_id: str
    service_account_path: Optional[str] = None
    encryption_key: Optional[str] = field(default=None, repr=False)
    
    @classmethod
    def from_env(cls) -> 'SecurityConfig':
        """從環境變數載入配置"""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ConfigurationError("GOOGLE_API_KEY 環境變數未設置")
        
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        if not project_id:
            raise ConfigurationError("GOOGLE_CLOUD_PROJECT 環境變數未設置")
        
        return cls(
            api_key=api_key,
            project_id=project_id,
            service_account_path=os.getenv('GOOGLE_APPLICATION_CREDENTIALS'),
            encryption_key=os.getenv('ENCRYPTION_KEY')
        )
```

### 輸入驗證與清理

```python
import re
from typing import Any, Dict
from html import escape

class InputValidator:
    """輸入驗證器"""
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """清理文本輸入"""
        if not isinstance(text, str):
            raise ValidationError("輸入必須是字符串")
        
        # 移除潛在的惡意字符
        text = escape(text)  # HTML 轉義
        text = re.sub(r'[<>"\']', '', text)  # 移除危險字符
        text = text.strip()  # 移除首尾空格
        
        return text
    
    @staticmethod
    def validate_query(query: str) -> str:
        """驗證查詢字符串"""
        query = InputValidator.sanitize_text(query)
        
        if len(query) == 0:
            raise ValidationError("查詢不能為空")
        
        if len(query) > 1000:
            raise ValidationError("查詢長度不能超過 1000 字符")
        
        # 檢查是否包含 SQL 注入模式
        sql_patterns = [
            r'\b(DROP|DELETE|UPDATE|INSERT|ALTER)\b',
            r'[;\'"]\s*(DROP|DELETE|UPDATE|INSERT|ALTER)',
            r'UNION\s+SELECT',
            r'--\s*$'
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                raise ValidationError("查詢包含潛在的惡意內容")
        
        return query
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> Dict[str, Any]:
        """驗證配置參數"""
        validated = {}
        
        # 驗證數值範圍
        if 'temperature' in config:
            temp = float(config['temperature'])
            if not 0 <= temp <= 1:
                raise ValidationError("temperature 必須在 0-1 之間")
            validated['temperature'] = temp
        
        if 'max_tokens' in config:
            max_tokens = int(config['max_tokens'])
            if not 1 <= max_tokens <= 8192:
                raise ValidationError("max_tokens 必須在 1-8192 之間")
            validated['max_tokens'] = max_tokens
        
        return validated
```

### 權限管理

```python
from enum import Enum
from functools import wraps
from typing import Set, Callable

class Permission(Enum):
    """權限枚舉"""
    READ_DOCUMENTS = "read_documents"
    WRITE_DOCUMENTS = "write_documents"
    ADMIN_ACCESS = "admin_access"
    API_ACCESS = "api_access"

class User:
    """用戶類別"""
    
    def __init__(self, user_id: str, permissions: Set[Permission]):
        self.user_id = user_id
        self.permissions = permissions
    
    def has_permission(self, permission: Permission) -> bool:
        """檢查用戶是否有特定權限"""
        return permission in self.permissions

def require_permission(permission: Permission):
    """權限檢查裝飾器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(self, user: User, *args, **kwargs):
            if not user.has_permission(permission):
                raise PermissionError(f"用戶 {user.user_id} 沒有 {permission.value} 權限")
            return func(self, user, *args, **kwargs)
        return wrapper
    return decorator

class SecureAgent(BaseAgent):
    """安全的 Agent 實作"""
    
    @require_permission(Permission.READ_DOCUMENTS)
    def retrieve_documents(self, user: User, query: str) -> List[Dict[str, Any]]:
        """需要讀取權限的文檔檢索"""
        validated_query = InputValidator.validate_query(query)
        return super().retrieve_documents(validated_query)
    
    @require_permission(Permission.WRITE_DOCUMENTS)
    def add_documents(self, user: User, documents: List[Dict[str, Any]]) -> None:
        """需要寫入權限的文檔添加"""
        # 驗證文檔內容
        for doc in documents:
            if 'content' not in doc:
                raise ValidationError("文檔必須包含 content 欄位")
            doc['content'] = InputValidator.sanitize_text(doc['content'])
        
        super().add_documents(documents)
```

---

## 📋 測試策略

### 測試金字塔

```python
# tests/unit/test_agent.py
import unittest
from unittest.mock import Mock, patch
from my_agent.core.agent import RAGAgent

class TestRAGAgent(unittest.TestCase):
    """RAG Agent 單元測試"""
    
    def setUp(self):
        """測試前設置"""
        self.agent = RAGAgent("test_collection")
    
    def test_input_validation(self):
        """測試輸入驗證"""
        with self.assertRaises(ValidationError):
            self.agent.handle_request("")
        
        with self.assertRaises(ValidationError):
            self.agent.handle_request("x" * 10001)
    
    @patch('my_agent.core.agent.Model')
    def test_generate_response(self, mock_model):
        """測試響應生成"""
        mock_model.generate.return_value.text = "測試響應"
        
        result = self.agent.generate_response("測試查詢", "測試上下文")
        
        self.assertEqual(result, "測試響應")
        mock_model.generate.assert_called_once()

# tests/integration/test_rag_workflow.py
import pytest
from my_agent.core.agent import RAGAgent

class TestRAGWorkflow:
    """RAG 工作流程整合測試"""
    
    @pytest.fixture
    def agent(self):
        """創建測試 Agent"""
        agent = RAGAgent("integration_test")
        # 添加測試文檔
        test_docs = [
            {"content": "機器學習是人工智能的分支", "metadata": {"topic": "AI"}}
        ]
        agent.add_documents(test_docs)
        return agent
    
    def test_end_to_end_workflow(self, agent):
        """端到端工作流程測試"""
        query = "什麼是機器學習？"
        result = agent.handle_request(query)
        
        assert "answer" in result
        assert "sources" in result
        assert len(result["sources"]) > 0
        assert "機器學習" in result["answer"]

# tests/e2e/test_api.py
import requests
import pytest

class TestAPIEndpoints:
    """API 端到端測試"""
    
    @pytest.fixture
    def api_base_url(self):
        return "http://localhost:8080"
    
    def test_query_endpoint(self, api_base_url):
        """測試查詢端點"""
        response = requests.post(
            f"{api_base_url}/query",
            json={"query": "測試查詢"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data
```

### 性能測試

```python
# tests/performance/test_load.py
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import statistics

class PerformanceTest:
    """性能測試類別"""
    
    def __init__(self, agent):
        self.agent = agent
        self.results = []
    
    def single_request_test(self, query: str) -> float:
        """單一請求性能測試"""
        start_time = time.time()
        self.agent.handle_request(query)
        end_time = time.time()
        return end_time - start_time
    
    def concurrent_request_test(self, queries: list, max_workers: int = 10):
        """並發請求測試"""
        response_times = []
        
        def make_request(query):
            return self.single_request_test(query)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(make_request, query) for query in queries]
            response_times = [future.result() for future in futures]
        
        return {
            "mean_response_time": statistics.mean(response_times),
            "median_response_time": statistics.median(response_times),
            "max_response_time": max(response_times),
            "min_response_time": min(response_times),
            "total_requests": len(queries)
        }
```

---

## 📊 監控與觀測

### 日誌記錄

```python
# utils/logging.py
import logging
import json
from datetime import datetime
from typing import Any, Dict

class StructuredLogger:
    """結構化日誌記錄器"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """設置日誌格式"""
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_request(self, user_id: str, query: str, response_time: float):
        """記錄請求日誌"""
        log_data = {
            "event_type": "request",
            "user_id": user_id,
            "query": query[:100],  # 只記錄前 100 字符
            "response_time": response_time,
            "timestamp": datetime.now().isoformat()
        }
        self.logger.info(json.dumps(log_data, ensure_ascii=False))
    
    def log_error(self, error: Exception, context: Dict[str, Any]):
        """記錄錯誤日誌"""
        log_data = {
            "event_type": "error",
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        self.logger.error(json.dumps(log_data, ensure_ascii=False))
```

### 性能指標

```python
# utils/metrics.py
import time
from functools import wraps
from typing import Dict, Any
from collections import defaultdict, deque

class MetricsCollector:
    """性能指標收集器"""
    
    def __init__(self):
        self.request_counts = defaultdict(int)
        self.response_times = defaultdict(deque)
        self.error_counts = defaultdict(int)
    
    def record_request(self, endpoint: str, response_time: float, success: bool):
        """記錄請求指標"""
        self.request_counts[endpoint] += 1
        self.response_times[endpoint].append(response_time)
        
        # 保持最近 1000 筆記錄
        if len(self.response_times[endpoint]) > 1000:
            self.response_times[endpoint].popleft()
        
        if not success:
            self.error_counts[endpoint] += 1
    
    def get_metrics(self) -> Dict[str, Any]:
        """獲取指標摘要"""
        metrics = {}
        
        for endpoint in self.request_counts:
            response_times = list(self.response_times[endpoint])
            
            if response_times:
                metrics[endpoint] = {
                    "total_requests": self.request_counts[endpoint],
                    "error_count": self.error_counts[endpoint],
                    "error_rate": self.error_counts[endpoint] / self.request_counts[endpoint],
                    "avg_response_time": sum(response_times) / len(response_times),
                    "p95_response_time": sorted(response_times)[int(len(response_times) * 0.95)],
                    "p99_response_time": sorted(response_times)[int(len(response_times) * 0.99)]
                }
        
        return metrics

# 全局指標收集器
metrics_collector = MetricsCollector()

def monitor_performance(endpoint: str):
    """性能監控裝飾器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                response_time = time.time() - start_time
                metrics_collector.record_request(endpoint, response_time, success)
        
        return wrapper
    return decorator
```

---

## 🔗 相關資源

- **[程式碼規範詳解](./01-coding-standards.md)**
- **[性能優化指南](./02-performance.md)**
- **[安全實踐手冊](./03-security.md)**
- **[部署最佳實踐](../05-deployment/README.md)**

---

## 💡 總結建議

1. **從簡單開始**：先實作基本功能，再逐步優化
2. **重視測試**：完整的測試覆蓋是品質保證的基礎
3. **安全第一**：從設計階段就考慮安全性
4. **持續監控**：生產環境必須有完善的監控系統
5. **文檔化**：良好的文檔是專案成功的關鍵

遵循這些最佳實踐將幫助您構建高品質、可維護的 ADK 應用程式。