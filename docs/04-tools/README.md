# ADK 工具開發指南

> Agent Development Kit 工具系統開發完整指南

## 📑 目錄

1. [工具系統概覽](#-工具系統概覽)
2. [工具開發基礎](#-工具開發基礎)
3. [進階工具開發](#-進階工具開發)
4. [工具最佳實踐](#-工具最佳實踐)
5. [工具測試與調試](#-工具測試與調試)
6. [工具部署與維護](#-工具部署與維護)

---

## 🛠️ 工具系統概覽

### 什麼是 ADK 工具？

ADK 工具是 Agent 用來與外部世界互動的介面，包括：
- **數據存取工具**：資料庫查詢、API 調用、檔案操作
- **計算工具**：數學運算、數據分析、機器學習推理
- **通訊工具**：發送郵件、推播通知、訊息傳遞
- **整合工具**：第三方服務整合、系統間數據同步

### 工具系統架構

```mermaid
graph TB
    subgraph "Agent 層"
        A[Agent Instance]
    end
    
    subgraph "工具管理層"
        B[Tool Registry]
        C[Tool Executor]
        D[Tool Context]
        E[Tool Validator]
    end
    
    subgraph "工具實作層"
        F[Sync Tools]
        G[Async Tools]
        H[Batch Tools]
        I[Stream Tools]
    end
    
    subgraph "外部系統層"
        J[Databases]
        K[APIs]
        L[File Systems]
        M[Cloud Services]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    C --> F
    C --> G
    C --> H
    C --> I
    
    F --> J
    G --> K
    H --> L
    I --> M
```

---

## 🔧 工具開發基礎

### 1. 基本工具結構

```python
# tools/base/tool_foundation.py
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import logging
import time
import functools

logger = logging.getLogger(__name__)

class ToolStatus(Enum):
    """工具狀態"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"

@dataclass
class ToolResult:
    """工具執行結果"""
    status: ToolStatus
    data: Any
    error: Optional[str] = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class ToolContext:
    """工具執行上下文"""
    
    def __init__(self, session_id: str = None, user_id: str = None):
        self.session_id = session_id
        self.user_id = user_id
        self.state: Dict[str, Any] = {}
        self.shared_data: Dict[str, Any] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self.created_at = datetime.now()
    
    def log_execution(self, tool_name: str, result: ToolResult):
        """記錄工具執行"""
        log_entry = {
            "tool_name": tool_name,
            "timestamp": datetime.now().isoformat(),
            "status": result.status.value,
            "execution_time": result.execution_time,
            "error": result.error
        }
        self.execution_history.append(log_entry)
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """獲取執行統計"""
        total_executions = len(self.execution_history)
        successful_executions = sum(
            1 for entry in self.execution_history 
            if entry["status"] == ToolStatus.COMPLETED.value
        )
        
        avg_execution_time = 0.0
        if total_executions > 0:
            total_time = sum(
                entry["execution_time"] for entry in self.execution_history
            )
            avg_execution_time = total_time / total_executions
        
        return {
            "total_executions": total_executions,
            "successful_executions": successful_executions,
            "success_rate": successful_executions / total_executions if total_executions > 0 else 0,
            "avg_execution_time": avg_execution_time
        }

class BaseTool(ABC):
    """工具基礎抽象類別"""
    
    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        config: Dict[str, Any] = None
    ):
        self.name = name
        self.description = description
        self.version = version
        self.config = config or {}
        self.status = ToolStatus.IDLE
        
        # 執行統計
        self.call_count = 0
        self.success_count = 0
        self.error_count = 0
        self.total_execution_time = 0.0
        
        # 設定選項
        self.timeout = self.config.get("timeout", 30.0)  # 預設30秒超時
        self.retry_count = self.config.get("retry_count", 3)
        self.retry_delay = self.config.get("retry_delay", 1.0)
    
    @abstractmethod
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """執行工具邏輯"""
        pass
    
    def validate_input(self, *args, **kwargs) -> bool:
        """驗證輸入參數"""
        return True
    
    def before_execute(self, *args, **kwargs):
        """執行前的鉤子方法"""
        self.call_count += 1
        self.status = ToolStatus.RUNNING
    
    def after_execute(self, result: ToolResult):
        """執行後的鉤子方法"""
        if result.status == ToolStatus.COMPLETED:
            self.success_count += 1
        else:
            self.error_count += 1
        
        self.total_execution_time += result.execution_time
        self.status = result.status
    
    def get_statistics(self) -> Dict[str, Any]:
        """獲取工具統計資訊"""
        return {
            "name": self.name,
            "call_count": self.call_count,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "success_rate": self.success_count / max(self.call_count, 1),
            "avg_execution_time": self.total_execution_time / max(self.call_count, 1)
        }
    
    def __call__(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """使工具可調用"""
        start_time = time.time()
        
        try:
            # 輸入驗證
            if not self.validate_input(*args, **kwargs):
                return ToolResult(
                    status=ToolStatus.FAILED,
                    data=None,
                    error="Input validation failed"
                )
            
            # 執行前鉤子
            self.before_execute(*args, **kwargs)
            
            # 執行工具邏輯（帶重試機制）
            result = self._execute_with_retry(*args, tool_context=tool_context, **kwargs)
            
            # 執行後鉤子
            self.after_execute(result)
            
            # 記錄到上下文
            tool_context.log_execution(self.name, result)
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_result = ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e),
                execution_time=execution_time
            )
            
            self.after_execute(error_result)
            tool_context.log_execution(self.name, error_result)
            
            return error_result
    
    def _execute_with_retry(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """帶重試機制的執行"""
        last_error = None
        
        for attempt in range(self.retry_count):
            try:
                start_time = time.time()
                
                # 設置超時
                if self.timeout > 0:
                    result = self._execute_with_timeout(*args, tool_context=tool_context, **kwargs)
                else:
                    result = self.execute(*args, tool_context=tool_context, **kwargs)
                
                result.execution_time = time.time() - start_time
                
                if result.status == ToolStatus.COMPLETED:
                    return result
                
                last_error = result.error
                
            except Exception as e:
                last_error = str(e)
            
            # 重試延遲
            if attempt < self.retry_count - 1:
                time.sleep(self.retry_delay * (2 ** attempt))  # 指數退避
        
        # 所有重試都失敗
        return ToolResult(
            status=ToolStatus.FAILED,
            data=None,
            error=f"Tool failed after {self.retry_count} attempts. Last error: {last_error}",
            execution_time=time.time() - start_time
        )
    
    def _execute_with_timeout(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """帶超時的執行"""
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Tool execution timed out after {self.timeout} seconds")
        
        # 設置超時信號
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(int(self.timeout))
        
        try:
            result = self.execute(*args, tool_context=tool_context, **kwargs)
            signal.alarm(0)  # 取消超時
            return result
        except TimeoutError as e:
            signal.alarm(0)
            return ToolResult(
                status=ToolStatus.TIMEOUT,
                data=None,
                error=str(e)
            )
```

### 2. 基本工具類型實作

#### 同步工具
```python
class SyncTool(BaseTool):
    """同步工具基類"""
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """同步執行邏輯"""
        try:
            # 實際的同步處理邏輯
            result_data = self.process(*args, **kwargs)
            
            return ToolResult(
                status=ToolStatus.COMPLETED,
                data=result_data
            )
            
        except Exception as e:
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e)
            )
    
    @abstractmethod
    def process(self, *args, **kwargs) -> Any:
        """子類需要實作的處理邏輯"""
        pass

# 範例：簡單計算工具
class CalculatorTool(SyncTool):
    """計算機工具"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="執行基本數學運算",
            version="1.0.0"
        )
    
    def process(self, expression: str) -> float:
        """安全的數學表達式計算"""
        # 白名單安全評估
        allowed_chars = set("0123456789+-*/().() ")
        if not set(expression).issubset(allowed_chars):
            raise ValueError("Expression contains invalid characters")
        
        try:
            result = eval(expression)
            if isinstance(result, (int, float)):
                return float(result)
            else:
                raise ValueError("Expression must evaluate to a number")
        except Exception as e:
            raise ValueError(f"Invalid mathematical expression: {e}")
    
    def validate_input(self, expression: str) -> bool:
        return isinstance(expression, str) and len(expression.strip()) > 0
```

#### 異步工具
```python
import asyncio
import aiohttp
from typing import AsyncGenerator

class AsyncTool(BaseTool):
    """異步工具基類"""
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """同步包裝異步執行"""
        try:
            # 在事件循環中執行異步邏輯
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 如果已有事件循環在運行，創建任務
                task = asyncio.create_task(self.async_execute(*args, tool_context=tool_context, **kwargs))
                result_data = loop.run_until_complete(task)
            else:
                # 創建新的事件循環
                result_data = asyncio.run(self.async_execute(*args, tool_context=tool_context, **kwargs))
            
            return ToolResult(
                status=ToolStatus.COMPLETED,
                data=result_data
            )
            
        except Exception as e:
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e)
            )
    
    @abstractmethod
    async def async_execute(self, *args, tool_context: ToolContext, **kwargs) -> Any:
        """子類需要實作的異步執行邏輯"""
        pass

# 範例：HTTP 請求工具
class HTTPRequestTool(AsyncTool):
    """HTTP 請求工具"""
    
    def __init__(self):
        super().__init__(
            name="http_request",
            description="執行 HTTP 請求並返回響應",
            version="1.0.0",
            config={"timeout": 30}
        )
    
    async def async_execute(
        self,
        url: str,
        method: str = "GET",
        headers: Dict[str, str] = None,
        data: Dict[str, Any] = None,
        tool_context: ToolContext = None,
        **kwargs
    ) -> Dict[str, Any]:
        """執行 HTTP 請求"""
        
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
            async with session.request(
                method=method.upper(),
                url=url,
                headers=headers,
                json=data
            ) as response:
                
                result = {
                    "status_code": response.status,
                    "headers": dict(response.headers),
                    "url": str(response.url)
                }
                
                # 根據內容類型解析響應
                content_type = response.headers.get("Content-Type", "").lower()
                
                if "application/json" in content_type:
                    result["data"] = await response.json()
                elif "text/" in content_type:
                    result["data"] = await response.text()
                else:
                    result["data"] = await response.read()
                
                return result
    
    def validate_input(self, url: str, method: str = "GET", **kwargs) -> bool:
        if not isinstance(url, str) or not url.startswith(("http://", "https://")):
            return False
        
        if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD"]:
            return False
        
        return True
```

#### 批處理工具
```python
class BatchTool(BaseTool):
    """批處理工具基類"""
    
    def __init__(self, *args, batch_size: int = 100, **kwargs):
        super().__init__(*args, **kwargs)
        self.batch_size = batch_size
    
    def execute(self, items: List[Any], tool_context: ToolContext, **kwargs) -> ToolResult:
        """批處理執行"""
        try:
            all_results = []
            errors = []
            
            # 分批處理
            for i in range(0, len(items), self.batch_size):
                batch = items[i:i + self.batch_size]
                
                try:
                    batch_results = self.process_batch(batch, tool_context, **kwargs)
                    all_results.extend(batch_results)
                except Exception as e:
                    errors.append({
                        "batch_index": i // self.batch_size,
                        "error": str(e)
                    })
            
            return ToolResult(
                status=ToolStatus.COMPLETED if not errors else ToolStatus.FAILED,
                data={
                    "results": all_results,
                    "processed_count": len(all_results),
                    "errors": errors
                }
            )
            
        except Exception as e:
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e)
            )
    
    @abstractmethod
    def process_batch(self, batch: List[Any], tool_context: ToolContext, **kwargs) -> List[Any]:
        """處理批次項目"""
        pass

# 範例：批量數據處理工具
class DataProcessorTool(BatchTool):
    """批量數據處理工具"""
    
    def __init__(self):
        super().__init__(
            name="data_processor",
            description="批量處理數據項目",
            version="1.0.0",
            batch_size=50
        )
    
    def process_batch(self, batch: List[Dict[str, Any]], tool_context: ToolContext, **kwargs) -> List[Dict[str, Any]]:
        """處理數據批次"""
        processed_items = []
        
        for item in batch:
            # 數據清理和轉換
            processed_item = self.clean_and_transform(item)
            processed_items.append(processed_item)
        
        return processed_items
    
    def clean_and_transform(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """清理和轉換單個數據項"""
        cleaned_item = {}
        
        for key, value in item.items():
            # 清理空值
            if value is not None and value != "":
                # 數據類型轉換
                if isinstance(value, str):
                    cleaned_item[key.lower()] = value.strip()
                else:
                    cleaned_item[key.lower()] = value
        
        # 添加處理時間戳
        cleaned_item["processed_at"] = datetime.now().isoformat()
        
        return cleaned_item
    
    def validate_input(self, items: List[Any]) -> bool:
        return isinstance(items, list) and all(isinstance(item, dict) for item in items)
```

---

## 📡 進階工具開發

### 1. 數據庫工具

```python
# tools/database/db_tools.py
import sqlite3
import psycopg2
from google.cloud import bigquery
from typing import List, Dict, Any, Optional, Union
import pandas as pd

class DatabaseTool(SyncTool):
    """通用數據庫工具"""
    
    def __init__(self, db_type: str, connection_config: Dict[str, Any]):
        super().__init__(
            name=f"{db_type}_database_tool",
            description=f"Execute queries on {db_type} database",
            version="1.0.0"
        )
        self.db_type = db_type.lower()
        self.connection_config = connection_config
        self.connection = None
    
    def connect(self):
        """建立數據庫連接"""
        if self.connection is not None:
            return self.connection
        
        if self.db_type == "sqlite":
            self.connection = sqlite3.connect(
                self.connection_config.get("database", ":memory:"),
                check_same_thread=False
            )
            # 啟用行工廠以獲取字典結果
            self.connection.row_factory = sqlite3.Row
            
        elif self.db_type == "postgresql":
            self.connection = psycopg2.connect(
                host=self.connection_config.get("host", "localhost"),
                port=self.connection_config.get("port", 5432),
                database=self.connection_config.get("database"),
                user=self.connection_config.get("user"),
                password=self.connection_config.get("password")
            )
            
        elif self.db_type == "bigquery":
            self.connection = bigquery.Client(
                project=self.connection_config.get("project_id")
            )
        
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")
        
        return self.connection
    
    def process(
        self,
        query: str,
        parameters: Dict[str, Any] = None,
        fetch_size: int = 1000
    ) -> Dict[str, Any]:
        """執行數據庫查詢"""
        
        connection = self.connect()
        parameters = parameters or {}
        
        try:
            if self.db_type in ["sqlite", "postgresql"]:
                return self._execute_sql_query(connection, query, parameters, fetch_size)
            elif self.db_type == "bigquery":
                return self._execute_bigquery(connection, query, parameters)
            else:
                raise ValueError(f"Query execution not implemented for {self.db_type}")
                
        except Exception as e:
            raise RuntimeError(f"Database query failed: {str(e)}")
    
    def _execute_sql_query(
        self,
        connection: Union[sqlite3.Connection, psycopg2.extensions.connection],
        query: str,
        parameters: Dict[str, Any],
        fetch_size: int
    ) -> Dict[str, Any]:
        """執行 SQL 查詢"""
        
        cursor = connection.cursor()
        
        try:
            # 執行查詢
            if self.db_type == "sqlite":
                cursor.execute(query, parameters)
            else:  # PostgreSQL
                cursor.execute(query, parameters)
            
            # 獲取結果
            if query.strip().upper().startswith("SELECT"):
                # 查詢操作
                if self.db_type == "sqlite":
                    rows = cursor.fetchmany(fetch_size)
                    results = [dict(row) for row in rows]
                else:  # PostgreSQL
                    rows = cursor.fetchmany(fetch_size)
                    column_names = [desc[0] for desc in cursor.description]
                    results = [dict(zip(column_names, row)) for row in rows]
                
                return {
                    "type": "query_result",
                    "data": results,
                    "row_count": len(results),
                    "has_more": len(results) == fetch_size
                }
            else:
                # 修改操作
                connection.commit()
                return {
                    "type": "modification_result",
                    "rows_affected": cursor.rowcount,
                    "message": "Query executed successfully"
                }
                
        finally:
            cursor.close()
    
    def _execute_bigquery(
        self,
        client: bigquery.Client,
        query: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """執行 BigQuery 查詢"""
        
        # 配置查詢作業
        job_config = bigquery.QueryJobConfig()
        
        # 設置參數
        if parameters:
            job_config.query_parameters = [
                bigquery.ScalarQueryParameter(key, "STRING", value)
                for key, value in parameters.items()
            ]
        
        # 執行查詢
        query_job = client.query(query, job_config=job_config)
        results = query_job.result()
        
        # 轉換為字典列表
        data = []
        for row in results:
            row_dict = {}
            for field in results.schema:
                row_dict[field.name] = row[field.name]
            data.append(row_dict)
        
        return {
            "type": "bigquery_result",
            "data": data,
            "row_count": len(data),
            "bytes_processed": query_job.total_bytes_processed,
            "job_id": query_job.job_id
        }
    
    def validate_input(self, query: str, parameters: Dict[str, Any] = None) -> bool:
        """驗證查詢輸入"""
        if not isinstance(query, str) or len(query.strip()) == 0:
            return False
        
        # 基本 SQL 注入檢查
        dangerous_keywords = [
            "DROP", "DELETE", "TRUNCATE", "INSERT", "UPDATE", 
            "CREATE", "ALTER", "EXEC", "EXECUTE"
        ]
        
        query_upper = query.upper()
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                # 允許在參數化查詢中使用某些關鍵字
                if parameters is None:
                    return False
        
        return True
    
    def close(self):
        """關閉數據庫連接"""
        if self.connection:
            if self.db_type in ["sqlite", "postgresql"]:
                self.connection.close()
            self.connection = None
```

### 2. 文件處理工具

```python
# tools/file/file_tools.py
import os
import json
import csv
import yaml
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Union, Optional
import logging

logger = logging.getLogger(__name__)

class FileOperationTool(SyncTool):
    """文件操作工具"""
    
    def __init__(self, base_directory: str = None):
        super().__init__(
            name="file_operation",
            description="執行文件讀取、寫入和操作",
            version="1.0.0"
        )
        self.base_directory = Path(base_directory) if base_directory else Path.cwd()
    
    def process(
        self,
        operation: str,
        file_path: str,
        data: Any = None,
        encoding: str = "utf-8",
        **kwargs
    ) -> Dict[str, Any]:
        """執行文件操作"""
        
        # 安全路徑檢查
        safe_path = self._get_safe_path(file_path)
        
        if operation == "read":
            return self._read_file(safe_path, encoding, **kwargs)
        elif operation == "write":
            return self._write_file(safe_path, data, encoding, **kwargs)
        elif operation == "append":
            return self._append_file(safe_path, data, encoding, **kwargs)
        elif operation == "delete":
            return self._delete_file(safe_path)
        elif operation == "list":
            return self._list_directory(safe_path, **kwargs)
        elif operation == "exists":
            return self._check_exists(safe_path)
        elif operation == "info":
            return self._get_file_info(safe_path)
        else:
            raise ValueError(f"Unsupported operation: {operation}")
    
    def _get_safe_path(self, file_path: str) -> Path:
        """獲取安全的文件路徑"""
        path = Path(file_path)
        
        # 如果是相對路徑，基於基礎目錄
        if not path.is_absolute():
            path = self.base_directory / path
        
        # 解析路徑以防止目錄遍歷攻擊
        resolved_path = path.resolve()
        
        # 確保路徑在允許的基礎目錄內
        try:
            resolved_path.relative_to(self.base_directory.resolve())
        except ValueError:
            raise SecurityError(f"Path {file_path} is outside allowed directory")
        
        return resolved_path
    
    def _read_file(self, file_path: Path, encoding: str, **kwargs) -> Dict[str, Any]:
        """讀取文件"""
        if not file_path.exists():
            raise FileNotFoundError(f"File {file_path} does not exist")
        
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == ".json":
                with open(file_path, "r", encoding=encoding) as f:
                    content = json.load(f)
            elif file_extension == ".yaml" or file_extension == ".yml":
                with open(file_path, "r", encoding=encoding) as f:
                    content = yaml.safe_load(f)
            elif file_extension == ".csv":
                content = pd.read_csv(file_path, encoding=encoding).to_dict("records")
            elif file_extension in [".xlsx", ".xls"]:
                content = pd.read_excel(file_path).to_dict("records")
            else:
                # 純文本文件
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
            
            return {
                "operation": "read",
                "file_path": str(file_path),
                "content": content,
                "file_size": file_path.stat().st_size,
                "file_type": file_extension,
                "encoding": encoding
            }
            
        except Exception as e:
            raise RuntimeError(f"Failed to read file {file_path}: {str(e)}")
    
    def _write_file(self, file_path: Path, data: Any, encoding: str, **kwargs) -> Dict[str, Any]:
        """寫入文件"""
        
        # 確保目錄存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_extension = file_path.suffix.lower()
        overwrite = kwargs.get("overwrite", False)
        
        # 檢查文件是否已存在
        if file_path.exists() and not overwrite:
            raise FileExistsError(f"File {file_path} already exists and overwrite=False")
        
        try:
            if file_extension == ".json":
                with open(file_path, "w", encoding=encoding) as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            elif file_extension == ".yaml" or file_extension == ".yml":
                with open(file_path, "w", encoding=encoding) as f:
                    yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
            elif file_extension == ".csv":
                if isinstance(data, list) and all(isinstance(item, dict) for item in data):
                    df = pd.DataFrame(data)
                    df.to_csv(file_path, index=False, encoding=encoding)
                else:
                    raise ValueError("CSV data must be a list of dictionaries")
            elif file_extension in [".xlsx", ".xls"]:
                if isinstance(data, list) and all(isinstance(item, dict) for item in data):
                    df = pd.DataFrame(data)
                    df.to_excel(file_path, index=False)
                else:
                    raise ValueError("Excel data must be a list of dictionaries")
            else:
                # 純文本文件
                with open(file_path, "w", encoding=encoding) as f:
                    if isinstance(data, str):
                        f.write(data)
                    else:
                        f.write(str(data))
            
            file_size = file_path.stat().st_size
            
            return {
                "operation": "write",
                "file_path": str(file_path),
                "bytes_written": file_size,
                "file_type": file_extension,
                "encoding": encoding
            }
            
        except Exception as e:
            raise RuntimeError(f"Failed to write file {file_path}: {str(e)}")
    
    def _list_directory(self, dir_path: Path, **kwargs) -> Dict[str, Any]:
        """列出目錄內容"""
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory {dir_path} does not exist")
        
        if not dir_path.is_dir():
            raise NotADirectoryError(f"Path {dir_path} is not a directory")
        
        recursive = kwargs.get("recursive", False)
        pattern = kwargs.get("pattern", "*")
        
        files = []
        directories = []
        
        if recursive:
            items = dir_path.rglob(pattern)
        else:
            items = dir_path.glob(pattern)
        
        for item in items:
            item_info = {
                "name": item.name,
                "path": str(item.relative_to(self.base_directory)),
                "size": item.stat().st_size if item.is_file() else 0,
                "modified": item.stat().st_mtime,
                "is_directory": item.is_dir()
            }
            
            if item.is_file():
                files.append(item_info)
            elif item.is_dir():
                directories.append(item_info)
        
        return {
            "operation": "list",
            "directory": str(dir_path),
            "files": files,
            "directories": directories,
            "total_files": len(files),
            "total_directories": len(directories)
        }
    
    def validate_input(self, operation: str, file_path: str, **kwargs) -> bool:
        """驗證輸入參數"""
        if not isinstance(operation, str) or operation not in [
            "read", "write", "append", "delete", "list", "exists", "info"
        ]:
            return False
        
        if not isinstance(file_path, str) or len(file_path.strip()) == 0:
            return False
        
        # 檢查惡意路徑
        if ".." in file_path or file_path.startswith("/"):
            return False
        
        return True

class SecurityError(Exception):
    """安全性錯誤"""
    pass
```

### 3. API 整合工具

```python
# tools/integration/api_tools.py
import requests
import aiohttp
import asyncio
from typing import Dict, Any, Optional, List
import time
import hashlib
from urllib.parse import urlencode, urljoin
import logging

logger = logging.getLogger(__name__)

class APIIntegrationTool(AsyncTool):
    """API 整合工具"""
    
    def __init__(self, api_config: Dict[str, Any]):
        super().__init__(
            name="api_integration",
            description="整合外部 API 服務",
            version="1.0.0",
            config=api_config
        )
        
        self.base_url = api_config.get("base_url", "")
        self.api_key = api_config.get("api_key", "")
        self.auth_type = api_config.get("auth_type", "api_key")
        self.rate_limit = api_config.get("rate_limit", 100)  # 每分鐘請求數
        self.retry_count = api_config.get("retry_count", 3)
        
        # 速率限制追蹤
        self.request_times: List[float] = []
    
    async def async_execute(
        self,
        endpoint: str,
        method: str = "GET",
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: Dict[str, Any] = None,
        json_data: Dict[str, Any] = None,
        tool_context: ToolContext = None,
        **kwargs
    ) -> Dict[str, Any]:
        """執行 API 請求"""
        
        # 速率限制檢查
        await self._check_rate_limit()
        
        # 構建完整 URL
        url = urljoin(self.base_url, endpoint)
        
        # 準備請求頭
        request_headers = self._prepare_headers(headers)
        
        # 準備身份驗證
        auth_headers = self._prepare_auth()
        request_headers.update(auth_headers)
        
        # 執行請求
        async with aiohttp.ClientSession() as session:
            try:
                async with session.request(
                    method=method.upper(),
                    url=url,
                    headers=request_headers,
                    params=params,
                    data=data,
                    json=json_data,
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                ) as response:
                    
                    # 記錄請求時間
                    self.request_times.append(time.time())
                    
                    # 處理響應
                    result = await self._process_response(response, tool_context)
                    
                    return result
                    
            except aiohttp.ClientError as e:
                raise RuntimeError(f"API request failed: {str(e)}")
            except asyncio.TimeoutError:
                raise RuntimeError(f"API request timed out after {self.timeout} seconds")
    
    def _prepare_headers(self, custom_headers: Dict[str, str] = None) -> Dict[str, str]:
        """準備請求頭"""
        headers = {
            "User-Agent": "ADK-Agent/1.0",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        if custom_headers:
            headers.update(custom_headers)
        
        return headers
    
    def _prepare_auth(self) -> Dict[str, str]:
        """準備身份驗證"""
        auth_headers = {}
        
        if self.auth_type == "api_key":
            if self.api_key:
                auth_headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.auth_type == "header":
            api_key_header = self.config.get("api_key_header", "X-API-Key")
            auth_headers[api_key_header] = self.api_key
        elif self.auth_type == "basic":
            import base64
            username = self.config.get("username", "")
            password = self.config.get("password", "")
            credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
            auth_headers["Authorization"] = f"Basic {credentials}"
        
        return auth_headers
    
    async def _process_response(
        self, 
        response: aiohttp.ClientResponse,
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """處理 API 響應"""
        
        result = {
            "status_code": response.status,
            "headers": dict(response.headers),
            "url": str(response.url)
        }
        
        # 檢查響應狀態
        if response.status >= 400:
            error_text = await response.text()
            raise RuntimeError(f"API error {response.status}: {error_text}")
        
        # 解析響應內容
        content_type = response.headers.get("Content-Type", "").lower()
        
        if "application/json" in content_type:
            result["data"] = await response.json()
            result["content_type"] = "json"
        elif "text/" in content_type:
            result["data"] = await response.text()
            result["content_type"] = "text"
        elif "image/" in content_type:
            result["data"] = await response.read()
            result["content_type"] = "binary"
        else:
            result["data"] = await response.read()
            result["content_type"] = "binary"
        
        # 解析分頁資訊（如果存在）
        pagination_info = self._extract_pagination_info(response.headers)
        if pagination_info:
            result["pagination"] = pagination_info
        
        # 解析速率限制資訊
        rate_limit_info = self._extract_rate_limit_info(response.headers)
        if rate_limit_info:
            result["rate_limit"] = rate_limit_info
        
        return result
    
    def _extract_pagination_info(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """提取分頁資訊"""
        pagination = {}
        
        # 常見的分頁標頭
        if "X-Total-Count" in headers:
            pagination["total_count"] = int(headers["X-Total-Count"])
        
        if "X-Page" in headers:
            pagination["current_page"] = int(headers["X-Page"])
        
        if "X-Per-Page" in headers:
            pagination["per_page"] = int(headers["X-Per-Page"])
        
        if "Link" in headers:
            pagination["links"] = self._parse_link_header(headers["Link"])
        
        return pagination if pagination else None
    
    def _extract_rate_limit_info(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """提取速率限制資訊"""
        rate_limit = {}
        
        # 常見的速率限制標頭
        if "X-RateLimit-Limit" in headers:
            rate_limit["limit"] = int(headers["X-RateLimit-Limit"])
        
        if "X-RateLimit-Remaining" in headers:
            rate_limit["remaining"] = int(headers["X-RateLimit-Remaining"])
        
        if "X-RateLimit-Reset" in headers:
            rate_limit["reset"] = int(headers["X-RateLimit-Reset"])
        
        return rate_limit if rate_limit else None
    
    async def _check_rate_limit(self):
        """檢查速率限制"""
        current_time = time.time()
        
        # 清理超過1分鐘的請求記錄
        self.request_times = [
            req_time for req_time in self.request_times
            if current_time - req_time < 60
        ]
        
        # 檢查是否超過速率限制
        if len(self.request_times) >= self.rate_limit:
            # 計算等待時間
            oldest_request = min(self.request_times)
            wait_time = 60 - (current_time - oldest_request)
            
            if wait_time > 0:
                logger.info(f"Rate limit reached, waiting {wait_time:.2f} seconds")
                await asyncio.sleep(wait_time)
    
    def validate_input(
        self,
        endpoint: str,
        method: str = "GET",
        **kwargs
    ) -> bool:
        """驗證輸入參數"""
        if not isinstance(endpoint, str) or len(endpoint.strip()) == 0:
            return False
        
        if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]:
            return False
        
        return True

# 專用 API 工具範例
class OpenAITool(APIIntegrationTool):
    """OpenAI API 工具"""
    
    def __init__(self, api_key: str):
        config = {
            "base_url": "https://api.openai.com/v1/",
            "api_key": api_key,
            "auth_type": "api_key",
            "rate_limit": 60  # 每分鐘60次請求
        }
        super().__init__(config)
        self.name = "openai_api"
        self.description = "OpenAI API 整合工具"
    
    async def generate_text(
        self,
        prompt: str,
        model: str = "gpt-3.5-turbo",
        max_tokens: int = 150,
        temperature: float = 0.7,
        tool_context: ToolContext = None
    ) -> str:
        """生成文本"""
        
        response = await self.async_execute(
            endpoint="chat/completions",
            method="POST",
            json_data={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": temperature
            },
            tool_context=tool_context
        )
        
        if response["status_code"] == 200:
            choices = response["data"].get("choices", [])
            if choices:
                return choices[0]["message"]["content"]
        
        raise RuntimeError("Failed to generate text from OpenAI API")

class SlackTool(APIIntegrationTool):
    """Slack API 工具"""
    
    def __init__(self, bot_token: str):
        config = {
            "base_url": "https://slack.com/api/",
            "api_key": bot_token,
            "auth_type": "api_key",
            "rate_limit": 50  # Slack 有不同的速率限制
        }
        super().__init__(config)
        self.name = "slack_api"
        self.description = "Slack API 整合工具"
    
    async def send_message(
        self,
        channel: str,
        text: str,
        thread_ts: str = None,
        tool_context: ToolContext = None
    ) -> Dict[str, Any]:
        """發送 Slack 訊息"""
        
        message_data = {
            "channel": channel,
            "text": text
        }
        
        if thread_ts:
            message_data["thread_ts"] = thread_ts
        
        response = await self.async_execute(
            endpoint="chat.postMessage",
            method="POST",
            json_data=message_data,
            tool_context=tool_context
        )
        
        if response["status_code"] == 200 and response["data"].get("ok"):
            return {
                "message_ts": response["data"]["ts"],
                "channel": response["data"]["channel"],
                "message": text
            }
        
        raise RuntimeError(f"Failed to send Slack message: {response['data'].get('error', 'Unknown error')}")
```

---

## 🧪 工具測試與調試

### 1. 單元測試框架

```python
# tests/test_tools.py
import unittest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from tools.base.tool_foundation import ToolContext, ToolResult, ToolStatus
from tools.file.file_tools import FileOperationTool
from tools.integration.api_tools import HTTPRequestTool

class ToolTestCase(unittest.TestCase):
    """工具測試基類"""
    
    def setUp(self):
        """設置測試環境"""
        self.tool_context = ToolContext(session_id="test_session", user_id="test_user")
        self.temp_dir = "/tmp/adk_test"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def tearDown(self):
        """清理測試環境"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def assert_tool_result_success(self, result: ToolResult):
        """斷言工具執行成功"""
        self.assertIsInstance(result, ToolResult)
        self.assertEqual(result.status, ToolStatus.COMPLETED)
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.data)
    
    def assert_tool_result_failure(self, result: ToolResult, expected_error: str = None):
        """斷言工具執行失敗"""
        self.assertIsInstance(result, ToolResult)
        self.assertEqual(result.status, ToolStatus.FAILED)
        self.assertIsNotNone(result.error)
        if expected_error:
            self.assertIn(expected_error, result.error)

class TestFileOperationTool(ToolTestCase):
    """文件操作工具測試"""
    
    def setUp(self):
        super().setUp()
        self.file_tool = FileOperationTool(base_directory=self.temp_dir)
    
    def test_write_and_read_text_file(self):
        """測試文本文件讀寫"""
        test_content = "Hello, ADK Tools!"
        file_path = "test.txt"
        
        # 寫入文件
        write_result = self.file_tool(
            operation="write",
            file_path=file_path,
            data=test_content,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(write_result)
        
        # 讀取文件
        read_result = self.file_tool(
            operation="read",
            file_path=file_path,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(read_result)
        self.assertEqual(read_result.data["content"], test_content)
    
    def test_write_and_read_json_file(self):
        """測試 JSON 文件讀寫"""
        test_data = {"name": "ADK", "version": "1.0.0", "features": ["agents", "tools"]}
        file_path = "test.json"
        
        # 寫入 JSON 文件
        write_result = self.file_tool(
            operation="write",
            file_path=file_path,
            data=test_data,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(write_result)
        
        # 讀取 JSON 文件
        read_result = self.file_tool(
            operation="read",
            file_path=file_path,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(read_result)
        self.assertEqual(read_result.data["content"], test_data)
    
    def test_invalid_operation(self):
        """測試無效操作"""
        result = self.file_tool(
            operation="invalid_operation",
            file_path="test.txt",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "Unsupported operation")
    
    def test_security_path_traversal(self):
        """測試路徑遍歷安全性"""
        result = self.file_tool(
            operation="read",
            file_path="../../../etc/passwd",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "outside allowed directory")

class TestHTTPRequestTool(ToolTestCase):
    """HTTP 請求工具測試"""
    
    def setUp(self):
        super().setUp()
        self.http_tool = HTTPRequestTool()
    
    @patch('aiohttp.ClientSession.request')
    def test_successful_get_request(self, mock_request):
        """測試成功的 GET 請求"""
        # 模擬響應
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {"Content-Type": "application/json"}
        mock_response.url = "https://api.example.com/test"
        mock_response.json.return_value = {"message": "success"}
        
        mock_request.return_value.__aenter__.return_value = mock_response
        
        # 執行請求
        result = self.http_tool(
            url="https://api.example.com/test",
            method="GET",
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_success(result)
        self.assertEqual(result.data["status_code"], 200)
        self.assertEqual(result.data["data"], {"message": "success"})
    
    @patch('aiohttp.ClientSession.request')
    def test_failed_request(self, mock_request):
        """測試失敗的請求"""
        # 模擬錯誤響應
        mock_response = AsyncMock()
        mock_response.status = 404
        mock_response.text.return_value = "Not Found"
        
        mock_request.return_value.__aenter__.return_value = mock_response
        
        # 執行請求
        result = self.http_tool(
            url="https://api.example.com/nonexistent",
            method="GET",
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_failure(result, "API error 404")
    
    def test_invalid_url(self):
        """測試無效 URL"""
        result = self.http_tool(
            url="invalid-url",
            method="GET",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "Input validation failed")

class TestToolPerformance(ToolTestCase):
    """工具性能測試"""
    
    def test_tool_execution_time(self):
        """測試工具執行時間"""
        from tools.base.tool_foundation import CalculatorTool
        
        calc_tool = CalculatorTool()
        
        # 執行簡單計算
        result = calc_tool(
            expression="2 + 2",
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_success(result)
        self.assertLess(result.execution_time, 1.0)  # 應該在1秒內完成
    
    def test_batch_processing_performance(self):
        """測試批處理性能"""
        from tools.base.tool_foundation import DataProcessorTool
        
        processor = DataProcessorTool()
        
        # 準備大量測試數據
        test_data = [
            {"id": i, "name": f"item_{i}", "value": i * 10}
            for i in range(1000)
        ]
        
        result = processor(
            items=test_data,
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_success(result)
        self.assertEqual(result.data["processed_count"], 1000)
        self.assertLess(result.execution_time, 10.0)  # 應該在10秒內完成

# 運行測試
if __name__ == "__main__":
    unittest.main()
```

### 2. 工具調試助手

```python
# tools/debug/debug_tools.py
import inspect
import json
import logging
from typing import Any, Dict, List
from datetime import datetime
from tools.base.tool_foundation import BaseTool, ToolResult, ToolStatus, ToolContext

class DebugTool(BaseTool):
    """調試工具"""
    
    def __init__(self):
        super().__init__(
            name="debug_tool",
            description="工具執行調試和診斷",
            version="1.0.0"
        )
        self.debug_log = []
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """執行調試操作"""
        debug_info = self.collect_debug_info(tool_context, *args, **kwargs)
        
        return ToolResult(
            status=ToolStatus.COMPLETED,
            data=debug_info
        )
    
    def collect_debug_info(self, tool_context: ToolContext, *args, **kwargs) -> Dict[str, Any]:
        """收集調試資訊"""
        
        # 獲取調用棧資訊
        frame = inspect.currentframe()
        caller_info = []
        
        while frame:
            caller_info.append({
                "filename": frame.f_code.co_filename,
                "function": frame.f_code.co_name,
                "line_number": frame.f_lineno,
                "local_vars": dict(frame.f_locals.keys())  # 只保留變數名，不保留值
            })
            frame = frame.f_back
        
        # 分析工具上下文
        context_info = {
            "session_id": tool_context.session_id,
            "user_id": tool_context.user_id,
            "state_keys": list(tool_context.state.keys()),
            "shared_data_keys": list(tool_context.shared_data.keys()),
            "execution_history_count": len(tool_context.execution_history),
            "created_at": tool_context.created_at.isoformat()
        }
        
        # 分析執行統計
        execution_stats = tool_context.get_execution_stats()
        
        debug_info = {
            "timestamp": datetime.now().isoformat(),
            "caller_stack": caller_info[-5:],  # 只保留最近5層
            "context_info": context_info,
            "execution_stats": execution_stats,
            "input_args": self._serialize_args(args),
            "input_kwargs": self._serialize_kwargs(kwargs)
        }
        
        # 保存到調試日誌
        self.debug_log.append(debug_info)
        
        # 限制日誌大小
        if len(self.debug_log) > 100:
            self.debug_log = self.debug_log[-50:]
        
        return debug_info
    
    def _serialize_args(self, args) -> List[str]:
        """序列化參數"""
        serialized = []
        for arg in args:
            try:
                if isinstance(arg, (str, int, float, bool, list, dict)):
                    serialized.append(str(arg)[:200])  # 限制長度
                else:
                    serialized.append(f"<{type(arg).__name__}>")
            except:
                serialized.append("<unserializable>")
        return serialized
    
    def _serialize_kwargs(self, kwargs) -> Dict[str, str]:
        """序列化關鍵字參數"""
        serialized = {}
        for key, value in kwargs.items():
            try:
                if isinstance(value, (str, int, float, bool, list, dict)):
                    serialized[key] = str(value)[:200]  # 限制長度
                else:
                    serialized[key] = f"<{type(value).__name__}>"
            except:
                serialized[key] = "<unserializable>"
        return serialized
    
    def get_debug_summary(self) -> Dict[str, Any]:
        """獲取調試摘要"""
        if not self.debug_log:
            return {"message": "No debug information available"}
        
        recent_errors = []
        for entry in self.debug_log[-10:]:  # 最近10次調用
            if "error" in str(entry).lower():
                recent_errors.append(entry)
        
        return {
            "total_debug_entries": len(self.debug_log),
            "recent_errors_count": len(recent_errors),
            "recent_errors": recent_errors,
            "last_debug_entry": self.debug_log[-1] if self.debug_log else None
        }

class ToolProfiler:
    """工具性能分析器"""
    
    def __init__(self):
        self.profiles = {}
        self.enabled = True
    
    def profile_tool(self, tool: BaseTool):
        """為工具添加性能分析"""
        if not self.enabled:
            return tool
        
        original_execute = tool.execute
        
        def profiled_execute(*args, tool_context: ToolContext, **kwargs):
            start_time = time.time()
            memory_before = self._get_memory_usage()
            
            try:
                result = original_execute(*args, tool_context=tool_context, **kwargs)
                
                end_time = time.time()
                memory_after = self._get_memory_usage()
                
                profile_data = {
                    "tool_name": tool.name,
                    "execution_time": end_time - start_time,
                    "memory_before": memory_before,
                    "memory_after": memory_after,
                    "memory_delta": memory_after - memory_before,
                    "timestamp": datetime.now().isoformat(),
                    "success": result.status == ToolStatus.COMPLETED
                }
                
                self._record_profile(tool.name, profile_data)
                
                return result
                
            except Exception as e:
                end_time = time.time()
                profile_data = {
                    "tool_name": tool.name,
                    "execution_time": end_time - start_time,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat(),
                    "success": False
                }
                
                self._record_profile(tool.name, profile_data)
                raise
        
        tool.execute = profiled_execute
        return tool
    
    def _get_memory_usage(self) -> float:
        """獲取記憶體使用量 (MB)"""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            return 0.0
    
    def _record_profile(self, tool_name: str, profile_data: Dict[str, Any]):
        """記錄性能數據"""
        if tool_name not in self.profiles:
            self.profiles[tool_name] = []
        
        self.profiles[tool_name].append(profile_data)
        
        # 限制記錄數量
        if len(self.profiles[tool_name]) > 1000:
            self.profiles[tool_name] = self.profiles[tool_name][-500:]
    
    def get_performance_report(self, tool_name: str = None) -> Dict[str, Any]:
        """獲取性能報告"""
        if tool_name:
            return self._generate_tool_report(tool_name)
        else:
            return self._generate_summary_report()
    
    def _generate_tool_report(self, tool_name: str) -> Dict[str, Any]:
        """生成單個工具的性能報告"""
        if tool_name not in self.profiles:
            return {"error": f"No profile data for tool {tool_name}"}
        
        profiles = self.profiles[tool_name]
        successful_profiles = [p for p in profiles if p.get("success", False)]
        
        if not successful_profiles:
            return {"error": f"No successful executions for tool {tool_name}"}
        
        execution_times = [p["execution_time"] for p in successful_profiles]
        memory_deltas = [p.get("memory_delta", 0) for p in successful_profiles]
        
        return {
            "tool_name": tool_name,
            "total_executions": len(profiles),
            "successful_executions": len(successful_profiles),
            "success_rate": len(successful_profiles) / len(profiles),
            "avg_execution_time": sum(execution_times) / len(execution_times),
            "min_execution_time": min(execution_times),
            "max_execution_time": max(execution_times),
            "avg_memory_delta": sum(memory_deltas) / len(memory_deltas),
            "recent_executions": profiles[-10:]
        }
    
    def _generate_summary_report(self) -> Dict[str, Any]:
        """生成總體性能報告"""
        summary = {
            "total_tools_profiled": len(self.profiles),
            "tool_summaries": {}
        }
        
        for tool_name in self.profiles:
            tool_report = self._generate_tool_report(tool_name)
            if "error" not in tool_report:
                summary["tool_summaries"][tool_name] = {
                    "success_rate": tool_report["success_rate"],
                    "avg_execution_time": tool_report["avg_execution_time"],
                    "total_executions": tool_report["total_executions"]
                }
        
        return summary
```

---

## 🚀 工具最佳實踐

### 1. 設計原則

#### 單一責任原則
```python
# ❌ 不好的設計：一個工具做太多事情
class BadMultiTool(BaseTool):
    def process(self, operation, *args):
        if operation == "calculate":
            return self.calculate(args[0])
        elif operation == "send_email":
            return self.send_email(args[0], args[1])
        elif operation == "query_database":
            return self.query_db(args[0])

# ✅ 好的設計：每個工具負責一件事
class CalculatorTool(BaseTool):
    def process(self, expression):
        return self.calculate(expression)

class EmailTool(BaseTool):
    def process(self, recipient, message):
        return self.send_email(recipient, message)

class DatabaseTool(BaseTool):
    def process(self, query):
        return self.execute_query(query)
```

#### 輸入驗證
```python
class SecureFileTool(BaseTool):
    def validate_input(self, file_path: str, operation: str) -> bool:
        # 1. 類型檢查
        if not isinstance(file_path, str) or not isinstance(operation, str):
            return False
        
        # 2. 路徑安全檢查
        if ".." in file_path or file_path.startswith("/"):
            return False
        
        # 3. 操作有效性檢查
        if operation not in ["read", "write", "delete"]:
            return False
        
        # 4. 文件擴展名檢查
        allowed_extensions = [".txt", ".json", ".csv", ".yaml"]
        if not any(file_path.endswith(ext) for ext in allowed_extensions):
            return False
        
        return True
```

#### 錯誤處理
```python
class RobustAPITool(AsyncTool):
    async def async_execute(self, url: str, **kwargs) -> Any:
        max_retries = 3
        base_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                response = await self._make_request(url, **kwargs)
                return response
                
            except aiohttp.ClientConnectionError as e:
                if attempt == max_retries - 1:
                    raise RuntimeError(f"Connection failed after {max_retries} attempts: {e}")
                
                # 指數退避重試
                delay = base_delay * (2 ** attempt)
                await asyncio.sleep(delay)
                
            except aiohttp.ClientResponseError as e:
                if e.status >= 500 and attempt < max_retries - 1:
                    # 服務器錯誤才重試
                    delay = base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                else:
                    raise RuntimeError(f"API error {e.status}: {e.message}")
                    
            except Exception as e:
                # 其他錯誤不重試
                raise RuntimeError(f"Unexpected error: {e}")
```

### 2. 性能優化

#### 連接池
```python
class OptimizedDatabaseTool(BaseTool):
    _connection_pool = None
    _pool_lock = threading.Lock()
    
    @classmethod
    def get_connection_pool(cls, config: Dict[str, Any]):
        if cls._connection_pool is None:
            with cls._pool_lock:
                if cls._connection_pool is None:
                    cls._connection_pool = psycopg2.pool.ThreadedConnectionPool(
                        minconn=1,
                        maxconn=10,
                        **config
                    )
        return cls._connection_pool
    
    def process(self, query: str, parameters: Dict[str, Any] = None):
        pool = self.get_connection_pool(self.config)
        connection = pool.getconn()
        
        try:
            # 執行查詢
            with connection.cursor() as cursor:
                cursor.execute(query, parameters)
                return cursor.fetchall()
        finally:
            pool.putconn(connection)
```

#### 緩存機制
```python
from functools import lru_cache
import hashlib

class CachedAPITool(AsyncTool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cache_ttl = self.config.get("cache_ttl", 300)  # 5分鐘
        self.cache = {}
    
    async def async_execute(self, url: str, **kwargs) -> Any:
        # 生成緩存鍵
        cache_key = self._generate_cache_key(url, kwargs)
        
        # 檢查緩存
        cached_result = self._get_from_cache(cache_key)
        if cached_result is not None:
            return cached_result
        
        # 執行 API 調用
        result = await self._make_api_request(url, **kwargs)
        
        # 緩存結果
        self._set_cache(cache_key, result)
        
        return result
    
    def _generate_cache_key(self, url: str, kwargs: Dict[str, Any]) -> str:
        # 創建緩存鍵
        key_data = {"url": url, **kwargs}
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_from_cache(self, key: str) -> Optional[Any]:
        if key in self.cache:
            entry = self.cache[key]
            if time.time() - entry["timestamp"] < self.cache_ttl:
                return entry["data"]
            else:
                del self.cache[key]
        return None
    
    def _set_cache(self, key: str, data: Any):
        self.cache[key] = {
            "data": data,
            "timestamp": time.time()
        }
        
        # 清理過期緩存
        self._cleanup_expired_cache()
    
    def _cleanup_expired_cache(self):
        current_time = time.time()
        expired_keys = [
            key for key, entry in self.cache.items()
            if current_time - entry["timestamp"] >= self.cache_ttl
        ]
        
        for key in expired_keys:
            del self.cache[key]
```

### 3. 監控和觀測

```python
class ObservableTool(BaseTool):
    """可觀測的工具基類"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metrics = {
            "total_calls": 0,
            "successful_calls": 0,
            "failed_calls": 0,
            "total_execution_time": 0.0,
            "last_error": None,
            "last_success": None
        }
    
    def before_execute(self, *args, **kwargs):
        super().before_execute(*args, **kwargs)
        self.metrics["total_calls"] += 1
        
        # 發送開始事件
        self._emit_metric("tool.execution.started", {
            "tool_name": self.name,
            "timestamp": time.time()
        })
    
    def after_execute(self, result: ToolResult):
        super().after_execute(result)
        
        # 更新指標
        if result.status == ToolStatus.COMPLETED:
            self.metrics["successful_calls"] += 1
            self.metrics["last_success"] = time.time()
        else:
            self.metrics["failed_calls"] += 1
            self.metrics["last_error"] = {
                "timestamp": time.time(),
                "error": result.error
            }
        
        self.metrics["total_execution_time"] += result.execution_time
        
        # 發送完成事件
        self._emit_metric("tool.execution.completed", {
            "tool_name": self.name,
            "status": result.status.value,
            "execution_time": result.execution_time,
            "timestamp": time.time()
        })
    
    def _emit_metric(self, event_type: str, data: Dict[str, Any]):
        """發送指標事件"""
        # 可以整合到監控系統，如 Prometheus, DataDog 等
        logger.info(f"METRIC: {event_type}", extra=data)
    
    def get_health_status(self) -> Dict[str, Any]:
        """獲取健康狀態"""
        total_calls = self.metrics["total_calls"]
        if total_calls == 0:
            return {"status": "unknown", "reason": "no_calls"}
        
        success_rate = self.metrics["successful_calls"] / total_calls
        avg_execution_time = self.metrics["total_execution_time"] / total_calls
        
        if success_rate < 0.9:
            status = "unhealthy"
            reason = f"low_success_rate_{success_rate:.2%}"
        elif avg_execution_time > 10.0:
            status = "degraded"
            reason = f"slow_execution_{avg_execution_time:.2f}s"
        else:
            status = "healthy"
            reason = "all_good"
        
        return {
            "status": status,
            "reason": reason,
            "metrics": self.metrics.copy(),
            "avg_execution_time": avg_execution_time,
            "success_rate": success_rate
        }
```

這個工具開發指南涵蓋了從基礎工具實作到進階功能開發的完整內容，為開發者提供了構建高質量、可擴展 ADK 工具的完整指導。