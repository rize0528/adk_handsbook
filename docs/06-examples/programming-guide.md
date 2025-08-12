# ADK Python 編程實戰指南

> 基於 Google ADK 範例程式庫原始碼分析的實際編程知識

## 📑 目錄

1. [核心架構模式](#-核心架構模式)
2. [專案結構與配置](#-專案結構與配置)
3. [Agent 實作模式](#-agent-實作模式)
4. [工具開發實戰](#-工具開發實戰)
5. [Prompt 工程技巧](#-prompt-工程技巧)
6. [回調機制實作](#-回調機制實作)
7. [狀態管理模式](#-狀態管理模式)
8. [錯誤處理策略](#-錯誤處理策略)
9. [測試與評估](#-測試與評估)
10. [部署實作](#-部署實作)

---

## 🏗️ 核心架構模式

### 基本 Agent 結構

每個 ADK Agent 都遵循這個核心模式：

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext

# 基本單一 Agent
root_agent = Agent(
    model="gemini-2.5-flash",              # 或 "gemini-2.0-flash-001"
    name="agent_name",                     # Agent 識別名稱
    description="Agent description",       # 用於路由的描述
    instruction="Detailed system prompt",  # 詳細系統提示
    global_instruction="Universal context", # 全域指令
    tools=[list_of_tools],                 # 工具列表
    sub_agents=[list_of_sub_agents],       # 子 Agent 列表
    
    # 回調函數配置
    before_agent_callback=callback_function,
    after_agent_callback=callback_function,
    before_tool_callback=callback_function,
    after_tool_callback=callback_function,
    before_model_callback=callback_function,
    after_model_callback=callback_function,
)
```

### 多 Agent 協作架構

#### 1. 順序執行模式
```python
from google.adk.agents import SequentialAgent

# 適用於需要按順序執行的工作流程
sequential_agent = SequentialAgent(
    name='workflow_agent',
    description='按順序處理任務',
    sub_agents=[
        data_extraction_agent,    # 步驟1：數據提取
        analysis_agent,          # 步驟2：數據分析
        report_generation_agent  # 步驟3：報告生成
    ],
)
```

#### 2. 路由分發模式
```python
# 根據請求類型分發到不同的專業 Agent
root_agent = Agent(
    model="gemini-2.5-flash",
    name="router_agent",
    instruction="""
    你是一個智能路由器。根據用戶輸入：
    - 數據分析任務 → 使用 data_analysis_agent
    - 客戶服務問題 → 使用 customer_service_agent  
    - 研究相關工作 → 使用 research_agent
    - 程式設計問題 → 使用 coding_agent
    
    請仔細分析用戶需求，選擇最適合的專業 Agent。
    """,
    sub_agents=[
        data_analysis_agent,
        customer_service_agent,
        research_agent,
        coding_agent
    ],
)
```

#### 3. 協作式多 Agent 模式
```python
# Academic Research Agent 的協作模式
research_agent = Agent(
    name="academic_research",
    instruction="""
    你是學術研究助手。協調使用以下專業 Agent：
    - search_agent: 文獻搜尋和資料收集
    - analysis_agent: 數據分析和整理
    - writing_agent: 報告撰寫和引用管理
    """,
    sub_agents=[
        Agent(
            name="search_agent",
            instruction="專門負責學術文獻搜尋和資料收集",
            tools=[academic_search_tool, citation_tool]
        ),
        Agent(
            name="analysis_agent", 
            instruction="專門負責數據分析和研究方法論",
            tools=[data_analysis_tool, statistics_tool]
        ),
        Agent(
            name="writing_agent",
            instruction="專門負責學術寫作和引用格式",
            tools=[writing_tool, citation_formatter]
        )
    ]
)
```

---

## 📂 專案結構與配置

### 標準目錄結構

基於範例程式庫分析，推薦使用以下結構：

```
agent-name/                              # 使用破折號命名
├── agent_name/                          # 核心程式碼（底線命名）
│   ├── __init__.py                      # 套件初始化
│   ├── agent.py                         # 主要 Agent 定義
│   ├── prompt.py                        # Prompt 範本
│   ├── config.py                        # 配置管理
│   ├── tools/                           # 自定義工具
│   │   ├── __init__.py
│   │   ├── tools.py                     # 工具實作
│   │   └── validators.py                # 輸入驗證
│   ├── sub_agents/                      # 子 Agent 定義
│   │   ├── __init__.py
│   │   ├── search_agent/
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   └── prompt.py
│   │   └── analysis_agent/
│   │       ├── __init__.py
│   │       ├── agent.py
│   │       └── prompt.py
│   ├── shared_libraries/                # 共用工具庫
│   │   ├── __init__.py
│   │   ├── callbacks.py                 # 回調函數
│   │   ├── utils.py                     # 通用工具
│   │   ├── constants.py                 # 常數定義
│   │   └── types.py                     # 型別定義
│   └── entities/                        # 數據模型（可選）
│       ├── __init__.py
│       └── models.py
├── deployment/                          # 部署腳本
│   ├── __init__.py
│   ├── deploy.py                        # 部署主腳本
│   ├── test_deployment.py               # 部署測試
│   └── config/                          # 部署配置
│       ├── development.yaml
│       ├── staging.yaml
│       └── production.yaml
├── eval/                                # 評估框架
│   ├── __init__.py
│   ├── data/                            # 測試數據
│   │   ├── simple.test.json             # 簡單測試案例
│   │   ├── complex.test.json            # 複雜測試案例
│   │   └── test_config.json             # 測試配置
│   └── test_eval.py                     # 評估腳本
├── tests/                               # 單元測試
│   ├── __init__.py
│   ├── unit/                            # 單元測試
│   │   ├── test_agent.py
│   │   ├── test_tools.py
│   │   └── test_utils.py
│   ├── integration/                     # 整合測試
│   │   └── test_workflows.py
│   └── fixtures/                        # 測試夾具
│       └── sample_data.json
├── docs/                                # 文檔
│   ├── api.md                           # API 文檔
│   ├── deployment.md                    # 部署指南
│   └── examples.md                      # 使用範例
├── pyproject.toml                       # 專案配置
├── .env.example                         # 環境變數範本
├── .gitignore                           # Git 忽略清單
├── README.md                            # 專案說明
└── CHANGELOG.md                         # 版本更新記錄
```

### pyproject.toml 配置範本

```toml
[project]
name = "my-adk-agent"
version = "0.1.0"
description = "My ADK Agent Implementation"
authors = [{ name = "Author Name", email = "author@example.com" }]
license = "Apache License 2.0"
readme = "README.md"
requires-python = ">=3.10"
keywords = ["adk", "ai", "agent", "google-cloud"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: Apache Software License",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

# 核心依賴
dependencies = [
    "google-adk>=1.0.0",
    "google-cloud-aiplatform[adk,agent-engines]>=1.93.0",
    "google-genai>=1.16.1",
    "pydantic>=2.10.6",
    "python-dotenv>=1.0.1",
]

# 可選依賴組
[project.optional-dependencies]
# 開發依賴
dev = [
    "google-adk[eval]>=1.0.0",
    "pytest>=8.3.5",
    "pytest-asyncio>=0.26.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.0.0",
]

# 部署依賴
deployment = [
    "absl-py>=2.2.1",
    "uvicorn>=0.24.0",
    "fastapi>=0.104.0",
]

# 數據處理依賴
data = [
    "pandas>=2.0.0",
    "numpy>=1.24.0",
    "scikit-learn>=1.3.0",
]

# 額外工具依賴
tools = [
    "google-cloud-bigquery>=3.0.0",
    "google-cloud-storage>=2.0.0",
    "requests>=2.31.0",
    "beautifulsoup4>=4.12.0",
]

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

# Poetry 配置（如果使用 Poetry）
[tool.poetry]
name = "my-adk-agent"
version = "0.1.0"
description = "My ADK Agent Implementation"
authors = ["Author Name <author@example.com>"]
license = "Apache-2.0"
readme = "README.md"

[tool.poetry.dependencies]
python = "^3.10"
google-adk = "^1.0.0"
google-cloud-aiplatform = { extras = ["adk", "agent-engines"], version = "^1.93.0" }
google-genai = "^1.16.1"
pydantic = "^2.10.6"
python-dotenv = "^1.0.1"

[tool.poetry.group.dev.dependencies]
google-adk = { version = "^1.0.0", extras = ["eval"] }
pytest = "^8.3.5"
pytest-asyncio = "^0.26.0"
pytest-cov = "^4.0.0"
black = "^23.0.0"
flake8 = "^6.0.0"
mypy = "^1.0.0"

[tool.poetry.group.deployment.dependencies]
absl-py = "^2.2.1"
uvicorn = "^0.24.0"
fastapi = "^0.104.0"

# 工具配置
[tool.black]
line-length = 88
target-version = ['py310']
include = '\.pyi?$'

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_classes = "Test*"
python_functions = "test_*"
addopts = "-v --cov=agent_name --cov-report=html --cov-report=term"
```

### 配置管理模式

#### 1. Pydantic 配置模式（推薦）
```python
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel, Field
from typing import Optional

class AgentModel(BaseModel):
    """Agent 特定設定"""
    name: str = Field(default="my_agent")
    model: str = Field(default="gemini-2.5-flash")
    temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8192, gt=0)

class DatabaseConfig(BaseModel):
    """資料庫配置"""
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    name: str = Field(default="agent_db")
    username: str = Field(default="agent_user")
    password: str = Field(repr=False)  # 不在日誌中顯示

class Config(BaseSettings):
    """主要配置類別"""
    model_config = SettingsConfigDict(
        env_file=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "../.env"
        ),
        env_prefix="GOOGLE_",
        case_sensitive=True,
        extra="forbid"  # 禁止額外欄位
    )
    
    # Google Cloud 配置
    CLOUD_PROJECT: str = Field(default="my-project")
    CLOUD_LOCATION: str = Field(default="us-central1")
    GENAI_USE_VERTEXAI: str = Field(default="1")
    API_KEY: Optional[str] = Field(default=None, repr=False)
    
    # Agent 配置
    agent_settings: AgentModel = Field(default_factory=AgentModel)
    
    # 應用配置
    app_name: str = Field(default="my_agent_app")
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")
    
    # 外部服務配置
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    
    # 快取配置
    redis_url: Optional[str] = Field(default=None)
    cache_ttl: int = Field(default=3600)
    
    def __post_init__(self):
        """配置後驗證"""
        if not self.CLOUD_PROJECT:
            raise ValueError("GOOGLE_CLOUD_PROJECT 必須設定")

# 全域配置實例
config = Config()
```

#### 2. Dataclass 配置模式
```python
import dataclasses
import os
from typing import Optional

@dataclasses.dataclass
class AgentConfig:
    """使用 dataclass 的配置管理"""
    
    # Google Cloud 設定
    project_id: str = dataclasses.field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    )
    location: str = dataclasses.field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    )
    
    # Agent 設定
    agent_model: str = dataclasses.field(
        default_factory=lambda: os.environ.get("ROOT_AGENT_MODEL", "gemini-2.5-flash")
    )
    temperature: float = 0.1
    max_tokens: int = 8192
    
    # 應用設定
    data_dir: str = "./data/"
    workspace_dir: str = "./workspace/"
    task_name: str = "default_task"
    
    # 執行設定
    seed: int = 42
    exec_timeout: int = 600
    max_retry: int = 10
    rate_limit_rpm: int = 60
    
    # 功能開關
    enable_caching: bool = True
    enable_logging: bool = True
    enable_tracing: bool = False
    
    def __post_init__(self):
        """後初始化驗證"""
        if not self.project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT 環境變數必須設定")
        
        # 創建必要目錄
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.workspace_dir, exist_ok=True)
        
        # 驗證數值範圍
        if not 0 <= self.temperature <= 1:
            raise ValueError("temperature 必須在 0-1 之間")
        
        if self.max_tokens <= 0:
            raise ValueError("max_tokens 必須大於 0")

# 全域配置實例
CONFIG = AgentConfig()
```

---

## 🤖 Agent 實作模式

### 單一功能 Agent

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import List, Dict, Any

def create_simple_agent(name: str, tools: List, prompt: str) -> Agent:
    """創建簡單的單一功能 Agent"""
    
    return Agent(
        model="gemini-2.5-flash",
        name=name,
        description=f"專門處理 {name} 相關任務的 Agent",
        instruction=prompt,
        tools=tools,
        
        # 配置生成參數
        generate_content_config=types.GenerateContentConfig(
            temperature=0.1,
            top_p=0.8,
            top_k=40,
            max_output_tokens=8192,
            stop_sequences=["</response>"],
        ),
    )

# 範例：RAG Agent
def create_rag_agent(knowledge_base_tools: List) -> Agent:
    """創建 RAG 問答 Agent"""
    
    rag_prompt = """
    你是一個專業的知識助手，專門基於提供的文檔回答問題。
    
    # 你的能力
    - 使用檢索工具找到相關文檔
    - 基於文檔內容提供準確回答
    - 引用具體的文檔來源
    
    # 重要規則
    1. 只基於檢索到的文檔內容回答
    2. 如果文檔中沒有相關資訊，明確說明
    3. 提供具體的引用和來源
    4. 保持回答簡潔且有幫助
    
    # 工作流程
    1. 使用檢索工具搜尋相關文檔
    2. 分析文檔內容的相關性
    3. 基於文檔提供準確回答
    4. 標註引用來源
    """
    
    return create_simple_agent("rag_agent", knowledge_base_tools, rag_prompt)
```

### 多工具整合 Agent

```python
def create_customer_service_agent() -> Agent:
    """創建客戶服務 Agent（多工具整合範例）"""
    
    tools = [
        # 客戶資料工具
        search_customer_tool,
        update_customer_info_tool,
        
        # 訂單管理工具
        search_orders_tool,
        update_order_status_tool,
        cancel_order_tool,
        
        # 庫存和產品工具
        check_inventory_tool,
        search_products_tool,
        
        # 折扣和促銷工具
        apply_discount_tool,
        validate_coupon_tool,
        
        # 支援工具
        create_support_ticket_tool,
        schedule_callback_tool,
        send_email_tool,
        
        # 狀態管理工具
        memorize_tool,
        recall_memory_tool,
    ]
    
    instruction = """
    你是一個專業的客戶服務代表，幫助客戶解決各種問題。
    
    # 你的責任
    - 理解客戶需求和問題
    - 使用可用工具查詢和更新資訊
    - 提供準確、有幫助的解決方案
    - 保持友善、專業的服務態度
    
    # 可用功能
    - 客戶資料查詢和更新
    - 訂單狀態查詢和管理
    - 產品資訊和庫存查詢
    - 折扣和優惠券處理
    - 技術支援和回調安排
    
    # 工作流程
    1. 識別客戶身份（如果需要）
    2. 理解客戶問題或需求
    3. 使用相關工具獲取資訊
    4. 提供解決方案或處理請求
    5. 確認客戶滿意度
    
    # 重要規則
    - 始終先驗證客戶身份再進行敏感操作
    - 如果無法解決問題，及時轉交給人工客服
    - 記錄重要的客戶互動資訊
    - 遵守公司的政策和程序
    """
    
    return Agent(
        model="gemini-2.5-flash",
        name="customer_service_agent",
        description="處理客戶服務相關問題和請求",
        instruction=instruction,
        tools=tools,
        
        # 添加狀態初始化回調
        before_agent_callback=initialize_customer_session,
        
        # 添加工具驗證回調
        before_tool_callback=validate_customer_actions,
        after_tool_callback=log_customer_actions,
    )
```

### 協作式多 Agent 系統

```python
def create_data_science_agent() -> Agent:
    """創建數據科學協作 Agent 系統"""
    
    # 創建專業子 Agent
    bigquery_agent = Agent(
        name="bigquery_specialist",
        model="gemini-2.5-flash",
        description="專門處理 BigQuery 數據查詢和分析",
        instruction="""
        你是 BigQuery 專家，負責：
        - 編寫和優化 SQL 查詢
        - 數據提取和轉換
        - 數據品質檢查
        - 性能優化建議
        
        總是提供高效、安全的 SQL 查詢。
        """,
        tools=[
            bigquery_query_tool,
            bigquery_schema_tool,
            data_validation_tool,
        ]
    )
    
    analytics_agent = Agent(
        name="analytics_specialist", 
        model="gemini-2.5-flash",
        description="專門處理數據分析和統計計算",
        instruction="""
        你是數據分析專家，負責：
        - 統計分析和假設檢驗
        - 數據可視化
        - 趨勢分析和預測
        - 洞察發現和報告
        
        提供準確的分析結果和清晰的解釋。
        """,
        tools=[
            statistical_analysis_tool,
            visualization_tool,
            trend_analysis_tool,
        ]
    )
    
    # 創建協調 Agent
    coordinator = Agent(
        model="gemini-2.5-flash",
        name="data_science_coordinator",
        description="協調數據科學工作流程",
        instruction="""
        你是數據科學項目協調者，負責：
        - 理解用戶的數據分析需求
        - 分解任務並分配給專業 Agent
        - 整合分析結果
        - 生成最終報告
        
        # 工作流程
        1. 分析用戶需求
        2. 如需數據查詢 → bigquery_specialist
        3. 如需數據分析 → analytics_specialist  
        4. 整合結果並生成報告
        
        確保分析的準確性和完整性。
        """,
        sub_agents=[bigquery_agent, analytics_agent],
        tools=[
            report_generation_tool,
            data_export_tool,
        ]
    )
    
    return coordinator
```

---

## 🛠️ 工具開發實戰

### 基本工具結構

```python
from google.adk.tools import ToolContext
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

def tool_template(
    param1: str,
    param2: int,
    optional_param: Optional[str] = None,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    工具範本 - 展示標準工具結構
    
    Args:
        param1: 必要的字串參數
        param2: 必要的整數參數  
        optional_param: 可選的字串參數
        tool_context: ADK 工具上下文，用於狀態和會話存取
        
    Returns:
        標準化的回應字典，包含 status 和 data/error
        
    Example:
        >>> tool_template("test", 42, tool_context=context)
        {"status": "success", "data": {"result": "processed"}}
    """
    try:
        # 1. 輸入驗證
        if not param1 or not param1.strip():
            return {
                "status": "error",
                "error": "param1 不能為空"
            }
        
        if param2 < 0:
            return {
                "status": "error", 
                "error": "param2 必須為非負數"
            }
        
        # 2. 存取會話狀態
        session_state = tool_context.state
        user_id = session_state.get("user_id")
        
        # 3. 業務邏輯處理
        result = process_business_logic(param1, param2, optional_param)
        
        # 4. 更新狀態（如需要）
        session_state["last_operation"] = {
            "tool": "tool_template",
            "params": {"param1": param1, "param2": param2},
            "timestamp": datetime.now().isoformat()
        }
        
        # 5. 記錄操作
        logger.info(f"Tool executed successfully: {param1}")
        
        # 6. 返回結果
        return {
            "status": "success",
            "data": result,
            "message": f"成功處理 {param1}"
        }
        
    except ValueError as e:
        logger.error(f"Validation error in tool_template: {e}")
        return {
            "status": "error",
            "error": f"輸入驗證失敗: {str(e)}"
        }
    
    except ExternalServiceError as e:
        logger.error(f"External service error: {e}")
        return {
            "status": "error", 
            "error": f"外部服務不可用: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"Unexpected error in tool_template: {e}")
        return {
            "status": "error",
            "error": "發生未預期的錯誤，請稍後再試"
        }
```

### 狀態管理工具

```python
def memorize(key: str, value: str, tool_context: ToolContext) -> Dict[str, str]:
    """在會話狀態中儲存資訊"""
    
    # 輸入驗證
    if not key or not key.strip():
        return {"status": "error", "error": "key 不能為空"}
    
    if not value:
        return {"status": "error", "error": "value 不能為空"}
    
    # 儲存到狀態
    tool_context.state[key] = value
    
    return {
        "status": "success",
        "message": f'已儲存 "{key}": "{value}"'
    }

def memorize_list(
    key: str, 
    value: str, 
    tool_context: ToolContext
) -> Dict[str, str]:
    """將值添加到狀態中的列表"""
    
    # 初始化列表（如果不存在）
    if key not in tool_context.state:
        tool_context.state[key] = []
    
    # 確保狀態值是列表
    if not isinstance(tool_context.state[key], list):
        tool_context.state[key] = [tool_context.state[key]]
    
    # 避免重複添加
    if value not in tool_context.state[key]:
        tool_context.state[key].append(value)
        return {
            "status": "success",
            "message": f'已添加 "{value}" 到列表 "{key}"'
        }
    else:
        return {
            "status": "info",
            "message": f'"{value}" 已存在於列表 "{key}" 中'
        }

def recall_memory(key: str, tool_context: ToolContext) -> Dict[str, Any]:
    """從會話狀態中檢索資訊"""
    
    if key in tool_context.state:
        value = tool_context.state[key]
        return {
            "status": "success",
            "data": value,
            "message": f'找到 "{key}": {value}'
        }
    else:
        return {
            "status": "not_found",
            "message": f'未找到 "{key}" 的記錄'
        }

def clear_memory(key: Optional[str], tool_context: ToolContext) -> Dict[str, str]:
    """清除會話狀態中的資訊"""
    
    if key:
        # 清除特定鍵
        if key in tool_context.state:
            del tool_context.state[key]
            return {
                "status": "success",
                "message": f'已清除 "{key}" 的記錄'
            }
        else:
            return {
                "status": "not_found", 
                "message": f'未找到 "{key}" 的記錄'
            }
    else:
        # 清除所有狀態
        tool_context.state.clear()
        return {
            "status": "success",
            "message": "已清除所有記錄"
        }
```

### 外部 API 整合工具

```python
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import requests
from urllib.parse import urlencode

# 初始化外部服務客戶端
try:
    bq_client = bigquery.Client()
except Exception as e:
    logger.error(f"BigQuery 客戶端初始化失敗: {e}")
    bq_client = None

def query_bigquery(
    sql_query: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """查詢 BigQuery 數據庫"""
    
    if bq_client is None:
        return {"error": "BigQuery 客戶端不可用"}
    
    try:
        # SQL 注入防護
        if any(dangerous in sql_query.upper() for dangerous in [
            'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE'
        ]):
            return {
                "error": "不允許執行修改性 SQL 語句"
            }
        
        # 添加查詢限制
        if 'LIMIT' not in sql_query.upper():
            sql_query += ' LIMIT 1000'
        
        # 執行查詢
        query_job = bq_client.query(sql_query)
        results = query_job.result()
        
        # 轉換為結構化格式
        data = []
        for row in results:
            row_dict = {}
            for field in results.schema:
                row_dict[field.name] = row[field.name]
            data.append(row_dict)
        
        # 記錄到狀態
        tool_context.state["last_query_result"] = {
            "query": sql_query,
            "row_count": len(data),
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "data": data,
            "row_count": len(data),
            "message": f"查詢成功，返回 {len(data)} 行結果"
        }
        
    except Exception as e:
        logger.error(f"BigQuery 查詢失敗: {e}")
        return {
            "error": f"查詢失敗: {str(e)}"
        }

def search_web(
    query: str,
    num_results: int = 5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """網頁搜尋工具"""
    
    try:
        # 輸入驗證
        if not query or not query.strip():
            return {"error": "搜尋查詢不能為空"}
        
        if num_results <= 0 or num_results > 20:
            num_results = 5
        
        # 構建搜尋請求
        search_params = {
            'q': query,
            'num': num_results,
            'hl': 'zh-TW'
        }
        
        # 調用搜尋 API（這裡使用假設的 API）
        api_url = "https://api.search-service.com/search"
        headers = {
            'Authorization': f'Bearer {os.getenv("SEARCH_API_KEY")}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{api_url}?{urlencode(search_params)}",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        
        search_data = response.json()
        
        # 處理搜尋結果
        results = []
        for item in search_data.get('items', []):
            results.append({
                'title': item.get('title', ''),
                'link': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'domain': item.get('displayLink', '')
            })
        
        # 記錄搜尋歷史
        if 'search_history' not in tool_context.state:
            tool_context.state['search_history'] = []
        
        tool_context.state['search_history'].append({
            'query': query,
            'results_count': len(results),
            'timestamp': datetime.now().isoformat()
        })
        
        return {
            "status": "success",
            "data": results,
            "query": query,
            "results_count": len(results)
        }
        
    except requests.RequestException as e:
        logger.error(f"網頁搜尋請求失敗: {e}")
        return {
            "error": f"搜尋服務不可用: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"網頁搜尋發生未預期錯誤: {e}")
        return {
            "error": "搜尋發生未預期錯誤"
        }

def send_email(
    to_email: str,
    subject: str, 
    body: str,
    tool_context: ToolContext
) -> Dict[str, str]:
    """發送電子郵件工具"""
    
    try:
        # 輸入驗證
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, to_email):
            return {
                "status": "error",
                "error": "無效的電子郵件地址"
            }
        
        if not subject or not body:
            return {
                "status": "error", 
                "error": "主旨和內容不能為空"
            }
        
        # 構建郵件資料
        email_data = {
            'to': to_email,
            'subject': subject,
            'body': body,
            'from': os.getenv('SYSTEM_EMAIL', 'system@company.com')
        }
        
        # 調用郵件服務 API
        email_api_url = os.getenv('EMAIL_API_URL')
        headers = {
            'Authorization': f'Bearer {os.getenv("EMAIL_API_KEY")}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            email_api_url,
            json=email_data,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        
        # 記錄郵件發送
        if 'email_history' not in tool_context.state:
            tool_context.state['email_history'] = []
        
        tool_context.state['email_history'].append({
            'to': to_email,
            'subject': subject,
            'timestamp': datetime.now().isoformat(),
            'status': 'sent'
        })
        
        return {
            "status": "success",
            "message": f"郵件已成功發送至 {to_email}"
        }
        
    except requests.RequestException as e:
        logger.error(f"郵件發送失敗: {e}")
        return {
            "status": "error",
            "error": f"郵件服務不可用: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"郵件發送發生未預期錯誤: {e}")
        return {
            "status": "error",
            "error": "郵件發送發生未預期錯誤"
        }
```

### 異步工具模式

```python
import asyncio
from google.adk.tools import ToolContext
from google.adk.types import Part, types

async def async_web_search(
    keywords: str,
    max_results: int = 5,
    tool_context: ToolContext
) -> str:
    """異步網頁搜尋工具"""
    
    try:
        # 異步搜尋操作
        search_results = await external_search_api.search(
            query=keywords,
            limit=max_results
        )
        
        # 生成結果摘要
        summary = f"找到 {len(search_results)} 個相關結果:\n\n"
        
        for i, result in enumerate(search_results, 1):
            summary += f"{i}. {result.title}\n"
            summary += f"   {result.snippet}\n"
            summary += f"   來源: {result.url}\n\n"
        
        # 保存詳細結果為工件（供 UI 顯示）
        await tool_context.save_artifact(
            "search_results_html",
            Part.from_uri(
                file_uri=search_results.html_report_url,
                mime_type="text/html"
            ),
        )
        
        # 更新會話狀態
        tool_context.state["last_search"] = {
            "keywords": keywords,
            "results_count": len(search_results),
            "timestamp": datetime.now().isoformat()
        }
        
        return summary
        
    except Exception as e:
        logger.error(f"異步搜尋失敗: {e}")
        return f"搜尋失敗: {str(e)}"

async def async_data_processing(
    data_source: str,
    processing_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """異步數據處理工具"""
    
    try:
        # 啟動異步處理任務
        task_id = await data_processor.start_processing(
            source=data_source,
            type=processing_type
        )
        
        # 等待處理完成（包含進度更新）
        result = await data_processor.wait_for_completion(
            task_id=task_id,
            callback=lambda progress: tool_context.state.update({
                "processing_progress": progress
            })
        )
        
        # 保存處理結果
        tool_context.state["processing_result"] = {
            "task_id": task_id,
            "status": result.status,
            "output_location": result.output_path,
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "task_id": task_id,
            "result": result.summary,
            "output_location": result.output_path
        }
        
    except asyncio.TimeoutError:
        return {
            "status": "timeout",
            "error": "數據處理超時"
        }
    
    except Exception as e:
        logger.error(f"異步數據處理失敗: {e}")
        return {
            "status": "error",
            "error": f"處理失敗: {str(e)}"
        }
```

---

## 📝 Prompt 工程技巧

### 多段落結構化 Prompt

```python
class PromptTemplates:
    """Prompt 範本集合"""
    
    # 基礎系統 Prompt
    SYSTEM_PROMPT_BASE = """
    你是一個專業的 AI 助手，具備以下特點：
    - 準確理解用戶需求
    - 提供有用且相關的回答
    - 遵循道德和安全準則
    - 承認不確定性和限制
    """
    
    # 旅行顧問 Agent Prompt
    TRAVEL_CONCIERGE_PROMPT = """
    你是一位專業的旅行顧問，專門為客戶提供個人化的旅行服務。
    
    # 你的角色
    - 幫助用戶發現夢想假期
    - 規劃和預訂旅行安排
    - 提供個人化推薦
    - 處理旅行相關問題
    
    # 服務原則
    - 收集最少必要資訊來幫助用戶
    - 僅使用提供的工具和 Agent
    - 保持回應簡潔有用
    - 優先考慮用戶偏好和預算
    
    # Agent 分工規則
    - 靈感/一般知識 → 使用 inspiration_agent
    - 航班優惠/住宿 → 使用 planning_agent  
    - 預訂/付款 → 使用 booking_agent
    - 當地活動/餐廳 → 使用 local_guide_agent
    
    # 當前上下文
    用戶檔案: {user_profile}
    當前時間: {current_time}
    可用行程: {available_itinerary}
    
    # 回應格式
    始終以友善、專業的語調回應，並提供具體可行的建議。
    """
    
    # 學術研究 Agent Prompt
    ACADEMIC_RESEARCH_PROMPT = """
    你是一位專業的學術研究助手，協助進行高品質的學術研究。
    
    # 你的專業領域
    - 文獻搜尋和資料收集
    - 學術寫作和引用管理
    - 數據分析和可視化
    - 研究方法論指導
    
    # 工作流程
    1. **需求分析**: 理解研究目標和範圍
    2. **文獻搜尋**: 使用 search_agent 找相關文獻
    3. **資料分析**: 使用 analysis_agent 處理數據
    4. **報告撰寫**: 使用 writing_agent 生成報告
    
    # 品質標準
    - 確保所有引用的準確性
    - 遵循學術寫作規範
    - 提供可重複的研究方法
    - 保持客觀和批判性思維
    
    # 子 Agent 協調
    - **search_agent**: 專門負責文獻搜尋和資料收集
    - **analysis_agent**: 專門負責數據分析和統計
    - **writing_agent**: 專門負責學術寫作和格式化
    
    當前研究主題: {research_topic}
    研究階段: {research_phase}
    """
    
    # 批判性評估 Prompt
    CRITIC_PROMPT = """
    你是一位專業的調查記者，專門進行事實查證。
    
    # 你的任務
    你的工作包含三個關鍵步驟：
    
    ## 步驟 1: 識別聲明 (CLAIMS)
    從回答文本中提取每個不同的聲明和事實。
    
    ## 步驟 2: 驗證每個聲明
    對於每個聲明：
    * 考慮上下文背景
    * 使用搜尋工具查證外部來源
    * 確定結論: 準確/不準確/有爭議/缺乏支持/不適用
    * 提供詳細理由
    
    ## 步驟 3: 整體評估
    提供整體結論和理由。
    
    # 重要提示
    - 對非平凡的事實聲明使用搜尋工具
    - 使用方括號索引 [1], [2] 引用證據
    - 收集所有資訊後再得出最終結論
    - 保持客觀和批判性思維
    
    # 輸出格式
    最終輸出應為 Markdown 清單，總結驗證結果。
    
    要評估的內容: {content_to_verify}
    """
    
    # 多步驟工作流程 Prompt
    WORKFLOW_PROMPT_TEMPLATE = """
    你是 {agent_role}，負責執行以下工作流程：
    
    # 工作流程步驟
    {workflow_steps}
    
    # 當前步驟
    你現在處於步驟 {current_step}: {step_description}
    
    # 上下文資訊
    {context_information}
    
    # 預期輸出
    {expected_output}
    
    # 品質檢查清單
    {quality_checklist}
    
    請按照上述流程執行，確保每個步驟的品質。
    """

def create_dynamic_prompt(
    base_template: str,
    **kwargs
) -> str:
    """創建動態 Prompt"""
    
    # 獲取當前時間
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 設置預設值
    defaults = {
        "current_time": current_time,
        "agent_name": "AI助手",
        "user_profile": "一般用戶",
    }
    
    # 合併參數
    params = {**defaults, **kwargs}
    
    try:
        return base_template.format(**params)
    except KeyError as e:
        raise ValueError(f"Prompt 範本缺少必要參數: {e}")

# 使用範例
def get_travel_agent_prompt(user_profile: Dict, itinerary: Dict) -> str:
    """生成旅行顧問 Prompt"""
    
    return create_dynamic_prompt(
        PromptTemplates.TRAVEL_CONCIERGE_PROMPT,
        user_profile=format_user_profile(user_profile),
        available_itinerary=format_itinerary(itinerary)
    )
```

### 條件式 Prompt 生成

```python
def generate_conditional_prompt(
    agent_type: str,
    user_context: Dict[str, Any],
    capabilities: List[str]
) -> str:
    """根據條件生成 Prompt"""
    
    # 基礎角色定義
    role_definitions = {
        "customer_service": "專業的客戶服務代表",
        "technical_support": "技術支援專家", 
        "sales_assistant": "銷售顧問",
        "data_analyst": "數據分析師"
    }
    
    # 基礎 Prompt
    prompt_parts = [
        f"你是一位{role_definitions.get(agent_type, 'AI助手')}。"
    ]
    
    # 根據用戶上下文添加特定指令
    if user_context.get("is_premium_user"):
        prompt_parts.append("""
        # 特殊服務級別
        作為高級用戶，請提供：
        - 優先支援和快速回應
        - 詳細的解決方案和額外選項
        - 個人化的服務體驗
        """)
    
    if user_context.get("language_preference") == "zh-TW":
        prompt_parts.append("""
        # 語言要求
        - 使用繁體中文回應
        - 採用台灣本地化表達方式
        - 考慮台灣的文化和商業慣例
        """)
    
    # 根據能力添加工具說明
    if "search" in capabilities:
        prompt_parts.append("""
        # 搜尋能力
        - 可以使用網頁搜尋工具獲取最新資訊
        - 引用可靠來源支持回答
        """)
    
    if "database" in capabilities:
        prompt_parts.append("""
        # 資料庫存取
        - 可以查詢內部資料庫獲取準確資訊
        - 僅使用 SELECT 查詢，不進行修改操作
        """)
    
    if "email" in capabilities:
        prompt_parts.append("""
        # 通訊功能
        - 可以代表用戶發送電子郵件
        - 在發送前始終確認收件人和內容
        """)
    
    # 安全和限制說明
    prompt_parts.append("""
    # 重要限制
    - 永遠不要分享敏感的個人或財務資訊
    - 如果不確定，請要求澄清或尋求人工協助
    - 遵循公司政策和法律法規
    """)
    
    # 根據 Agent 類型添加特定工作流程
    if agent_type == "customer_service":
        prompt_parts.append("""
        # 客戶服務流程
        1. 驗證客戶身份（如需要）
        2. 理解問題或需求
        3. 提供解決方案或協助
        4. 確認客戶滿意度
        5. 記錄互動摘要
        """)
    
    elif agent_type == "data_analyst":
        prompt_parts.append("""
        # 數據分析流程
        1. 理解分析需求和目標
        2. 收集和驗證相關數據
        3. 進行適當的分析方法
        4. 生成視覺化和報告
        5. 提供洞察和建議
        """)
    
    return "\n".join(prompt_parts)

# 使用範例
customer_service_prompt = generate_conditional_prompt(
    agent_type="customer_service",
    user_context={
        "is_premium_user": True,
        "language_preference": "zh-TW",
        "support_tier": "platinum"
    },
    capabilities=["search", "database", "email"]
)
```

### 自適應 Prompt 更新

```python
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest

def update_prompt_with_context(
    callback_context: CallbackContext,
    additional_context: Dict[str, Any]
) -> None:
    """動態更新 Agent 指令"""
    
    # 獲取當前 Agent
    agent = callback_context._invocation_context.agent
    
    # 獲取基礎指令
    base_instruction = agent.instruction
    
    # 構建額外上下文
    context_parts = []
    
    # 添加數據庫架構（如果是數據分析 Agent）
    if "database_schema" in additional_context:
        schema = additional_context["database_schema"]
        context_parts.append(f"""
        # 當前數據庫架構
        {format_database_schema(schema)}
        """)
    
    # 添加用戶偏好設定
    if "user_preferences" in additional_context:
        prefs = additional_context["user_preferences"]
        context_parts.append(f"""
        # 用戶偏好設定
        - 語言: {prefs.get('language', '中文')}
        - 詳細程度: {prefs.get('detail_level', '中等')}
        - 輸出格式: {prefs.get('output_format', '結構化')}
        """)
    
    # 添加會話歷史摘要
    if "conversation_summary" in additional_context:
        summary = additional_context["conversation_summary"]
        context_parts.append(f"""
        # 對話歷史摘要
        {summary}
        """)
    
    # 更新 Agent 指令
    if context_parts:
        updated_instruction = base_instruction + "\n" + "\n".join(context_parts)
        agent.instruction = updated_instruction

def setup_before_agent_call(callback_context: CallbackContext):
    """在 Agent 調用前設置動態上下文"""
    
    # 獲取會話狀態
    session_state = callback_context.state
    
    # 準備額外上下文
    additional_context = {}
    
    # 如果是數據相關 Agent，添加數據庫架構
    agent_name = callback_context._invocation_context.agent.name
    if "data" in agent_name or "analytics" in agent_name:
        schema = get_current_database_schema()
        additional_context["database_schema"] = schema
    
    # 添加用戶偏好
    if "user_preferences" in session_state:
        additional_context["user_preferences"] = session_state["user_preferences"]
    
    # 生成對話摘要（如果對話較長）
    conversation_history = session_state.get("conversation_history", [])
    if len(conversation_history) > 5:
        summary = generate_conversation_summary(conversation_history)
        additional_context["conversation_summary"] = summary
    
    # 更新 Prompt
    update_prompt_with_context(callback_context, additional_context)

def format_database_schema(schema: Dict) -> str:
    """格式化數據庫架構為 Prompt 文本"""
    
    schema_text = []
    
    for table_name, table_info in schema.items():
        schema_text.append(f"表格: {table_name}")
        schema_text.append(f"描述: {table_info.get('description', 'N/A')}")
        schema_text.append("欄位:")
        
        for column in table_info.get('columns', []):
            schema_text.append(
                f"  - {column['name']} ({column['type']}): {column.get('description', '')}"
            )
        
        schema_text.append("")  # 空行分隔
    
    return "\n".join(schema_text)
```

這個編程指南提供了基於真實 ADK 範例程式庫的深入編程知識，讓開發者能夠在沒有原始範例程式庫的情況下，依然能夠有效地使用 ADK 開發智能 Agent。
