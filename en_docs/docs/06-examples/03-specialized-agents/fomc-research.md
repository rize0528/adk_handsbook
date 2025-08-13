# FOMC Research Agent Complete Implementation Guide

> Federal Open Market Committee Policy Analysis and Financial Market Research System

## 📑 Table of Contents

1. [Agent Overview](#-agent-overview)
2. [Architecture Design](#-architecture-design)
3. [Core Component Implementation](#-core-component-implementation)
4. [Tool Development Details](#-tool-development-details)
5. [Complete Implementation Process](#-complete-implementation-process)
6. [Advanced Features](#-advanced-features)
7. [Deployment & Optimization](#-deployment--optimization)

---

## 🎯 Agent Overview

### Key Features
- **📊 FOMC Policy Analysis**: Automatically parse meeting minutes, policy statements, and economic projections
- **📈 Market Impact Assessment**: Analyze potential impact of policy decisions on financial markets
- **🔍 Historical Comparison**: Comparative analysis with past policies under similar economic conditions
- **📋 Investment Recommendation Generation**: Investment strategy recommendations based on policy analysis
- **⚡ Real-time Monitoring**: Monitor Fed officials' speeches and policy developments

### Technology Stack
- **Data Sources**: Fed website, BigQuery financial data, market futures data
- **Analysis Engine**: Natural Language Processing, time series analysis
- **Document Processing**: PDF parsing, text comparison, semantic analysis
- **Models**: Gemini Pro for analysis, Gemini Flash for real-time processing
- **Deployment**: Vertex AI Agent Engines, Google Cloud Functions

### Complexity Metrics
- **Development Time**: 3-5 weeks
- **Skill Requirements**: ⭐⭐⭐⭐ (Advanced)
- **Maintenance Difficulty**: ⭐⭐⭐⭐ (High)

---

## 🏗️ Architecture Design

### System Architecture Diagram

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

### Core Architecture Patterns

#### 1. Main Coordinator Design
```python
# fomc_research/core/coordinator.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_fomc_coordinator() -> Agent:
    """Create FOMC research coordinator"""
    
    return Agent(
        name="fomc_research_coordinator",
        model="gemini-pro",
        description="Federal Open Market Committee policy research and analysis coordinator",
        instruction="""
        You are a FOMC (Federal Open Market Committee) research expert responsible for:
        
        # Core Responsibilities
        1. Collect and analyze FOMC meeting materials
        2. Assess monetary policy impact on markets
        3. Compare current policy with historical situations
        4. Generate investment strategy recommendations
        
        # Analysis Dimensions
        - **Policy Stance**: Hawkish/dovish sentiment analysis
        - **Economic Data**: Employment, inflation, GDP trends
        - **Market Reaction**: Interest rate futures, bond and equity performance
        - **Forward Guidance**: Future policy path predictions
        
        # Analysis Workflow
        1. Data Collection: Latest FOMC statements, minutes, economic projections
        2. Policy Analysis: Compare with previous statements, identify key changes
        3. Market Impact: Assess impact on bonds, stocks, currencies
        4. Investment Recommendations: Specific investment strategies based on analysis
        
        Available specialized agents:
        - data_collector: Collect Fed materials and market data
        - policy_analyzer: Deep policy analysis and comparison
        - market_impact_assessor: Market impact assessment
        - report_generator: Generate research reports
        
        Always provide data-supported objective analysis and avoid subjective speculation.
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
    """Orchestrate FOMC research workflow"""
    
    try:
        workflow_context = {
            "request": research_request,
            "scope": analysis_scope,
            "stage_results": {},
            "data_sources": [],
            "analysis_artifacts": []
        }
        
        # Stage 1: Data Collection
        logger.info("Starting data collection stage")
        collection_result = delegate_to_data_collector(
            research_request, workflow_context, tool_context
        )
        workflow_context["stage_results"]["data_collection"] = collection_result
        
        if collection_result["status"] != "success":
            return handle_workflow_failure("data_collection", collection_result)
        
        # Stage 2: Policy Analysis
        logger.info("Starting policy analysis stage")
        analysis_result = delegate_to_policy_analyzer(
            collection_result["data"], workflow_context, tool_context
        )
        workflow_context["stage_results"]["policy_analysis"] = analysis_result
        
        # Stage 3: Market Impact Assessment
        logger.info("Starting market impact assessment")
        impact_result = delegate_to_market_assessor(
            analysis_result, workflow_context, tool_context
        )
        workflow_context["stage_results"]["market_impact"] = impact_result
        
        # Stage 4: Report Generation
        logger.info("Starting report generation")
        report_result = delegate_to_report_generator(
            workflow_context["stage_results"], tool_context
        )
        workflow_context["stage_results"]["final_report"] = report_result
        
        # Integrate final results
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
        
        # Store research results
        store_research_session(final_result, tool_context.state)
        
        return final_result
        
    except Exception as e:
        logger.error(f"FOMC research workflow failed: {e}")
        return {
            "status": "workflow_error",
            "error": str(e),
            "partial_results": workflow_context.get("stage_results", {})
        }
```

#### 2. Workflow State Management
```python
# fomc_research/core/workflow.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

@dataclass
class FomcResearchSession:
    """FOMC research session state"""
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
    """Workflow state manager"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.session_key = "fomc_research_session"
    
    def initialize_session(
        self, 
        research_request: str
    ) -> FomcResearchSession:
        """Initialize research session"""
        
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
        """Get current session"""
        session_data = self.context.state.get(self.session_key)
        if session_data:
            return FomcResearchSession.from_dict(session_data)
        return None
    
    def save_session(self, session: FomcResearchSession):
        """Save session state"""
        self.context.state[self.session_key] = session.to_dict()
    
    def update_stage(self, stage: str, result: Dict[str, Any]):
        """Update stage results"""
        session = self.get_session()
        if session:
            session.current_stage = stage
            session.stage_results[stage] = result
            self.save_session(session)
    
    def add_artifact(self, artifact: Dict[str, Any]):
        """Add analysis artifact"""
        session = self.get_session()
        if session:
            session.data_artifacts.append(artifact)
            self.save_session(session)
```

---

## 🧩 Core Component Implementation

### 1. Data Collection Agent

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
    """Create data collection specialized agent"""
    
    return Agent(
        name="fomc_data_collector",
        model="gemini-flash",
        description="Specialized in collecting FOMC-related data and documents",
        instruction="""
        You are a FOMC data collection expert responsible for:
        
        # Data Collection Scope
        1. FOMC Meeting Statements
        2. Meeting Minutes
        3. Summary of Economic Projections
        4. Fed Officials' Speech Transcripts
        5. Market Data (interest rate futures, economic indicators)
        
        # Data Processing Principles
        - Ensure authoritative and timely data sources
        - Standardize data formats for subsequent analysis
        - Preserve integrity of original data
        - Record data collection time and sources
        
        # Quality Control
        - Verify PDF document integrity
        - Check web scraping accuracy
        - Ensure time series data continuity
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
    """Scrape Fed website content"""
    
    try:
        fed_base_url = "https://www.federalreserve.gov"
        scraped_data = {}
        
        for page_type in target_pages:
            logger.info(f"Scraping {page_type} pages")
            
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
        
        # Data quality validation
        quality_report = validate_scraped_data(scraped_data)
        
        # Store in state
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
        logger.error(f"Website scraping failed: {e}")
        return {
            "status": "error",
            "error": f"Scraping failed: {str(e)}"
        }

def scrape_fomc_statements(
    base_url: str, 
    date_range: Dict[str, str]
) -> List[Dict[str, Any]]:
    """Scrape FOMC meeting statements"""
    
    statements = []
    
    try:
        # Build query parameters
        params = {
            "widget": "pressreleases",
            "topic": "monetary-policy",
            "from": date_range.get("start_date"),
            "to": date_range.get("end_date")
        }
        
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Parse statement list
        statement_links = soup.find_all('a', href=re.compile(r'/newsevents/pressreleases/'))
        
        for link in statement_links:
            if 'fomc' in link.get('href', '').lower():
                statement_url = f"https://www.federalreserve.gov{link['href']}"
                statement_data = extract_statement_content(statement_url)
                
                if statement_data:
                    statements.append(statement_data)
        
        return statements
        
    except Exception as e:
        logger.error(f"FOMC statement scraping failed: {e}")
        return []

def extract_statement_content(url: str) -> Optional[Dict[str, Any]]:
    """Extract statement content"""
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title_elem = soup.find('h1') or soup.find('title')
        title = title_elem.get_text().strip() if title_elem else ""
        
        # Extract publication date
        date_elem = soup.find('time') or soup.find(class_=re.compile(r'date'))
        date_str = date_elem.get_text().strip() if date_elem else ""
        
        # Extract main content
        content_elem = soup.find('div', class_=re.compile(r'content|article'))
        if not content_elem:
            content_elem = soup.find('main') or soup.body
        
        content = content_elem.get_text().strip() if content_elem else ""
        
        # Parse key information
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
        logger.error(f"Statement content extraction failed {url}: {e}")
        return None

def download_fomc_documents(
    document_types: List[str],
    date_range: Dict[str, str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Download FOMC documents"""
    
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
        
        # Process PDF documents
        processed_docs = {}
        for doc_type, docs in downloaded_docs.items():
            processed_docs[doc_type] = []
            
            for doc in docs:
                if doc.get("file_path") and doc["file_path"].endswith('.pdf'):
                    pdf_content = parse_pdf_content(doc["file_path"])
                    doc["parsed_content"] = pdf_content
                
                processed_docs[doc_type].append(doc)
        
        # Store document information
        store_document_metadata(processed_docs, tool_context.state)
        
        return {
            "status": "success",
            "documents": processed_docs,
            "document_count": sum([len(docs) for docs in processed_docs.values()])
        }
        
    except Exception as e:
        logger.error(f"Document download failed: {e}")
        return {
            "status": "error",
            "error": f"Document download failed: {str(e)}"
        }

def fetch_market_data(
    data_types: List[str],
    date_range: Dict[str, str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Fetch market data"""
    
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
            
            # Execute query
            query_result = client.query(query).result()
            data_rows = [dict(row) for row in query_result]
            market_data[data_type] = data_rows
        
        # Store market data
        store_market_data(market_data, tool_context.state)
        
        return {
            "status": "success",
            "market_data": market_data,
            "data_points": sum([len(data) for data in market_data.values()])
        }
        
    except Exception as e:
        logger.error(f"Market data fetch failed: {e}")
        return {
            "status": "error",
            "error": f"Market data fetch failed: {str(e)}"
        }
```

### 2. Policy Analysis Agent

```python
# fomc_research/agents/policy_analyzer.py
import difflib
from typing import Dict, List, Any, Optional
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from textstat import flesch_reading_ease
import re

def create_policy_analyzer() -> Agent:
    """Create policy analysis specialized agent"""
    
    return Agent(
        name="fomc_policy_analyzer",
        model="gemini-pro",
        description="Specialized in analyzing FOMC policy stance and changes",
        instruction="""
        You are a FOMC policy analysis expert responsible for:
        
        # Analysis Focus
        1. Policy Stance Changes: Compare key differences in statement texts
        2. Tone Analysis: Identify hawkish/dovish tendencies
        3. Forward Guidance: Interpret future policy path implications
        4. Economic Assessment: Analyze changes in economic condition judgments
        
        # Analysis Methods
        - Text Difference Analysis: Sentence-by-sentence policy statement comparison
        - Semantic Sentiment Analysis: Quantify policy tone
        - Keyword Tracking: Monitor changes in policy keyword usage
        - Historical Pattern Matching: Compare with past similar situations
        
        # Output Standards
        - Objective quantified analysis results
        - Clear policy stance judgments
        - Specific textual evidence support
        - Historical context reference comparisons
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
    """Policy statement comparison tool"""
    
    try:
        # Text preprocessing
        current_clean = preprocess_statement_text(current_statement)
        previous_clean = preprocess_statement_text(previous_statement)
        
        # Generate text differences
        diff_result = generate_text_diff(previous_clean, current_clean)
        
        # Key section comparison
        section_comparison = compare_key_sections(
            current_clean, previous_clean, comparison_focus
        )
        
        # Tone change analysis
        tone_analysis = analyze_tone_changes(current_clean, previous_clean)
        
        # Policy keyword changes
        keyword_changes = track_policy_keywords(current_clean, previous_clean)
        
        # Significance scoring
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
        
        # Store comparison results
        store_comparison_analysis(comparison_result, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "statement_comparison",
            "results": comparison_result
        }
        
    except Exception as e:
        logger.error(f"Policy statement comparison failed: {e}")
        return {
            "status": "error",
            "error": f"Comparison analysis failed: {str(e)}"
        }

def generate_text_diff(previous: str, current: str) -> Dict[str, Any]:
    """Generate text difference analysis"""
    
    # Split by sentences
    previous_sentences = nltk.sent_tokenize(previous)
    current_sentences = nltk.sent_tokenize(current)
    
    # Use difflib for difference comparison
    diff = difflib.unified_diff(
        previous_sentences,
        current_sentences,
        fromfile='previous_statement',
        tofile='current_statement',
        lineterm=''
    )
    
    # Analyze difference types
    additions = []
    deletions = []
    modifications = []
    
    for line in diff:
        if line.startswith('+') and not line.startswith('+++'):
            additions.append(line[1:].strip())
        elif line.startswith('-') and not line.startswith('---'):
            deletions.append(line[1:].strip())
    
    # Identify semantic modifications
    for i, prev_sent in enumerate(previous_sentences):
        for j, curr_sent in enumerate(current_sentences):
            similarity = difflib.SequenceMatcher(None, prev_sent, curr_sent).ratio()
            if 0.3 <= similarity <= 0.8:  # Partially similar, likely modified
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
    """Analyze policy tone"""
    
    try:
        # Sentiment analysis
        sia = SentimentIntensityAnalyzer()
        sentiment_scores = sia.polarity_scores(statement_text)
        
        # Hawkish/dovish keyword analysis
        hawkish_keywords = [
            'inflation', 'tighten', 'raise', 'increase', 'strong', 'robust',
            'overheating', 'concern', 'monitor', 'vigilant'
        ]
        
        dovish_keywords = [
            'accommodation', 'support', 'gradual', 'patient', 'appropriate',
            'careful', 'monitor', 'flexible', 'measured'
        ]
        
        # Count keyword frequency
        text_lower = statement_text.lower()
        hawkish_count = sum([text_lower.count(word) for word in hawkish_keywords])
        dovish_count = sum([text_lower.count(word) for word in dovish_keywords])
        
        # Calculate hawkish/dovish tendency scores
        total_keywords = hawkish_count + dovish_count
        if total_keywords > 0:
            hawkish_ratio = hawkish_count / total_keywords
            dovish_ratio = dovish_count / total_keywords
        else:
            hawkish_ratio = dovish_ratio = 0
        
        # Language complexity analysis
        reading_ease = flesch_reading_ease(statement_text)
        
        # Uncertainty vocabulary analysis
        uncertainty_words = [
            'may', 'might', 'could', 'would', 'likely', 'expect',
            'anticipate', 'project', 'estimate', 'uncertain'
        ]
        uncertainty_count = sum([text_lower.count(word) for word in uncertainty_words])
        
        # Compare with historical tone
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
        
        # Store tone analysis
        store_tone_analysis(tone_analysis, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "policy_tone",
            "results": tone_analysis
        }
        
    except Exception as e:
        logger.error(f"Policy tone analysis failed: {e}")
        return {
            "status": "error",
            "error": f"Tone analysis failed: {str(e)}"
        }

def extract_forward_guidance(
    statement_text: str,
    meeting_minutes: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Extract forward guidance"""
    
    try:
        # Forward guidance key phrases
        guidance_patterns = [
            r'the Committee will.*?(?:\.|;)',
            r'the Committee expects.*?(?:\.|;)',
            r'the Committee anticipates.*?(?:\.|;)',
            r'the Committee intends.*?(?:\.|;)',
            r'going forward.*?(?:\.|;)',
            r'in the coming.*?(?:\.|;)',
            r'future.*?(?:meetings|policy|decisions).*?(?:\.|;)'
        ]
        
        # Extract forward guidance sentences
        guidance_statements = []
        text_combined = f"{statement_text} {meeting_minutes}"
        
        for pattern in guidance_patterns:
            matches = re.findall(pattern, text_combined, re.IGNORECASE | re.DOTALL)
            guidance_statements.extend(matches)
        
        # Categorize forward guidance types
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
        
        # Analyze guidance strength
        guidance_strength = analyze_guidance_strength(guidance_statements)
        
        # Compare with market expectations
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
        
        # Store forward guidance analysis
        store_forward_guidance(forward_guidance, tool_context.state)
        
        return {
            "status": "success",
            "analysis_type": "forward_guidance",
            "results": forward_guidance
        }
        
    except Exception as e:
        logger.error(f"Forward guidance extraction failed: {e}")
        return {
            "status": "error",
            "error": f"Forward guidance analysis failed: {str(e)}"
        }
```

This FOMC Research Agent implementation demonstrates a complete automated workflow for financial policy analysis, including all key components from data collection to in-depth analysis. The system provides comprehensive Federal Reserve policy analysis capabilities with professional-grade data processing and market impact assessment.

The implementation showcases advanced features including:
- Automated Fed website scraping and document processing
- Sophisticated policy statement comparison and tone analysis
- Market data integration from BigQuery
- Forward guidance extraction and interpretation
- Historical pattern matching and context analysis
- Professional research report generation

This agent serves as a powerful tool for financial professionals, researchers, and investment managers who need timely and accurate analysis of Federal Reserve monetary policy decisions and their potential market impacts.