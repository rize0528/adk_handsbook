# ADK 常見問題與解決方案

> 基於 Google ADK 範例程式庫整理的常見問題解答

## 📑 目錄

1. [安裝與環境問題](#-安裝與環境問題)
2. [配置與認證問題](#-配置與認證問題)
3. [模型與 API 問題](#-模型與-api-問題)
4. [工具與整合問題](#-工具與整合問題)
5. [性能與資源問題](#-性能與資源問題)
6. [部署與運行問題](#-部署與運行問題)

---

## 🔧 安裝與環境問題

### Q: 安裝 google-adk 時出現依賴衝突怎麼辦？

**問題症狀**：
```bash
ERROR: pip's dependency resolver does not currently consider all the packages that are installed
```

**解決方案**：

1. **使用虛擬環境**（推薦）：
```bash
# 創建全新的虛擬環境
python -m venv fresh-adk-env
source fresh-adk-env/bin/activate  # Linux/macOS
# fresh-adk-env\Scripts\activate   # Windows

# 升級 pip
pip install --upgrade pip

# 安裝 ADK
pip install google-adk
```

2. **使用 Poetry**：
```bash
poetry init
poetry add google-adk
poetry install
```

3. **強制重新安裝**：
```bash
pip install --force-reinstall --no-deps google-adk
pip install -r requirements.txt
```

### Q: Python 版本不相容怎麼辦？

**問題症狀**：
```bash
ERROR: This package requires Python '>=3.9.0'
```

**解決方案**：

1. **檢查當前版本**：
```bash
python --version
python3 --version
```

2. **安裝正確版本**：
```bash
# macOS with Homebrew
brew install python@3.11

# Ubuntu/Debian
sudo apt install python3.11 python3.11-venv

# Windows (使用 winget)
winget install Python.Python.3.11
```

3. **使用 pyenv 管理版本**：
```bash
# 安裝 pyenv
curl https://pyenv.run | bash

# 安裝並設置 Python 3.11
pyenv install 3.11.7
pyenv global 3.11.7
```

### Q: 在 M1/M2 Mac 上安裝失敗怎麼辦？

**問題症狀**：
```bash
Building wheel for some-package failed
```

**解決方案**：

1. **確保使用正確的 Python**：
```bash
# 檢查是否為 ARM64 版本
python -c "import platform; print(platform.machine())"
# 應該顯示 'arm64'
```

2. **安裝開發工具**：
```bash
xcode-select --install
brew install cmake
```

3. **使用 Conda**（如果其他方法失敗）：
```bash
conda create -n adk-env python=3.11
conda activate adk-env
pip install google-adk
```

---

## 🔐 配置與認證問題

### Q: Google Cloud 認證失敗怎麼辦？

**問題症狀**：
```python
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**解決方案**：

1. **檢查認證狀態**：
```bash
gcloud auth list
gcloud config list
```

2. **重新設置認證**：
```bash
# 用戶認證
gcloud auth login
gcloud auth application-default login

# 設置專案
gcloud config set project YOUR_PROJECT_ID
```

3. **使用服務帳戶金鑰**：
```bash
# 創建服務帳戶
gcloud iam service-accounts create adk-service-account

# 下載金鑰
gcloud iam service-accounts keys create ~/adk-key.json \
    --iam-account=adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com

# 設置環境變數
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/adk-key.json"
```

### Q: 環境變數設置不生效怎麼辦？

**問題症狀**：
```python
KeyError: 'GOOGLE_CLOUD_PROJECT'
```

**解決方案**：

1. **檢查環境變數**：
```bash
echo $GOOGLE_CLOUD_PROJECT
env | grep GOOGLE
```

2. **使用 .env 文件**：
```python
# 創建 .env 文件
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_API_KEY=your-api-key

# 在 Python 中載入
from dotenv import load_dotenv
load_dotenv()
```

3. **程式碼中設置**：
```python
import os
os.environ['GOOGLE_CLOUD_PROJECT'] = 'your-project-id'
```

### Q: API 金鑰無效怎麼辦？

**問題症狀**：
```python
google.api_core.exceptions.PermissionDenied: 403 API key not valid
```

**解決方案**：

1. **檢查 API 金鑰**：
- 確保在 Google Cloud Console 中創建了有效的 API 金鑰
- 檢查金鑰是否有 Vertex AI API 權限

2. **重新生成 API 金鑰**：
```bash
# 在 Google Cloud Console 中
# 1. 進入 "APIs & Services" > "Credentials"
# 2. 點擊 "Create Credentials" > "API key"
# 3. 設置 API 限制（推薦）
```

3. **使用 gcloud 獲取存取令牌**：
```bash
gcloud auth print-access-token
```

---

## 🤖 模型與 API 問題

### Q: 模型調用超時怎麼辦？

**問題症狀**：
```python
google.api_core.exceptions.DeadlineExceeded: 504 Deadline exceeded
```

**解決方案**：

1. **增加超時時間**：
```python
from google.cloud import aiplatform

# 設置超時
client = aiplatform.gapic.PredictionServiceClient(
    client_options={"api_endpoint": "us-central1-aiplatform.googleapis.com"}
)

# 調用時設置超時
response = client.predict(
    endpoint=endpoint_name,
    instances=instances,
    timeout=60.0  # 60 秒超時
)
```

2. **實作重試機制**：
```python
import time
from google.api_core.exceptions import DeadlineExceeded

def retry_with_backoff(func, max_retries=3, base_delay=1.0):
    for attempt in range(max_retries):
        try:
            return func()
        except DeadlineExceeded:
            if attempt == max_retries - 1:
                raise
            delay = base_delay * (2 ** attempt)
            time.sleep(delay)
```

3. **優化請求大小**：
```python
# 減少輸入長度
def truncate_input(text, max_length=4000):
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text
```

### Q: 配額超限怎麼辦？

**問題症狀**：
```python
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**解決方案**：

1. **檢查配額使用情況**：
```bash
# 在 Google Cloud Console 中查看
# "IAM & Admin" > "Quotas"
```

2. **實作速率限制**：
```python
import time
from threading import Semaphore

class RateLimiter:
    def __init__(self, max_calls_per_minute=60):
        self.max_calls = max_calls_per_minute
        self.calls = []
        self.semaphore = Semaphore(max_calls_per_minute)
    
    def wait_if_needed(self):
        with self.semaphore:
            now = time.time()
            # 移除一分鐘前的調用記錄
            self.calls = [call_time for call_time in self.calls if now - call_time < 60]
            
            if len(self.calls) >= self.max_calls:
                wait_time = 60 - (now - self.calls[0])
                if wait_time > 0:
                    time.sleep(wait_time)
            
            self.calls.append(now)
```

3. **申請配額增加**：
- 在 Google Cloud Console 中申請提高配額
- 提供使用案例說明

### Q: 模型回應格式不正確怎麼辦？

**問題症狀**：
```python
AttributeError: 'str' object has no attribute 'text'
```

**解決方案**：

1. **檢查回應格式**：
```python
def safe_extract_text(response):
    """安全地提取文本回應"""
    if hasattr(response, 'text'):
        return response.text
    elif hasattr(response, 'content'):
        return response.content
    elif isinstance(response, str):
        return response
    elif isinstance(response, dict):
        return response.get('text', str(response))
    else:
        return str(response)
```

2. **使用類型檢查**：
```python
from typing import Union, Any

def handle_model_response(response: Any) -> str:
    """處理不同類型的模型回應"""
    if isinstance(response, str):
        return response
    
    # 處理 Vertex AI 回應
    if hasattr(response, 'candidates'):
        if response.candidates:
            return response.candidates[0].content.parts[0].text
    
    # 處理其他格式
    if hasattr(response, 'text'):
        return response.text
    
    return str(response)
```

---

## 🛠️ 工具與整合問題

### Q: 向量資料庫連接失敗怎麼辦？

**問題症狀**：
```python
ConnectionError: Failed to connect to Chroma database
```

**解決方案**：

1. **檢查資料庫路徑**：
```python
import os
from pathlib import Path

# 確保路徑存在
db_path = Path(os.getenv('CHROMA_DB_PATH', './chroma_db'))
db_path.mkdir(parents=True, exist_ok=True)

# 使用絕對路徑
import chromadb
client = chromadb.PersistentClient(path=str(db_path.absolute()))
```

2. **重置資料庫**：
```python
# 刪除現有資料庫（注意：會丟失數據）
import shutil
if db_path.exists():
    shutil.rmtree(db_path)

# 重新創建
client = chromadb.PersistentClient(path=str(db_path))
```

3. **使用記憶體資料庫（測試用）**：
```python
# 用於測試和開發
client = chromadb.Client()
```

### Q: 文檔載入編碼錯誤怎麼辦？

**問題症狀**：
```python
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**解決方案**：

1. **自動檢測編碼**：
```python
import chardet

def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding']

def load_text_file(file_path):
    encoding = detect_encoding(file_path)
    with open(file_path, 'r', encoding=encoding) as f:
        return f.read()
```

2. **嘗試多種編碼**：
```python
def load_with_fallback_encoding(file_path):
    encodings = ['utf-8', 'gbk', 'utf-16', 'iso-8859-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    
    raise ValueError(f"無法讀取文件 {file_path}")
```

### Q: BigQuery 連接失敗怎麼辦？

**問題症狀**：
```python
google.cloud.exceptions.NotFound: 404 Dataset not found
```

**解決方案**：

1. **檢查資料集存在**：
```python
from google.cloud import bigquery

def check_dataset_exists(project_id, dataset_id):
    client = bigquery.Client(project=project_id)
    
    try:
        dataset = client.get_dataset(dataset_id)
        print(f"資料集 {dataset_id} 存在")
        return True
    except Exception as e:
        print(f"資料集 {dataset_id} 不存在: {e}")
        return False
```

2. **創建資料集**：
```python
def create_dataset_if_not_exists(project_id, dataset_id, location='US'):
    client = bigquery.Client(project=project_id)
    
    dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
    
    try:
        client.get_dataset(dataset_ref)
        print(f"資料集 {dataset_id} 已存在")
    except Exception:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = location
        dataset = client.create_dataset(dataset)
        print(f"創建資料集 {dataset_id}")
```

3. **檢查權限**：
```bash
# 授予必要權限
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="user:your-email@gmail.com" \
    --role="roles/bigquery.dataEditor"
```

---

## ⚡ 性能與資源問題

### Q: 記憶體使用過高怎麼辦？

**問題症狀**：
```python
MemoryError: Unable to allocate array
```

**解決方案**：

1. **批次處理大型文檔**：
```python
def process_documents_in_batches(documents, batch_size=100):
    """批次處理文檔以減少記憶體使用"""
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        yield batch

# 使用方式
for batch in process_documents_in_batches(large_document_list):
    process_batch(batch)
    # 強制垃圾回收
    import gc
    gc.collect()
```

2. **使用生成器**：
```python
def document_generator(file_paths):
    """文檔生成器，按需載入"""
    for file_path in file_paths:
        with open(file_path, 'r') as f:
            yield f.read()

# 替代一次性載入所有文檔
for document in document_generator(file_list):
    process_document(document)
```

3. **限制向量資料庫快取**：
```python
# 設置較小的快取大小
import chromadb
client = chromadb.PersistentClient(
    path="./chroma_db",
    settings=chromadb.config.Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory="./chroma_db"
    )
)
```

### Q: 處理速度太慢怎麼辦？

**問題症狀**：
- 單次查詢耗時過長
- 批次處理效率低下

**解決方案**：

1. **並行處理**：
```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def parallel_process(items, process_func, max_workers=5):
    """並行處理項目"""
    loop = asyncio.get_event_loop()
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        tasks = [
            loop.run_in_executor(executor, process_func, item)
            for item in items
        ]
        results = await asyncio.gather(*tasks)
    
    return results

# 使用方式
async def main():
    results = await parallel_process(queries, agent.handle_request)
```

2. **快取頻繁查詢**：
```python
from functools import lru_cache
import hashlib

class CachedAgent:
    def __init__(self):
        self.cache = {}
    
    def get_cache_key(self, query):
        return hashlib.md5(query.encode()).hexdigest()
    
    def handle_request(self, query):
        cache_key = self.get_cache_key(query)
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        result = self._process_request(query)
        self.cache[cache_key] = result
        return result
```

3. **優化向量檢索**：
```python
# 調整檢索參數
collection.query(
    query_texts=[query],
    n_results=5,  # 減少檢索數量
    include=["documents", "distances"]  # 只包含需要的字段
)
```

---

## 🚀 部署與運行問題

### Q: Docker 建置失敗怎麼辦？

**問題症狀**：
```bash
ERROR: failed to solve: process "/bin/sh -c pip install requirements.txt" did not complete successfully
```

**解決方案**：

1. **改進 Dockerfile**：
```dockerfile
FROM python:3.11-slim

# 設置工作目錄
WORKDIR /app

# 安裝系統依賴
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 複製並安裝 Python 依賴
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製應用程式碼
COPY . .

# 設置環境變數
ENV PYTHONPATH=/app

# 暴露端口
EXPOSE 8080

# 啟動命令
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

2. **使用多階段建置**：
```dockerfile
# 建置階段
FROM python:3.11 as builder

WORKDIR /app
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# 運行階段
FROM python:3.11-slim

WORKDIR /app
COPY --from=builder /app/wheels /wheels
COPY requirements.txt .

RUN pip install --no-cache /wheels/*
```

### Q: Cloud Run 部署失敗怎麼辦？

**問題症狀**：
```bash
ERROR: The user-provided container failed to start and listen on the port defined by the PORT environment variable
```

**解決方案**：

1. **正確設置端口**：
```python
import os
from fastapi import FastAPI
import uvicorn

app = FastAPI()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
```

2. **添加健康檢查**：
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

3. **配置 Cloud Run 服務**：
```bash
gcloud run deploy my-adk-agent \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300
```

### Q: 服務啟動後立即退出怎麼辦？

**問題症狀**：
```bash
Container terminated. Error: Main container terminated before health checks passed
```

**解決方案**：

1. **檢查日誌**：
```bash
# 本地 Docker
docker logs container_name

# Cloud Run
gcloud logging read "resource.type=cloud_run_revision" --limit 50
```

2. **添加啟動檢查**：
```python
import sys
import traceback

def main():
    try:
        # 檢查環境變數
        required_vars = ['GOOGLE_CLOUD_PROJECT', 'GOOGLE_API_KEY']
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            raise ValueError(f"缺少必要環境變數: {missing_vars}")
        
        # 初始化 Agent
        agent = MyAgent()
        
        # 啟動服務
        start_server()
        
    except Exception as e:
        print(f"啟動失敗: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
```

3. **優雅關閉**：
```python
import signal
import sys

def signal_handler(sig, frame):
    print('正在關閉服務...')
    # 清理資源
    cleanup_resources()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
```

---

## 🔧 故障排除流程

### 系統化診斷步驟

1. **收集信息**：
```bash
# 檢查系統信息
python --version
pip list | grep google
gcloud --version

# 檢查環境變數
env | grep GOOGLE
```

2. **檢查日誌**：
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 啟用詳細日誌
os.environ['GOOGLE_SDK_DEBUG'] = '1'
```

3. **最小化測試**：
```python
# 創建最簡單的測試案例
def minimal_test():
    try:
        from google.adk import Agent
        agent = Agent()
        print("✅ ADK 基本功能正常")
    except Exception as e:
        print(f"❌ ADK 基本功能失敗: {e}")

minimal_test()
```

4. **逐步排除**：
- 移除所有自定義程式碼
- 使用預設配置
- 逐一添加功能直到找到問題

### 獲取幫助的資源

- **[GitHub Issues](https://github.com/google/adk-samples/issues)**
- **[Stack Overflow](https://stackoverflow.com/questions/tagged/google-adk)**
- **[Google Cloud Support](https://cloud.google.com/support/)**
- **[ADK 官方文檔](https://google.github.io/adk-docs/)**

---

## 💡 預防問題的最佳實踐

1. **使用版本鎖定**：
```bash
# requirements.txt
google-adk==0.1.0
google-cloud-aiplatform==1.36.0
```

2. **環境隔離**：
```bash
# 為每個專案創建獨立環境
python -m venv project-specific-env
```

3. **配置驗證**：
```python
def validate_configuration():
    """啟動前驗證配置"""
    required_vars = [
        'GOOGLE_CLOUD_PROJECT',
        'GOOGLE_CLOUD_LOCATION'
    ]
    
    for var in required_vars:
        if not os.getenv(var):
            raise ConfigurationError(f"缺少環境變數: {var}")
```

4. **健康檢查**：
```python
async def health_check():
    """系統健康檢查"""
    checks = {
        "database": check_database_connection(),
        "model": check_model_availability(),
        "apis": check_external_apis()
    }
    
    return {"healthy": all(checks.values()), "details": checks}
```

遵循這些故障排除指南和最佳實踐，可以有效減少問題發生並快速解決遇到的困難。