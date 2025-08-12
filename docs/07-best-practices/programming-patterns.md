# ADK 編程模式與最佳實踐

> 基於真實範例程式庫源碼分析的 ADK 編程模式指南

## 📑 目錄

1. [回調機制實作](#-回調機制實作)
2. [狀態管理模式](#-狀態管理模式)
3. [錯誤處理策略](#-錯誤處理策略)
4. [性能優化技巧](#-性能優化技巧)
5. [安全編程實踐](#-安全編程實踐)
6. [測試與評估](#-測試與評估)
7. [部署與監控](#-部署與監控)

---

## 🔄 回調機制實作

### 基本回調模式

ADK 提供六種回調時機，每種都有特定用途：

```python
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools import BaseTool, ToolContext
from typing import Optional, Dict, Any
import time
import logging

logger = logging.getLogger(__name__)

# 1. Agent 執行前回調
def before_agent_callback(callback_context: CallbackContext) -> None:
    """在 Agent 開始處理請求前執行"""
    
    # 初始化會話狀態
    if "session_start_time" not in callback_context.state:
        callback_context.state["session_start_time"] = time.time()
        callback_context.state["request_count"] = 0
    
    # 增加請求計數
    callback_context.state["request_count"] += 1
    
    # 記錄請求開始
    logger.info(f"Agent {callback_context._invocation_context.agent.name} 開始處理第 {callback_context.state['request_count']} 個請求")
    
    # 動態更新 Agent 指令（如前面示例）
    update_agent_instruction_with_context(callback_context)

# 2. Agent 執行後回調  
def after_agent_callback(
    callback_context: CallbackContext,
    agent_response: str
) -> Optional[str]:
    """在 Agent 完成請求處理後執行"""
    
    # 計算處理時間
    processing_time = time.time() - callback_context.state.get("request_start_time", time.time())
    
    # 記錄性能指標
    callback_context.state["last_processing_time"] = processing_time
    
    # 更新會話歷史
    if "conversation_history" not in callback_context.state:
        callback_context.state["conversation_history"] = []
    
    callback_context.state["conversation_history"].append({
        "response": agent_response[:200],  # 只保存前200字符
        "processing_time": processing_time,
        "timestamp": time.time()
    })
    
    # 保持歷史記錄不超過10條
    if len(callback_context.state["conversation_history"]) > 10:
        callback_context.state["conversation_history"] = callback_context.state["conversation_history"][-10:]
    
    logger.info(f"Agent 處理完成，耗時 {processing_time:.2f} 秒")
    
    # 可以修改回應內容
    return agent_response

# 3. 工具執行前回調
def before_tool_callback(
    tool: BaseTool,
    args: Dict[str, Any], 
    tool_context: ToolContext
) -> Optional[Dict[str, Any]]:
    """在工具執行前進行驗證和預處理"""
    
    # 記錄工具調用
    logger.info(f"準備執行工具: {tool.name}, 參數: {args}")
    
    # 業務規則驗證
    validation_result = validate_tool_execution(tool.name, args, tool_context.state)
    if validation_result:
        return validation_result  # 返回錯誤，阻止工具執行
    
    # 速率限制檢查
    rate_limit_result = check_rate_limit(tool.name, tool_context.state)
    if rate_limit_result:
        return rate_limit_result
    
    # 預處理參數
    sanitized_args = sanitize_tool_args(args)
    if sanitized_args != args:
        logger.warning(f"工具參數已被清理: {tool.name}")
    
    return None  # 允許執行

# 4. 工具執行後回調
def after_tool_callback(
    tool: BaseTool,
    args: Dict[str, Any],
    tool_context: ToolContext, 
    tool_response: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """在工具執行後進行後處理"""
    
    # 記錄工具執行結果
    status = tool_response.get("status", "unknown")
    logger.info(f"工具 {tool.name} 執行完成，狀態: {status}")
    
    # 更新工具使用統計
    update_tool_usage_stats(tool.name, status, tool_context.state)
    
    # 執行副作用操作
    handle_tool_side_effects(tool.name, args, tool_response, tool_context.state)
    
    # 後處理回應
    processed_response = post_process_tool_response(tool.name, tool_response)
    
    return processed_response

# 5. 模型調用前回調
def before_model_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest
) -> None:
    """在調用 LLM 前執行"""
    
    # 記錄模型調用開始時間
    callback_context.state["model_call_start"] = time.time()
    
    # 實施速率限制
    implement_rate_limiting(callback_context)
    
    # 記錄 token 使用量（如果可獲得）
    if hasattr(llm_request, 'contents'):
        estimated_tokens = estimate_token_count(llm_request.contents)
        callback_context.state["estimated_input_tokens"] = estimated_tokens
        
        # 檢查 token 限制
        if estimated_tokens > 100000:  # 假設限制
            logger.warning(f"輸入 token 數量較高: {estimated_tokens}")

# 6. 模型調用後回調
def after_model_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
    llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """在 LLM 回應後執行"""
    
    # 計算模型調用時間
    model_time = time.time() - callback_context.state.get("model_call_start", time.time())
    callback_context.state["last_model_time"] = model_time
    
    # 記錄 token 使用量
    if hasattr(llm_response, 'usage_metadata'):
        usage = llm_response.usage_metadata
        callback_context.state["token_usage"] = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
    
    # 添加引用和參考資料
    enhanced_response = add_grounding_references(llm_response)
    
    logger.info(f"模型調用完成，耗時 {model_time:.2f} 秒")
    
    return enhanced_response
```

### 進階回調模式

#### 1. 速率限制回調
```python
RATE_LIMIT_SECS = 60
RPM_QUOTA = 10

def implement_rate_limiting(callback_context: CallbackContext) -> None:
    """實施查詢速率限制"""
    
    now = time.time()
    
    # 初始化速率限制狀態
    if "rate_limit_timer" not in callback_context.state:
        callback_context.state["rate_limit_timer"] = now
        callback_context.state["rate_limit_count"] = 1
        return
    
    # 檢查當前請求數量
    request_count = callback_context.state["rate_limit_count"] + 1
    elapsed_time = now - callback_context.state["rate_limit_timer"]
    
    if request_count > RPM_QUOTA:
        # 超過限制，需要等待
        wait_time = RATE_LIMIT_SECS - elapsed_time + 1
        if wait_time > 0:
            logger.info(f"達到速率限制，等待 {wait_time:.1f} 秒")
            time.sleep(wait_time)
        
        # 重置計數器
        callback_context.state["rate_limit_timer"] = time.time()
        callback_context.state["rate_limit_count"] = 1
    else:
        # 更新計數器
        callback_context.state["rate_limit_count"] = request_count

def check_rate_limit(tool_name: str, state: Dict) -> Optional[Dict]:
    """檢查工具特定的速率限制"""
    
    # 高成本工具的特殊限制
    expensive_tools = ["bigquery_query", "web_search", "send_email"]
    
    if tool_name in expensive_tools:
        tool_key = f"{tool_name}_last_call"
        last_call = state.get(tool_key, 0)
        
        # 限制高成本工具每分鐘只能調用一次
        if time.time() - last_call < 60:
            return {
                "status": "rate_limited",
                "error": f"工具 {tool_name} 調用過於頻繁，請稍後再試"
            }
        
        state[tool_key] = time.time()
    
    return None
```

#### 2. 引用渲染回調
```python
def add_grounding_references(llm_response: LlmResponse) -> LlmResponse:
    """為回應添加引用參考"""
    
    if not llm_response.grounding_metadata:
        return llm_response
    
    # 收集引用資料
    references = []
    for chunk in llm_response.grounding_metadata.grounding_chunks or []:
        title, uri, text = '', '', ''
        
        if chunk.web:
            title = chunk.web.title
            uri = chunk.web.uri
        elif chunk.retrieved_context:
            title = chunk.retrieved_context.title  
            uri = chunk.retrieved_context.uri
            text = chunk.retrieved_context.text
        
        if uri and title:
            references.append(f'* [{title}]({uri})\n')
    
    # 添加參考資料到回應
    if references:
        reference_text = '\n\n## 參考資料\n\n' + ''.join(references)
        
        # 添加到回應內容
        from google.adk.types import Part
        llm_response.content.parts.append(
            Part(text=reference_text)
        )
    
    return llm_response
```

#### 3. 狀態初始化回調
```python
def initialize_session_state(callback_context: CallbackContext) -> None:
    """初始化會話狀態"""
    
    if "initialized" not in callback_context.state:
        # 載入用戶配置
        user_config = load_user_configuration()
        
        # 設置初始狀態
        callback_context.state.update({
            "initialized": True,
            "session_id": generate_session_id(),
            "start_time": datetime.now().isoformat(),
            "user_preferences": user_config.get("preferences", {}),
            "conversation_history": [],
            "tool_usage_stats": {},
            "performance_metrics": {
                "total_requests": 0,
                "average_response_time": 0,
                "total_tokens_used": 0
            }
        })
        
        logger.info(f"會話已初始化: {callback_context.state['session_id']}")

def load_user_configuration() -> Dict:
    """載入用戶配置（示例）"""
    try:
        # 從配置文件或資料庫載入
        with open("user_config.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"preferences": {"language": "zh-TW", "detail_level": "medium"}}
```

---

## 🗄️ 狀態管理模式

### 會話狀態最佳實踐

```python
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime
import json

@dataclass
class UserProfile:
    """用戶檔案數據類別"""
    user_id: str
    name: str
    email: str
    preferences: Dict[str, Any]
    subscription_tier: str = "basic"
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class ConversationContext:
    """對話上下文數據類別"""
    topic: str
    intent: str
    entities: Dict[str, Any]
    confidence: float
    last_updated: str = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()

class StateManager:
    """狀態管理器"""
    
    def __init__(self, tool_context: ToolContext):
        self.state = tool_context.state
    
    def get_user_profile(self) -> Optional[UserProfile]:
        """獲取用戶檔案"""
        profile_data = self.state.get("user_profile")
        if profile_data:
            return UserProfile(**profile_data)
        return None
    
    def set_user_profile(self, profile: UserProfile) -> None:
        """設置用戶檔案"""
        self.state["user_profile"] = asdict(profile)
    
    def get_conversation_context(self) -> Optional[ConversationContext]:
        """獲取對話上下文"""
        context_data = self.state.get("conversation_context")
        if context_data:
            return ConversationContext(**context_data)
        return None
    
    def update_conversation_context(
        self, 
        topic: str = None,
        intent: str = None,
        entities: Dict[str, Any] = None,
        confidence: float = None
    ) -> None:
        """更新對話上下文"""
        
        current_context = self.get_conversation_context()
        
        if current_context:
            # 更新現有上下文
            if topic:
                current_context.topic = topic
            if intent:
                current_context.intent = intent
            if entities:
                current_context.entities.update(entities)
            if confidence:
                current_context.confidence = confidence
            current_context.last_updated = datetime.now().isoformat()
        else:
            # 創建新上下文
            current_context = ConversationContext(
                topic=topic or "general",
                intent=intent or "unknown",
                entities=entities or {},
                confidence=confidence or 0.0
            )
        
        self.state["conversation_context"] = asdict(current_context)
    
    def add_to_history(self, event_type: str, data: Dict[str, Any]) -> None:
        """添加事件到歷史記錄"""
        
        if "history" not in self.state:
            self.state["history"] = []
        
        event = {
            "type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        
        self.state["history"].append(event)
        
        # 限制歷史記錄長度
        max_history = 50
        if len(self.state["history"]) > max_history:
            self.state["history"] = self.state["history"][-max_history:]
    
    def get_recent_history(self, event_type: str = None, limit: int = 10) -> List[Dict]:
        """獲取最近的歷史記錄"""
        
        history = self.state.get("history", [])
        
        if event_type:
            # 過濾特定類型的事件
            history = [event for event in history if event["type"] == event_type]
        
        # 返回最近的記錄
        return history[-limit:]
    
    def increment_counter(self, counter_name: str) -> int:
        """增加計數器"""
        
        if "counters" not in self.state:
            self.state["counters"] = {}
        
        current_value = self.state["counters"].get(counter_name, 0)
        new_value = current_value + 1
        self.state["counters"][counter_name] = new_value
        
        return new_value
    
    def set_temporary_data(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """設置臨時數據（帶過期時間）"""
        
        if "temp_data" not in self.state:
            self.state["temp_data"] = {}
        
        expiry_time = time.time() + ttl_seconds
        
        self.state["temp_data"][key] = {
            "value": value,
            "expires_at": expiry_time
        }
    
    def get_temporary_data(self, key: str) -> Optional[Any]:
        """獲取臨時數據（自動清理過期數據）"""
        
        temp_data = self.state.get("temp_data", {})
        
        if key in temp_data:
            data_entry = temp_data[key]
            
            # 檢查是否過期
            if time.time() < data_entry["expires_at"]:
                return data_entry["value"]
            else:
                # 清理過期數據
                del self.state["temp_data"][key]
        
        return None
    
    def cleanup_expired_data(self) -> int:
        """清理所有過期的臨時數據"""
        
        temp_data = self.state.get("temp_data", {})
        current_time = time.time()
        
        expired_keys = [
            key for key, data in temp_data.items()
            if current_time >= data["expires_at"]
        ]
        
        for key in expired_keys:
            del self.state["temp_data"][key]
        
        return len(expired_keys)

# 使用狀態管理器的工具範例
def enhanced_customer_service_tool(
    customer_id: str,
    request_type: str,
    details: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """使用狀態管理器的客戶服務工具"""
    
    state_manager = StateManager(tool_context)
    
    try:
        # 獲取或創建用戶檔案
        user_profile = state_manager.get_user_profile()
        if not user_profile:
            # 從數據庫載入用戶資料
            user_data = load_customer_from_database(customer_id)
            user_profile = UserProfile(**user_data)
            state_manager.set_user_profile(user_profile)
        
        # 更新對話上下文
        state_manager.update_conversation_context(
            topic="customer_service",
            intent=request_type,
            entities={"customer_id": customer_id, "request_details": details},
            confidence=0.9
        )
        
        # 增加請求計數
        request_count = state_manager.increment_counter(f"requests_{request_type}")
        
        # 記錄服務歷史
        state_manager.add_to_history("service_request", {
            "customer_id": customer_id,
            "request_type": request_type,
            "details": details[:100],  # 只記錄前100字符
            "request_number": request_count
        })
        
        # 處理客戶請求
        result = process_customer_request(customer_id, request_type, details, user_profile)
        
        # 設置結果為臨時數據（1小時過期）
        state_manager.set_temporary_data(
            f"last_result_{customer_id}",
            result,
            ttl_seconds=3600
        )
        
        return {
            "status": "success",
            "data": result,
            "user_tier": user_profile.subscription_tier,
            "request_count": request_count
        }
        
    except Exception as e:
        logger.error(f"客戶服務工具執行失敗: {e}")
        
        # 記錄錯誤
        state_manager.add_to_history("service_error", {
            "customer_id": customer_id,
            "error": str(e),
            "request_type": request_type
        })
        
        return {
            "status": "error",
            "error": "服務暫時不可用，請稍後再試"
        }
```

### 跨工具狀態共享

```python
class CrossToolStateManager:
    """跨工具狀態管理器"""
    
    @staticmethod
    def share_search_results(
        search_results: List[Dict],
        tool_context: ToolContext
    ) -> None:
        """共享搜尋結果給其他工具使用"""
        
        # 儲存搜尋結果
        tool_context.state["shared_search_results"] = {
            "results": search_results,
            "timestamp": datetime.now().isoformat(),
            "result_count": len(search_results)
        }
        
        # 建立結果索引，方便其他工具查詢
        results_index = {}
        for i, result in enumerate(search_results):
            # 按標題和域名建立索引
            title_key = result.get("title", "").lower()
            domain_key = result.get("domain", "").lower()
            
            if title_key:
                results_index[title_key] = i
            if domain_key:
                if domain_key not in results_index:
                    results_index[domain_key] = []
                if isinstance(results_index[domain_key], list):
                    results_index[domain_key].append(i)
                else:
                    results_index[domain_key] = [results_index[domain_key], i]
        
        tool_context.state["search_results_index"] = results_index
    
    @staticmethod
    def get_shared_search_results(
        tool_context: ToolContext,
        filter_domain: str = None
    ) -> List[Dict]:
        """獲取共享的搜尋結果"""
        
        shared_data = tool_context.state.get("shared_search_results")
        if not shared_data:
            return []
        
        results = shared_data["results"]
        
        if filter_domain:
            # 根據域名過濾結果
            filtered_results = [
                result for result in results
                if filter_domain.lower() in result.get("domain", "").lower()
            ]
            return filtered_results
        
        return results
    
    @staticmethod
    def share_analysis_context(
        analysis_type: str,
        context_data: Dict[str, Any],
        tool_context: ToolContext
    ) -> None:
        """共享分析上下文"""
        
        if "analysis_contexts" not in tool_context.state:
            tool_context.state["analysis_contexts"] = {}
        
        tool_context.state["analysis_contexts"][analysis_type] = {
            "data": context_data,
            "created_at": datetime.now().isoformat(),
            "version": 1
        }
    
    @staticmethod
    def get_analysis_context(
        analysis_type: str,
        tool_context: ToolContext
    ) -> Optional[Dict[str, Any]]:
        """獲取分析上下文"""
        
        contexts = tool_context.state.get("analysis_contexts", {})
        context = contexts.get(analysis_type)
        
        if context:
            return context["data"]
        
        return None
    
    @staticmethod
    def create_workflow_checkpoint(
        workflow_name: str,
        step_name: str,
        step_data: Dict[str, Any],
        tool_context: ToolContext
    ) -> None:
        """創建工作流程檢查點"""
        
        if "workflow_checkpoints" not in tool_context.state:
            tool_context.state["workflow_checkpoints"] = {}
        
        if workflow_name not in tool_context.state["workflow_checkpoints"]:
            tool_context.state["workflow_checkpoints"][workflow_name] = {}
        
        tool_context.state["workflow_checkpoints"][workflow_name][step_name] = {
            "data": step_data,
            "completed_at": datetime.now().isoformat(),
            "step_number": len(tool_context.state["workflow_checkpoints"][workflow_name]) + 1
        }
    
    @staticmethod
    def get_workflow_progress(
        workflow_name: str,
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """獲取工作流程進度"""
        
        checkpoints = tool_context.state.get("workflow_checkpoints", {})
        workflow_data = checkpoints.get(workflow_name, {})
        
        if not workflow_data:
            return {"status": "not_started", "completed_steps": 0}
        
        completed_steps = list(workflow_data.keys())
        last_step = max(workflow_data.values(), key=lambda x: x["step_number"])
        
        return {
            "status": "in_progress",
            "completed_steps": len(completed_steps),
            "last_step": last_step,
            "step_history": completed_steps
        }

# 使用跨工具狀態管理的範例
def search_and_analyze_tool(
    query: str,
    analysis_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """搜尋並分析工具（展示跨工具狀態使用）"""
    
    # 檢查是否有可重用的搜尋結果
    existing_results = CrossToolStateManager.get_shared_search_results(tool_context)
    
    if existing_results:
        logger.info("使用現有搜尋結果")
        search_results = existing_results
    else:
        # 執行新搜尋
        search_results = perform_web_search(query)
        
        # 共享搜尋結果
        CrossToolStateManager.share_search_results(search_results, tool_context)
    
    # 建立工作流程檢查點
    CrossToolStateManager.create_workflow_checkpoint(
        "search_and_analyze",
        "search_completed",
        {"query": query, "results_count": len(search_results)},
        tool_context
    )
    
    # 執行分析
    analysis_result = analyze_search_results(search_results, analysis_type)
    
    # 共享分析上下文
    CrossToolStateManager.share_analysis_context(
        analysis_type,
        analysis_result,
        tool_context
    )
    
    # 完成工作流程檢查點
    CrossToolStateManager.create_workflow_checkpoint(
        "search_and_analyze", 
        "analysis_completed",
        {"analysis_type": analysis_type, "insights_count": len(analysis_result.get("insights", []))},
        tool_context
    )
    
    return {
        "status": "success",
        "search_results": search_results,
        "analysis": analysis_result,
        "workflow_progress": CrossToolStateManager.get_workflow_progress("search_and_analyze", tool_context)
    }
```

---

## 🛡️ 錯誤處理策略

### 分層錯誤處理

```python
import traceback
from enum import Enum
from typing import Union, Callable, Any
from functools import wraps

class ErrorSeverity(Enum):
    """錯誤嚴重性等級"""
    LOW = "low"          # 可恢復的警告
    MEDIUM = "medium"    # 需要注意的錯誤
    HIGH = "high"        # 嚴重錯誤
    CRITICAL = "critical" # 系統級錯誤

class ADKError(Exception):
    """ADK 基礎錯誤類別"""
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.MEDIUM, details: Dict = None):
        self.message = message
        self.severity = severity
        self.details = details or {}
        super().__init__(message)

class ValidationError(ADKError):
    """輸入驗證錯誤"""
    def __init__(self, message: str, field: str = None, value: Any = None):
        details = {"field": field, "value": str(value) if value is not None else None}
        super().__init__(message, ErrorSeverity.MEDIUM, details)

class ExternalServiceError(ADKError):
    """外部服務錯誤"""
    def __init__(self, service_name: str, message: str, status_code: int = None):
        details = {"service": service_name, "status_code": status_code}
        super().__init__(f"{service_name} 服務錯誤: {message}", ErrorSeverity.HIGH, details)

class RateLimitError(ADKError):
    """速率限制錯誤"""
    def __init__(self, resource: str, retry_after: int = None):
        details = {"resource": resource, "retry_after": retry_after}
        super().__init__(f"達到 {resource} 速率限制", ErrorSeverity.MEDIUM, details)

class SecurityError(ADKError):
    """安全相關錯誤"""
    def __init__(self, message: str, action: str = None):
        details = {"action": action}
        super().__init__(message, ErrorSeverity.CRITICAL, details)

def error_handler(
    fallback_response: Callable = None,
    log_errors: bool = True,
    reraise_critical: bool = True
):
    """錯誤處理裝飾器"""
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            
            except ValidationError as e:
                if log_errors:
                    logger.warning(f"驗證錯誤在 {func.__name__}: {e.message}")
                
                return {
                    "status": "validation_error",
                    "error": e.message,
                    "field": e.details.get("field"),
                    "severity": e.severity.value
                }
            
            except RateLimitError as e:
                if log_errors:
                    logger.warning(f"速率限制在 {func.__name__}: {e.message}")
                
                return {
                    "status": "rate_limited", 
                    "error": e.message,
                    "retry_after": e.details.get("retry_after"),
                    "severity": e.severity.value
                }
            
            except ExternalServiceError as e:
                if log_errors:
                    logger.error(f"外部服務錯誤在 {func.__name__}: {e.message}")
                
                if fallback_response:
                    return fallback_response(*args, **kwargs)
                
                return {
                    "status": "service_error",
                    "error": "外部服務暫時不可用",
                    "service": e.details.get("service"),
                    "severity": e.severity.value
                }
            
            except SecurityError as e:
                if log_errors:
                    logger.critical(f"安全錯誤在 {func.__name__}: {e.message}")
                
                if reraise_critical:
                    raise
                
                return {
                    "status": "security_error",
                    "error": "安全檢查失敗",
                    "severity": e.severity.value
                }
            
            except Exception as e:
                if log_errors:
                    logger.error(f"未處理錯誤在 {func.__name__}: {str(e)}")
                    logger.error(traceback.format_exc())
                
                if fallback_response:
                    return fallback_response(*args, **kwargs)
                
                return {
                    "status": "internal_error",
                    "error": "發生內部錯誤，請稍後再試",
                    "severity": ErrorSeverity.HIGH.value
                }
        
        return wrapper
    return decorator

# 輸入驗證器
class InputValidator:
    """強化的輸入驗證器"""
    
    @staticmethod
    def validate_string(
        value: Any,
        field_name: str,
        min_length: int = 1,
        max_length: int = 1000,
        pattern: str = None,
        required: bool = True
    ) -> str:
        """驗證字串輸入"""
        
        if value is None or value == "":
            if required:
                raise ValidationError(f"{field_name} 為必填欄位", field_name, value)
            return ""
        
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} 必須為字串", field_name, value)
        
        cleaned_value = value.strip()
        
        if len(cleaned_value) < min_length:
            raise ValidationError(
                f"{field_name} 長度至少需要 {min_length} 個字符",
                field_name,
                cleaned_value
            )
        
        if len(cleaned_value) > max_length:
            raise ValidationError(
                f"{field_name} 長度不能超過 {max_length} 個字符",
                field_name,
                cleaned_value
            )
        
        # 安全性檢查：移除潛在危險字符
        import re
        dangerous_patterns = [
            r'<script[^>]*>.*?</script>',  # XSS
            r'javascript:',                # Javascript URLs
            r'on\w+\s*=',                 # Event handlers
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, cleaned_value, re.IGNORECASE):
                raise SecurityError(
                    f"{field_name} 包含不安全的內容",
                    action="input_validation"
                )
        
        # 自定義模式檢查
        if pattern:
            if not re.match(pattern, cleaned_value):
                raise ValidationError(
                    f"{field_name} 格式不正確",
                    field_name,
                    cleaned_value
                )
        
        return cleaned_value
    
    @staticmethod
    def validate_integer(
        value: Any,
        field_name: str,
        min_value: int = None,
        max_value: int = None,
        required: bool = True
    ) -> int:
        """驗證整數輸入"""
        
        if value is None:
            if required:
                raise ValidationError(f"{field_name} 為必填欄位", field_name, value)
            return 0
        
        try:
            int_value = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} 必須為整數", field_name, value)
        
        if min_value is not None and int_value < min_value:
            raise ValidationError(
                f"{field_name} 不能小於 {min_value}",
                field_name,
                int_value
            )
        
        if max_value is not None and int_value > max_value:
            raise ValidationError(
                f"{field_name} 不能大於 {max_value}",
                field_name,
                int_value
            )
        
        return int_value
    
    @staticmethod
    def validate_email(value: Any, field_name: str, required: bool = True) -> str:
        """驗證電子郵件地址"""
        
        email = InputValidator.validate_string(value, field_name, required=required)
        
        if email:
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                raise ValidationError(f"{field_name} 不是有效的電子郵件地址", field_name, email)
        
        return email

# 具有錯誤處理的工具範例
@error_handler(
    fallback_response=lambda *args, **kwargs: {
        "status": "fallback",
        "message": "使用備用處理方式"
    },
    log_errors=True
)
def robust_customer_search(
    search_term: str,
    search_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """具有強健錯誤處理的客戶搜尋工具"""
    
    # 輸入驗證
    search_term = InputValidator.validate_string(
        search_term,
        "search_term",
        min_length=2,
        max_length=100
    )
    
    search_type = InputValidator.validate_string(
        search_type,
        "search_type",
        pattern=r'^(name|email|phone|id)$'
    )
    
    # 檢查速率限制
    last_search_time = tool_context.state.get("last_customer_search", 0)
    if time.time() - last_search_time < 2:  # 2秒間隔
        raise RateLimitError("customer_search", retry_after=2)
    
    # 執行搜尋
    try:
        # 模擬外部 API 調用
        search_results = external_customer_api.search(search_term, search_type)
        
        # 更新狀態
        tool_context.state["last_customer_search"] = time.time()
        tool_context.state["last_search_results"] = search_results
        
        return {
            "status": "success",
            "results": search_results,
            "search_term": search_term,
            "search_type": search_type
        }
    
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            raise RateLimitError("external_api", retry_after=60)
        elif e.response.status_code >= 500:
            raise ExternalServiceError("customer_api", "服務器內部錯誤", e.response.status_code)
        else:
            raise ExternalServiceError("customer_api", "API 請求失敗", e.response.status_code)
    
    except requests.exceptions.Timeout:
        raise ExternalServiceError("customer_api", "請求超時")
    
    except requests.exceptions.ConnectionError:
        raise ExternalServiceError("customer_api", "連接失敗")

# 錯誤恢復機制
class ErrorRecoveryManager:
    """錯誤恢復管理器"""
    
    @staticmethod
    def create_fallback_response(
        operation: str,
        error: Exception,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """創建回退響應"""
        
        context = context or {}
        
        fallback_responses = {
            "search": {
                "status": "partial_success",
                "message": "搜尋服務暫時不可用，顯示快取結果",
                "data": context.get("cached_results", [])
            },
            "email": {
                "status": "deferred",
                "message": "郵件已加入發送佇列，將稍後處理",
                "ticket_id": f"email_{int(time.time())}"
            },
            "analysis": {
                "status": "simplified",
                "message": "提供簡化分析結果",
                "data": context.get("basic_analysis", {})
            }
        }
        
        return fallback_responses.get(operation, {
            "status": "error",
            "message": "操作暫時不可用，請稍後再試"
        })
    
    @staticmethod
    def should_retry(error: Exception, attempt: int, max_attempts: int = 3) -> bool:
        """判斷是否應該重試"""
        
        if attempt >= max_attempts:
            return False
        
        # 不重試的錯誤類型
        non_retryable = (ValidationError, SecurityError)
        if isinstance(error, non_retryable):
            return False
        
        # 外部服務錯誤可以重試
        if isinstance(error, ExternalServiceError):
            return True
        
        # 速率限制錯誤可以重試（但需要等待）
        if isinstance(error, RateLimitError):
            return True
        
        return False
    
    @staticmethod
    def calculate_retry_delay(attempt: int, base_delay: float = 1.0) -> float:
        """計算重試延遲（指數退避）"""
        return base_delay * (2 ** (attempt - 1))

def retry_with_recovery(
    max_attempts: int = 3,
    fallback_operation: str = None
):
    """重試和恢復裝飾器"""
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                
                except Exception as e:
                    last_error = e
                    
                    if not ErrorRecoveryManager.should_retry(e, attempt, max_attempts):
                        break
                    
                    if attempt < max_attempts:
                        delay = ErrorRecoveryManager.calculate_retry_delay(attempt)
                        logger.warning(f"嘗試 {attempt} 失敗，{delay} 秒後重試: {str(e)}")
                        time.sleep(delay)
            
            # 所有重試都失敗，使用回退機制
            if fallback_operation:
                context = kwargs.get("tool_context", {})
                return ErrorRecoveryManager.create_fallback_response(
                    fallback_operation,
                    last_error,
                    getattr(context, 'state', {}) if hasattr(context, 'state') else {}
                )
            
            # 重新拋出最後的錯誤
            raise last_error
        
        return wrapper
    return decorator

# 使用重試和恢復的工具範例
@retry_with_recovery(max_attempts=3, fallback_operation="search")
@error_handler(log_errors=True)
def resilient_web_search(
    query: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """具有彈性的網頁搜尋工具"""
    
    # 輸入驗證
    query = InputValidator.validate_string(query, "query", max_length=200)
    
    # 嘗試搜尋
    search_results = external_search_service.search(query)
    
    # 快取結果
    tool_context.state["cached_search_results"] = search_results
    tool_context.state["last_successful_search"] = time.time()
    
    return {
        "status": "success",
        "results": search_results,
        "query": query
    }
```

這個編程模式指南提供了實際可用的 ADK 編程技巧，包含完整的回調機制、狀態管理和錯誤處理策略。開發者可以直接使用這些模式來構建穩健可靠的 ADK 應用程式。
