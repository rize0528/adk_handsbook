# 簡單 Agent 範例詳解

> 適合 ADK 初學者的單一功能 Agent 實作指南

## 📑 目錄

1. [範例概覽](#-範例概覽)
2. [學習目標](#-學習目標)
3. [共同特點](#-共同特點)
4. [實作指南](#-實作指南)

---

## 🎯 範例概覽

| Agent | 主要功能 | 複雜度 | 學習重點 |
|-------|----------|--------|----------|
| **[RAG](./rag.md)** | 文檔問答系統 | ⭐⭐ | 基本 Agent 架構 |
| **[Image Scoring](./image-scoring.md)** | 圖像品質評分 | ⭐⭐ | 多媒體處理 |
| **[Auto Insurance](./auto-insurance.md)** | 保險理賠助手 | ⭐⭐⭐ | 工具整合 |

---

## 🎓 學習目標

通過這些簡單範例，您將學會：

### 核心概念
- ✅ ADK Agent 基本架構
- ✅ 工具（Tools）的定義和使用
- ✅ 提示詞（Prompts）設計
- ✅ 環境配置和部署

### 技術技能
- ✅ Python ADK 套件使用
- ✅ Google Cloud 服務整合
- ✅ API 調用和錯誤處理
- ✅ 基本測試和評估

### 實作能力
- ✅ 從零開始建立 Agent
- ✅ 自定義工具開發
- ✅ 配置文件管理
- ✅ 本地測試和部署

---

## 🔧 共同特點

### 架構模式
所有簡單 Agent 都採用以下基本架構：

```python
from google.adk import Agent

class SimpleAgent(Agent):
    def __init__(self):
        super().__init__()
        self.model = self.setup_model()
        self.tools = self.register_tools()
        self.prompts = self.load_prompts()
    
    def setup_model(self):
        # 配置 LLM 模型
        pass
    
    def register_tools(self):
        # 註冊工具函數
        pass
    
    def load_prompts(self):
        # 載入提示詞範本
        pass
    
    def handle_request(self, request):
        # 處理用戶請求
        pass
```

### 專案結構
```
simple-agent/
├── agent.py          # 主要 Agent 類別
├── tools.py           # 工具函數定義（可選）
├── prompts.py         # 提示詞範本
├── config.py          # 配置設定
├── requirements.txt   # 依賴套件
├── .env.example      # 環境變數範例
├── README.md         # 說明文檔
└── tests/            # 測試文件
    ├── test_agent.py
    └── test_tools.py
```

### 核心組件

#### 1. Agent 主類別
```python
class MyAgent(Agent):
    """主要的 Agent 類別，負責協調所有組件"""
    
    def __init__(self):
        super().__init__()
        self.initialize_components()
    
    def initialize_components(self):
        """初始化所有組件"""
        self.model = self.create_model()
        self.tools = self.setup_tools()
        self.memory = self.setup_memory()
```

#### 2. 工具系統
```python
from google.adk import Tool

@Tool
def example_tool(param: str) -> str:
    """範例工具函數
    
    Args:
        param: 輸入參數
        
    Returns:
        處理結果
    """
    # 工具邏輯實作
    return result
```

#### 3. 提示詞管理
```python
class Prompts:
    SYSTEM_PROMPT = """
    你是一個專業的助手，專門協助用戶處理特定任務。
    請根據用戶的需求，使用可用的工具來提供準確的回答。
    """
    
    USER_PROMPT_TEMPLATE = """
    用戶請求：{user_input}
    
    請分析請求並使用適當的工具來處理。
    """
```

#### 4. 配置管理
```python
import os
from dataclasses import dataclass

@dataclass
class Config:
    project_id: str = os.getenv('GOOGLE_CLOUD_PROJECT')
    location: str = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
    model_name: str = os.getenv('MODEL_NAME', 'gemini-pro')
    temperature: float = float(os.getenv('TEMPERATURE', '0.1'))
```

---

## 🛠️ 實作指南

### 步驟 1：環境準備

```bash
# 1. 創建專案目錄
mkdir my-simple-agent
cd my-simple-agent

# 2. 設置虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 3. 安裝基本依賴
pip install google-adk python-dotenv
```

### 步驟 2：基本配置

創建 `.env` 文件：
```bash
# Google Cloud 配置
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# 模型配置
MODEL_NAME=gemini-pro
TEMPERATURE=0.1

# 其他配置
DEBUG=true
LOG_LEVEL=INFO
```

### 步驟 3：實作 Agent

創建 `agent.py`：
```python
import os
from typing import Dict, Any
from google.adk import Agent, Tool
from dotenv import load_dotenv

load_dotenv()

class MySimpleAgent(Agent):
    def __init__(self):
        super().__init__()
        self.setup_configuration()
        self.register_tools()
    
    def setup_configuration(self):
        """設置基本配置"""
        self.project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        self.location = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
        self.model_name = os.getenv('MODEL_NAME', 'gemini-pro')
    
    def register_tools(self):
        """註冊工具"""
        @Tool
        def hello_world(name: str = "World") -> str:
            """簡單的問候工具
            
            Args:
                name: 要問候的名字
                
            Returns:
                問候訊息
            """
            return f"Hello, {name}!"
        
        self.tools = [hello_world]
    
    def handle_request(self, request: str) -> str:
        """處理用戶請求"""
        # 基本的請求處理邏輯
        response = self.model.generate(
            prompt=f"User request: {request}",
            tools=self.tools
        )
        return response

# 創建 Agent 實例
agent = MySimpleAgent()

if __name__ == "__main__":
    # 簡單的測試
    result = agent.handle_request("Say hello to ADK")
    print(result)
```

### 步驟 4：添加測試

創建 `tests/test_agent.py`：
```python
import unittest
from unittest.mock import patch, MagicMock
from agent import MySimpleAgent

class TestMySimpleAgent(unittest.TestCase):
    def setUp(self):
        """測試前的設置"""
        self.agent = MySimpleAgent()
    
    def test_agent_initialization(self):
        """測試 Agent 初始化"""
        self.assertIsNotNone(self.agent.project_id)
        self.assertIsNotNone(self.agent.tools)
    
    @patch('agent.MySimpleAgent.model')
    def test_handle_request(self, mock_model):
        """測試請求處理"""
        # 模擬模型回應
        mock_model.generate.return_value = "Hello, ADK!"
        
        result = self.agent.handle_request("Say hello")
        
        self.assertEqual(result, "Hello, ADK!")
        mock_model.generate.assert_called_once()

if __name__ == '__main__':
    unittest.main()
```

### 步驟 5：運行和測試

```bash
# 運行 Agent
python agent.py

# 運行測試
python -m pytest tests/ -v

# 或使用 unittest
python -m unittest tests.test_agent -v
```

---

## 📚 詳細範例說明

### 🔍 [RAG Agent](./rag.md)
- **適用場景**：文檔問答、知識庫檢索
- **核心技術**：向量檢索、文本嵌入
- **學習重點**：ADK 基本概念、RAG 實作

### 🖼️ [Image Scoring Agent](./image-scoring.md)
- **適用場景**：內容審核、品質評估
- **核心技術**：計算機視覺、多媒體處理
- **學習重點**：多模態 Agent、圖像工具

### 🚗 [Auto Insurance Agent](./auto-insurance.md)
- **適用場景**：保險理賠、客戶服務
- **核心技術**：業務流程自動化、數據整合
- **學習重點**：複雜工具整合、業務邏輯

---

## 🎯 下一步建議

完成簡單 Agent 學習後，建議：

1. **深入理解**：閱讀 [ADK 架構模式](../../03-architecture/README.md)
2. **進階挑戰**：嘗試 [中等複雜度 Agent](../02-complex-agents/README.md)
3. **最佳實踐**：學習 [程式碼規範](../../07-best-practices/01-coding-standards.md)
4. **實際應用**：根據自己的需求自訂 Agent

---

## 🔗 相關資源

- **[ADK 基礎概念](../../01-fundamentals/README.md)**
- **[開發環境設置](../../02-setup/README.md)**
- **[工具與整合](../../04-tools/README.md)**
- **[故障排除指南](../../08-troubleshooting/README.md)**

---

## 💡 學習小提示

1. **從 RAG 開始**：RAG Agent 是最佳的入門範例
2. **逐步增加複雜度**：每次只學習一個新概念
3. **多實驗**：修改範例程式碼，觀察結果變化
4. **閱讀文檔**：深入閱讀每個組件的官方文檔
5. **記錄筆記**：記錄學習過程中的重點和問題