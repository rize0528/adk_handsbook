# Software Bug Assistant Agent 完整實作指南

> 智能軟體問題管理與解決方案推薦系統

## 📑 目錄

1. [Agent 概覽](#-agent-概覽)
2. [架構設計](#-架構設計)
3. [核心功能實作](#-核心功能實作)
4. [資料庫整合](#-資料庫整合)
5. [外部服務整合](#-外部服務整合)
6. [完整實作流程](#-完整實作流程)
7. [部署與監控](#-部署與監控)

---

## 🎯 Agent 概覽

### 功能特色
- **🔍 智能 Bug 分析**：自動分類、優先級評估、相似問題檢索
- **📊 問題管理**：完整的 Bug 生命週期管理
- **🔗 外部整合**：GitHub Issues、StackOverflow 解決方案
- **🎯 RAG 檢索**：基於歷史問題的相似性搜尋
- **📈 統計分析**：團隊效率和問題趨勢分析

### 技術棧
- **資料庫**：PostgreSQL（Bug 數據存儲）
- **檢索系統**：RAG with vector similarity
- **外部 API**：GitHub, StackOverflow, Google Search
- **MCP 工具**：MCP Toolbox integration
- **前端界面**：Web UI for bug management

### 應用場景
- 軟體開發團隊的 Bug 管理
- 技術支援部門的問題處理
- 開源專案的社群支援
- 企業 IT 服務台

---

## 🏗️ 架構設計

### 系統架構圖

```mermaid
graph TB
    subgraph "Software Bug Assistant System"
        A[Main Bug Agent] --> B[Bug Analysis Module]
        A --> C[Solution Finder Module]
        A --> D[Database Manager Module]
        A --> E[External Integration Module]
        
        B --> F[Bug Classification Tool]
        B --> G[Priority Assessment Tool]
        B --> H[Similarity Detection Tool]
        
        C --> I[Solution Search Tool]
        C --> J[Documentation Lookup Tool]
        C --> K[Code Analysis Tool]
        
        D --> L[Bug Storage Tool]
        D --> M[Query Tool]
        D --> N[Statistics Tool]
        
        E --> O[GitHub Integration Tool]
        E --> P[StackOverflow Tool]
        E --> Q[MCP Toolbox Tool]
    end
    
    subgraph "Data Sources"
        R[PostgreSQL Database]
        S[GitHub Issues]
        T[StackOverflow]
        U[Internal Documentation]
        V[Code Repositories]
    end
    
    D -.-> R
    E -.-> S
    E -.-> T
    C -.-> U
    C -.-> V
```

### 核心資料模型

```python
# software_bug_assistant/entities/models.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class BugSeverity(Enum):
    """Bug 嚴重性等級"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class BugStatus(Enum):
    """Bug 狀態"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    RESOLVED = "resolved"
    CLOSED = "closed"
    DUPLICATE = "duplicate"

class BugCategory(Enum):
    """Bug 分類"""
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    API = "api"
    SECURITY = "security"
    PERFORMANCE = "performance"
    UI_UX = "ui_ux"
    INTEGRATION = "integration"

@dataclass
class BugReport:
    """Bug 報告數據模型"""
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    severity: BugSeverity = BugSeverity.MEDIUM
    status: BugStatus = BugStatus.OPEN
    category: BugCategory = BugCategory.BACKEND
    
    # 報告者資訊
    reporter_name: str = ""
    reporter_email: str = ""
    
    # 技術詳細資訊
    environment: str = ""
    browser: Optional[str] = None
    os: Optional[str] = None
    version: Optional[str] = None
    
    # 重現步驟
    steps_to_reproduce: List[str] = None
    expected_behavior: str = ""
    actual_behavior: str = ""
    
    # 附加資訊
    error_logs: List[str] = None
    screenshots: List[str] = None
    related_files: List[str] = None
    
    # 解決資訊
    assigned_to: Optional[str] = None
    resolution: Optional[str] = None
    solution_links: List[str] = None
    
    # 時間戳記
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    # 相似性和標籤
    tags: List[str] = None
    similarity_scores: Dict[int, float] = None  # bug_id -> similarity_score
    
    def __post_init__(self):
        if self.steps_to_reproduce is None:
            self.steps_to_reproduce = []
        if self.error_logs is None:
            self.error_logs = []
        if self.screenshots is None:
            self.screenshots = []
        if self.related_files is None:
            self.related_files = []
        if self.solution_links is None:
            self.solution_links = []
        if self.tags is None:
            self.tags = []
        if self.similarity_scores is None:
            self.similarity_scores = {}
        if self.created_at is None:
            self.created_at = datetime.now()

@dataclass
class SolutionSuggestion:
    """解決方案建議"""
    source: str  # "internal", "github", "stackoverflow", "documentation"
    title: str
    description: str
    url: Optional[str] = None
    confidence_score: float = 0.0
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
```

---

## 🧩 核心功能實作

### 1. 主要 Bug Assistant Agent

```python
# software_bug_assistant/agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from .tools.bug_management import *
from .tools.solution_finder import *
from .tools.external_integration import *
from .prompt import BugAssistantPrompts

def create_bug_assistant_agent() -> Agent:
    """創建軟體 Bug 助手 Agent"""
    
    return Agent(
        name="software_bug_assistant",
        model="gemini-2.5-flash",
        description="專業的軟體 Bug 分析、管理和解決方案推薦助手",
        instruction=BugAssistantPrompts.MAIN_SYSTEM_PROMPT,
        tools=[
            # Bug 管理工具
            create_bug_report,
            update_bug_status,
            search_similar_bugs,
            get_bug_details,
            assign_bug,
            
            # 解決方案工具
            find_solutions,
            search_stackoverflow,
            search_github_issues,
            analyze_error_logs,
            
            # 分析工具
            classify_bug,
            assess_priority,
            generate_bug_statistics,
            
            # 外部整合工具
            sync_with_github,
            update_from_mcp_toolbox,
            search_documentation
        ],
        
        # 回調函數
        before_agent_callback=initialize_bug_session,
        after_tool_callback=log_bug_activity,
    )

def initialize_bug_session(callback_context):
    """初始化 Bug 管理會話"""
    
    if "bug_session_initialized" not in callback_context.state:
        # 設置會話狀態
        callback_context.state.update({
            "bug_session_initialized": True,
            "session_start_time": datetime.now().isoformat(),
            "active_bugs": [],
            "user_role": "developer",  # developer, qa, manager
            "current_project": None,
            "session_statistics": {
                "bugs_created": 0,
                "bugs_resolved": 0,
                "solutions_found": 0
            }
        })
        
        logger.info("Bug 管理會話已初始化")

def log_bug_activity(tool, args, tool_context, tool_response):
    """記錄 Bug 活動日誌"""
    
    activity = {
        "tool": tool.name,
        "timestamp": datetime.now().isoformat(),
        "user_role": tool_context.state.get("user_role", "unknown"),
        "success": tool_response.get("status") == "success"
    }
    
    if "activity_log" not in tool_context.state:
        tool_context.state["activity_log"] = []
    
    tool_context.state["activity_log"].append(activity)
    
    # 保持最近 100 條記錄
    if len(tool_context.state["activity_log"]) > 100:
        tool_context.state["activity_log"] = tool_context.state["activity_log"][-100:]
```

### 2. Bug 管理工具

```python
# software_bug_assistant/tools/bug_management.py
from google.adk.tools import ToolContext
from ..database.bug_database import BugDatabase
from ..entities.models import BugReport, BugSeverity, BugStatus, BugCategory
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

# 初始化資料庫連接
bug_db = BugDatabase()

def create_bug_report(
    title: str,
    description: str,
    severity: str = "medium",
    category: str = "backend",
    reporter_name: str = "",
    environment: str = "",
    steps_to_reproduce: str = "",
    expected_behavior: str = "",
    actual_behavior: str = "",
    error_logs: str = "",
    tool_context: ToolContext
) -> Dict[str, Any]:
    """創建新的 Bug 報告"""
    
    try:
        # 輸入驗證
        if not title or not title.strip():
            return {
                "status": "error",
                "error": "Bug 標題不能為空"
            }
        
        if not description or not description.strip():
            return {
                "status": "error", 
                "error": "Bug 描述不能為空"
            }
        
        # 轉換枚舉值
        try:
            bug_severity = BugSeverity(severity.lower())
            bug_category = BugCategory(category.lower())
        except ValueError as e:
            return {
                "status": "error",
                "error": f"無效的嚴重性或分類: {e}"
            }
        
        # 創建 Bug 報告物件
        bug_report = BugReport(
            title=title.strip(),
            description=description.strip(),
            severity=bug_severity,
            category=bug_category,
            reporter_name=reporter_name.strip() if reporter_name else "Anonymous",
            environment=environment.strip(),
            expected_behavior=expected_behavior.strip(),
            actual_behavior=actual_behavior.strip()
        )
        
        # 處理重現步驟
        if steps_to_reproduce:
            steps = [step.strip() for step in steps_to_reproduce.split('\n') if step.strip()]
            bug_report.steps_to_reproduce = steps
        
        # 處理錯誤日誌
        if error_logs:
            logs = [log.strip() for log in error_logs.split('\n') if log.strip()]
            bug_report.error_logs = logs
        
        # 自動分類和優先級評估
        classification_result = auto_classify_bug(bug_report)
        if classification_result["status"] == "success":
            bug_report.category = BugCategory(classification_result["suggested_category"])
            bug_report.tags = classification_result.get("suggested_tags", [])
        
        # 保存到資料庫
        bug_id = bug_db.save_bug(bug_report)
        bug_report.id = bug_id
        
        # 搜尋相似的 Bug
        similar_bugs = find_similar_bugs_internal(bug_report)
        if similar_bugs:
            bug_report.similarity_scores = {
                bug["id"]: bug["similarity_score"] 
                for bug in similar_bugs[:5]  # 只保存前5個相似的
            }
            bug_db.update_bug(bug_report)
        
        # 更新會話統計
        tool_context.state["session_statistics"]["bugs_created"] += 1
        
        # 記錄活動
        log_bug_activity_to_state(
            "bug_created",
            {"bug_id": bug_id, "title": title},
            tool_context.state
        )
        
        response = {
            "status": "success",
            "bug_id": bug_id,
            "bug": {
                "id": bug_id,
                "title": bug_report.title,
                "severity": bug_report.severity.value,
                "category": bug_report.category.value,
                "status": bug_report.status.value
            },
            "message": f"Bug #{bug_id} 已成功創建"
        }
        
        # 如果找到相似 Bug，包含在回應中
        if similar_bugs:
            response["similar_bugs"] = similar_bugs[:3]  # 顯示前3個
            response["message"] += f"，發現 {len(similar_bugs)} 個相似的問題"
        
        return response
        
    except Exception as e:
        logger.error(f"創建 Bug 報告失敗: {e}")
        return {
            "status": "error",
            "error": f"創建 Bug 報告時發生錯誤: {str(e)}"
        }

def search_similar_bugs(
    query: str,
    max_results: int = 10,
    include_resolved: bool = True,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """搜尋相似的 Bug 報告"""
    
    try:
        if not query or not query.strip():
            return {
                "status": "error",
                "error": "搜尋查詢不能為空"
            }
        
        # 執行相似性搜尋
        similar_bugs = bug_db.search_similar_bugs(
            query.strip(),
            max_results=max_results,
            include_resolved=include_resolved
        )
        
        # 格式化結果
        formatted_results = []
        for bug in similar_bugs:
            formatted_bug = {
                "id": bug["id"],
                "title": bug["title"],
                "status": bug["status"],
                "severity": bug["severity"],
                "category": bug["category"],
                "similarity_score": round(bug["similarity_score"], 3),
                "created_at": bug["created_at"],
                "description_preview": bug["description"][:200] + "..." if len(bug["description"]) > 200 else bug["description"]
            }
            
            # 如果已解決，包含解決方案
            if bug["status"] in ["resolved", "closed"] and bug.get("resolution"):
                formatted_bug["resolution_preview"] = bug["resolution"][:150] + "..." if len(bug["resolution"]) > 150 else bug["resolution"]
            
            formatted_results.append(formatted_bug)
        
        # 記錄搜尋活動
        log_bug_activity_to_state(
            "bug_search",
            {"query": query, "results_count": len(formatted_results)},
            tool_context.state
        )
        
        return {
            "status": "success",
            "query": query,
            "results": formatted_results,
            "total_found": len(formatted_results),
            "search_timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"搜尋相似 Bug 失敗: {e}")
        return {
            "status": "error",
            "error": f"搜尋過程中發生錯誤: {str(e)}"
        }

def update_bug_status(
    bug_id: int,
    new_status: str,
    resolution: str = "",
    assigned_to: str = "",
    tool_context: ToolContext
) -> Dict[str, Any]:
    """更新 Bug 狀態"""
    
    try:
        # 驗證 Bug ID
        bug = bug_db.get_bug_by_id(bug_id)
        if not bug:
            return {
                "status": "error",
                "error": f"未找到 Bug #{bug_id}"
            }
        
        # 驗證狀態值
        try:
            status_enum = BugStatus(new_status.lower())
        except ValueError:
            valid_statuses = [status.value for status in BugStatus]
            return {
                "status": "error",
                "error": f"無效的狀態值。有效值: {valid_statuses}"
            }
        
        # 更新 Bug
        update_data = {
            "status": status_enum,
            "updated_at": datetime.now()
        }
        
        if resolution:
            update_data["resolution"] = resolution.strip()
        
        if assigned_to:
            update_data["assigned_to"] = assigned_to.strip()
        
        if status_enum in [BugStatus.RESOLVED, BugStatus.CLOSED]:
            update_data["resolved_at"] = datetime.now()
            # 更新會話統計
            tool_context.state["session_statistics"]["bugs_resolved"] += 1
        
        # 執行更新
        success = bug_db.update_bug_fields(bug_id, update_data)
        
        if not success:
            return {
                "status": "error",
                "error": f"更新 Bug #{bug_id} 失敗"
            }
        
        # 記錄活動
        log_bug_activity_to_state(
            "bug_updated",
            {
                "bug_id": bug_id,
                "old_status": bug.status.value,
                "new_status": new_status,
                "assigned_to": assigned_to
            },
            tool_context.state
        )
        
        # 獲取更新後的 Bug 資訊
        updated_bug = bug_db.get_bug_by_id(bug_id)
        
        return {
            "status": "success",
            "bug_id": bug_id,
            "old_status": bug.status.value,
            "new_status": updated_bug.status.value,
            "updated_fields": list(update_data.keys()),
            "message": f"Bug #{bug_id} 狀態已更新為 {updated_bug.status.value}"
        }
        
    except Exception as e:
        logger.error(f"更新 Bug 狀態失敗: {e}")
        return {
            "status": "error",
            "error": f"更新 Bug 狀態時發生錯誤: {str(e)}"
        }

def get_bug_details(
    bug_id: int,
    include_similar: bool = True,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """獲取 Bug 詳細資訊"""
    
    try:
        bug = bug_db.get_bug_by_id(bug_id)
        
        if not bug:
            return {
                "status": "error",
                "error": f"未找到 Bug #{bug_id}"
            }
        
        # 格式化 Bug 資訊
        bug_details = {
            "id": bug.id,
            "title": bug.title,
            "description": bug.description,
            "severity": bug.severity.value,
            "status": bug.status.value,
            "category": bug.category.value,
            "reporter_name": bug.reporter_name,
            "environment": bug.environment,
            "steps_to_reproduce": bug.steps_to_reproduce,
            "expected_behavior": bug.expected_behavior,
            "actual_behavior": bug.actual_behavior,
            "error_logs": bug.error_logs,
            "assigned_to": bug.assigned_to,
            "resolution": bug.resolution,
            "solution_links": bug.solution_links,
            "tags": bug.tags,
            "created_at": bug.created_at.isoformat() if bug.created_at else None,
            "updated_at": bug.updated_at.isoformat() if bug.updated_at else None,
            "resolved_at": bug.resolved_at.isoformat() if bug.resolved_at else None
        }
        
        # 如果需要，包含相似的 Bug
        similar_bugs = []
        if include_similar and bug.similarity_scores:
            for similar_id, score in bug.similarity_scores.items():
                similar_bug = bug_db.get_bug_by_id(similar_id)
                if similar_bug:
                    similar_bugs.append({
                        "id": similar_bug.id,
                        "title": similar_bug.title,
                        "status": similar_bug.status.value,
                        "similarity_score": score
                    })
        
        response = {
            "status": "success",
            "bug": bug_details
        }
        
        if similar_bugs:
            response["similar_bugs"] = similar_bugs
        
        return response
        
    except Exception as e:
        logger.error(f"獲取 Bug 詳細資訊失敗: {e}")
        return {
            "status": "error",
            "error": f"獲取 Bug 詳細資訊時發生錯誤: {str(e)}"
        }

def classify_bug(
    title: str,
    description: str,
    error_logs: str = "",
    tool_context: ToolContext
) -> Dict[str, Any]:
    """智能 Bug 分類工具"""
    
    try:
        # 構建分類提示
        classification_input = f"""
        Bug 標題: {title}
        
        Bug 描述: {description}
        
        錯誤日誌: {error_logs if error_logs else "無"}
        """
        
        # 使用 LLM 進行分類
        from google.genai import GenerativeModel
        model = GenerativeModel("gemini-flash")
        
        classification_prompt = f"""
        請分析以下 Bug 報告並進行分類：
        
        {classification_input}
        
        請提供以下分類結果：
        1. 分類 (category): frontend, backend, database, api, security, performance, ui_ux, integration
        2. 嚴重性 (severity): critical, high, medium, low
        3. 標籤 (tags): 相關的技術標籤（最多5個）
        4. 信心度 (confidence): 0.0-1.0
        
        請以 JSON 格式回應：
        {{
          "category": "分類",
          "severity": "嚴重性", 
          "tags": ["標籤1", "標籤2"],
          "confidence": 0.8,
          "reasoning": "分類理由"
        }}
        """
        
        response = model.generate_content(classification_prompt)
        
        # 解析 JSON 回應
        import json
        try:
            classification_result = json.loads(response.text)
        except json.JSONDecodeError:
            # 備用簡單分類邏輯
            classification_result = simple_rule_based_classification(
                title, description, error_logs
            )
        
        # 驗證分類結果
        validated_result = validate_classification_result(classification_result)
        
        return {
            "status": "success",
            "classification": validated_result,
            "input": {
                "title": title,
                "description": description[:100] + "..." if len(description) > 100 else description
            }
        }
        
    except Exception as e:
        logger.error(f"Bug 分類失敗: {e}")
        # 使用備用分類
        fallback_result = simple_rule_based_classification(title, description, error_logs)
        return {
            "status": "partial_success",
            "classification": fallback_result,
            "message": "使用備用分類邏輯",
            "error": str(e)
        }

# 輔助函數
def auto_classify_bug(bug_report: BugReport) -> Dict[str, Any]:
    """自動分類 Bug 報告"""
    
    classification_text = f"{bug_report.title} {bug_report.description}"
    if bug_report.error_logs:
        classification_text += " " + " ".join(bug_report.error_logs)
    
    return classify_bug(
        bug_report.title,
        bug_report.description,
        " ".join(bug_report.error_logs) if bug_report.error_logs else "",
        None  # tool_context 在這裡不需要
    )

def find_similar_bugs_internal(bug_report: BugReport) -> List[Dict[str, Any]]:
    """內部相似性搜尋"""
    
    query_text = f"{bug_report.title} {bug_report.description}"
    return bug_db.search_similar_bugs(query_text, max_results=10)

def log_bug_activity_to_state(
    activity_type: str,
    activity_data: Dict[str, Any],
    state: Dict[str, Any]
) -> None:
    """記錄 Bug 活動到會話狀態"""
    
    if "bug_activities" not in state:
        state["bug_activities"] = []
    
    activity = {
        "type": activity_type,
        "data": activity_data,
        "timestamp": datetime.now().isoformat()
    }
    
    state["bug_activities"].append(activity)
    
    # 保持最近 50 條活動記錄
    if len(state["bug_activities"]) > 50:
        state["bug_activities"] = state["bug_activities"][-50:]
```

### 3. 解決方案搜尋工具

```python
# software_bug_assistant/tools/solution_finder.py
from google.adk.tools import ToolContext
from ..entities.models import SolutionSuggestion
import requests
from bs4 import BeautifulSoup
import re
import logging

logger = logging.getLogger(__name__)

def find_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = "",
    max_suggestions: int = 5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """綜合解決方案搜尋工具"""
    
    try:
        if not bug_description.strip():
            return {
                "status": "error",
                "error": "Bug 描述不能為空"
            }
        
        all_suggestions = []
        search_sources = []
        
        # 1. 搜尋內部解決方案（已解決的相似 Bug）
        internal_solutions = search_internal_solutions(
            bug_description, error_message, technology_stack
        )
        all_suggestions.extend(internal_solutions)
        search_sources.append("internal")
        
        # 2. 搜尋 StackOverflow
        try:
            stackoverflow_solutions = search_stackoverflow_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(stackoverflow_solutions)
            search_sources.append("stackoverflow")
        except Exception as e:
            logger.warning(f"StackOverflow 搜尋失敗: {e}")
        
        # 3. 搜尋 GitHub Issues
        try:
            github_solutions = search_github_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(github_solutions)
            search_sources.append("github")
        except Exception as e:
            logger.warning(f"GitHub 搜尋失敗: {e}")
        
        # 4. 搜尋文檔和知識庫
        try:
            documentation_solutions = search_documentation_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(documentation_solutions)
            search_sources.append("documentation")
        except Exception as e:
            logger.warning(f"文檔搜尋失敗: {e}")
        
        # 按信心度排序並限制數量
        all_suggestions.sort(key=lambda x: x.confidence_score, reverse=True)
        top_suggestions = all_suggestions[:max_suggestions]
        
        # 更新會話統計
        if top_suggestions:
            tool_context.state["session_statistics"]["solutions_found"] += len(top_suggestions)
        
        # 記錄搜尋活動
        log_solution_search_activity(
            bug_description, search_sources, len(top_suggestions), tool_context.state
        )
        
        return {
            "status": "success",
            "suggestions": [
                {
                    "source": s.source,
                    "title": s.title,
                    "description": s.description,
                    "url": s.url,
                    "confidence_score": s.confidence_score,
                    "tags": s.tags
                } for s in top_suggestions
            ],
            "total_found": len(all_suggestions),
            "sources_searched": search_sources,
            "query": {
                "description": bug_description,
                "error_message": error_message,
                "technology_stack": technology_stack
            }
        }
        
    except Exception as e:
        logger.error(f"解決方案搜尋失敗: {e}")
        return {
            "status": "error",
            "error": f"搜尋解決方案時發生錯誤: {str(e)}"
        }

def search_stackoverflow_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = "",
    max_results: int = 3
) -> List[SolutionSuggestion]:
    """搜尋 StackOverflow 解決方案"""
    
    solutions = []
    
    try:
        # 構建搜尋查詢
        search_terms = []
        if error_message:
            # 提取關鍵錯誤信息
            error_keywords = extract_error_keywords(error_message)
            search_terms.extend(error_keywords)
        
        # 從描述中提取關鍵詞
        description_keywords = extract_technical_keywords(bug_description)
        search_terms.extend(description_keywords)
        
        if technology_stack:
            tech_keywords = technology_stack.split()
            search_terms.extend(tech_keywords)
        
        # 去重並限制搜尋詞數量
        unique_terms = list(set(search_terms))[:8]
        query = " ".join(unique_terms)
        
        # StackOverflow API 搜尋
        stackoverflow_api_url = "https://api.stackexchange.com/2.3/search/advanced"
        params = {
            "q": query,
            "order": "desc",
            "sort": "relevance",
            "accepted": "True",  # 只搜尋有接受答案的問題
            "site": "stackoverflow",
            "pagesize": max_results,
            "filter": "!*Mg4PjfNnqpqRS8(T"  # 包含答案內容
        }
        
        response = requests.get(stackoverflow_api_url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        for item in data.get("items", []):
            # 計算相關性分數
            relevance_score = calculate_stackoverflow_relevance(
                item, bug_description, error_message
            )
            
            if relevance_score > 0.3:  # 只保留相關性較高的結果
                solution = SolutionSuggestion(
                    source="stackoverflow",
                    title=item.get("title", ""),
                    description=extract_solution_from_stackoverflow(item),
                    url=item.get("link", ""),
                    confidence_score=relevance_score,
                    tags=item.get("tags", [])
                )
                solutions.append(solution)
        
    except Exception as e:
        logger.error(f"StackOverflow 搜尋錯誤: {e}")
    
    return solutions

def search_github_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = "",
    max_results: int = 2
) -> List[SolutionSuggestion]:
    """搜尋 GitHub Issues 解決方案"""
    
    solutions = []
    
    try:
        # GitHub Search API
        github_api_url = "https://api.github.com/search/issues"
        
        # 構建搜尋查詢
        search_query_parts = []
        
        if error_message:
            # 提取錯誤關鍵詞
            error_keywords = extract_error_keywords(error_message)
            for keyword in error_keywords[:3]:  # 最多3個關鍵詞
                search_query_parts.append(f'"{keyword}"')
        
        # 添加技術棧相關詞
        if technology_stack:
            tech_terms = technology_stack.split()[:2]  # 最多2個技術詞
            search_query_parts.extend(tech_terms)
        
        # 限制為已關閉的 issues (表示已解決)
        search_query_parts.append("state:closed")
        search_query_parts.append("is:issue")
        
        query = " ".join(search_query_parts)
        
        params = {
            "q": query,
            "sort": "relevance",
            "order": "desc",
            "per_page": max_results
        }
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Bug-Assistant-Agent"
        }
        
        # 如果有 GitHub token，添加認證
        github_token = os.getenv("GITHUB_TOKEN")
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        response = requests.get(github_api_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        for item in data.get("items", []):
            # 檢查是否有標記為解決的標籤或評論
            if is_github_issue_resolved(item):
                relevance_score = calculate_github_relevance(
                    item, bug_description, error_message
                )
                
                if relevance_score > 0.2:
                    solution = SolutionSuggestion(
                        source="github",
                        title=item.get("title", ""),
                        description=extract_solution_from_github(item),
                        url=item.get("html_url", ""),
                        confidence_score=relevance_score,
                        tags=[item.get("repository", {}).get("name", "")]
                    )
                    solutions.append(solution)
        
    except Exception as e:
        logger.error(f"GitHub 搜尋錯誤: {e}")
    
    return solutions

def search_internal_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = ""
) -> List[SolutionSuggestion]:
    """搜尋內部已解決的相似問題"""
    
    solutions = []
    
    try:
        # 搜尋已解決的相似 Bug
        query_text = f"{bug_description} {error_message}"
        
        similar_resolved_bugs = bug_db.search_similar_bugs(
            query_text,
            max_results=5,
            include_resolved=True,
            only_resolved=True  # 只搜尋已解決的
        )
        
        for bug in similar_resolved_bugs:
            if bug.get("resolution") and bug["similarity_score"] > 0.5:
                solution = SolutionSuggestion(
                    source="internal",
                    title=f"Bug #{bug['id']}: {bug['title']}",
                    description=bug["resolution"],
                    url=f"/bug/{bug['id']}",  # 內部連結
                    confidence_score=bug["similarity_score"],
                    tags=bug.get("tags", [])
                )
                solutions.append(solution)
        
    except Exception as e:
        logger.error(f"內部解決方案搜尋錯誤: {e}")
    
    return solutions

# 輔助函數
def extract_error_keywords(error_message: str) -> List[str]:
    """從錯誤信息中提取關鍵詞"""
    
    keywords = []
    
    # 常見錯誤模式
    error_patterns = [
        r'(\w+Error|\w+Exception)',  # 錯誤類型
        r'(\w+)\s+is\s+not\s+defined',  # 未定義錯誤
        r'Cannot\s+(\w+)',  # Cannot 錯誤
        r'Failed\s+to\s+(\w+)',  # Failed 錯誤
        r'(\w+)\s+not\s+found',  # 未找到錯誤
    ]
    
    for pattern in error_patterns:
        matches = re.findall(pattern, error_message, re.IGNORECASE)
        keywords.extend([match if isinstance(match, str) else match[0] for match in matches])
    
    # 提取技術相關詞彙
    tech_words = re.findall(r'\b[A-Z][a-z]*[A-Z][a-zA-Z]*\b', error_message)  # CamelCase words
    keywords.extend(tech_words)
    
    return list(set(keywords))

def extract_technical_keywords(description: str) -> List[str]:
    """從描述中提取技術關鍵詞"""
    
    # 常見技術詞彙模式
    tech_patterns = [
        r'\b(React|Vue|Angular|Node|Python|Java|JavaScript|TypeScript)\b',
        r'\b(API|REST|GraphQL|HTTP|HTTPS|JSON|XML)\b',
        r'\b(database|DB|SQL|MySQL|PostgreSQL|MongoDB)\b',
        r'\b(server|client|frontend|backend|middleware)\b',
        r'\b(authentication|authorization|login|session)\b'
    ]
    
    keywords = []
    for pattern in tech_patterns:
        matches = re.findall(pattern, description, re.IGNORECASE)
        keywords.extend(matches)
    
    return list(set(keywords))

def calculate_stackoverflow_relevance(
    item: Dict,
    bug_description: str,
    error_message: str
) -> float:
    """計算 StackOverflow 結果的相關性分數"""
    
    score = 0.0
    
    # 基於得分
    if item.get("score", 0) > 0:
        score += min(item["score"] * 0.1, 0.3)
    
    # 基於接受答案
    if item.get("is_answered", False):
        score += 0.2
    
    if item.get("accepted_answer_id"):
        score += 0.3
    
    # 基於標籤匹配
    item_tags = item.get("tags", [])
    description_lower = bug_description.lower()
    
    for tag in item_tags:
        if tag.lower() in description_lower:
            score += 0.1
    
    # 基於標題相似性
    title_similarity = calculate_text_similarity(
        item.get("title", ""), 
        bug_description
    )
    score += title_similarity * 0.4
    
    return min(score, 1.0)

def calculate_github_relevance(
    item: Dict,
    bug_description: str, 
    error_message: str
) -> float:
    """計算 GitHub Issues 的相關性分數"""
    
    score = 0.0
    
    # 基於關閉狀態（已解決）
    if item.get("state") == "closed":
        score += 0.3
    
    # 基於評論數（表示活躍度）
    comments = item.get("comments", 0)
    if comments > 0:
        score += min(comments * 0.05, 0.2)
    
    # 基於標題相似性
    title_similarity = calculate_text_similarity(
        item.get("title", ""),
        bug_description
    )
    score += title_similarity * 0.5
    
    return min(score, 1.0)

def calculate_text_similarity(text1: str, text2: str) -> float:
    """計算兩個文本的相似性（簡化版）"""
    
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0

def is_github_issue_resolved(item: Dict) -> bool:
    """檢查 GitHub Issue 是否已解決"""
    
    # 檢查狀態
    if item.get("state") == "closed":
        # 檢查標籤中是否有解決相關的標籤
        labels = item.get("labels", [])
        resolved_labels = ["resolved", "fixed", "completed", "done"]
        
        for label in labels:
            if any(resolved_word in label.get("name", "").lower() for resolved_word in resolved_labels):
                return True
        
        # 如果沒有特殊標籤，但是已關閉，也視為已解決
        return True
    
    return False
```

這個 Software Bug Assistant Agent 展示了一個完整的企業級 Bug 管理系統，集成了資料庫存儲、智能分析、外部服務整合等多個複雜功能。接下來我會繼續完成其他專業 Agent 的實作指南。