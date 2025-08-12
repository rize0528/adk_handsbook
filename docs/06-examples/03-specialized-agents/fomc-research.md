# FOMC Research Agent 完整實作指南

> 聯邦公開市場委員會政策分析與金融市場研究系統

## 📑 目錄

1. [Agent 概覽](#-agent-概覽)
2. [架構設計](#-架構設計)
3. [核心組件實作](#-核心組件實作)
4. [工具開發詳解](#-工具開發詳解)
5. [完整實作流程](#-完整實作流程)
6. [高級功能](#-高級功能)
7. [部署與優化](#-部署與優化)

---

## 🎯 Agent 概覽

### 功能特色
- **📊 FOMC 政策分析**：自動解析會議紀錄、政策聲明和經濟預測
- **📈 市場影響評估**：分析政策決定對金融市場的潛在影響
- **🔍 歷史比較**：與過往相似經濟情況的政策比較分析
- **📋 投資建議生成**：基於政策分析的投資策略建議
- **⚡ 實時監控**：監控 Fed 官員講話和政策動向

### 技術棧
- **數據源**：Fed 官網、BigQuery 金融數據、市場期貨數據
- **分析引擎**：Natural Language Processing、時間序列分析
- **文檔處理**：PDF 解析、文本比較、語義分析
- **模型**：Gemini Pro for analysis, Gemini Flash for real-time processing
- **部署**：Vertex AI Agent Engines, Google Cloud Functions

### 複雜度指標
- **開發時間**：3-5 週
- **技能要求**：⭐⭐⭐⭐ (高級)
- **維護難度**：⭐⭐⭐⭐ (高)

---

## 🏗️ 架構設計

### 系統架構圖

```mermaid
graph TB
    subgraph "FOMC Research System"
        A[Root Coordinator Agent] --> B[Data Collection Agent]
        A --> C[Policy Analysis Agent]
        A --> D[Market Impact Agent]
        A --> E[Report Generation Agent]
        
        B --> F[Fed Website Scraper]
        B --> G[PDF Document Processor]
        B --> H[Market Data Collector]
        
        C --> I[Statement Comparison Tool]
        C --> J[Policy Tone Analyzer]
        C --> K[Historical Pattern Matcher]
        
        D --> L[Rate Probability Calculator]
        D --> M[Market Volatility Predictor]
        D --> N[Sector Impact Analyzer]
        
        E --> O[Research Report Generator]
        E --> P[Executive Summary Tool]
        E --> Q[Visualization Creator]
    end
    
    subgraph "External Data Sources"
        R[Federal Reserve Website]
        S[BigQuery Financial Data]
        T[Market Data APIs]
        U[Economic Indicators]
    end
    
    B -.-> R
    B -.-> S
    D -.-> T
    C -.-> U
```

### 核心架構模式

#### 1. 主協調器設計
```python
# fomc_research/core/coordinator.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_fomc_coordinator() -> Agent:
    """創建 FOMC 研究協調器"""
    
    return Agent(
        name="fomc_research_coordinator",
        model="gemini-pro",
        description="聯邦公開市場委員會政策研究與分析協調器",
        instruction="""
        你是 FOMC (Federal Open Market Committee) 研究專家，負責：
        
        # 核心職責
        1. 收集和分析 FOMC 會議資料
        2. 評估貨幣政策對市場的影響
        3. 比較當前政策與歷史情況
        4. 生成投資策略建議
        
        # 分析維度
        - **政策立場**：鷹派/鴿派傾向分析
        - **經濟數據**：就業、通脹、GDP 趨勢
        - **市場反應**：利率期貨、股債表現
        - **前瞻指引**：未來政策路徑預測
        
        # 分析流程
        1. 數據收集：最新 FOMC 聲明、紀錄、經濟預測
        2. 政策分析：與前期聲明比較，識別關鍵變化
        3. 市場影響：評估對債券、股票、匯率的影響
        4. 投資建議：基於分析的具體投資策略
        
        可用的專業 Agent：
        - data_collector: 收集 Fed 資料和市場數據
        - policy_analyzer: 深度政策分析和比較
        - market_impact_assessor: 市場影響評估
        - report_generator: 生成研究報告
        
        始終提供數據支持的客觀分析，避免主觀臆測。
        """,
        sub_agents=[
            create_data_collector(),
            create_policy_analyzer(), 
            create_market_impact_assessor(),
            create_report_generator()
        ],
        tools=[
            orchestrate_fomc_research,
            validate_analysis_quality,
            export_research_results
        ]
    )

def orchestrate_fomc_research(
    research_request: str,
    analysis_scope: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """編排 FOMC 研究工作流程"""
    
    try:
        workflow_context = {
            "request": research_request,
            "scope": analysis_scope,
            "stage_results": {},
            "data_sources": [],
            "analysis_artifacts": []
        }
        
        # 階段 1: 數據收集
        logger.info("開始數據收集階段")
        collection_result = delegate_to_data_collector(
            research_request, workflow_context, tool_context
        )
        workflow_context["stage_results"]["data_collection"] = collection_result
        
        if collection_result["status"] != "success":
            return handle_workflow_failure("data_collection", collection_result)
        
        # 階段 2: 政策分析
        logger.info("開始政策分析階段")
        analysis_result = delegate_to_policy_analyzer(
            collection_result["data"], workflow_context, tool_context
        )
        workflow_context["stage_results"]["policy_analysis"] = analysis_result
        
        # 階段 3: 市場影響評估
        logger.info("開始市場影響評估")
        impact_result = delegate_to_market_assessor(
            analysis_result, workflow_context, tool_context
        )
        workflow_context["stage_results"]["market_impact"] = impact_result
        
        # 階段 4: 報告生成
        logger.info("開始報告生成")
        report_result = delegate_to_report_generator(
            workflow_context["stage_results"], tool_context
        )
        workflow_context["stage_results"]["final_report"] = report_result
        
        # 整合最終結果
        final_result = {
            "status": "research_completed",
            "research_summary": {
                "policy_stance": analysis_result.get("policy_stance"),
                "market_outlook": impact_result.get("market_outlook"),
                "investment_recommendations": impact_result.get("recommendations")
            },
            "detailed_analysis": workflow_context["stage_results"],
            "artifacts": workflow_context["analysis_artifacts"]
        }
        
        # 儲存研究結果
        store_research_session(final_result, tool_context.state)
        
        return final_result
        
    except Exception as e:
        logger.error(f"FOMC 研究工作流程失敗: {e}")
        return {
            "status": "workflow_error",
            "error": str(e),
            "partial_results": workflow_context.get("stage_results", {})
        }
```

#### 2. 工作流程狀態管理
```python
# fomc_research/core/workflow.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

@dataclass
class FomcResearchSession:
    """FOMC 研究會話狀態"""
    session_id: str
    created_at: datetime
    research_request: str
    current_stage: str
    stage_results: Dict[str, Any]
    data_artifacts: List[Dict]
    analysis_context: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "research_request": self.research_request,
            "current_stage": self.current_stage,
            "stage_results": self.stage_results,
            "data_artifacts": self.data_artifacts,
            "analysis_context": self.analysis_context
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FomcResearchSession':
        return cls(
            session_id=data["session_id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            research_request=data["research_request"],
            current_stage=data["current_stage"],
            stage_results=data["stage_results"],
            data_artifacts=data["data_artifacts"],
            analysis_context=data["analysis_context"]
        )

class WorkflowStateManager:
    """工作流程狀態管理器"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.session_key = "fomc_research_session"
    
    def initialize_session(
        self, 
        research_request: str
    ) -> FomcResearchSession:
        """初始化研究會話"""
        
        session = FomcResearchSession(
            session_id=f"fomc_{int(datetime.now().timestamp())}",
            created_at=datetime.now(),
            research_request=research_request,
            current_stage="initialization",
            stage_results={},
            data_artifacts=[],
            analysis_context={}
        )
        
        self.save_session(session)
        return session
    
    def get_session(self) -> Optional[FomcResearchSession]:
        """獲取當前會話"""
        session_data = self.context.state.get(self.session_key)
        if session_data:
            return FomcResearchSession.from_dict(session_data)
        return None
    
    def save_session(self, session: FomcResearchSession):
        """儲存會話狀態"""
        self.context.state[self.session_key] = session.to_dict()
    
    def update_stage(self, stage: str, result: Dict[str, Any]):
        """更新階段結果"""
        session = self.get_session()
        if session:
            session.current_stage = stage
            session.stage_results[stage] = result
            self.save_session(session)
    
    def add_artifact(self, artifact: Dict[str, Any]):
        """添加分析產物"""
        session = self.get_session()
        if session:
            session.data_artifacts.append(artifact)
            self.save_session(session)
```

---

## 🧩 核心組件實作

### 1. 數據收集 Agent

```python
# fomc_research/agents/data_collector.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import requests
from bs4 import BeautifulSoup
import PyPDF2
from datetime import datetime, timedelta
import re
import logging

logger = logging.getLogger(__name__)

def create_data_collector() -> Agent:
    """創建數據收集專業 Agent"""
    
    return Agent(
        name="fomc_data_collector",
        model="gemini-flash",
        description="專門收集 FOMC 相關數據和文檔",
        instruction="""
        你是 FOMC 數據收集專家，負責：
        
        # 數據收集範圍
        1. FOMC 會議聲明 (Meeting Statements)
        2. 會議紀錄 (Meeting Minutes)
        3. 經濟預測摘要 (Summary of Economic Projections)
        4. Fed 官員講話 (Speech Transcripts)
        5. 市場數據 (利率期貨、經濟指標)
        
        # 數據處理原則
        - 確保數據來源的權威性和時效性
        - 標準化數據格式便於後續分析
        - 保留原始數據的完整性
        - 記錄數據收集時間和來源
        
        # 品質控制
        - 驗證 PDF 文檔的完整性
        - 檢查網頁抓取的準確性
        - 確保時間序列數據的連續性
        """,
        tools=[
            scrape_fed_website,
            download_fomc_documents,
            fetch_market_data,
            parse_pdf_documents,
            validate_data_quality
        ]
    )

def scrape_fed_website(
    target_pages: List[str],
    date_range: Dict[str, str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """抓取 Fed 官網內容"""
    
    try:
        fed_base_url = "https://www.federalreserve.gov"
        scraped_data = {}
        
        for page_type in target_pages:
            logger.info(f"抓取 {page_type} 頁面")
            
            if page_type == "fomc_statements":
                url = f"{fed_base_url}/newsevents/pressreleases/"
                scraped_data[page_type] = scrape_fomc_statements(
                    url, date_range
                )
            
            elif page_type == "meeting_minutes":
                url = f"{fed_base_url}/monetarypolicy/fomcminutes/"
                scraped_data[page_type] = scrape_meeting_minutes(
                    url, date_range
                )
            
            elif page_type == "economic_projections":
                url = f"{fed_base_url}/monetarypolicy/fomcprojtabl/"
                scraped_data[page_type] = scrape_economic_projections(
                    url, date_range
                )
            
            elif page_type == "speeches":
                url = f"{fed_base_url}/newsevents/speech/"
                scraped_data[page_type] = scrape_fed_speeches(
                    url, date_range
                )
        
        # 數據品質驗證
        quality_report = validate_scraped_data(scraped_data)
        
        # 儲存到狀態
        store_scraped_data(scraped_data, tool_context.state)
        
        return {
            "status": "success",
            "data": scraped_data,
            "quality_report": quality_report,
            "scraped_pages": len(target_pages),
            "total_documents": sum([
                len(data) for data in scraped_data.values() 
                if isinstance(data, list)
            ])
        }
        
    except Exception as e:
        logger.error(f"網站抓取失敗: {e}")
        return {
            "status": "error",
            "error": f"抓取失敗: {str(e)}"
        }

def scrape_fomc_statements(
    base_url: str, 
    date_range: Dict[str, str]
) -> List[Dict[str, Any]]:
    """抓取 FOMC 會議聲明"""
    
    statements = []
    
    try:
        # 構建查詢參數
        params = {
            "widget": "pressreleases",
            "topic": "monetary-policy",
            "from": date_range.get("start_date"),
            "to": date_range.get("end_date")
        }
        
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 解析聲明列表
        statement_links = soup.find_all('a', href=re.compile(r'/newsevents/pressreleases/'))
        
        for link in statement_links:
            if 'fomc' in link.get('href', '').lower():
                statement_url = f"https://www.federalreserve.gov{link['href']}"
                statement_data = extract_statement_content(statement_url)
                
                if statement_data:
                    statements.append(statement_data)
        
        return statements
        
    except Exception as e:
        logger.error(f"FOMC 聲明抓取失敗: {e}")
        return []

def extract_statement_content(url: str) -> Optional[Dict[str, Any]]:
    """提取聲明內容"""
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 提取標題
        title_elem = soup.find('h1') or soup.find('title')
        title = title_elem.get_text().strip() if title_elem else ""
        
        # 提取發布日期
        date_elem = soup.find('time') or soup.find(class_=re.compile(r'date'))
        date_str = date_elem.get_text().strip() if date_elem else ""
        
        # 提取主要內容
        content_elem = soup.find('div', class_=re.compile(r'content|article'))
        if not content_elem:
            content_elem = soup.find('main') or soup.body
        
        content = content_elem.get_text().strip() if content_elem else ""
        
        # 解析關鍵信息
        key_phrases = extract_key_phrases(content)
        policy_rate = extract_policy_rate(content)
        
        return {
            "url": url,
            "title": title,
            "date": parse_date_string(date_str),
            "content": content,
            "key_phrases": key_phrases,
            "policy_rate": policy_rate,
            "extracted_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"聲明內容提取失敗 {url}: {e}")
        return None

def download_fomc_documents(
    document_types: List[str],
    date_range: Dict[str, str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """下載 FOMC 文檔"""
    
    try:
        downloaded_docs = {}
        
        for doc_type in document_types:
            if doc_type == "minutes":
                docs = download_meeting_minutes(date_range)
            elif doc_type == "projections":
                docs = download_economic_projections(date_range)
            elif doc_type == "transcripts":
                docs = download_transcripts(date_range)
            else:
                continue
            
            downloaded_docs[doc_type] = docs
        
        # 處理 PDF 文檔
        processed_docs = {}
        for doc_type, docs in downloaded_docs.items():
            processed_docs[doc_type] = []
            
            for doc in docs:
                if doc.get("file_path") and doc["file_path"].endswith('.pdf'):
                    pdf_content = parse_pdf_content(doc["file_path"])
                    doc["parsed_content"] = pdf_content
                
                processed_docs[doc_type].append(doc)
        
        # 儲存文檔資訊
        store_document_metadata(processed_docs, tool_context.state)
        
        return {
            "status": "success",
            "documents": processed_docs,
            "document_count": sum([len(docs) for docs in processed_docs.values()])
        }
        
    except Exception as e:
        logger.error(f"文檔下載失敗: {e}")
        return {
            "status": "error",
            "error": f"文檔下載失敗: {str(e)}"
        }

def fetch_market_data(
    data_types: List[str],
    date_range: Dict[str, str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """獲取市場數據"""
    
    try:
        from google.cloud import bigquery
        
        client = bigquery.Client()
        market_data = {}
        
        for data_type in data_types:
            if data_type == "fed_funds_futures":
                query = f"""
                SELECT 
                    date,
                    contract_month,
                    implied_rate,
                    open_interest,
                    volume
                FROM `{PROJECT_ID}.financial_data.fed_funds_futures`
                WHERE date BETWEEN '{date_range["start_date"]}' 
                    AND '{date_range["end_date"]}'
                ORDER BY date DESC, contract_month
                """
                
            elif data_type == "treasury_yields":
                query = f"""
                SELECT 
                    date,
                    term,
                    yield_rate
                FROM `{PROJECT_ID}.financial_data.treasury_yields`
                WHERE date BETWEEN '{date_range["start_date"]}' 
                    AND '{date_range["end_date"]}'
                ORDER BY date DESC, term
                """
            
            elif data_type == "economic_indicators":
                query = f"""
                SELECT 
                    date,
                    indicator_name,
                    value,
                    unit
                FROM `{PROJECT_ID}.financial_data.economic_indicators`
                WHERE date BETWEEN '{date_range["start_date"]}' 
                    AND '{date_range["end_date"]}'
                    AND indicator_name IN ('CPI', 'Unemployment_Rate', 'GDP_Growth')
                ORDER BY date DESC, indicator_name
                """
            
            else:
                continue
            
            # 執行查詢
            query_result = client.query(query).result()
            data_rows = [dict(row) for row in query_result]
            market_data[data_type] = data_rows
        
        # 儲存市場數據
        store_market_data(market_data, tool_context.state)
        
        return {
            "status": "success",
            "market_data": market_data,
            "data_points": sum([len(data) for data in market_data.values()])
        }
        
    except Exception as e:
        logger.error(f"市場數據獲取失敗: {e}")
        return {
            "status": "error",
            "error": f"市場數據獲取失敗: {str(e)}"
        }
```

### 2. 政策分析 Agent

```python
# fomc_research/agents/policy_analyzer.py
import difflib
from typing import Dict, List, Any, Optional
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from textstat import flesch_reading_ease
import re

def create_policy_analyzer() -> Agent:
    """創建政策分析專業 Agent"""
    
    return Agent(
        name="fomc_policy_analyzer",
        model="gemini-pro",
        description="專門分析 FOMC 政策立場和變化",
        instruction="""
        你是 FOMC 政策分析專家，負責：
        
        # 分析重點
        1. 政策立場變化：比較聲明文本的關鍵差異
        2. 語調分析：識別鷹派/鴿派傾向
        3. 前瞻指引：解讀未來政策路徑暗示
        4. 經濟評估：分析對經濟情況的判斷變化
        
        # 分析方法
        - 文本差異分析：逐句比較政策聲明
        - 語義情感分析：量化政策語調
        - 關鍵詞追蹤：監控政策關鍵詞使用變化
        - 歷史模式匹配：與過往類似情況比較
        
        # 輸出標準
        - 客觀量化的分析結果
        - 明確的政策立場判斷
        - 具體的文本證據支持
        - 歷史脈絡的參考比較
        """,
        tools=[
            compare_policy_statements,
            analyze_policy_tone,
            extract_forward_guidance,
            identify_policy_shifts,
            historical_pattern_analysis
        ]
    )

def compare_policy_statements(
    current_statement: str,
    previous_statement: str,
    comparison_focus: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """比較政策聲明工具"""
    
    try:
        # 文本預處理
        current_clean = preprocess_statement_text(current_statement)
        previous_clean = preprocess_statement_text(previous_statement)
        
        # 生成文本差異
        diff_result = generate_text_diff(previous_clean, current_clean)
        
        # 關鍵段落比較
        section_comparison = compare_key_sections(
            current_clean, previous_clean, comparison_focus
        )
        
        # 語調變化分析
        tone_analysis = analyze_tone_changes(current_clean, previous_clean)
        
        # 政策關鍵詞變化
        keyword_changes = track_policy_keywords(current_clean, previous_clean)
        
        # 重要性評分
        change_significance = calculate_change_significance(
            diff_result, section_comparison, tone_analysis
        )
        
        comparison_result = {
            "text_differences": diff_result,
            "section_analysis": section_comparison,
            "tone_changes": tone_analysis,
            "keyword_changes": keyword_changes,
            "significance_score": change_significance,
            "key_insights": generate_comparison_insights(
                diff_result, section_comparison, tone_analysis
            )
        }
        
        # 儲存比較結果
        store_comparison_analysis(comparison_result, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "statement_comparison",
            "results": comparison_result
        }
        
    except Exception as e:
        logger.error(f"政策聲明比較失敗: {e}")
        return {
            "status": "error",
            "error": f"比較分析失敗: {str(e)}"
        }

def generate_text_diff(previous: str, current: str) -> Dict[str, Any]:
    """生成文本差異分析"""
    
    # 按句子分割
    previous_sentences = nltk.sent_tokenize(previous)
    current_sentences = nltk.sent_tokenize(current)
    
    # 使用 difflib 進行差異比較
    diff = difflib.unified_diff(
        previous_sentences,
        current_sentences,
        fromfile='previous_statement',
        tofile='current_statement',
        lineterm=''
    )
    
    # 分析差異類型
    additions = []
    deletions = []
    modifications = []
    
    for line in diff:
        if line.startswith('+') and not line.startswith('+++'):
            additions.append(line[1:].strip())
        elif line.startswith('-') and not line.startswith('---'):
            deletions.append(line[1:].strip())
    
    # 識別語義修改
    for i, prev_sent in enumerate(previous_sentences):
        for j, curr_sent in enumerate(current_sentences):
            similarity = difflib.SequenceMatcher(None, prev_sent, curr_sent).ratio()
            if 0.3 <= similarity <= 0.8:  # 部分相似，可能是修改
                modifications.append({
                    "previous": prev_sent,
                    "current": curr_sent,
                    "similarity": similarity
                })
    
    return {
        "additions": additions,
        "deletions": deletions,
        "modifications": modifications,
        "total_changes": len(additions) + len(deletions) + len(modifications)
    }

def analyze_policy_tone(
    statement_text: str,
    historical_context: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """分析政策語調"""
    
    try:
        # 情感分析
        sia = SentimentIntensityAnalyzer()
        sentiment_scores = sia.polarity_scores(statement_text)
        
        # 鷹派/鴿派關鍵詞分析
        hawkish_keywords = [
            'inflation', 'tighten', 'raise', 'increase', 'strong', 'robust',
            'overheating', 'concern', 'monitor', 'vigilant'
        ]
        
        dovish_keywords = [
            'accommodation', 'support', 'gradual', 'patient', 'appropriate',
            'careful', 'monitor', 'flexible', 'measured'
        ]
        
        # 統計關鍵詞出現頻率
        text_lower = statement_text.lower()
        hawkish_count = sum([text_lower.count(word) for word in hawkish_keywords])
        dovish_count = sum([text_lower.count(word) for word in dovish_keywords])
        
        # 計算鷹派/鴿派傾向分數
        total_keywords = hawkish_count + dovish_count
        if total_keywords > 0:
            hawkish_ratio = hawkish_count / total_keywords
            dovish_ratio = dovish_count / total_keywords
        else:
            hawkish_ratio = dovish_ratio = 0
        
        # 語言複雜度分析
        reading_ease = flesch_reading_ease(statement_text)
        
        # 不確定性詞彙分析
        uncertainty_words = [
            'may', 'might', 'could', 'would', 'likely', 'expect',
            'anticipate', 'project', 'estimate', 'uncertain'
        ]
        uncertainty_count = sum([text_lower.count(word) for word in uncertainty_words])
        
        # 與歷史語調比較
        historical_comparison = compare_with_historical_tone(
            sentiment_scores, hawkish_ratio, dovish_ratio, historical_context
        )
        
        tone_analysis = {
            "sentiment_scores": sentiment_scores,
            "policy_stance": {
                "hawkish_ratio": hawkish_ratio,
                "dovish_ratio": dovish_ratio,
                "overall_stance": "hawkish" if hawkish_ratio > dovish_ratio else "dovish"
            },
            "language_metrics": {
                "reading_ease": reading_ease,
                "uncertainty_level": uncertainty_count,
                "total_words": len(statement_text.split())
            },
            "historical_comparison": historical_comparison
        }
        
        # 儲存語調分析
        store_tone_analysis(tone_analysis, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "policy_tone",
            "results": tone_analysis
        }
        
    except Exception as e:
        logger.error(f"政策語調分析失敗: {e}")
        return {
            "status": "error",
            "error": f"語調分析失敗: {str(e)}"
        }

def extract_forward_guidance(
    statement_text: str,
    meeting_minutes: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """提取前瞻指引"""
    
    try:
        # 前瞻指引關鍵短語
        guidance_patterns = [
            r'the Committee will.*?(?:\.|;)',
            r'the Committee expects.*?(?:\.|;)',
            r'the Committee anticipates.*?(?:\.|;)',
            r'the Committee intends.*?(?:\.|;)',
            r'going forward.*?(?:\.|;)',
            r'in the coming.*?(?:\.|;)',
            r'future.*?(?:meetings|policy|decisions).*?(?:\.|;)'
        ]
        
        # 提取前瞻指引句子
        guidance_statements = []
        text_combined = f"{statement_text} {meeting_minutes}"
        
        for pattern in guidance_patterns:
            matches = re.findall(pattern, text_combined, re.IGNORECASE | re.DOTALL)
            guidance_statements.extend(matches)
        
        # 分類前瞻指引類型
        guidance_categories = {
            "rate_path": [],
            "policy_duration": [],
            "economic_conditions": [],
            "balance_sheet": []
        }
        
        for statement in guidance_statements:
            statement_lower = statement.lower()
            
            if any(word in statement_lower for word in ['rate', 'increase', 'decrease', 'funds']):
                guidance_categories["rate_path"].append(statement)
            elif any(word in statement_lower for word in ['until', 'while', 'as long as']):
                guidance_categories["policy_duration"].append(statement)
            elif any(word in statement_lower for word in ['employment', 'inflation', 'growth']):
                guidance_categories["economic_conditions"].append(statement)
            elif any(word in statement_lower for word in ['balance sheet', 'portfolio', 'holdings']):
                guidance_categories["balance_sheet"].append(statement)
        
        # 分析指引強度
        guidance_strength = analyze_guidance_strength(guidance_statements)
        
        # 與市場預期比較
        market_comparison = compare_with_market_expectations(
            guidance_categories, tool_context.state
        )
        
        forward_guidance = {
            "guidance_statements": guidance_statements,
            "categorized_guidance": guidance_categories,
            "guidance_strength": guidance_strength,
            "market_comparison": market_comparison,
            "extracted_count": len(guidance_statements)
        }
        
        # 儲存前瞻指引分析
        store_forward_guidance(forward_guidance, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "forward_guidance",
            "results": forward_guidance
        }
        
    except Exception as e:
        logger.error(f"前瞻指引提取失敗: {e}")
        return {
            "status": "error",
            "error": f"前瞻指引分析失敗: {str(e)}"
        }
```

這個 FOMC Research Agent 實作展示了金融政策分析的完整自動化流程，包含了從數據收集到深度分析的所有關鍵環節。接下來我會繼續創建其他專業 Agent 的詳細實作指南。

你希望我繼續完成其他專業 Agent（如 Brand Search Optimization、Financial Advisor、Personalized Shopping 等）的實作指南嗎？