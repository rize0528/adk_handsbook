# ADK 開發環境設置指南

> 完整的 Google Agent Development Kit Python 開發環境配置指南

## 📑 目錄

1. [系統需求](#-系統需求)
2. [Python 環境設置](#-python-環境設置)
3. [Google Cloud 配置](#-google-cloud-配置)
4. [ADK 安裝與配置](#-adk-安裝與配置)
5. [驗證安裝](#-驗證安裝)
6. [常見問題排除](#-常見問題排除)

---

## 💻 系統需求

### 最低需求
- **作業系統**：Windows 10+, macOS 10.15+, Linux (Ubuntu 18.04+)
- **Python**：3.9 或更高版本
- **記憶體**：至少 8GB RAM（推薦 16GB）
- **儲存空間**：至少 10GB 可用空間

### 推薦配置
- **Python**：3.11+
- **記憶體**：16GB+ RAM
- **處理器**：多核心 CPU（Intel i7/AMD Ryzen 7 或以上）
- **網路**：穩定的網際網路連接（用於 API 調用）

---

## 🐍 Python 環境設置

### 1. 安裝 Python

#### macOS
```bash
# 使用 Homebrew（推薦）
brew install python@3.11

# 或使用 pyenv
brew install pyenv
pyenv install 3.11.7
pyenv global 3.11.7
```

#### Ubuntu/Debian
```bash
# 更新套件列表
sudo apt update

# 安裝 Python 3.11
sudo apt install python3.11 python3.11-pip python3.11-venv

# 設置預設版本
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
```

#### Windows
```powershell
# 使用 winget
winget install Python.Python.3.11

# 或從官方網站下載安裝包
# https://www.python.org/downloads/windows/
```

### 2. 設置虛擬環境

#### 使用 venv（內建）
```bash
# 創建虛擬環境
python3 -m venv adk-env

# 啟動虛擬環境
# macOS/Linux
source adk-env/bin/activate

# Windows
adk-env\Scripts\activate

# 升級 pip
pip install --upgrade pip
```

#### 使用 Poetry（推薦）
```bash
# 安裝 Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 創建新專案
poetry new my-adk-project
cd my-adk-project

# 啟動 Poetry 環境
poetry shell
```

#### 使用 Conda
```bash
# 創建 Conda 環境
conda create -n adk-env python=3.11
conda activate adk-env
```

---

## ☁️ Google Cloud 配置

### 1. 創建 Google Cloud 專案

```bash
# 安裝 Google Cloud CLI
# macOS
brew install google-cloud-sdk

# Ubuntu/Debian
sudo apt-get install google-cloud-cli

# Windows
# 下載並安裝：https://cloud.google.com/sdk/docs/install
```

### 2. 初始化 gcloud

```bash
# 初始化配置
gcloud init

# 登入 Google Cloud
gcloud auth login

# 設置預設專案
gcloud config set project YOUR_PROJECT_ID

# 設置預設區域（推薦）
gcloud config set compute/zone us-central1-a
gcloud config set compute/region us-central1
```

### 3. 啟用必要的 API

```bash
# 啟用 Vertex AI API
gcloud services enable aiplatform.googleapis.com

# 啟用 Compute Engine API
gcloud services enable compute.googleapis.com

# 啟用 Cloud Run API（如需部署）
gcloud services enable run.googleapis.com

# 啟用 BigQuery API（如需數據分析）
gcloud services enable bigquery.googleapis.com

# 啟用 Cloud SQL API（如需資料庫）
gcloud services enable sqladmin.googleapis.com
```

### 4. 設置認證

#### 方法一：應用程式預設認證（推薦）
```bash
# 設置應用程式預設認證
gcloud auth application-default login
```

#### 方法二：服務帳戶金鑰
```bash
# 創建服務帳戶
gcloud iam service-accounts create adk-service-account \
    --display-name="ADK Service Account"

# 授予必要權限
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

# 創建並下載金鑰
gcloud iam service-accounts keys create ~/adk-key.json \
    --iam-account=adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com

# 設置環境變數
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/adk-key.json"
```

---

## 🛠️ ADK 安裝與配置

### 1. 安裝 ADK Python 套件

```bash
# 安裝最新版本
pip install google-adk

# 安裝特定版本
pip install google-adk==0.1.0

# 使用 Poetry
poetry add google-adk

# 從 GitHub 安裝開發版本
pip install git+https://github.com/google/adk-python.git
```

### 2. 安裝相關依賴

```bash
# 常用依賴套件
pip install \
    google-cloud-aiplatform \
    google-cloud-bigquery \
    google-cloud-storage \
    pandas \
    numpy \
    fastapi \
    uvicorn

# 開發工具
pip install \
    pytest \
    black \
    flake8 \
    mypy
```

### 3. 設置環境變數

創建 `.env` 檔案：

```bash
# Google Cloud 配置
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# Vertex AI 配置
VERTEX_AI_LOCATION=us-central1

# API 金鑰（如果使用）
GOOGLE_API_KEY=your-api-key

# 其他配置
LOG_LEVEL=INFO
DEBUG=false
```

載入環境變數：

```python
# 在 Python 程式中
import os
from dotenv import load_dotenv

load_dotenv()

project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
location = os.getenv('GOOGLE_CLOUD_LOCATION')
```

### 4. 創建基本專案結構

```bash
# 創建專案目錄
mkdir my-adk-project
cd my-adk-project

# 創建基本結構
mkdir -p {src,tests,docs,deployment}
touch {.env.example,.gitignore,README.md,requirements.txt}

# 創建基本檔案
cat > src/agent.py << 'EOF'
from google.adk import Agent

class MyAgent(Agent):
    def __init__(self):
        super().__init__()
    
    def handle_request(self, request):
        return "Hello from ADK!"
EOF

cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.venv/

# IDEs
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Environment variables
.env
*.key
*.json

# Logs
logs/
*.log
EOF
```

---

## ✅ 驗證安裝

### 1. 測試 Python 環境

```bash
# 檢查 Python 版本
python --version

# 檢查 pip 版本
pip --version

# 列出已安裝套件
pip list
```

### 2. 測試 Google Cloud 連接

```bash
# 檢查認證狀態
gcloud auth list

# 檢查專案配置
gcloud config list

# 測試 API 存取
gcloud ai models list --region=us-central1
```

### 3. 測試 ADK 安裝

```python
# test_adk.py
try:
    import google.adk
    print(f"ADK version: {google.adk.__version__}")
    print("✅ ADK imported successfully!")
except ImportError as e:
    print(f"❌ ADK import failed: {e}")

# 測試基本功能
from google.adk import Agent

class TestAgent(Agent):
    def handle_request(self, request):
        return "ADK is working!"

agent = TestAgent()
result = agent.handle_request("test")
print(f"Agent response: {result}")
```

執行測試：

```bash
python test_adk.py
```

### 4. 運行範例程式

```bash
# 克隆範例程式庫
git clone https://github.com/google/adk-samples.git
cd adk-samples/python

# 選擇一個簡單範例
cd agents/RAG

# 安裝依賴
pip install -r requirements.txt
# 或使用 Poetry
poetry install

# 配置環境變數
cp .env.example .env
# 編輯 .env 檔案填入您的配置

# 運行範例
python -m rag.agent
```

---

## 🔧 常見問題排除

### 問題 1：Python 版本不符

**錯誤訊息**：
```
ERROR: This package requires Python '>=3.9.0'
```

**解決方案**：
```bash
# 檢查當前版本
python --version

# 安裝正確版本
# macOS with Homebrew
brew install python@3.11

# Ubuntu
sudo apt install python3.11

# 更新虛擬環境
python3.11 -m venv adk-env
```

### 問題 2：Google Cloud 認證失敗

**錯誤訊息**：
```
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**解決方案**：
```bash
# 重新設置認證
gcloud auth application-default login

# 或設置服務帳戶金鑰
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/key.json"

# 檢查環境變數
echo $GOOGLE_APPLICATION_CREDENTIALS
```

### 問題 3：API 未啟用

**錯誤訊息**：
```
google.api_core.exceptions.PermissionDenied: 403 Vertex AI API has not been used in project
```

**解決方案**：
```bash
# 啟用 Vertex AI API
gcloud services enable aiplatform.googleapis.com

# 檢查 API 狀態
gcloud services list --enabled
```

### 問題 4：權限不足

**�誤訊息**：
```
google.api_core.exceptions.PermissionDenied: 403 The caller does not have permission
```

**解決方案**：
```bash
# 檢查當前用戶權限
gcloud auth list

# 添加必要角色
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="user:your-email@gmail.com" \
    --role="roles/aiplatform.user"
```

### 問題 5：套件安裝失敗

**錯誤訊息**：
```
ERROR: Could not install packages due to an EnvironmentError
```

**解決方案**：
```bash
# 升級 pip
pip install --upgrade pip

# 清除快取
pip cache purge

# 使用不同來源安裝
pip install --no-cache-dir google-adk

# 在虛擬環境中安裝
python -m venv fresh-env
source fresh-env/bin/activate
pip install google-adk
```

---

## 🎯 下一步

環境設置完成後，建議按以下順序學習：

1. **[ADK 基礎概念](../01-fundamentals/README.md)** - 理解 ADK 核心概念
2. **[簡單 Agent 範例](../06-examples/01-simple-agents/README.md)** - 從簡單範例開始
3. **[架構設計模式](../03-architecture/README.md)** - 學習不同的設計模式
4. **[工具與整合](../04-tools/README.md)** - 掌握外部服務整合

---

## 🔗 相關資源

- **[ADK 官方安裝指南](https://google.github.io/adk-docs/get-started/installation/)**
- **[Google Cloud SDK 安裝](https://cloud.google.com/sdk/docs/install)**
- **[Python 虛擬環境指南](https://docs.python.org/3/tutorial/venv.html)**
- **[Poetry 使用指南](https://python-poetry.org/docs/)**

---

## 💡 小提示

- 建議使用 Poetry 管理依賴，避免版本衝突
- 定期更新 ADK 和相關套件以獲得最新功能
- 使用 `.env` 檔案管理敏感資訊，不要提交到版本控制
- 為不同專案創建獨立的虛擬環境