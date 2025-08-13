# ADK Tool Development Guide

> Complete guide for Agent Development Kit tool system development

## 📑 Table of Contents

1. [Tool System Overview](#-tool-system-overview)
2. [Tool Development Fundamentals](#-tool-development-fundamentals)
3. [Advanced Tool Development](#-advanced-tool-development)
4. [Tool Best Practices](#-tool-best-practices)
5. [Tool Testing and Debugging](#-tool-testing-and-debugging)
6. [Tool Deployment and Maintenance](#-tool-deployment-and-maintenance)

---

## 🛠️ Tool System Overview

### What are ADK Tools?

ADK tools are interfaces that Agents use to interact with the external world, including:
- **Data Access Tools**: Database queries, API calls, file operations
- **Computational Tools**: Mathematical operations, data analysis, machine learning inference
- **Communication Tools**: Email sending, push notifications, message delivery
- **Integration Tools**: Third-party service integration, inter-system data synchronization

### Tool System Architecture

```mermaid
graph TB
    subgraph "Agent Layer"
        A[Agent Instance]
    end
    
    subgraph "Tool Management Layer"
        B[Tool Registry]
        C[Tool Executor]
        D[Tool Context]
        E[Tool Validator]
    end
    
    subgraph "Tool Implementation Layer"
        F[Sync Tools]
        G[Async Tools]
        H[Batch Tools]
        I[Stream Tools]
    end
    
    subgraph "External Systems Layer"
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

## 🔧 Tool Development Fundamentals

### 1. Basic Tool Structure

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
    """Tool status"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"

@dataclass
class ToolResult:
    """Tool execution result"""
    status: ToolStatus
    data: Any
    error: Optional[str] = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class ToolContext:
    """Tool execution context"""
    
    def __init__(self, session_id: str = None, user_id: str = None):
        self.session_id = session_id
        self.user_id = user_id
        self.state: Dict[str, Any] = {}
        self.shared_data: Dict[str, Any] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self.created_at = datetime.now()
    
    def log_execution(self, tool_name: str, result: ToolResult):
        """Log tool execution"""
        log_entry = {
            "tool_name": tool_name,
            "timestamp": datetime.now().isoformat(),
            "status": result.status.value,
            "execution_time": result.execution_time,
            "error": result.error
        }
        self.execution_history.append(log_entry)
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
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
    """Base tool abstract class"""
    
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
        
        # Execution statistics
        self.call_count = 0
        self.success_count = 0
        self.error_count = 0
        self.total_execution_time = 0.0
        
        # Configuration options
        self.timeout = self.config.get("timeout", 30.0)  # Default 30 seconds timeout
        self.retry_count = self.config.get("retry_count", 3)
        self.retry_delay = self.config.get("retry_delay", 1.0)
    
    @abstractmethod
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Execute tool logic"""
        pass
    
    def validate_input(self, *args, **kwargs) -> bool:
        """Validate input parameters"""
        return True
    
    def before_execute(self, *args, **kwargs):
        """Hook method before execution"""
        self.call_count += 1
        self.status = ToolStatus.RUNNING
    
    def after_execute(self, result: ToolResult):
        """Hook method after execution"""
        if result.status == ToolStatus.COMPLETED:
            self.success_count += 1
        else:
            self.error_count += 1
        
        self.total_execution_time += result.execution_time
        self.status = result.status
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get tool statistics"""
        return {
            "name": self.name,
            "call_count": self.call_count,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "success_rate": self.success_count / max(self.call_count, 1),
            "avg_execution_time": self.total_execution_time / max(self.call_count, 1)
        }
    
    def __call__(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Make tool callable"""
        start_time = time.time()
        
        try:
            # Input validation
            if not self.validate_input(*args, **kwargs):
                return ToolResult(
                    status=ToolStatus.FAILED,
                    data=None,
                    error="Input validation failed"
                )
            
            # Before execution hook
            self.before_execute(*args, **kwargs)
            
            # Execute tool logic (with retry mechanism)
            result = self._execute_with_retry(*args, tool_context=tool_context, **kwargs)
            
            # After execution hook
            self.after_execute(result)
            
            # Log to context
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
        """Execute with retry mechanism"""
        last_error = None
        
        for attempt in range(self.retry_count):
            try:
                start_time = time.time()
                
                # Set timeout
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
            
            # Retry delay
            if attempt < self.retry_count - 1:
                time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
        
        # All retries failed
        return ToolResult(
            status=ToolStatus.FAILED,
            data=None,
            error=f"Tool failed after {self.retry_count} attempts. Last error: {last_error}",
            execution_time=time.time() - start_time
        )
    
    def _execute_with_timeout(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Execute with timeout"""
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Tool execution timed out after {self.timeout} seconds")
        
        # Set timeout signal
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(int(self.timeout))
        
        try:
            result = self.execute(*args, tool_context=tool_context, **kwargs)
            signal.alarm(0)  # Cancel timeout
            return result
        except TimeoutError as e:
            signal.alarm(0)
            return ToolResult(
                status=ToolStatus.TIMEOUT,
                data=None,
                error=str(e)
            )
```

### 2. Basic Tool Type Implementations

#### Synchronous Tools
```python
class SyncTool(BaseTool):
    """Synchronous tool base class"""
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Synchronous execution logic"""
        try:
            # Actual synchronous processing logic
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
        """Processing logic that subclasses need to implement"""
        pass

# Example: Simple calculator tool
class CalculatorTool(SyncTool):
    """Calculator tool"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="Execute basic mathematical operations",
            version="1.0.0"
        )
    
    def process(self, expression: str) -> float:
        """Safe mathematical expression calculation"""
        # Whitelist safety evaluation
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

#### Asynchronous Tools
```python
import asyncio
import aiohttp
from typing import AsyncGenerator

class AsyncTool(BaseTool):
    """Asynchronous tool base class"""
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Synchronous wrapper for asynchronous execution"""
        try:
            # Execute asynchronous logic in event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If event loop is already running, create task
                task = asyncio.create_task(self.async_execute(*args, tool_context=tool_context, **kwargs))
                result_data = loop.run_until_complete(task)
            else:
                # Create new event loop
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
        """Asynchronous execution logic that subclasses need to implement"""
        pass

# Example: HTTP request tool
class HTTPRequestTool(AsyncTool):
    """HTTP request tool"""
    
    def __init__(self):
        super().__init__(
            name="http_request",
            description="Execute HTTP requests and return responses",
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
        """Execute HTTP request"""
        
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
                
                # Parse response based on content type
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

#### Batch Processing Tools
```python
class BatchTool(BaseTool):
    """Batch processing tool base class"""
    
    def __init__(self, *args, batch_size: int = 100, **kwargs):
        super().__init__(*args, **kwargs)
        self.batch_size = batch_size
    
    def execute(self, items: List[Any], tool_context: ToolContext, **kwargs) -> ToolResult:
        """Batch processing execution"""
        try:
            all_results = []
            errors = []
            
            # Process in batches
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
        """Process batch items"""
        pass

# Example: Batch data processing tool
class DataProcessorTool(BatchTool):
    """Batch data processing tool"""
    
    def __init__(self):
        super().__init__(
            name="data_processor",
            description="Process data items in batches",
            version="1.0.0",
            batch_size=50
        )
    
    def process_batch(self, batch: List[Dict[str, Any]], tool_context: ToolContext, **kwargs) -> List[Dict[str, Any]]:
        """Process data batch"""
        processed_items = []
        
        for item in batch:
            # Data cleaning and transformation
            processed_item = self.clean_and_transform(item)
            processed_items.append(processed_item)
        
        return processed_items
    
    def clean_and_transform(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and transform single data item"""
        cleaned_item = {}
        
        for key, value in item.items():
            # Clean null values
            if value is not None and value != "":
                # Data type conversion
                if isinstance(value, str):
                    cleaned_item[key.lower()] = value.strip()
                else:
                    cleaned_item[key.lower()] = value
        
        # Add processing timestamp
        cleaned_item["processed_at"] = datetime.now().isoformat()
        
        return cleaned_item
    
    def validate_input(self, items: List[Any]) -> bool:
        return isinstance(items, list) and all(isinstance(item, dict) for item in items)
```

---

## 📡 Advanced Tool Development

### 1. Database Tools

```python
# tools/database/db_tools.py
import sqlite3
import psycopg2
from google.cloud import bigquery
from typing import List, Dict, Any, Optional, Union
import pandas as pd

class DatabaseTool(SyncTool):
    """Universal database tool"""
    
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
        """Establish database connection"""
        if self.connection is not None:
            return self.connection
        
        if self.db_type == "sqlite":
            self.connection = sqlite3.connect(
                self.connection_config.get("database", ":memory:"),
                check_same_thread=False
            )
            # Enable row factory to get dictionary results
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
        """Execute database query"""
        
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
        """Execute SQL query"""
        
        cursor = connection.cursor()
        
        try:
            # Execute query
            if self.db_type == "sqlite":
                cursor.execute(query, parameters)
            else:  # PostgreSQL
                cursor.execute(query, parameters)
            
            # Get results
            if query.strip().upper().startswith("SELECT"):
                # Query operation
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
                # Modification operation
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
        """Execute BigQuery query"""
        
        # Configure query job
        job_config = bigquery.QueryJobConfig()
        
        # Set parameters
        if parameters:
            job_config.query_parameters = [
                bigquery.ScalarQueryParameter(key, "STRING", value)
                for key, value in parameters.items()
            ]
        
        # Execute query
        query_job = client.query(query, job_config=job_config)
        results = query_job.result()
        
        # Convert to dictionary list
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
        """Validate query input"""
        if not isinstance(query, str) or len(query.strip()) == 0:
            return False
        
        # Basic SQL injection check
        dangerous_keywords = [
            "DROP", "DELETE", "TRUNCATE", "INSERT", "UPDATE", 
            "CREATE", "ALTER", "EXEC", "EXECUTE"
        ]
        
        query_upper = query.upper()
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                # Allow certain keywords in parameterized queries
                if parameters is None:
                    return False
        
        return True
    
    def close(self):
        """Close database connection"""
        if self.connection:
            if self.db_type in ["sqlite", "postgresql"]:
                self.connection.close()
            self.connection = None
```

### 2. File Processing Tools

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
    """File operation tool"""
    
    def __init__(self, base_directory: str = None):
        super().__init__(
            name="file_operation",
            description="Execute file reading, writing and operations",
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
        """Execute file operation"""
        
        # Safe path check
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
        """Get safe file path"""
        path = Path(file_path)
        
        # If relative path, base on base directory
        if not path.is_absolute():
            path = self.base_directory / path
        
        # Resolve path to prevent directory traversal attacks
        resolved_path = path.resolve()
        
        # Ensure path is within allowed base directory
        try:
            resolved_path.relative_to(self.base_directory.resolve())
        except ValueError:
            raise SecurityError(f"Path {file_path} is outside allowed directory")
        
        return resolved_path
    
    def _read_file(self, file_path: Path, encoding: str, **kwargs) -> Dict[str, Any]:
        """Read file"""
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
                # Plain text file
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
        """Write file"""
        
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_extension = file_path.suffix.lower()
        overwrite = kwargs.get("overwrite", False)
        
        # Check if file already exists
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
                # Plain text file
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
        """List directory contents"""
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
        """Validate input parameters"""
        if not isinstance(operation, str) or operation not in [
            "read", "write", "append", "delete", "list", "exists", "info"
        ]:
            return False
        
        if not isinstance(file_path, str) or len(file_path.strip()) == 0:
            return False
        
        # Check for malicious paths
        if ".." in file_path or file_path.startswith("/"):
            return False
        
        return True

class SecurityError(Exception):
    """Security error"""
    pass
```

### 3. API Integration Tools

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
    """API integration tool"""
    
    def __init__(self, api_config: Dict[str, Any]):
        super().__init__(
            name="api_integration",
            description="Integrate external API services",
            version="1.0.0",
            config=api_config
        )
        
        self.base_url = api_config.get("base_url", "")
        self.api_key = api_config.get("api_key", "")
        self.auth_type = api_config.get("auth_type", "api_key")
        self.rate_limit = api_config.get("rate_limit", 100)  # Requests per minute
        self.retry_count = api_config.get("retry_count", 3)
        
        # Rate limiting tracking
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
        """Execute API request"""
        
        # Rate limiting check
        await self._check_rate_limit()
        
        # Build complete URL
        url = urljoin(self.base_url, endpoint)
        
        # Prepare request headers
        request_headers = self._prepare_headers(headers)
        
        # Prepare authentication
        auth_headers = self._prepare_auth()
        request_headers.update(auth_headers)
        
        # Execute request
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
                    
                    # Record request time
                    self.request_times.append(time.time())
                    
                    # Process response
                    result = await self._process_response(response, tool_context)
                    
                    return result
                    
            except aiohttp.ClientError as e:
                raise RuntimeError(f"API request failed: {str(e)}")
            except asyncio.TimeoutError:
                raise RuntimeError(f"API request timed out after {self.timeout} seconds")
    
    def _prepare_headers(self, custom_headers: Dict[str, str] = None) -> Dict[str, str]:
        """Prepare request headers"""
        headers = {
            "User-Agent": "ADK-Agent/1.0",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        if custom_headers:
            headers.update(custom_headers)
        
        return headers
    
    def _prepare_auth(self) -> Dict[str, str]:
        """Prepare authentication"""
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
        """Process API response"""
        
        result = {
            "status_code": response.status,
            "headers": dict(response.headers),
            "url": str(response.url)
        }
        
        # Check response status
        if response.status >= 400:
            error_text = await response.text()
            raise RuntimeError(f"API error {response.status}: {error_text}")
        
        # Parse response content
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
        
        # Parse pagination info (if exists)
        pagination_info = self._extract_pagination_info(response.headers)
        if pagination_info:
            result["pagination"] = pagination_info
        
        # Parse rate limit info
        rate_limit_info = self._extract_rate_limit_info(response.headers)
        if rate_limit_info:
            result["rate_limit"] = rate_limit_info
        
        return result
    
    def _extract_pagination_info(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """Extract pagination information"""
        pagination = {}
        
        # Common pagination headers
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
        """Extract rate limit information"""
        rate_limit = {}
        
        # Common rate limit headers
        if "X-RateLimit-Limit" in headers:
            rate_limit["limit"] = int(headers["X-RateLimit-Limit"])
        
        if "X-RateLimit-Remaining" in headers:
            rate_limit["remaining"] = int(headers["X-RateLimit-Remaining"])
        
        if "X-RateLimit-Reset" in headers:
            rate_limit["reset"] = int(headers["X-RateLimit-Reset"])
        
        return rate_limit if rate_limit else None
    
    async def _check_rate_limit(self):
        """Check rate limit"""
        current_time = time.time()
        
        # Clean request records older than 1 minute
        self.request_times = [
            req_time for req_time in self.request_times
            if current_time - req_time < 60
        ]
        
        # Check if rate limit exceeded
        if len(self.request_times) >= self.rate_limit:
            # Calculate wait time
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
        """Validate input parameters"""
        if not isinstance(endpoint, str) or len(endpoint.strip()) == 0:
            return False
        
        if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]:
            return False
        
        return True

# Specialized API tool examples
class OpenAITool(APIIntegrationTool):
    """OpenAI API tool"""
    
    def __init__(self, api_key: str):
        config = {
            "base_url": "https://api.openai.com/v1/",
            "api_key": api_key,
            "auth_type": "api_key",
            "rate_limit": 60  # 60 requests per minute
        }
        super().__init__(config)
        self.name = "openai_api"
        self.description = "OpenAI API integration tool"
    
    async def generate_text(
        self,
        prompt: str,
        model: str = "gpt-3.5-turbo",
        max_tokens: int = 150,
        temperature: float = 0.7,
        tool_context: ToolContext = None
    ) -> str:
        """Generate text"""
        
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
    """Slack API tool"""
    
    def __init__(self, bot_token: str):
        config = {
            "base_url": "https://slack.com/api/",
            "api_key": bot_token,
            "auth_type": "api_key",
            "rate_limit": 50  # Slack has different rate limits
        }
        super().__init__(config)
        self.name = "slack_api"
        self.description = "Slack API integration tool"
    
    async def send_message(
        self,
        channel: str,
        text: str,
        thread_ts: str = None,
        tool_context: ToolContext = None
    ) -> Dict[str, Any]:
        """Send Slack message"""
        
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

## 🧪 Tool Testing and Debugging

### 1. Unit Testing Framework

```python
# tests/test_tools.py
import unittest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from tools.base.tool_foundation import ToolContext, ToolResult, ToolStatus
from tools.file.file_tools import FileOperationTool
from tools.integration.api_tools import HTTPRequestTool

class ToolTestCase(unittest.TestCase):
    """Tool test base class"""
    
    def setUp(self):
        """Set up test environment"""
        self.tool_context = ToolContext(session_id="test_session", user_id="test_user")
        self.temp_dir = "/tmp/adk_test"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def assert_tool_result_success(self, result: ToolResult):
        """Assert tool execution success"""
        self.assertIsInstance(result, ToolResult)
        self.assertEqual(result.status, ToolStatus.COMPLETED)
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.data)
    
    def assert_tool_result_failure(self, result: ToolResult, expected_error: str = None):
        """Assert tool execution failure"""
        self.assertIsInstance(result, ToolResult)
        self.assertEqual(result.status, ToolStatus.FAILED)
        self.assertIsNotNone(result.error)
        if expected_error:
            self.assertIn(expected_error, result.error)

class TestFileOperationTool(ToolTestCase):
    """File operation tool test"""
    
    def setUp(self):
        super().setUp()
        self.file_tool = FileOperationTool(base_directory=self.temp_dir)
    
    def test_write_and_read_text_file(self):
        """Test text file read/write"""
        test_content = "Hello, ADK Tools!"
        file_path = "test.txt"
        
        # Write file
        write_result = self.file_tool(
            operation="write",
            file_path=file_path,
            data=test_content,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(write_result)
        
        # Read file
        read_result = self.file_tool(
            operation="read",
            file_path=file_path,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(read_result)
        self.assertEqual(read_result.data["content"], test_content)
    
    def test_write_and_read_json_file(self):
        """Test JSON file read/write"""
        test_data = {"name": "ADK", "version": "1.0.0", "features": ["agents", "tools"]}
        file_path = "test.json"
        
        # Write JSON file
        write_result = self.file_tool(
            operation="write",
            file_path=file_path,
            data=test_data,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(write_result)
        
        # Read JSON file
        read_result = self.file_tool(
            operation="read",
            file_path=file_path,
            tool_context=self.tool_context
        )
        self.assert_tool_result_success(read_result)
        self.assertEqual(read_result.data["content"], test_data)
    
    def test_invalid_operation(self):
        """Test invalid operation"""
        result = self.file_tool(
            operation="invalid_operation",
            file_path="test.txt",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "Unsupported operation")
    
    def test_security_path_traversal(self):
        """Test path traversal security"""
        result = self.file_tool(
            operation="read",
            file_path="../../../etc/passwd",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "outside allowed directory")

class TestHTTPRequestTool(ToolTestCase):
    """HTTP request tool test"""
    
    def setUp(self):
        super().setUp()
        self.http_tool = HTTPRequestTool()
    
    @patch('aiohttp.ClientSession.request')
    def test_successful_get_request(self, mock_request):
        """Test successful GET request"""
        # Mock response
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {"Content-Type": "application/json"}
        mock_response.url = "https://api.example.com/test"
        mock_response.json.return_value = {"message": "success"}
        
        mock_request.return_value.__aenter__.return_value = mock_response
        
        # Execute request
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
        """Test failed request"""
        # Mock error response
        mock_response = AsyncMock()
        mock_response.status = 404
        mock_response.text.return_value = "Not Found"
        
        mock_request.return_value.__aenter__.return_value = mock_response
        
        # Execute request
        result = self.http_tool(
            url="https://api.example.com/nonexistent",
            method="GET",
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_failure(result, "API error 404")
    
    def test_invalid_url(self):
        """Test invalid URL"""
        result = self.http_tool(
            url="invalid-url",
            method="GET",
            tool_context=self.tool_context
        )
        self.assert_tool_result_failure(result, "Input validation failed")

class TestToolPerformance(ToolTestCase):
    """Tool performance test"""
    
    def test_tool_execution_time(self):
        """Test tool execution time"""
        from tools.base.tool_foundation import CalculatorTool
        
        calc_tool = CalculatorTool()
        
        # Execute simple calculation
        result = calc_tool(
            expression="2 + 2",
            tool_context=self.tool_context
        )
        
        self.assert_tool_result_success(result)
        self.assertLess(result.execution_time, 1.0)  # Should complete within 1 second
    
    def test_batch_processing_performance(self):
        """Test batch processing performance"""
        from tools.base.tool_foundation import DataProcessorTool
        
        processor = DataProcessorTool()
        
        # Prepare large test data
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
        self.assertLess(result.execution_time, 10.0)  # Should complete within 10 seconds

# Run tests
if __name__ == "__main__":
    unittest.main()
```

### 2. Tool Debugging Assistant

```python
# tools/debug/debug_tools.py
import inspect
import json
import logging
from typing import Any, Dict, List
from datetime import datetime
from tools.base.tool_foundation import BaseTool, ToolResult, ToolStatus, ToolContext

class DebugTool(BaseTool):
    """Debugging tool"""
    
    def __init__(self):
        super().__init__(
            name="debug_tool",
            description="Tool execution debugging and diagnostics",
            version="1.0.0"
        )
        self.debug_log = []
    
    def execute(self, *args, tool_context: ToolContext, **kwargs) -> ToolResult:
        """Execute debugging operation"""
        debug_info = self.collect_debug_info(tool_context, *args, **kwargs)
        
        return ToolResult(
            status=ToolStatus.COMPLETED,
            data=debug_info
        )
    
    def collect_debug_info(self, tool_context: ToolContext, *args, **kwargs) -> Dict[str, Any]:
        """Collect debugging information"""
        
        # Get call stack information
        frame = inspect.currentframe()
        caller_info = []
        
        while frame:
            caller_info.append({
                "filename": frame.f_code.co_filename,
                "function": frame.f_code.co_name,
                "line_number": frame.f_lineno,
                "local_vars": dict(frame.f_locals.keys())  # Only keep variable names, not values
            })
            frame = frame.f_back
        
        # Analyze tool context
        context_info = {
            "session_id": tool_context.session_id,
            "user_id": tool_context.user_id,
            "state_keys": list(tool_context.state.keys()),
            "shared_data_keys": list(tool_context.shared_data.keys()),
            "execution_history_count": len(tool_context.execution_history),
            "created_at": tool_context.created_at.isoformat()
        }
        
        # Analyze execution statistics
        execution_stats = tool_context.get_execution_stats()
        
        debug_info = {
            "timestamp": datetime.now().isoformat(),
            "caller_stack": caller_info[-5:],  # Only keep last 5 levels
            "context_info": context_info,
            "execution_stats": execution_stats,
            "input_args": self._serialize_args(args),
            "input_kwargs": self._serialize_kwargs(kwargs)
        }
        
        # Save to debug log
        self.debug_log.append(debug_info)
        
        # Limit log size
        if len(self.debug_log) > 100:
            self.debug_log = self.debug_log[-50:]
        
        return debug_info
    
    def _serialize_args(self, args) -> List[str]:
        """Serialize arguments"""
        serialized = []
        for arg in args:
            try:
                if isinstance(arg, (str, int, float, bool, list, dict)):
                    serialized.append(str(arg)[:200])  # Limit length
                else:
                    serialized.append(f"<{type(arg).__name__}>")
            except:
                serialized.append("<unserializable>")
        return serialized
    
    def _serialize_kwargs(self, kwargs) -> Dict[str, str]:
        """Serialize keyword arguments"""
        serialized = {}
        for key, value in kwargs.items():
            try:
                if isinstance(value, (str, int, float, bool, list, dict)):
                    serialized[key] = str(value)[:200]  # Limit length
                else:
                    serialized[key] = f"<{type(value).__name__}>"
            except:
                serialized[key] = "<unserializable>"
        return serialized
    
    def get_debug_summary(self) -> Dict[str, Any]:
        """Get debug summary"""
        if not self.debug_log:
            return {"message": "No debug information available"}
        
        recent_errors = []
        for entry in self.debug_log[-10:]:  # Last 10 calls
            if "error" in str(entry).lower():
                recent_errors.append(entry)
        
        return {
            "total_debug_entries": len(self.debug_log),
            "recent_errors_count": len(recent_errors),
            "recent_errors": recent_errors,
            "last_debug_entry": self.debug_log[-1] if self.debug_log else None
        }

class ToolProfiler:
    """Tool performance profiler"""
    
    def __init__(self):
        self.profiles = {}
        self.enabled = True
    
    def profile_tool(self, tool: BaseTool):
        """Add performance profiling to tool"""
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
        """Get memory usage (MB)"""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            return 0.0
    
    def _record_profile(self, tool_name: str, profile_data: Dict[str, Any]):
        """Record performance data"""
        if tool_name not in self.profiles:
            self.profiles[tool_name] = []
        
        self.profiles[tool_name].append(profile_data)
        
        # Limit record count
        if len(self.profiles[tool_name]) > 1000:
            self.profiles[tool_name] = self.profiles[tool_name][-500:]
    
    def get_performance_report(self, tool_name: str = None) -> Dict[str, Any]:
        """Get performance report"""
        if tool_name:
            return self._generate_tool_report(tool_name)
        else:
            return self._generate_summary_report()
    
    def _generate_tool_report(self, tool_name: str) -> Dict[str, Any]:
        """Generate performance report for single tool"""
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
        """Generate overall performance report"""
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

## 🚀 Tool Best Practices

### 1. Design Principles

#### Single Responsibility Principle
```python
# ❌ Bad design: One tool doing too many things
class BadMultiTool(BaseTool):
    def process(self, operation, *args):
        if operation == "calculate":
            return self.calculate(args[0])
        elif operation == "send_email":
            return self.send_email(args[0], args[1])
        elif operation == "query_database":
            return self.query_db(args[0])

# ✅ Good design: Each tool responsible for one thing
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

#### Input Validation
```python
class SecureFileTool(BaseTool):
    def validate_input(self, file_path: str, operation: str) -> bool:
        # 1. Type checking
        if not isinstance(file_path, str) or not isinstance(operation, str):
            return False
        
        # 2. Path security check
        if ".." in file_path or file_path.startswith("/"):
            return False
        
        # 3. Operation validity check
        if operation not in ["read", "write", "delete"]:
            return False
        
        # 4. File extension check
        allowed_extensions = [".txt", ".json", ".csv", ".yaml"]
        if not any(file_path.endswith(ext) for ext in allowed_extensions):
            return False
        
        return True
```

#### Error Handling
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
                
                # Exponential backoff retry
                delay = base_delay * (2 ** attempt)
                await asyncio.sleep(delay)
                
            except aiohttp.ClientResponseError as e:
                if e.status >= 500 and attempt < max_retries - 1:
                    # Only retry on server errors
                    delay = base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                else:
                    raise RuntimeError(f"API error {e.status}: {e.message}")
                    
            except Exception as e:
                # Don't retry other errors
                raise RuntimeError(f"Unexpected error: {e}")
```

### 2. Performance Optimization

#### Connection Pooling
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
            # Execute query
            with connection.cursor() as cursor:
                cursor.execute(query, parameters)
                return cursor.fetchall()
        finally:
            pool.putconn(connection)
```

#### Caching Mechanism
```python
from functools import lru_cache
import hashlib

class CachedAPITool(AsyncTool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cache_ttl = self.config.get("cache_ttl", 300)  # 5 minutes
        self.cache = {}
    
    async def async_execute(self, url: str, **kwargs) -> Any:
        # Generate cache key
        cache_key = self._generate_cache_key(url, kwargs)
        
        # Check cache
        cached_result = self._get_from_cache(cache_key)
        if cached_result is not None:
            return cached_result
        
        # Execute API call
        result = await self._make_api_request(url, **kwargs)
        
        # Cache result
        self._set_cache(cache_key, result)
        
        return result
    
    def _generate_cache_key(self, url: str, kwargs: Dict[str, Any]) -> str:
        # Create cache key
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
        
        # Clean expired cache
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

### 3. Monitoring and Observability

```python
class ObservableTool(BaseTool):
    """Observable tool base class"""
    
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
        
        # Send start event
        self._emit_metric("tool.execution.started", {
            "tool_name": self.name,
            "timestamp": time.time()
        })
    
    def after_execute(self, result: ToolResult):
        super().after_execute(result)
        
        # Update metrics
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
        
        # Send completion event
        self._emit_metric("tool.execution.completed", {
            "tool_name": self.name,
            "status": result.status.value,
            "execution_time": result.execution_time,
            "timestamp": time.time()
        })
    
    def _emit_metric(self, event_type: str, data: Dict[str, Any]):
        """Emit metric event"""
        # Can integrate with monitoring systems like Prometheus, DataDog etc.
        logger.info(f"METRIC: {event_type}", extra=data)
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status"""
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

This tool development guide covers complete content from basic tool implementation to advanced feature development, providing developers with comprehensive guidance for building high-quality, scalable ADK tools.