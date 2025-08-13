# Personalized Shopping Agent Complete Implementation Guide

> Intelligent Personal Shopping Assistant with Recommendation System

## 📑 Table of Contents

1. [Agent Overview](#-agent-overview)
2. [Architecture Design](#-architecture-design)
3. [Core Component Implementation](#-core-component-implementation)
4. [Tool Development Details](#-tool-development-details)
5. [Complete Implementation Process](#-complete-implementation-process)
6. [Advanced Features](#-advanced-features)
7. [Deployment and Optimization](#-deployment-and-optimization)

---

## 🎯 Agent Overview

### Feature Highlights
- **🛍️ Personalized Recommendations**: Product recommendations based on user behavior and preferences
- **💰 Price Tracking**: Multi-platform price comparison and price drop alerts
- **📦 Order Management**: Order tracking and returns/exchanges assistance
- **🔍 Intelligent Search**: Natural language product search and filtering
- **📊 Shopping Analytics**: Spending habit analysis and budget management

### Technology Stack
- **E-commerce APIs**: Amazon, eBay, Shopify API integration
- **Recommendation Algorithms**: Collaborative filtering, content-based recommendations, deep learning
- **Price Monitoring**: Web scraping, price history tracking
- **Models**: Gemini Pro for analysis, Gemini Flash for real-time responses
- **Deployment**: Vertex AI Agent Engines, Cloud Functions

### Complexity Metrics
- **Development Time**: 3-4 weeks
- **Skill Requirements**: ⭐⭐⭐ (Intermediate-Advanced)
- **Maintenance Difficulty**: ⭐⭐⭐ (Intermediate-Advanced)

---

## 🏗️ Architecture Design

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Personalized Shopping System"
        A[Main Shopping Agent] --> B[Product Discovery Agent]
        A --> C[Price Comparison Agent]
        A --> D[Recommendation Engine Agent]
        A --> E[Order Management Agent]
        
        B --> F[Product Search Tool]
        B --> G[Category Filter Tool]
        B --> H[Inventory Check Tool]
        
        C --> I[Price Tracker Tool]
        C --> J[Deal Finder Tool]
        C --> K[Price History Tool]
        
        D --> L[Collaborative Filtering Tool]
        D --> M[Content-Based Filter]
        D --> N[Trend Analysis Tool]
        
        E --> O[Order Tracking Tool]
        E --> P[Return Manager Tool]
        E --> Q[Review Collector Tool]
    end
    
    subgraph "External Services"
        R[E-commerce APIs]
        S[Product Databases]
        T[Payment Gateways]
        U[Shipping Services]
    end
    
    B -.-> R
    C -.-> S
    E -.-> T
    E -.-> U
```

### Core Architecture Patterns

#### 1. Main Shopping Assistant Design
```python
# personalized_shopping/core/shopping_agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_personalized_shopping_agent() -> Agent:
    """Create personalized shopping assistant"""
    
    return Agent(
        name="personalized_shopping_assistant",
        model="gemini-pro",
        description="Intelligent personalized shopping assistant with recommendation system",
        instruction="""
        You are a personalized shopping assistant specializing in providing:
        
        # Core Services
        1. Personalized product recommendations and search
        2. Multi-platform price comparison and deal discovery
        3. Order tracking and after-sales service assistance
        4. Shopping behavior analysis and budget management
        
        # Service Principles
        - Understand user preferences and provide accurate recommendations
        - Help users save time and money
        - Ensure shopping security and privacy protection
        - Provide objective product review references
        
        # Recommendation Strategy
        - Based on historical purchase behavior
        - Consider seasonal and trend factors
        - Balance price and quality requirements
        - Provide alternative choice suggestions
        
        Available specialized Agents:
        - product_discovery: Product search and discovery
        - price_comparison: Price comparison and tracking
        - recommendation_engine: Personalized recommendation system
        - order_management: Order management and service
        
        Always aim for the optimal user shopping experience, providing thoughtful and professional service.
        """,
        sub_agents=[
            create_product_discovery_agent(),
            create_price_comparison_agent(),
            create_recommendation_engine(),
            create_order_management_agent()
        ],
        tools=[
            personalized_shopping_session,
            generate_shopping_recommendations,
            track_user_preferences,
            analyze_shopping_patterns
        ]
    )

def personalized_shopping_session(
    user_query: str,
    user_profile: Dict[str, Any],
    shopping_context: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Personalized shopping session tool"""
    
    try:
        session_context = {
            "user_id": user_profile.get("user_id"),
            "query": user_query,
            "session_start": datetime.now(),
            "shopping_intent": {},
            "search_results": [],
            "recommendations": [],
            "user_interactions": []
        }
        
        # Phase 1: Intent recognition
        logger.info("Analyzing user shopping intent")
        intent_analysis = analyze_shopping_intent(
            user_query, user_profile, shopping_context
        )
        session_context["shopping_intent"] = intent_analysis
        
        # Phase 2: Product search
        if intent_analysis.get("intent_type") in ["search", "browse"]:
            logger.info("Starting product search")
            search_results = delegate_to_product_discovery(
                user_query, intent_analysis, tool_context
            )
            session_context["search_results"] = search_results
        
        # Phase 3: Price comparison
        if session_context["search_results"]:
            logger.info("Executing price comparison")
            price_comparison = delegate_to_price_comparison(
                session_context["search_results"], user_profile, tool_context
            )
            session_context["price_analysis"] = price_comparison
        
        # Phase 4: Personalized recommendations
        logger.info("Generating personalized recommendations")
        recommendations = delegate_to_recommendation_engine(
            user_profile, session_context, tool_context
        )
        session_context["recommendations"] = recommendations
        
        # Phase 5: Result integration and ranking
        integrated_results = integrate_shopping_results(
            session_context, user_profile
        )
        
        # Store shopping session
        store_shopping_session(session_context, tool_context.state)
        
        return {
            "status": "shopping_session_completed",
            "user_id": user_profile.get("user_id"),
            "results": integrated_results,
            "session_summary": {
                "products_found": len(integrated_results.get("products", [])),
                "price_savings": integrated_results.get("potential_savings", 0),
                "recommendations_count": len(recommendations)
            }
        }
        
    except Exception as e:
        logger.error(f"Shopping session failed: {e}")
        return {
            "status": "session_error",
            "error": str(e),
            "user_id": user_profile.get("user_id")
        }

def analyze_shopping_intent(
    user_query: str,
    user_profile: Dict[str, Any],
    shopping_context: Dict[str, Any]
) -> Dict[str, Any]:
    """Analyze user shopping intent"""
    
    # Intent type classification
    intent_keywords = {
        "search": ["find", "search", "look for", "want", "need"],
        "compare": ["compare", "contrast", "which is better", "choose"],
        "price_check": ["price", "how much", "cheap", "discount"],
        "recommendation": ["recommend", "suggest", "what's good", "suitable"],
        "review": ["review", "feedback", "how is it", "is it good"],
        "track": ["track", "check", "order", "shipping"]
    }
    
    # Analyze query intent
    detected_intents = []
    for intent, keywords in intent_keywords.items():
        if any(keyword in user_query.lower() for keyword in keywords):
            detected_intents.append(intent)
    
    primary_intent = detected_intents[0] if detected_intents else "search"
    
    # Extract product categories and attributes
    product_categories = extract_product_categories(user_query)
    product_attributes = extract_product_attributes(user_query)
    
    # Budget analysis
    budget_info = extract_budget_info(user_query, user_profile)
    
    return {
        "intent_type": primary_intent,
        "secondary_intents": detected_intents[1:],
        "product_categories": product_categories,
        "product_attributes": product_attributes,
        "budget_constraints": budget_info,
        "urgency_level": analyze_urgency(user_query),
        "quality_preference": infer_quality_preference(user_query, user_profile)
    }
```

#### 2. User Preference Management
```python
# personalized_shopping/core/user_preferences.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

@dataclass
class UserShoppingProfile:
    """User shopping profile"""
    user_id: str
    demographic_info: Dict[str, Any]
    shopping_preferences: Dict[str, Any]
    purchase_history: List[Dict[str, Any]]
    browsing_behavior: Dict[str, Any]
    price_sensitivity: Dict[str, Any]
    brand_preferences: List[str]
    category_interests: Dict[str, float]
    created_at: datetime
    last_updated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "demographic_info": self.demographic_info,
            "shopping_preferences": self.shopping_preferences,
            "purchase_history": self.purchase_history,
            "browsing_behavior": self.browsing_behavior,
            "price_sensitivity": self.price_sensitivity,
            "brand_preferences": self.brand_preferences,
            "category_interests": self.category_interests,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }

class UserPreferenceManager:
    """User preference manager"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "user_shopping_profiles"
    
    def create_user_profile(
        self,
        user_id: str,
        initial_data: Dict[str, Any]
    ) -> UserShoppingProfile:
        """Create user shopping profile"""
        
        profile = UserShoppingProfile(
            user_id=user_id,
            demographic_info=initial_data.get("demographics", {}),
            shopping_preferences=initial_data.get("preferences", {}),
            purchase_history=[],
            browsing_behavior={},
            price_sensitivity={"level": "medium", "range": {}},
            brand_preferences=[],
            category_interests={},
            created_at=datetime.now(),
            last_updated=datetime.now()
        )
        
        self.save_profile(profile)
        return profile
    
    def get_profile(self, user_id: str) -> Optional[UserShoppingProfile]:
        """Get user profile"""
        profiles = self.context.state.get(self.profiles_key, {})
        profile_data = profiles.get(user_id)
        if profile_data:
            return UserShoppingProfile.from_dict(profile_data)
        return None
    
    def update_purchase_history(
        self,
        user_id: str,
        purchase_data: Dict[str, Any]
    ):
        """Update purchase history"""
        profile = self.get_profile(user_id)
        if profile:
            profile.purchase_history.append({
                **purchase_data,
                "timestamp": datetime.now().isoformat()
            })
            
            # Update category interests
            self.update_category_interests(profile, purchase_data)
            
            # Update brand preferences
            self.update_brand_preferences(profile, purchase_data)
            
            # Update price sensitivity
            self.update_price_sensitivity(profile, purchase_data)
            
            self.save_profile(profile)
    
    def update_category_interests(
        self,
        profile: UserShoppingProfile,
        purchase_data: Dict[str, Any]
    ):
        """Update category interest levels"""
        category = purchase_data.get("category")
        if category:
            current_interest = profile.category_interests.get(category, 0.0)
            # Use exponential decay to update interest level
            new_interest = current_interest * 0.9 + 0.1
            profile.category_interests[category] = min(1.0, new_interest)
```

---

## 🧩 Core Component Implementation

### 1. Product Discovery Agent

```python
# personalized_shopping/agents/product_discovery.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import requests
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_product_discovery_agent() -> Agent:
    """Create product discovery Agent"""
    
    return Agent(
        name="product_discovery_agent",
        model="gemini-flash",
        description="Intelligent product search and discovery system",
        instruction="""
        You are a product search expert responsible for:
        
        # Search Capabilities
        1. Multi-platform product search and aggregation
        2. Intelligent search term optimization and expansion
        3. Product categorization and attribute identification
        4. Real-time inventory status queries
        
        # Search Strategy
        - Understand user natural language requirements
        - Synonym and related term expansion
        - Multi-dimensional filtering and sorting
        - Result deduplication and quality filtering
        
        # Data Sources
        - Major e-commerce platform APIs
        - Product database integration
        - Real-time inventory queries
        - Product review aggregation
        """,
        tools=[
            smart_product_search,
            filter_products_by_attributes,
            check_product_availability,
            extract_product_details,
            aggregate_product_reviews
        ]
    )

def smart_product_search(
    search_query: str,
    search_filters: Dict[str, Any],
    user_preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Smart product search tool"""
    
    try:
        # Search term optimization
        optimized_query = optimize_search_terms(search_query, user_preferences)
        
        # Multi-platform parallel search
        search_tasks = []
        platforms = ["amazon", "ebay", "shopify", "local_stores"]
        
        for platform in platforms:
            if is_platform_enabled(platform, search_filters):
                search_tasks.append({
                    "platform": platform,
                    "query": optimized_query,
                    "filters": adapt_filters_for_platform(search_filters, platform)
                })
        
        # Execute parallel searches
        search_results = execute_parallel_searches(search_tasks)
        
        # Result aggregation and deduplication
        aggregated_products = aggregate_search_results(search_results)
        
        # Product information enrichment
        enriched_products = enrich_product_information(aggregated_products)
        
        # Result sorting
        sorted_products = sort_products_by_relevance(
            enriched_products, search_query, user_preferences
        )
        
        search_summary = {
            "total_results": len(sorted_products),
            "platforms_searched": len(search_tasks),
            "search_time": calculate_search_time(),
            "top_categories": identify_top_categories(sorted_products),
            "price_range": calculate_price_range(sorted_products)
        }
        
        # Store search results
        store_search_results(sorted_products, search_summary, tool_context.state)
        
        return {
            "status": "search_completed",
            "products": sorted_products[:50],  # Limit return quantity
            "search_summary": search_summary,
            "search_metadata": {
                "original_query": search_query,
                "optimized_query": optimized_query,
                "applied_filters": search_filters
            }
        }
        
    except Exception as e:
        logger.error(f"Product search failed: {e}")
        return {
            "status": "search_error",
            "error": str(e),
            "query": search_query
        }

def execute_parallel_searches(search_tasks: List[Dict[str, Any]]) -> Dict[str, List]:
    """Execute parallel searches"""
    
    results = {}
    
    for task in search_tasks:
        platform = task["platform"]
        query = task["query"]
        filters = task["filters"]
        
        try:
            if platform == "amazon":
                platform_results = search_amazon_products(query, filters)
            elif platform == "ebay":
                platform_results = search_ebay_products(query, filters)
            elif platform == "shopify":
                platform_results = search_shopify_products(query, filters)
            elif platform == "local_stores":
                platform_results = search_local_stores(query, filters)
            else:
                platform_results = []
            
            results[platform] = platform_results
            
        except Exception as e:
            logger.warning(f"{platform} search failed: {e}")
            results[platform] = []
    
    return results

def search_amazon_products(query: str, filters: Dict[str, Any]) -> List[Dict]:
    """Amazon product search"""
    
    # Amazon Product Advertising API integration
    amazon_api_config = {
        "access_key": os.getenv("AMAZON_ACCESS_KEY"),
        "secret_key": os.getenv("AMAZON_SECRET_KEY"), 
        "partner_tag": os.getenv("AMAZON_PARTNER_TAG"),
        "host": "webservices.amazon.com",
        "region": "us-east-1"
    }
    
    # Build search parameters
    search_params = {
        "Keywords": query,
        "SearchIndex": filters.get("category", "All"),
        "ItemCount": filters.get("limit", 20),
        "SortBy": filters.get("sort_by", "Relevance")
    }
    
    # Price range filtering
    if filters.get("min_price"):
        search_params["MinPrice"] = int(filters["min_price"] * 100)  # Convert to cents
    if filters.get("max_price"):
        search_params["MaxPrice"] = int(filters["max_price"] * 100)
    
    # Brand filtering
    if filters.get("brand"):
        search_params["Brand"] = filters["brand"]
    
    try:
        # Send API request
        response = make_amazon_api_request("SearchItems", search_params)
        
        products = []
        if response.get("SearchResult", {}).get("Items"):
            for item in response["SearchResult"]["Items"]:
                product = parse_amazon_product(item)
                if product:
                    products.append(product)
        
        return products
        
    except Exception as e:
        logger.error(f"Amazon search API error: {e}")
        return []

def parse_amazon_product(item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Parse Amazon product information"""
    
    try:
        # Basic product information
        product = {
            "platform": "amazon",
            "product_id": item.get("ASIN"),
            "title": item.get("ItemInfo", {}).get("Title", {}).get("DisplayValue", ""),
            "url": item.get("DetailPageURL", ""),
            "image_url": "",
            "price": 0,
            "currency": "USD",
            "rating": 0,
            "review_count": 0,
            "brand": "",
            "category": "",
            "availability": "unknown",
            "features": [],
            "specifications": {}
        }
        
        # Price information
        if item.get("Offers", {}).get("Listings"):
            listing = item["Offers"]["Listings"][0]
            price_info = listing.get("Price")
            if price_info:
                product["price"] = price_info.get("Amount", 0) / 100  # Convert from cents to dollars
                product["currency"] = price_info.get("Currency", "USD")
        
        # Image URL
        if item.get("Images", {}).get("Primary", {}).get("Large", {}).get("URL"):
            product["image_url"] = item["Images"]["Primary"]["Large"]["URL"]
        
        # Rating and review count
        if item.get("CustomerReviews"):
            reviews = item["CustomerReviews"]
            product["rating"] = reviews.get("StarRating", {}).get("Value", 0)
            product["review_count"] = reviews.get("Count", 0)
        
        # Brand
        if item.get("ItemInfo", {}).get("ByLineInfo", {}).get("Brand"):
            product["brand"] = item["ItemInfo"]["ByLineInfo"]["Brand"].get("DisplayValue", "")
        
        # Product features
        if item.get("ItemInfo", {}).get("Features", {}).get("DisplayValues"):
            product["features"] = item["ItemInfo"]["Features"]["DisplayValues"]
        
        # Availability
        if item.get("Offers", {}).get("Listings"):
            availability = item["Offers"]["Listings"][0].get("Availability", {})
            product["availability"] = availability.get("Type", "unknown")
        
        return product
        
    except Exception as e:
        logger.error(f"Amazon product parsing failed: {e}")
        return None

def check_product_availability(
    product_ids: List[str],
    platforms: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Product availability check tool"""
    
    try:
        availability_results = {}
        
        for platform in platforms:
            platform_results = {}
            
            for product_id in product_ids:
                try:
                    if platform == "amazon":
                        availability = check_amazon_availability(product_id)
                    elif platform == "ebay":
                        availability = check_ebay_availability(product_id)
                    else:
                        availability = {"status": "unknown", "quantity": 0}
                    
                    platform_results[product_id] = availability
                    
                except Exception as e:
                    logger.warning(f"{platform} {product_id} availability check failed: {e}")
                    platform_results[product_id] = {
                        "status": "error", 
                        "error": str(e)
                    }
            
            availability_results[platform] = platform_results
        
        # Generate availability summary
        summary = generate_availability_summary(availability_results)
        
        return {
            "status": "availability_checked",
            "results": availability_results,
            "summary": summary,
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Availability check failed: {e}")
        return {
            "status": "check_error",
            "error": str(e)
        }
```

### 2. Price Comparison Agent

```python
# personalized_shopping/agents/price_comparison.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_price_comparison_agent() -> Agent:
    """Create price comparison Agent"""
    
    return Agent(
        name="price_comparison_agent",
        model="gemini-flash",
        description="Intelligent price comparison and deal discovery system",
        instruction="""
        You are a price comparison expert responsible for:
        
        # Price Analysis
        1. Real-time multi-platform price comparison
        2. Price history trend analysis
        3. Optimal purchase timing recommendations
        4. Coupon and discount discovery
        
        # Comparison Strategy
        - Standardized product matching
        - Total cost calculation (including shipping, taxes)
        - Price volatility monitoring
        - Promotion activity tracking
        
        # Savings Opportunities
        - Price drop alerts
        - Bulk purchase discounts
        - Member discount identification
        - Cashback calculations
        """,
        tools=[
            compare_product_prices,
            track_price_history,
            find_best_deals,
            calculate_total_cost,
            monitor_price_drops
        ]
    )

def compare_product_prices(
    product_matches: List[Dict[str, Any]],
    comparison_criteria: Dict[str, Any],
    user_location: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Product price comparison tool"""
    
    try:
        price_comparisons = []
        
        for product_group in group_matching_products(product_matches):
            group_comparison = {
                "product_name": product_group["canonical_name"],
                "product_category": product_group["category"],
                "platform_prices": [],
                "price_statistics": {},
                "best_deal": {},
                "savings_opportunities": []
            }
            
            # Collect price information from each platform
            for product in product_group["products"]:
                platform_price = {
                    "platform": product["platform"],
                    "product_id": product["product_id"],
                    "base_price": product["price"],
                    "currency": product["currency"],
                    "shipping_cost": calculate_shipping_cost(
                        product, user_location
                    ),
                    "tax_amount": calculate_tax_amount(
                        product, user_location
                    ),
                    "total_cost": 0,  # Will be calculated below
                    "availability": product.get("availability", "unknown"),
                    "seller_rating": product.get("seller_rating", 0),
                    "estimated_delivery": estimate_delivery_time(
                        product, user_location
                    )
                }
                
                # Calculate total cost
                platform_price["total_cost"] = (
                    platform_price["base_price"] + 
                    platform_price["shipping_cost"] + 
                    platform_price["tax_amount"]
                )
                
                # Find applicable coupons and discounts
                discounts = find_applicable_discounts(product, user_location)
                platform_price["applicable_discounts"] = discounts
                
                # Calculate discounted price
                discounted_total = apply_discounts(
                    platform_price["total_cost"], discounts
                )
                platform_price["discounted_total"] = discounted_total
                platform_price["savings_amount"] = (
                    platform_price["total_cost"] - discounted_total
                )
                
                group_comparison["platform_prices"].append(platform_price)
            
            # Calculate price statistics
            prices = [p["discounted_total"] for p in group_comparison["platform_prices"]]
            group_comparison["price_statistics"] = {
                "min_price": min(prices) if prices else 0,
                "max_price": max(prices) if prices else 0,
                "avg_price": np.mean(prices) if prices else 0,
                "median_price": np.median(prices) if prices else 0,
                "price_std": np.std(prices) if len(prices) > 1 else 0,
                "price_range": max(prices) - min(prices) if len(prices) > 1 else 0
            }
            
            # Identify best deal
            best_deal = find_best_deal(
                group_comparison["platform_prices"], comparison_criteria
            )
            group_comparison["best_deal"] = best_deal
            
            # Savings opportunity analysis
            savings_opportunities = identify_savings_opportunities(
                group_comparison["platform_prices"], user_location
            )
            group_comparison["savings_opportunities"] = savings_opportunities
            
            price_comparisons.append(group_comparison)
        
        # Generate comparison summary
        comparison_summary = generate_comparison_summary(price_comparisons)
        
        # Store comparison results
        store_price_comparison(price_comparisons, comparison_summary, tool_context.state)
        
        return {
            "status": "comparison_completed",
            "comparisons": price_comparisons,
            "summary": comparison_summary,
            "compared_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Price comparison failed: {e}")
        return {
            "status": "comparison_error",
            "error": str(e)
        }

def find_best_deal(
    platform_prices: List[Dict[str, Any]],
    criteria: Dict[str, Any]
) -> Dict[str, Any]:
    """Find best deal"""
    
    # Scoring weights
    weights = {
        "price": criteria.get("price_weight", 0.4),
        "delivery_time": criteria.get("delivery_weight", 0.2),
        "seller_rating": criteria.get("rating_weight", 0.2),
        "availability": criteria.get("availability_weight", 0.2)
    }
    
    best_deal = None
    best_score = -1
    
    for price_info in platform_prices:
        # Price score (lower price = higher score)
        max_price = max([p["discounted_total"] for p in platform_prices])
        min_price = min([p["discounted_total"] for p in platform_prices])
        price_range = max_price - min_price
        
        if price_range > 0:
            price_score = (max_price - price_info["discounted_total"]) / price_range
        else:
            price_score = 1.0
        
        # Delivery time score (shorter time = higher score)
        delivery_days = price_info.get("estimated_delivery", {}).get("max_days", 30)
        delivery_score = max(0, (30 - delivery_days) / 30)
        
        # Seller rating score (direct use of rating)
        rating_score = price_info.get("seller_rating", 0) / 5.0
        
        # Availability score
        availability_score = 1.0 if price_info.get("availability") == "in_stock" else 0.5
        
        # Calculate total score
        total_score = (
            price_score * weights["price"] +
            delivery_score * weights["delivery_time"] +
            rating_score * weights["seller_rating"] +
            availability_score * weights["availability"]
        )
        
        if total_score > best_score:
            best_score = total_score
            best_deal = {
                **price_info,
                "deal_score": total_score,
                "score_breakdown": {
                    "price_score": price_score,
                    "delivery_score": delivery_score,
                    "rating_score": rating_score,
                    "availability_score": availability_score
                }
            }
    
    return best_deal

def track_price_history(
    product_id: str,
    platform: str,
    tracking_period_days: int,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Price history tracking tool"""
    
    try:
        # Get historical price data from state
        price_history_key = f"price_history_{platform}_{product_id}"
        price_history = tool_context.state.get(price_history_key, [])
        
        # Get current price
        current_price = get_current_product_price(product_id, platform)
        
        # Add current price record
        if current_price:
            price_record = {
                "timestamp": datetime.now().isoformat(),
                "price": current_price["price"],
                "currency": current_price["currency"],
                "availability": current_price.get("availability", "unknown")
            }
            price_history.append(price_record)
        
        # Keep data for specified period
        cutoff_date = datetime.now() - timedelta(days=tracking_period_days)
        price_history = [
            record for record in price_history
            if datetime.fromisoformat(record["timestamp"]) >= cutoff_date
        ]
        
        # Update state
        tool_context.state[price_history_key] = price_history
        
        # Analyze price trends
        if len(price_history) >= 2:
            price_analysis = analyze_price_trends(price_history)
        else:
            price_analysis = {
                "trend": "insufficient_data",
                "trend_strength": 0,
                "volatility": 0,
                "predictions": {}
            }
        
        # Identify price patterns
        price_patterns = identify_price_patterns(price_history)
        
        # Purchase recommendations
        purchase_recommendation = generate_purchase_timing_advice(
            price_analysis, price_patterns
        )
        
        tracking_result = {
            "product_id": product_id,
            "platform": platform,
            "tracking_period": tracking_period_days,
            "price_history": price_history[-30:],  # Return last 30 records
            "current_price": current_price,
            "price_analysis": price_analysis,
            "price_patterns": price_patterns,
            "purchase_recommendation": purchase_recommendation,
            "statistics": {
                "data_points": len(price_history),
                "min_price": min([r["price"] for r in price_history]) if price_history else 0,
                "max_price": max([r["price"] for r in price_history]) if price_history else 0,
                "avg_price": np.mean([r["price"] for r in price_history]) if price_history else 0
            }
        }
        
        return {
            "status": "tracking_completed",
            "tracking_result": tracking_result
        }
        
    except Exception as e:
        logger.error(f"Price tracking failed: {e}")
        return {
            "status": "tracking_error",
            "error": str(e),
            "product_id": product_id,
            "platform": platform
        }

def analyze_price_trends(price_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze price trends"""
    
    # Prepare time series data
    df = pd.DataFrame(price_history)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")
    
    prices = df["price"].values
    timestamps = df["timestamp"].values
    
    # Linear trend analysis
    from scipy.stats import linregress
    time_numeric = [(t - timestamps[0]).total_seconds() for t in timestamps]
    slope, intercept, r_value, p_value, std_err = linregress(time_numeric, prices)
    
    # Trend direction and strength
    if abs(slope) < 0.01:
        trend = "stable"
    elif slope > 0:
        trend = "increasing"
    else:
        trend = "decreasing"
    
    trend_strength = abs(r_value)  # Absolute value of correlation coefficient indicates trend strength
    
    # Price volatility
    volatility = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 0
    
    # Simple prediction (linear extrapolation)
    future_days = [1, 7, 30]  # Predict 1, 7, 30 days ahead
    predictions = {}
    
    for days in future_days:
        future_time = days * 24 * 3600  # Convert to seconds
        predicted_price = slope * (time_numeric[-1] + future_time) + intercept
        predictions[f"{days}_days"] = max(0, predicted_price)  # Ensure price is non-negative
    
    return {
        "trend": trend,
        "trend_strength": float(trend_strength),
        "volatility": float(volatility),
        "slope": float(slope),
        "r_squared": float(r_value ** 2),
        "predictions": predictions,
        "confidence": "low" if len(price_history) < 10 else "medium" if len(price_history) < 30 else "high"
    }
```

This Personalized Shopping Agent implementation demonstrates the complete functionality of an intelligent shopping assistant, including product search, price comparison, and personalized recommendations. The system can integrate e-commerce data across platforms, providing accurate shopping recommendations and price monitoring services.

Now I have created detailed implementation guides for four specialized Agents. These guides cover professional applications in different domains, providing developers with rich reference resources.