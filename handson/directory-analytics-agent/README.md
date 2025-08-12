# Directory Analytics Agent

> 一個基於 Google ADK 的智能目錄分析代理，使用 LiteLLM + Ollama 進行 AI 推理，通過 MCP 協議進行文件系統操作，生成詳細的目錄分析報告和可視化圖表。

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8+-green.svg)](https://python.org)
[![ADK](https://img.shields.io/badge/Google-ADK-orange.svg)](https://github.com/google/adk-samples)

## ✨ 功能特色

### 🎯 核心功能
- **智能目錄分析** - 深度分析目錄結構、文件分布和存儲使用
- **AI 驅動洞察** - 使用本地 Ollama 模型生成智能分析報告
- **交互式可視化** - 生成圓餅圖、分布圖、儀表板等多種圖表
- **MCP 協議整合** - 安全的文件系統訪問和操作
- **多格式輸出** - 支援 HTML、PNG、Markdown、JSON 等格式

### 📊 分析能力
- **文件類型分布** - 按擴展名和 MIME 類型統計
- **文件大小分析** - 大小分類、百分位數、大文件識別
- **時間模式分析** - 創建時間、修改時間、活動模式
- **目錄深度分析** - 目錄結構複雜度評估
- **重複文件檢測** - 基於內容 hash 的精確重複檢測
- **命名模式分析** - 文件命名規律和模式識別
- **存儲優化建議** - AI 生成的清理和優化建議

### 🔧 技術特色
- **本地 AI 推理** - 使用 Ollama 和 LiteLLM，無需外部 API
- **異步處理** - 高性能的異步文件操作
- **模組化設計** - 清晰的架構，易於擴展
- **安全控制** - 路徑驗證、權限檢查、大小限制
- **容錯處理** - 優雅的錯誤處理和回退機制

## 🚀 快速開始

### 環境要求
- Python 3.8+
- Google ADK
- Ollama (本地 LLM 服務)
- MCP 支援

### 安裝步驟

#### 1. 克隆代碼庫
```bash
git clone <repository-url>
cd directory-analytics-agent
```

#### 2. 安裝依賴
```bash
pip install -r requirements.txt
```

#### 3. 設置 Ollama
```bash
# 安裝 Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 下載並運行模型
ollama pull gpt-oss:20b
ollama serve
```

#### 4. 配置環境
```bash
# 複製並編輯環境變量文件
cp .env.example .env
vim .env

# 編輯配置文件
vim config/config.yaml
```

#### 5. 運行程序
```bash
# 分析當前目錄
python main.py analyze .

# 分析指定目錄
python main.py analyze /path/to/directory

# 進入交互模式
python main.py interactive

# 健康檢查
python main.py health
```

## 📋 使用指南

### 命令行界面

#### 基本命令
```bash
# 分析目錄
python main.py analyze <目錄路徑>

# 指定輸出目錄
python main.py -o ./my_output analyze /Users/username/Documents

# 使用自定義配置
python main.py -c my_config.yaml analyze ./project

# 詳細輸出
python main.py -v analyze ./data
```

#### 交互模式
```bash
python main.py interactive
```

在交互模式中可用命令：
- `analyze <目錄路徑>` - 分析指定目錄
- `health` - 檢查服務狀態
- `config` - 顯示當前配置
- `help` - 顯示幫助信息
- `quit` - 退出程序

### 配置選項

#### 主要配置文件：`config/config.yaml`

```yaml
# LLM 配置
llm:
  provider: "ollama"
  model: "gpt-oss:20b"
  base_url: "http://localhost:11434"
  temperature: 0.7
  max_tokens: 4000

# 分析配置
analysis:
  large_file_threshold: 10485760  # 10MB
  duplicate_detection:
    enabled: true
    max_files_to_hash: 1000

# 輸出配置
output:
  base_directory: "./output"
  report_formats: ["markdown", "json", "html"]
  
# 可視化配置
visualization:
  output_formats: ["html", "png"]
  style:
    theme: "plotly_white"
    color_palette: "husl"
```

#### 環境變量：`.env`

```bash
# Ollama 配置
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gpt-oss:20b

# 性能配置
MAX_CONCURRENT_OPERATIONS=4
MAX_FILE_SIZE=104857600

# 日誌配置
LOG_LEVEL=INFO
```

## 📊 輸出說明

### 生成的報告和圖表

分析完成後，程序會在輸出目錄生成以下內容：

#### 📄 報告文件
- `directory_analysis_report.json` - 完整的 JSON 格式報告
- `analysis_report.md` - Markdown 格式的分析報告
- `analysis_report.html` - HTML 格式報告（如果啟用）

#### 📈 可視化圖表
- `file_types_pie_chart.html/.png` - 文件類型圓餅圖
- `size_distribution.html/.png` - 文件大小分布圖
- `time_analysis.html/.png` - 時間分析圖
- `depth_distribution.html/.png` - 目錄深度分布圖
- `large_files.html/.png` - 大文件排行榜
- `dashboard.html/.png` - 綜合儀表板

#### 📝 分析內容

**基本統計**
- 總文件數和目錄數
- 總存儲大小
- 平均文件大小
- 目錄深度統計

**文件類型分析**
- 按擴展名分類統計
- 按 MIME 類型分類統計
- 文件數量和大小分布
- 百分比統計

**大小分析**
- 文件大小分類（微小、小、中等、大、巨大）
- 大小分布百分位數
- 最大和最小文件
- 平均和中位數大小

**時間分析**
- 按年份分布
- 最近活動統計
- 修改時間模式
- 文件年齡分析

**重複文件檢測**
- 重複文件組識別
- 浪費的存儲空間
- 重複文件列表

**AI 洞察報告**
- 目錄結構分析
- 優化建議
- 清理建議
- 存儲效率評估

## 🔧 進階使用

### 自定義分析

#### 程式化使用
```python
import asyncio
from src.directory_analytics_agent import DirectoryAnalyticsAgent, DirectoryAnalyticsConfig

async def custom_analysis():
    config = DirectoryAnalyticsConfig()
    agent = DirectoryAnalyticsAgent(config)
    
    # 執行分析
    result = await agent.analyze_directory("/path/to/directory")
    
    # 處理結果
    print(f"分析了 {result['statistics']['basic_stats']['total_files']} 個文件")

asyncio.run(custom_analysis())
```

#### 自定義圖表
```python
from src.visualization import ChartGenerator

generator = ChartGenerator()

# 自定義圖表配置
chart_config = {
    "type": "pie",
    "title": "我的自定義圓餅圖",
    "filename": "custom_pie"
}

data = {
    "labels": ["Type A", "Type B", "Type C"],
    "values": [30, 45, 25]
}

chart = await generator.generate_custom_chart(chart_config, data, "./output")
```

### 批量分析

#### 分析多個目錄
```bash
#!/bin/bash
directories=("/path/dir1" "/path/dir2" "/path/dir3")

for dir in "${directories[@]}"; do
    echo "分析目錄: $dir"
    python main.py analyze "$dir" -o "./batch_output/$(basename $dir)"
done
```

### 定時分析

#### 使用 cron 定時執行
```bash
# 編輯 crontab
crontab -e

# 每天凌晨 2 點分析指定目錄
0 2 * * * cd /path/to/directory-analytics-agent && python main.py analyze /data/important
```

## 🔍 故障排除

### 常見問題

#### 1. Ollama 連接失敗
```bash
# 檢查 Ollama 是否運行
ollama list

# 啟動 Ollama 服務
ollama serve

# 檢查端口
netstat -an | grep 11434
```

#### 2. MCP 服務器錯誤
```bash
# 檢查 MCP 依賴
pip install mcp mcp-server-filesystem

# 手動測試 MCP 服務器
mcp-server-filesystem --help
```

#### 3. 權限問題
```bash
# 檢查目錄權限
ls -la /path/to/directory

# 確保有讀取權限
chmod +r /path/to/directory
```

#### 4. 記憶體不足
- 減少 `MAX_CONCURRENT_OPERATIONS` 值
- 增加 `large_file_threshold` 來跳過大文件
- 限制 `max_files_to_hash` 減少重複檢測負載

#### 5. 圖表生成失敗
```bash
# 安裝圖表依賴
pip install kaleido plotly

# 檢查字體支援
fc-list | grep -i chinese
```

### 調試模式

#### 啟用詳細日誌
```bash
# 環境變量方式
export LOG_LEVEL=DEBUG
python main.py analyze ./test

# 配置文件方式
vim config/config.yaml
# 修改 logging.level: "DEBUG"
```

#### 健康檢查
```bash
python main.py health
```

### 性能優化

#### 配置建議
```yaml
# 針對大目錄優化
performance:
  max_concurrent_operations: 8
  max_memory_usage: "2GB"

analysis:
  large_file_threshold: 52428800  # 50MB
  duplicate_detection:
    max_files_to_hash: 500

visualization:
  output_formats: ["html"]  # 只生成 HTML，跳過 PNG
```

## 🤝 貢獻指南

歡迎貢獻代碼、報告問題或提出改進建議！

### 開發環境設置
```bash
# 克隆開發分支
git clone -b develop <repository-url>

# 安裝開發依賴
pip install -r requirements.txt
pip install pytest black ruff mypy

# 運行測試
pytest tests/

# 代碼格式化
black src/
ruff check src/
```

### 提交規範
- 使用清晰的提交信息
- 添加適當的測試
- 確保代碼通過所有檢查
- 更新相關文檔

## 📄 許可證

本項目使用 Apache 2.0 許可證。詳見 [LICENSE](LICENSE) 文件。

## 🔗 相關資源

- [Google ADK 官方文檔](https://google.github.io/adk-docs/)
- [Google ADK 範例程式庫](https://github.com/google/adk-samples)
- [LiteLLM 文檔](https://docs.litellm.ai/)
- [Ollama 官網](https://ollama.ai/)
- [MCP 協議](https://modelcontextprotocol.io/)

## 📞 支援

如果您遇到問題或有任何疑問，可以：

1. 查看本文檔的故障排除章節
2. 檢查 [GitHub Issues](https://github.com/your-repo/issues)
3. 提交新的 Issue
4. 聯繫開發團隊

---

**免責聲明**：本工具僅用於分析文件系統結構和統計信息，不會修改或刪除任何文件。請確保在使用前備份重要數據。