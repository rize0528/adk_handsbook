# Software Bug Assistant Agent Complete Implementation Guide

> Intelligent Software Issue Management and Solution Recommendation System

## 📑 Table of Contents

1. [Agent Overview](#-agent-overview)
2. [Architecture Design](#-architecture-design)
3. [Core Feature Implementation](#-core-feature-implementation)
4. [Database Integration](#-database-integration)
5. [External Service Integration](#-external-service-integration)
6. [Complete Implementation Process](#-complete-implementation-process)
7. [Deployment and Monitoring](#-deployment-and-monitoring)

---

## 🎯 Agent Overview

### Key Features
- **🔍 Intelligent Bug Analysis**: Automatic classification, priority assessment, similar issue retrieval
- **📊 Issue Management**: Complete bug lifecycle management
- **🔗 External Integration**: GitHub Issues, StackOverflow solutions
- **🎯 RAG Retrieval**: Similarity search based on historical issues
- **📈 Statistical Analysis**: Team efficiency and issue trend analysis

### Technology Stack
- **Database**: PostgreSQL (Bug data storage)
- **Retrieval System**: RAG with vector similarity
- **External APIs**: GitHub, StackOverflow, Google Search
- **MCP Tools**: MCP Toolbox integration
- **Frontend Interface**: Web UI for bug management

### Application Scenarios
- Bug management for software development teams
- Issue handling for technical support departments
- Community support for open source projects
- Enterprise IT service desk

---

## 🏗️ Architecture Design

### System Architecture Diagram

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

### Core Data Models

```python
# software_bug_assistant/entities/models.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class BugSeverity(Enum):
    """Bug severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class BugStatus(Enum):
    """Bug status"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    RESOLVED = "resolved"
    CLOSED = "closed"
    DUPLICATE = "duplicate"

class BugCategory(Enum):
    """Bug categories"""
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
    """Bug report data model"""
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    severity: BugSeverity = BugSeverity.MEDIUM
    status: BugStatus = BugStatus.OPEN
    category: BugCategory = BugCategory.BACKEND
    
    # Reporter information
    reporter_name: str = ""
    reporter_email: str = ""
    
    # Technical details
    environment: str = ""
    browser: Optional[str] = None
    os: Optional[str] = None
    version: Optional[str] = None
    
    # Reproduction steps
    steps_to_reproduce: List[str] = None
    expected_behavior: str = ""
    actual_behavior: str = ""
    
    # Additional information
    error_logs: List[str] = None
    screenshots: List[str] = None
    related_files: List[str] = None
    
    # Resolution information
    assigned_to: Optional[str] = None
    resolution: Optional[str] = None
    solution_links: List[str] = None
    
    # Timestamps
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    # Similarity and tags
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
    """Solution suggestion"""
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

## 🧩 Core Feature Implementation

### 1. Main Bug Assistant Agent

```python
# software_bug_assistant/agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from .tools.bug_management import *
from .tools.solution_finder import *
from .tools.external_integration import *
from .prompt import BugAssistantPrompts

def create_bug_assistant_agent() -> Agent:
    """Create Software Bug Assistant Agent"""
    
    return Agent(
        name="software_bug_assistant",
        model="gemini-2.5-flash",
        description="Professional software bug analysis, management and solution recommendation assistant",
        instruction=BugAssistantPrompts.MAIN_SYSTEM_PROMPT,
        tools=[
            # Bug management tools
            create_bug_report,
            update_bug_status,
            search_similar_bugs,
            get_bug_details,
            assign_bug,
            
            # Solution tools
            find_solutions,
            search_stackoverflow,
            search_github_issues,
            analyze_error_logs,
            
            # Analysis tools
            classify_bug,
            assess_priority,
            generate_bug_statistics,
            
            # External integration tools
            sync_with_github,
            update_from_mcp_toolbox,
            search_documentation
        ],
        
        # Callback functions
        before_agent_callback=initialize_bug_session,
        after_tool_callback=log_bug_activity,
    )

def initialize_bug_session(callback_context):
    """Initialize bug management session"""
    
    if "bug_session_initialized" not in callback_context.state:
        # Set session state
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
        
        logger.info("Bug management session initialized")

def log_bug_activity(tool, args, tool_context, tool_response):
    """Log bug activity"""
    
    activity = {
        "tool": tool.name,
        "timestamp": datetime.now().isoformat(),
        "user_role": tool_context.state.get("user_role", "unknown"),
        "success": tool_response.get("status") == "success"
    }
    
    if "activity_log" not in tool_context.state:
        tool_context.state["activity_log"] = []
    
    tool_context.state["activity_log"].append(activity)
    
    # Keep latest 100 records
    if len(tool_context.state["activity_log"]) > 100:
        tool_context.state["activity_log"] = tool_context.state["activity_log"][-100:]
```

### 2. Bug Management Tools

```python
# software_bug_assistant/tools/bug_management.py
from google.adk.tools import ToolContext
from ..database.bug_database import BugDatabase
from ..entities.models import BugReport, BugSeverity, BugStatus, BugCategory
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Initialize database connection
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
    """Create new bug report"""
    
    try:
        # Input validation
        if not title or not title.strip():
            return {
                "status": "error",
                "error": "Bug title cannot be empty"
            }
        
        if not description or not description.strip():
            return {
                "status": "error", 
                "error": "Bug description cannot be empty"
            }
        
        # Convert enum values
        try:
            bug_severity = BugSeverity(severity.lower())
            bug_category = BugCategory(category.lower())
        except ValueError as e:
            return {
                "status": "error",
                "error": f"Invalid severity or category: {e}"
            }
        
        # Create bug report object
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
        
        # Process reproduction steps
        if steps_to_reproduce:
            steps = [step.strip() for step in steps_to_reproduce.split('\n') if step.strip()]
            bug_report.steps_to_reproduce = steps
        
        # Process error logs
        if error_logs:
            logs = [log.strip() for log in error_logs.split('\n') if log.strip()]
            bug_report.error_logs = logs
        
        # Auto classification and priority assessment
        classification_result = auto_classify_bug(bug_report)
        if classification_result["status"] == "success":
            bug_report.category = BugCategory(classification_result["suggested_category"])
            bug_report.tags = classification_result.get("suggested_tags", [])
        
        # Save to database
        bug_id = bug_db.save_bug(bug_report)
        bug_report.id = bug_id
        
        # Search for similar bugs
        similar_bugs = find_similar_bugs_internal(bug_report)
        if similar_bugs:
            bug_report.similarity_scores = {
                bug["id"]: bug["similarity_score"] 
                for bug in similar_bugs[:5]  # Keep only top 5 similar ones
            }
            bug_db.update_bug(bug_report)
        
        # Update session statistics
        tool_context.state["session_statistics"]["bugs_created"] += 1
        
        # Log activity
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
            "message": f"Bug #{bug_id} created successfully"
        }
        
        # If similar bugs found, include in response
        if similar_bugs:
            response["similar_bugs"] = similar_bugs[:3]  # Show top 3
            response["message"] += f", found {len(similar_bugs)} similar issues"
        
        return response
        
    except Exception as e:
        logger.error(f"Failed to create bug report: {e}")
        return {
            "status": "error",
            "error": f"Error occurred while creating bug report: {str(e)}"
        }

def search_similar_bugs(
    query: str,
    max_results: int = 10,
    include_resolved: bool = True,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Search for similar bug reports"""
    
    try:
        if not query or not query.strip():
            return {
                "status": "error",
                "error": "Search query cannot be empty"
            }
        
        # Execute similarity search
        similar_bugs = bug_db.search_similar_bugs(
            query.strip(),
            max_results=max_results,
            include_resolved=include_resolved
        )
        
        # Format results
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
            
            # If resolved, include solution
            if bug["status"] in ["resolved", "closed"] and bug.get("resolution"):
                formatted_bug["resolution_preview"] = bug["resolution"][:150] + "..." if len(bug["resolution"]) > 150 else bug["resolution"]
            
            formatted_results.append(formatted_bug)
        
        # Log search activity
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
        logger.error(f"Failed to search similar bugs: {e}")
        return {
            "status": "error",
            "error": f"Error occurred during search: {str(e)}"
        }

def update_bug_status(
    bug_id: int,
    new_status: str,
    resolution: str = "",
    assigned_to: str = "",
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Update bug status"""
    
    try:
        # Validate bug ID
        bug = bug_db.get_bug_by_id(bug_id)
        if not bug:
            return {
                "status": "error",
                "error": f"Bug #{bug_id} not found"
            }
        
        # Validate status value
        try:
            status_enum = BugStatus(new_status.lower())
        except ValueError:
            valid_statuses = [status.value for status in BugStatus]
            return {
                "status": "error",
                "error": f"Invalid status value. Valid values: {valid_statuses}"
            }
        
        # Update bug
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
            # Update session statistics
            tool_context.state["session_statistics"]["bugs_resolved"] += 1
        
        # Execute update
        success = bug_db.update_bug_fields(bug_id, update_data)
        
        if not success:
            return {
                "status": "error",
                "error": f"Failed to update Bug #{bug_id}"
            }
        
        # Log activity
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
        
        # Get updated bug information
        updated_bug = bug_db.get_bug_by_id(bug_id)
        
        return {
            "status": "success",
            "bug_id": bug_id,
            "old_status": bug.status.value,
            "new_status": updated_bug.status.value,
            "updated_fields": list(update_data.keys()),
            "message": f"Bug #{bug_id} status updated to {updated_bug.status.value}"
        }
        
    except Exception as e:
        logger.error(f"Failed to update bug status: {e}")
        return {
            "status": "error",
            "error": f"Error occurred while updating bug status: {str(e)}"
        }

def get_bug_details(
    bug_id: int,
    include_similar: bool = True,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Get bug details"""
    
    try:
        bug = bug_db.get_bug_by_id(bug_id)
        
        if not bug:
            return {
                "status": "error",
                "error": f"Bug #{bug_id} not found"
            }
        
        # Format bug information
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
        
        # If needed, include similar bugs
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
        logger.error(f"Failed to get bug details: {e}")
        return {
            "status": "error",
            "error": f"Error occurred while getting bug details: {str(e)}"
        }

def classify_bug(
    title: str,
    description: str,
    error_logs: str = "",
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Intelligent bug classification tool"""
    
    try:
        # Build classification prompt
        classification_input = f"""
        Bug Title: {title}
        
        Bug Description: {description}
        
        Error Logs: {error_logs if error_logs else "None"}
        """
        
        # Use LLM for classification
        from google.genai import GenerativeModel
        model = GenerativeModel("gemini-flash")
        
        classification_prompt = f"""
        Please analyze the following bug report and classify it:
        
        {classification_input}
        
        Please provide the following classification results:
        1. Category: frontend, backend, database, api, security, performance, ui_ux, integration
        2. Severity: critical, high, medium, low
        3. Tags: relevant technical tags (maximum 5)
        4. Confidence: 0.0-1.0
        
        Please respond in JSON format:
        {{
          "category": "category",
          "severity": "severity", 
          "tags": ["tag1", "tag2"],
          "confidence": 0.8,
          "reasoning": "classification reasoning"
        }}
        """
        
        response = model.generate_content(classification_prompt)
        
        # Parse JSON response
        import json
        try:
            classification_result = json.loads(response.text)
        except json.JSONDecodeError:
            # Fallback simple classification logic
            classification_result = simple_rule_based_classification(
                title, description, error_logs
            )
        
        # Validate classification result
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
        logger.error(f"Bug classification failed: {e}")
        # Use fallback classification
        fallback_result = simple_rule_based_classification(title, description, error_logs)
        return {
            "status": "partial_success",
            "classification": fallback_result,
            "message": "Using fallback classification logic",
            "error": str(e)
        }

# Helper functions
def auto_classify_bug(bug_report: BugReport) -> Dict[str, Any]:
    """Auto classify bug report"""
    
    classification_text = f"{bug_report.title} {bug_report.description}"
    if bug_report.error_logs:
        classification_text += " " + " ".join(bug_report.error_logs)
    
    return classify_bug(
        bug_report.title,
        bug_report.description,
        " ".join(bug_report.error_logs) if bug_report.error_logs else "",
        None  # tool_context not needed here
    )

def find_similar_bugs_internal(bug_report: BugReport) -> List[Dict[str, Any]]:
    """Internal similarity search"""
    
    query_text = f"{bug_report.title} {bug_report.description}"
    return bug_db.search_similar_bugs(query_text, max_results=10)

def log_bug_activity_to_state(
    activity_type: str,
    activity_data: Dict[str, Any],
    state: Dict[str, Any]
) -> None:
    """Log bug activity to session state"""
    
    if "bug_activities" not in state:
        state["bug_activities"] = []
    
    activity = {
        "type": activity_type,
        "data": activity_data,
        "timestamp": datetime.now().isoformat()
    }
    
    state["bug_activities"].append(activity)
    
    # Keep latest 50 activity records
    if len(state["bug_activities"]) > 50:
        state["bug_activities"] = state["bug_activities"][-50:]
```

### 3. Solution Search Tools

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
    """Comprehensive solution search tool"""
    
    try:
        if not bug_description.strip():
            return {
                "status": "error",
                "error": "Bug description cannot be empty"
            }
        
        all_suggestions = []
        search_sources = []
        
        # 1. Search internal solutions (resolved similar bugs)
        internal_solutions = search_internal_solutions(
            bug_description, error_message, technology_stack
        )
        all_suggestions.extend(internal_solutions)
        search_sources.append("internal")
        
        # 2. Search StackOverflow
        try:
            stackoverflow_solutions = search_stackoverflow_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(stackoverflow_solutions)
            search_sources.append("stackoverflow")
        except Exception as e:
            logger.warning(f"StackOverflow search failed: {e}")
        
        # 3. Search GitHub Issues
        try:
            github_solutions = search_github_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(github_solutions)
            search_sources.append("github")
        except Exception as e:
            logger.warning(f"GitHub search failed: {e}")
        
        # 4. Search documentation and knowledge base
        try:
            documentation_solutions = search_documentation_solutions(
                bug_description, error_message, technology_stack
            )
            all_suggestions.extend(documentation_solutions)
            search_sources.append("documentation")
        except Exception as e:
            logger.warning(f"Documentation search failed: {e}")
        
        # Sort by confidence score and limit quantity
        all_suggestions.sort(key=lambda x: x.confidence_score, reverse=True)
        top_suggestions = all_suggestions[:max_suggestions]
        
        # Update session statistics
        if top_suggestions:
            tool_context.state["session_statistics"]["solutions_found"] += len(top_suggestions)
        
        # Log search activity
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
        logger.error(f"Solution search failed: {e}")
        return {
            "status": "error",
            "error": f"Error occurred while searching for solutions: {str(e)}"
        }

def search_stackoverflow_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = "",
    max_results: int = 3
) -> List[SolutionSuggestion]:
    """Search StackOverflow solutions"""
    
    solutions = []
    
    try:
        # Build search query
        search_terms = []
        if error_message:
            # Extract key error information
            error_keywords = extract_error_keywords(error_message)
            search_terms.extend(error_keywords)
        
        # Extract keywords from description
        description_keywords = extract_technical_keywords(bug_description)
        search_terms.extend(description_keywords)
        
        if technology_stack:
            tech_keywords = technology_stack.split()
            search_terms.extend(tech_keywords)
        
        # Deduplicate and limit search terms
        unique_terms = list(set(search_terms))[:8]
        query = " ".join(unique_terms)
        
        # StackOverflow API search
        stackoverflow_api_url = "https://api.stackexchange.com/2.3/search/advanced"
        params = {
            "q": query,
            "order": "desc",
            "sort": "relevance",
            "accepted": "True",  # Only search questions with accepted answers
            "site": "stackoverflow",
            "pagesize": max_results,
            "filter": "!*Mg4PjfNnqpqRS8(T"  # Include answer content
        }
        
        response = requests.get(stackoverflow_api_url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        for item in data.get("items", []):
            # Calculate relevance score
            relevance_score = calculate_stackoverflow_relevance(
                item, bug_description, error_message
            )
            
            if relevance_score > 0.3:  # Only keep highly relevant results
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
        logger.error(f"StackOverflow search error: {e}")
    
    return solutions

def search_github_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = "",
    max_results: int = 2
) -> List[SolutionSuggestion]:
    """Search GitHub Issues solutions"""
    
    solutions = []
    
    try:
        # GitHub Search API
        github_api_url = "https://api.github.com/search/issues"
        
        # Build search query
        search_query_parts = []
        
        if error_message:
            # Extract error keywords
            error_keywords = extract_error_keywords(error_message)
            for keyword in error_keywords[:3]:  # Maximum 3 keywords
                search_query_parts.append(f'"{keyword}"')
        
        # Add technology stack related terms
        if technology_stack:
            tech_terms = technology_stack.split()[:2]  # Maximum 2 tech terms
            search_query_parts.extend(tech_terms)
        
        # Limit to closed issues (indicating resolution)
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
        
        # If GitHub token exists, add authentication
        github_token = os.getenv("GITHUB_TOKEN")
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        response = requests.get(github_api_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        for item in data.get("items", []):
            # Check if issue has resolution labels or comments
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
        logger.error(f"GitHub search error: {e}")
    
    return solutions

def search_internal_solutions(
    bug_description: str,
    error_message: str = "",
    technology_stack: str = ""
) -> List[SolutionSuggestion]:
    """Search internal resolved similar issues"""
    
    solutions = []
    
    try:
        # Search resolved similar bugs
        query_text = f"{bug_description} {error_message}"
        
        similar_resolved_bugs = bug_db.search_similar_bugs(
            query_text,
            max_results=5,
            include_resolved=True,
            only_resolved=True  # Only search resolved ones
        )
        
        for bug in similar_resolved_bugs:
            if bug.get("resolution") and bug["similarity_score"] > 0.5:
                solution = SolutionSuggestion(
                    source="internal",
                    title=f"Bug #{bug['id']}: {bug['title']}",
                    description=bug["resolution"],
                    url=f"/bug/{bug['id']}",  # Internal link
                    confidence_score=bug["similarity_score"],
                    tags=bug.get("tags", [])
                )
                solutions.append(solution)
        
    except Exception as e:
        logger.error(f"Internal solution search error: {e}")
    
    return solutions

# Helper functions
def extract_error_keywords(error_message: str) -> List[str]:
    """Extract keywords from error message"""
    
    keywords = []
    
    # Common error patterns
    error_patterns = [
        r'(\w+Error|\w+Exception)',  # Error types
        r'(\w+)\s+is\s+not\s+defined',  # Undefined errors
        r'Cannot\s+(\w+)',  # Cannot errors
        r'Failed\s+to\s+(\w+)',  # Failed errors
        r'(\w+)\s+not\s+found',  # Not found errors
    ]
    
    for pattern in error_patterns:
        matches = re.findall(pattern, error_message, re.IGNORECASE)
        keywords.extend([match if isinstance(match, str) else match[0] for match in matches])
    
    # Extract technology-related words
    tech_words = re.findall(r'\b[A-Z][a-z]*[A-Z][a-zA-Z]*\b', error_message)  # CamelCase words
    keywords.extend(tech_words)
    
    return list(set(keywords))

def extract_technical_keywords(description: str) -> List[str]:
    """Extract technical keywords from description"""
    
    # Common technical word patterns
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
    """Calculate StackOverflow result relevance score"""
    
    score = 0.0
    
    # Based on score
    if item.get("score", 0) > 0:
        score += min(item["score"] * 0.1, 0.3)
    
    # Based on accepted answer
    if item.get("is_answered", False):
        score += 0.2
    
    if item.get("accepted_answer_id"):
        score += 0.3
    
    # Based on tag matching
    item_tags = item.get("tags", [])
    description_lower = bug_description.lower()
    
    for tag in item_tags:
        if tag.lower() in description_lower:
            score += 0.1
    
    # Based on title similarity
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
    """Calculate GitHub Issues relevance score"""
    
    score = 0.0
    
    # Based on closed status (resolved)
    if item.get("state") == "closed":
        score += 0.3
    
    # Based on comment count (indicates activity level)
    comments = item.get("comments", 0)
    if comments > 0:
        score += min(comments * 0.05, 0.2)
    
    # Based on title similarity
    title_similarity = calculate_text_similarity(
        item.get("title", ""),
        bug_description
    )
    score += title_similarity * 0.5
    
    return min(score, 1.0)

def calculate_text_similarity(text1: str, text2: str) -> float:
    """Calculate similarity between two texts (simplified version)"""
    
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0

def is_github_issue_resolved(item: Dict) -> bool:
    """Check if GitHub Issue is resolved"""
    
    # Check status
    if item.get("state") == "closed":
        # Check if labels contain resolution-related labels
        labels = item.get("labels", [])
        resolved_labels = ["resolved", "fixed", "completed", "done"]
        
        for label in labels:
            if any(resolved_word in label.get("name", "").lower() for resolved_word in resolved_labels):
                return True
        
        # If no special labels but closed, also consider as resolved
        return True
    
    return False
```

This Software Bug Assistant Agent demonstrates a complete enterprise-level bug management system that integrates database storage, intelligent analysis, external service integration, and multiple other complex features. Next, I'll continue completing the implementation guides for other professional agents.