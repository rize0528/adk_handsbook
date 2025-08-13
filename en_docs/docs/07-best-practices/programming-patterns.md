# ADK Programming Patterns and Best Practices

> ADK programming pattern guide based on real-world sample library source code analysis

## 📑 Table of Contents

1. [Callback Mechanism Implementation](#-callback-mechanism-implementation)
2. [State Management Patterns](#-state-management-patterns)
3. [Error Handling Strategies](#-error-handling-strategies)
4. [Performance Optimization Techniques](#-performance-optimization-techniques)
5. [Security Programming Practices](#-security-programming-practices)
6. [Testing and Evaluation](#-testing-and-evaluation)
7. [Deployment and Monitoring](#-deployment-and-monitoring)

---

## 🔄 Callback Mechanism Implementation

### Basic Callback Patterns

ADK provides six callback timings, each with specific purposes:

```python
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools import BaseTool, ToolContext
from typing import Optional, Dict, Any
import time
import logging

logger = logging.getLogger(__name__)

# 1. Before agent callback
def before_agent_callback(callback_context: CallbackContext) -> None:
    """Execute before Agent starts processing request"""
    
    # Initialize session state
    if "session_start_time" not in callback_context.state:
        callback_context.state["session_start_time"] = time.time()
        callback_context.state["request_count"] = 0
    
    # Increment request count
    callback_context.state["request_count"] += 1
    
    # Log request start
    logger.info(f"Agent {callback_context._invocation_context.agent.name} starting to process request {callback_context.state['request_count']}")
    
    # Dynamically update Agent instructions (as in previous example)
    update_agent_instruction_with_context(callback_context)

# 2. After agent callback  
def after_agent_callback(
    callback_context: CallbackContext,
    agent_response: str
) -> Optional[str]:
    """Execute after Agent completes request processing"""
    
    # Calculate processing time
    processing_time = time.time() - callback_context.state.get("request_start_time", time.time())
    
    # Record performance metrics
    callback_context.state["last_processing_time"] = processing_time
    
    # Update conversation history
    if "conversation_history" not in callback_context.state:
        callback_context.state["conversation_history"] = []
    
    callback_context.state["conversation_history"].append({
        "response": agent_response[:200],  # Only keep first 200 characters
        "processing_time": processing_time,
        "timestamp": time.time()
    })
    
    # Keep history to maximum 10 entries
    if len(callback_context.state["conversation_history"]) > 10:
        callback_context.state["conversation_history"] = callback_context.state["conversation_history"][-10:]
    
    logger.info(f"Agent processing completed, took {processing_time:.2f} seconds")
    
    # Can modify response content
    return agent_response

# 3. Before tool callback
def before_tool_callback(
    tool: BaseTool,
    args: Dict[str, Any], 
    tool_context: ToolContext
) -> Optional[Dict[str, Any]]:
    """Validate and preprocess before tool execution"""
    
    # Log tool invocation
    logger.info(f"Preparing to execute tool: {tool.name}, args: {args}")
    
    # Business rule validation
    validation_result = validate_tool_execution(tool.name, args, tool_context.state)
    if validation_result:
        return validation_result  # Return error, prevent tool execution
    
    # Rate limit check
    rate_limit_result = check_rate_limit(tool.name, tool_context.state)
    if rate_limit_result:
        return rate_limit_result
    
    # Preprocess arguments
    sanitized_args = sanitize_tool_args(args)
    if sanitized_args != args:
        logger.warning(f"Tool arguments were sanitized: {tool.name}")
    
    return None  # Allow execution

# 4. After tool callback
def after_tool_callback(
    tool: BaseTool,
    args: Dict[str, Any],
    tool_context: ToolContext, 
    tool_response: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Post-process after tool execution"""
    
    # Log tool execution result
    status = tool_response.get("status", "unknown")
    logger.info(f"Tool {tool.name} execution completed, status: {status}")
    
    # Update tool usage statistics
    update_tool_usage_stats(tool.name, status, tool_context.state)
    
    # Handle side effects
    handle_tool_side_effects(tool.name, args, tool_response, tool_context.state)
    
    # Post-process response
    processed_response = post_process_tool_response(tool.name, tool_response)
    
    return processed_response

# 5. Before model callback
def before_model_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest
) -> None:
    """Execute before calling LLM"""
    
    # Record model call start time
    callback_context.state["model_call_start"] = time.time()
    
    # Implement rate limiting
    implement_rate_limiting(callback_context)
    
    # Record token usage (if available)
    if hasattr(llm_request, 'contents'):
        estimated_tokens = estimate_token_count(llm_request.contents)
        callback_context.state["estimated_input_tokens"] = estimated_tokens
        
        # Check token limits
        if estimated_tokens > 100000:  # Assumed limit
            logger.warning(f"High input token count: {estimated_tokens}")

# 6. After model callback
def after_model_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
    llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """Execute after LLM response"""
    
    # Calculate model call time
    model_time = time.time() - callback_context.state.get("model_call_start", time.time())
    callback_context.state["last_model_time"] = model_time
    
    # Record token usage
    if hasattr(llm_response, 'usage_metadata'):
        usage = llm_response.usage_metadata
        callback_context.state["token_usage"] = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
    
    # Add grounding references
    enhanced_response = add_grounding_references(llm_response)
    
    logger.info(f"Model call completed, took {model_time:.2f} seconds")
    
    return enhanced_response
```

### Advanced Callback Patterns

#### 1. Rate Limiting Callback
```python
RATE_LIMIT_SECS = 60
RPM_QUOTA = 10

def implement_rate_limiting(callback_context: CallbackContext) -> None:
    """Implement query rate limiting"""
    
    now = time.time()
    
    # Initialize rate limit state
    if "rate_limit_timer" not in callback_context.state:
        callback_context.state["rate_limit_timer"] = now
        callback_context.state["rate_limit_count"] = 1
        return
    
    # Check current request count
    request_count = callback_context.state["rate_limit_count"] + 1
    elapsed_time = now - callback_context.state["rate_limit_timer"]
    
    if request_count > RPM_QUOTA:
        # Exceeded limit, need to wait
        wait_time = RATE_LIMIT_SECS - elapsed_time + 1
        if wait_time > 0:
            logger.info(f"Rate limit reached, waiting {wait_time:.1f} seconds")
            time.sleep(wait_time)
        
        # Reset counter
        callback_context.state["rate_limit_timer"] = time.time()
        callback_context.state["rate_limit_count"] = 1
    else:
        # Update counter
        callback_context.state["rate_limit_count"] = request_count

def check_rate_limit(tool_name: str, state: Dict) -> Optional[Dict]:
    """Check tool-specific rate limits"""
    
    # Special limits for high-cost tools
    expensive_tools = ["bigquery_query", "web_search", "send_email"]
    
    if tool_name in expensive_tools:
        tool_key = f"{tool_name}_last_call"
        last_call = state.get(tool_key, 0)
        
        # Limit expensive tools to once per minute
        if time.time() - last_call < 60:
            return {
                "status": "rate_limited",
                "error": f"Tool {tool_name} called too frequently, please try again later"
            }
        
        state[tool_key] = time.time()
    
    return None
```

#### 2. Grounding References Callback
```python
def add_grounding_references(llm_response: LlmResponse) -> LlmResponse:
    """Add grounding references to response"""
    
    if not llm_response.grounding_metadata:
        return llm_response
    
    # Collect reference data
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
    
    # Add references to response
    if references:
        reference_text = '\n\n## References\n\n' + ''.join(references)
        
        # Add to response content
        from google.adk.types import Part
        llm_response.content.parts.append(
            Part(text=reference_text)
        )
    
    return llm_response
```

#### 3. State Initialization Callback
```python
def initialize_session_state(callback_context: CallbackContext) -> None:
    """Initialize session state"""
    
    if "initialized" not in callback_context.state:
        # Load user configuration
        user_config = load_user_configuration()
        
        # Set initial state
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
        
        logger.info(f"Session initialized: {callback_context.state['session_id']}")

def load_user_configuration() -> Dict:
    """Load user configuration (example)"""
    try:
        # Load from config file or database
        with open("user_config.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"preferences": {"language": "en", "detail_level": "medium"}}
```

---

## 🗄️ State Management Patterns

### Session State Best Practices

```python
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime
import json

@dataclass
class UserProfile:
    """User profile data class"""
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
    """Conversation context data class"""
    topic: str
    intent: str
    entities: Dict[str, Any]
    confidence: float
    last_updated: str = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()

class StateManager:
    """State manager"""
    
    def __init__(self, tool_context: ToolContext):
        self.state = tool_context.state
    
    def get_user_profile(self) -> Optional[UserProfile]:
        """Get user profile"""
        profile_data = self.state.get("user_profile")
        if profile_data:
            return UserProfile(**profile_data)
        return None
    
    def set_user_profile(self, profile: UserProfile) -> None:
        """Set user profile"""
        self.state["user_profile"] = asdict(profile)
    
    def get_conversation_context(self) -> Optional[ConversationContext]:
        """Get conversation context"""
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
        """Update conversation context"""
        
        current_context = self.get_conversation_context()
        
        if current_context:
            # Update existing context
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
            # Create new context
            current_context = ConversationContext(
                topic=topic or "general",
                intent=intent or "unknown",
                entities=entities or {},
                confidence=confidence or 0.0
            )
        
        self.state["conversation_context"] = asdict(current_context)
    
    def add_to_history(self, event_type: str, data: Dict[str, Any]) -> None:
        """Add event to history"""
        
        if "history" not in self.state:
            self.state["history"] = []
        
        event = {
            "type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        
        self.state["history"].append(event)
        
        # Limit history length
        max_history = 50
        if len(self.state["history"]) > max_history:
            self.state["history"] = self.state["history"][-max_history:]
    
    def get_recent_history(self, event_type: str = None, limit: int = 10) -> List[Dict]:
        """Get recent history"""
        
        history = self.state.get("history", [])
        
        if event_type:
            # Filter specific event types
            history = [event for event in history if event["type"] == event_type]
        
        # Return recent records
        return history[-limit:]
    
    def increment_counter(self, counter_name: str) -> int:
        """Increment counter"""
        
        if "counters" not in self.state:
            self.state["counters"] = {}
        
        current_value = self.state["counters"].get(counter_name, 0)
        new_value = current_value + 1
        self.state["counters"][counter_name] = new_value
        
        return new_value
    
    def set_temporary_data(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Set temporary data (with expiration time)"""
        
        if "temp_data" not in self.state:
            self.state["temp_data"] = {}
        
        expiry_time = time.time() + ttl_seconds
        
        self.state["temp_data"][key] = {
            "value": value,
            "expires_at": expiry_time
        }
    
    def get_temporary_data(self, key: str) -> Optional[Any]:
        """Get temporary data (auto-cleanup expired data)"""
        
        temp_data = self.state.get("temp_data", {})
        
        if key in temp_data:
            data_entry = temp_data[key]
            
            # Check if expired
            if time.time() < data_entry["expires_at"]:
                return data_entry["value"]
            else:
                # Clean up expired data
                del self.state["temp_data"][key]
        
        return None
    
    def cleanup_expired_data(self) -> int:
        """Clean up all expired temporary data"""
        
        temp_data = self.state.get("temp_data", {})
        current_time = time.time()
        
        expired_keys = [
            key for key, data in temp_data.items()
            if current_time >= data["expires_at"]
        ]
        
        for key in expired_keys:
            del self.state["temp_data"][key]
        
        return len(expired_keys)

# Tool example using state manager
def enhanced_customer_service_tool(
    customer_id: str,
    request_type: str,
    details: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Customer service tool using state manager"""
    
    state_manager = StateManager(tool_context)
    
    try:
        # Get or create user profile
        user_profile = state_manager.get_user_profile()
        if not user_profile:
            # Load user data from database
            user_data = load_customer_from_database(customer_id)
            user_profile = UserProfile(**user_data)
            state_manager.set_user_profile(user_profile)
        
        # Update conversation context
        state_manager.update_conversation_context(
            topic="customer_service",
            intent=request_type,
            entities={"customer_id": customer_id, "request_details": details},
            confidence=0.9
        )
        
        # Increment request count
        request_count = state_manager.increment_counter(f"requests_{request_type}")
        
        # Record service history
        state_manager.add_to_history("service_request", {
            "customer_id": customer_id,
            "request_type": request_type,
            "details": details[:100],  # Only record first 100 characters
            "request_number": request_count
        })
        
        # Process customer request
        result = process_customer_request(customer_id, request_type, details, user_profile)
        
        # Set result as temporary data (expire in 1 hour)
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
        logger.error(f"Customer service tool execution failed: {e}")
        
        # Record error
        state_manager.add_to_history("service_error", {
            "customer_id": customer_id,
            "error": str(e),
            "request_type": request_type
        })
        
        return {
            "status": "error",
            "error": "Service temporarily unavailable, please try again later"
        }
```

### Cross-Tool State Sharing

```python
class CrossToolStateManager:
    """Cross-tool state manager"""
    
    @staticmethod
    def share_search_results(
        search_results: List[Dict],
        tool_context: ToolContext
    ) -> None:
        """Share search results for other tools to use"""
        
        # Store search results
        tool_context.state["shared_search_results"] = {
            "results": search_results,
            "timestamp": datetime.now().isoformat(),
            "result_count": len(search_results)
        }
        
        # Build result index for easy querying by other tools
        results_index = {}
        for i, result in enumerate(search_results):
            # Index by title and domain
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
        """Get shared search results"""
        
        shared_data = tool_context.state.get("shared_search_results")
        if not shared_data:
            return []
        
        results = shared_data["results"]
        
        if filter_domain:
            # Filter results by domain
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
        """Share analysis context"""
        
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
        """Get analysis context"""
        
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
        """Create workflow checkpoint"""
        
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
        """Get workflow progress"""
        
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

# Example using cross-tool state management
def search_and_analyze_tool(
    query: str,
    analysis_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Search and analyze tool (demonstrating cross-tool state usage)"""
    
    # Check if there are reusable search results
    existing_results = CrossToolStateManager.get_shared_search_results(tool_context)
    
    if existing_results:
        logger.info("Using existing search results")
        search_results = existing_results
    else:
        # Perform new search
        search_results = perform_web_search(query)
        
        # Share search results
        CrossToolStateManager.share_search_results(search_results, tool_context)
    
    # Create workflow checkpoint
    CrossToolStateManager.create_workflow_checkpoint(
        "search_and_analyze",
        "search_completed",
        {"query": query, "results_count": len(search_results)},
        tool_context
    )
    
    # Perform analysis
    analysis_result = analyze_search_results(search_results, analysis_type)
    
    # Share analysis context
    CrossToolStateManager.share_analysis_context(
        analysis_type,
        analysis_result,
        tool_context
    )
    
    # Complete workflow checkpoint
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

## 🛡️ Error Handling Strategies

### Layered Error Handling

```python
import traceback
from enum import Enum
from typing import Union, Callable, Any
from functools import wraps

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"          # Recoverable warning
    MEDIUM = "medium"    # Attention needed error
    HIGH = "high"        # Serious error
    CRITICAL = "critical" # System-level error

class ADKError(Exception):
    """ADK base error class"""
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.MEDIUM, details: Dict = None):
        self.message = message
        self.severity = severity
        self.details = details or {}
        super().__init__(message)

class ValidationError(ADKError):
    """Input validation error"""
    def __init__(self, message: str, field: str = None, value: Any = None):
        details = {"field": field, "value": str(value) if value is not None else None}
        super().__init__(message, ErrorSeverity.MEDIUM, details)

class ExternalServiceError(ADKError):
    """External service error"""
    def __init__(self, service_name: str, message: str, status_code: int = None):
        details = {"service": service_name, "status_code": status_code}
        super().__init__(f"{service_name} service error: {message}", ErrorSeverity.HIGH, details)

class RateLimitError(ADKError):
    """Rate limit error"""
    def __init__(self, resource: str, retry_after: int = None):
        details = {"resource": resource, "retry_after": retry_after}
        super().__init__(f"Rate limit reached for {resource}", ErrorSeverity.MEDIUM, details)

class SecurityError(ADKError):
    """Security-related error"""
    def __init__(self, message: str, action: str = None):
        details = {"action": action}
        super().__init__(message, ErrorSeverity.CRITICAL, details)

def error_handler(
    fallback_response: Callable = None,
    log_errors: bool = True,
    reraise_critical: bool = True
):
    """Error handling decorator"""
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            
            except ValidationError as e:
                if log_errors:
                    logger.warning(f"Validation error in {func.__name__}: {e.message}")
                
                return {
                    "status": "validation_error",
                    "error": e.message,
                    "field": e.details.get("field"),
                    "severity": e.severity.value
                }
            
            except RateLimitError as e:
                if log_errors:
                    logger.warning(f"Rate limit in {func.__name__}: {e.message}")
                
                return {
                    "status": "rate_limited", 
                    "error": e.message,
                    "retry_after": e.details.get("retry_after"),
                    "severity": e.severity.value
                }
            
            except ExternalServiceError as e:
                if log_errors:
                    logger.error(f"External service error in {func.__name__}: {e.message}")
                
                if fallback_response:
                    return fallback_response(*args, **kwargs)
                
                return {
                    "status": "service_error",
                    "error": "External service temporarily unavailable",
                    "service": e.details.get("service"),
                    "severity": e.severity.value
                }
            
            except SecurityError as e:
                if log_errors:
                    logger.critical(f"Security error in {func.__name__}: {e.message}")
                
                if reraise_critical:
                    raise
                
                return {
                    "status": "security_error",
                    "error": "Security check failed",
                    "severity": e.severity.value
                }
            
            except Exception as e:
                if log_errors:
                    logger.error(f"Unhandled error in {func.__name__}: {str(e)}")
                    logger.error(traceback.format_exc())
                
                if fallback_response:
                    return fallback_response(*args, **kwargs)
                
                return {
                    "status": "internal_error",
                    "error": "Internal error occurred, please try again later",
                    "severity": ErrorSeverity.HIGH.value
                }
        
        return wrapper
    return decorator

# Input validator
class InputValidator:
    """Enhanced input validator"""
    
    @staticmethod
    def validate_string(
        value: Any,
        field_name: str,
        min_length: int = 1,
        max_length: int = 1000,
        pattern: str = None,
        required: bool = True
    ) -> str:
        """Validate string input"""
        
        if value is None or value == "":
            if required:
                raise ValidationError(f"{field_name} is required", field_name, value)
            return ""
        
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} must be a string", field_name, value)
        
        cleaned_value = value.strip()
        
        if len(cleaned_value) < min_length:
            raise ValidationError(
                f"{field_name} must be at least {min_length} characters",
                field_name,
                cleaned_value
            )
        
        if len(cleaned_value) > max_length:
            raise ValidationError(
                f"{field_name} cannot exceed {max_length} characters",
                field_name,
                cleaned_value
            )
        
        # Security check: remove potentially dangerous characters
        import re
        dangerous_patterns = [
            r'<script[^>]*>.*?</script>',  # XSS
            r'javascript:',                # Javascript URLs
            r'on\w+\s*=',                 # Event handlers
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, cleaned_value, re.IGNORECASE):
                raise SecurityError(
                    f"{field_name} contains unsafe content",
                    action="input_validation"
                )
        
        # Custom pattern check
        if pattern:
            if not re.match(pattern, cleaned_value):
                raise ValidationError(
                    f"{field_name} format is incorrect",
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
        """Validate integer input"""
        
        if value is None:
            if required:
                raise ValidationError(f"{field_name} is required", field_name, value)
            return 0
        
        try:
            int_value = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be an integer", field_name, value)
        
        if min_value is not None and int_value < min_value:
            raise ValidationError(
                f"{field_name} cannot be less than {min_value}",
                field_name,
                int_value
            )
        
        if max_value is not None and int_value > max_value:
            raise ValidationError(
                f"{field_name} cannot be greater than {max_value}",
                field_name,
                int_value
            )
        
        return int_value
    
    @staticmethod
    def validate_email(value: Any, field_name: str, required: bool = True) -> str:
        """Validate email address"""
        
        email = InputValidator.validate_string(value, field_name, required=required)
        
        if email:
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                raise ValidationError(f"{field_name} is not a valid email address", field_name, email)
        
        return email

# Tool example with error handling
@error_handler(
    fallback_response=lambda *args, **kwargs: {
        "status": "fallback",
        "message": "Using fallback processing method"
    },
    log_errors=True
)
def robust_customer_search(
    search_term: str,
    search_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Customer search tool with robust error handling"""
    
    # Input validation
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
    
    # Check rate limit
    last_search_time = tool_context.state.get("last_customer_search", 0)
    if time.time() - last_search_time < 2:  # 2-second interval
        raise RateLimitError("customer_search", retry_after=2)
    
    # Perform search
    try:
        # Simulate external API call
        search_results = external_customer_api.search(search_term, search_type)
        
        # Update state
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
            raise ExternalServiceError("customer_api", "Server internal error", e.response.status_code)
        else:
            raise ExternalServiceError("customer_api", "API request failed", e.response.status_code)
    
    except requests.exceptions.Timeout:
        raise ExternalServiceError("customer_api", "Request timeout")
    
    except requests.exceptions.ConnectionError:
        raise ExternalServiceError("customer_api", "Connection failed")

# Error recovery mechanism
class ErrorRecoveryManager:
    """Error recovery manager"""
    
    @staticmethod
    def create_fallback_response(
        operation: str,
        error: Exception,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create fallback response"""
        
        context = context or {}
        
        fallback_responses = {
            "search": {
                "status": "partial_success",
                "message": "Search service temporarily unavailable, showing cached results",
                "data": context.get("cached_results", [])
            },
            "email": {
                "status": "deferred",
                "message": "Email added to send queue, will be processed later",
                "ticket_id": f"email_{int(time.time())}"
            },
            "analysis": {
                "status": "simplified",
                "message": "Providing simplified analysis results",
                "data": context.get("basic_analysis", {})
            }
        }
        
        return fallback_responses.get(operation, {
            "status": "error",
            "message": "Operation temporarily unavailable, please try again later"
        })
    
    @staticmethod
    def should_retry(error: Exception, attempt: int, max_attempts: int = 3) -> bool:
        """Determine if retry should be attempted"""
        
        if attempt >= max_attempts:
            return False
        
        # Non-retryable error types
        non_retryable = (ValidationError, SecurityError)
        if isinstance(error, non_retryable):
            return False
        
        # External service errors can be retried
        if isinstance(error, ExternalServiceError):
            return True
        
        # Rate limit errors can be retried (but need to wait)
        if isinstance(error, RateLimitError):
            return True
        
        return False
    
    @staticmethod
    def calculate_retry_delay(attempt: int, base_delay: float = 1.0) -> float:
        """Calculate retry delay (exponential backoff)"""
        return base_delay * (2 ** (attempt - 1))

def retry_with_recovery(
    max_attempts: int = 3,
    fallback_operation: str = None
):
    """Retry and recovery decorator"""
    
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
                        logger.warning(f"Attempt {attempt} failed, retrying in {delay} seconds: {str(e)}")
                        time.sleep(delay)
            
            # All retries failed, use fallback mechanism
            if fallback_operation:
                context = kwargs.get("tool_context", {})
                return ErrorRecoveryManager.create_fallback_response(
                    fallback_operation,
                    last_error,
                    getattr(context, 'state', {}) if hasattr(context, 'state') else {}
                )
            
            # Re-raise the last error
            raise last_error
        
        return wrapper
    return decorator

# Tool example using retry and recovery
@retry_with_recovery(max_attempts=3, fallback_operation="search")
@error_handler(log_errors=True)
def resilient_web_search(
    query: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Resilient web search tool"""
    
    # Input validation
    query = InputValidator.validate_string(query, "query", max_length=200)
    
    # Attempt search
    search_results = external_search_service.search(query)
    
    # Cache results
    tool_context.state["cached_search_results"] = search_results
    tool_context.state["last_successful_search"] = time.time()
    
    return {
        "status": "success",
        "results": search_results,
        "query": query
    }
```

This programming pattern guide provides practical ADK programming techniques, including complete callback mechanisms, state management, and error handling strategies. Developers can directly use these patterns to build robust and reliable ADK applications.