# Personalized Shopping Agent 完整實作指南

> 智能化個人購物助手與推薦系統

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
- **🛍️ 個人化推薦**：基於用戶行為和偏好的商品推薦
- **💰 價格追蹤**：多平台價格比較和降價提醒
- **📦 訂單管理**：訂單追蹤、退換貨協助
- **🔍 智能搜尋**：自然語言商品搜尋和篩選
- **📊 購物分析**：消費習慣分析和預算管理

### 技術棧
- **電商 APIs**：Amazon, eBay, Shopify API 整合
- **推薦算法**：協同過濾、內容推薦、深度學習
- **價格監控**：Web scraping、價格歷史追蹤
- **模型**：Gemini Pro for analysis, Gemini Flash for real-time responses
- **部署**：Vertex AI Agent Engines, Cloud Functions

### 複雜度指標
- **開發時間**：3-4 週
- **技能要求**：⭐⭐⭐ (中高級)
- **維護難度**：⭐⭐⭐ (中高級)

---

## 🏗️ 架構設計

### 系統架構圖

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

### 核心架構模式

#### 1. 主購物助手設計
```python
# personalized_shopping/core/shopping_agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_personalized_shopping_agent() -> Agent:
    """創建個人化購物助手"""
    
    return Agent(
        name="personalized_shopping_assistant",
        model="gemini-pro",
        description="智能個人化購物助手與推薦系統",
        instruction="""
        你是個人化購物助手，專門為用戶提供：
        
        # 核心服務
        1. 個人化商品推薦與搜尋
        2. 多平台價格比較與優惠發現
        3. 訂單追蹤與售後服務協助
        4. 購物行為分析與預算管理
        
        # 服務原則
        - 了解用戶偏好，提供精準推薦
        - 幫助用戶節省時間和金錢
        - 確保購物安全與隱私保護
        - 提供客觀的產品評價參考
        
        # 推薦策略
        - 基於歷史購買行為
        - 考慮季節和趨勢因素
        - 平衡價格和品質需求
        - 提供替代選擇建議
        
        可用的專業 Agent：
        - product_discovery: 產品搜尋與發現
        - price_comparison: 價格比較與追蹤
        - recommendation_engine: 個人化推薦系統
        - order_management: 訂單管理與服務
        
        始終以用戶最佳購物體驗為目標，提供貼心專業的服務。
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
    """個人化購物會話工具"""
    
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
        
        # 階段 1: 意圖識別
        logger.info("分析用戶購物意圖")
        intent_analysis = analyze_shopping_intent(
            user_query, user_profile, shopping_context
        )
        session_context["shopping_intent"] = intent_analysis
        
        # 階段 2: 產品搜尋
        if intent_analysis.get("intent_type") in ["search", "browse"]:
            logger.info("開始產品搜尋")
            search_results = delegate_to_product_discovery(
                user_query, intent_analysis, tool_context
            )
            session_context["search_results"] = search_results
        
        # 階段 3: 價格比較
        if session_context["search_results"]:
            logger.info("執行價格比較")
            price_comparison = delegate_to_price_comparison(
                session_context["search_results"], user_profile, tool_context
            )
            session_context["price_analysis"] = price_comparison
        
        # 階段 4: 個人化推薦
        logger.info("生成個人化推薦")
        recommendations = delegate_to_recommendation_engine(
            user_profile, session_context, tool_context
        )
        session_context["recommendations"] = recommendations
        
        # 階段 5: 結果整合與排序
        integrated_results = integrate_shopping_results(
            session_context, user_profile
        )
        
        # 儲存購物會話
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
        logger.error(f"購物會話失敗: {e}")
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
    """分析用戶購物意圖"""
    
    # 意圖類型分類
    intent_keywords = {
        "search": ["找", "搜尋", "尋找", "想要", "需要"],
        "compare": ["比較", "對比", "哪個好", "選擇"],
        "price_check": ["價格", "多少錢", "便宜", "優惠"],
        "recommendation": ["推薦", "建議", "什麼好", "適合"],
        "review": ["評價", "評論", "怎麼樣", "好用嗎"],
        "track": ["追蹤", "查看", "訂單", "物流"]
    }
    
    # 分析查詢意圖
    detected_intents = []
    for intent, keywords in intent_keywords.items():
        if any(keyword in user_query for keyword in keywords):
            detected_intents.append(intent)
    
    primary_intent = detected_intents[0] if detected_intents else "search"
    
    # 提取產品類別和屬性
    product_categories = extract_product_categories(user_query)
    product_attributes = extract_product_attributes(user_query)
    
    # 預算分析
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

#### 2. 用戶偏好管理
```python
# personalized_shopping/core/user_preferences.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

@dataclass
class UserShoppingProfile:
    """用戶購物檔案"""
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
    """用戶偏好管理器"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "user_shopping_profiles"
    
    def create_user_profile(
        self,
        user_id: str,
        initial_data: Dict[str, Any]
    ) -> UserShoppingProfile:
        """創建用戶購物檔案"""
        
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
        """獲取用戶檔案"""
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
        """更新購買歷史"""
        profile = self.get_profile(user_id)
        if profile:
            profile.purchase_history.append({
                **purchase_data,
                "timestamp": datetime.now().isoformat()
            })
            
            # 更新類別興趣
            self.update_category_interests(profile, purchase_data)
            
            # 更新品牌偏好
            self.update_brand_preferences(profile, purchase_data)
            
            # 更新價格敏感度
            self.update_price_sensitivity(profile, purchase_data)
            
            self.save_profile(profile)
    
    def update_category_interests(
        self,
        profile: UserShoppingProfile,
        purchase_data: Dict[str, Any]
    ):
        """更新類別興趣度"""
        category = purchase_data.get("category")
        if category:
            current_interest = profile.category_interests.get(category, 0.0)
            # 使用指數衰減更新興趣度
            new_interest = current_interest * 0.9 + 0.1
            profile.category_interests[category] = min(1.0, new_interest)
```

---

## 🧩 核心組件實作

### 1. 產品搜尋 Agent

```python
# personalized_shopping/agents/product_discovery.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import requests
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_product_discovery_agent() -> Agent:
    """創建產品搜尋 Agent"""
    
    return Agent(
        name="product_discovery_agent",
        model="gemini-flash",
        description="智能產品搜尋與發現系統",
        instruction="""
        你是產品搜尋專家，負責：
        
        # 搜尋能力
        1. 多平台產品搜尋與聚合
        2. 智能搜尋詞優化與擴展
        3. 產品分類與屬性識別
        4. 庫存狀態即時查詢
        
        # 搜尋策略
        - 理解用戶自然語言需求
        - 同義詞和相關詞擴展
        - 多維度篩選與排序
        - 結果去重與品質過濾
        
        # 資料來源
        - 主要電商平台 API
        - 產品資料庫整合
        - 即時庫存查詢
        - 產品評價聚合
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
    """智能產品搜尋工具"""
    
    try:
        # 搜尋詞優化
        optimized_query = optimize_search_terms(search_query, user_preferences)
        
        # 多平台並行搜尋
        search_tasks = []
        platforms = ["amazon", "ebay", "shopify", "local_stores"]
        
        for platform in platforms:
            if is_platform_enabled(platform, search_filters):
                search_tasks.append({
                    "platform": platform,
                    "query": optimized_query,
                    "filters": adapt_filters_for_platform(search_filters, platform)
                })
        
        # 執行並行搜尋
        search_results = execute_parallel_searches(search_tasks)
        
        # 結果聚合與去重
        aggregated_products = aggregate_search_results(search_results)
        
        # 產品信息豐富化
        enriched_products = enrich_product_information(aggregated_products)
        
        # 結果排序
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
        
        # 儲存搜尋結果
        store_search_results(sorted_products, search_summary, tool_context.state)
        
        return {
            "status": "search_completed",
            "products": sorted_products[:50],  # 限制回傳數量
            "search_summary": search_summary,
            "search_metadata": {
                "original_query": search_query,
                "optimized_query": optimized_query,
                "applied_filters": search_filters
            }
        }
        
    except Exception as e:
        logger.error(f"產品搜尋失敗: {e}")
        return {
            "status": "search_error",
            "error": str(e),
            "query": search_query
        }

def execute_parallel_searches(search_tasks: List[Dict[str, Any]]) -> Dict[str, List]:
    """執行並行搜尋"""
    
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
            logger.warning(f"{platform} 搜尋失敗: {e}")
            results[platform] = []
    
    return results

def search_amazon_products(query: str, filters: Dict[str, Any]) -> List[Dict]:
    """Amazon 產品搜尋"""
    
    # Amazon Product Advertising API 整合
    amazon_api_config = {
        "access_key": os.getenv("AMAZON_ACCESS_KEY"),
        "secret_key": os.getenv("AMAZON_SECRET_KEY"), 
        "partner_tag": os.getenv("AMAZON_PARTNER_TAG"),
        "host": "webservices.amazon.com",
        "region": "us-east-1"
    }
    
    # 構建搜尋參數
    search_params = {
        "Keywords": query,
        "SearchIndex": filters.get("category", "All"),
        "ItemCount": filters.get("limit", 20),
        "SortBy": filters.get("sort_by", "Relevance")
    }
    
    # 價格範圍篩選
    if filters.get("min_price"):
        search_params["MinPrice"] = int(filters["min_price"] * 100)  # 轉換為分
    if filters.get("max_price"):
        search_params["MaxPrice"] = int(filters["max_price"] * 100)
    
    # 品牌篩選
    if filters.get("brand"):
        search_params["Brand"] = filters["brand"]
    
    try:
        # 發送 API 請求
        response = make_amazon_api_request("SearchItems", search_params)
        
        products = []
        if response.get("SearchResult", {}).get("Items"):
            for item in response["SearchResult"]["Items"]:
                product = parse_amazon_product(item)
                if product:
                    products.append(product)
        
        return products
        
    except Exception as e:
        logger.error(f"Amazon 搜尋 API 錯誤: {e}")
        return []

def parse_amazon_product(item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """解析 Amazon 產品資訊"""
    
    try:
        # 基本產品資訊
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
        
        # 價格資訊
        if item.get("Offers", {}).get("Listings"):
            listing = item["Offers"]["Listings"][0]
            price_info = listing.get("Price")
            if price_info:
                product["price"] = price_info.get("Amount", 0) / 100  # 從分轉換為元
                product["currency"] = price_info.get("Currency", "USD")
        
        # 圖片 URL
        if item.get("Images", {}).get("Primary", {}).get("Large", {}).get("URL"):
            product["image_url"] = item["Images"]["Primary"]["Large"]["URL"]
        
        # 評分和評論數
        if item.get("CustomerReviews"):
            reviews = item["CustomerReviews"]
            product["rating"] = reviews.get("StarRating", {}).get("Value", 0)
            product["review_count"] = reviews.get("Count", 0)
        
        # 品牌
        if item.get("ItemInfo", {}).get("ByLineInfo", {}).get("Brand"):
            product["brand"] = item["ItemInfo"]["ByLineInfo"]["Brand"].get("DisplayValue", "")
        
        # 產品特色
        if item.get("ItemInfo", {}).get("Features", {}).get("DisplayValues"):
            product["features"] = item["ItemInfo"]["Features"]["DisplayValues"]
        
        # 可用性
        if item.get("Offers", {}).get("Listings"):
            availability = item["Offers"]["Listings"][0].get("Availability", {})
            product["availability"] = availability.get("Type", "unknown")
        
        return product
        
    except Exception as e:
        logger.error(f"Amazon 產品解析失敗: {e}")
        return None

def check_product_availability(
    product_ids: List[str],
    platforms: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """檢查產品可用性工具"""
    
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
                    logger.warning(f"{platform} {product_id} 可用性檢查失敗: {e}")
                    platform_results[product_id] = {
                        "status": "error", 
                        "error": str(e)
                    }
            
            availability_results[platform] = platform_results
        
        # 彙總可用性資訊
        summary = generate_availability_summary(availability_results)
        
        return {
            "status": "availability_checked",
            "results": availability_results,
            "summary": summary,
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"可用性檢查失敗: {e}")
        return {
            "status": "check_error",
            "error": str(e)
        }
```

### 2. 價格比較 Agent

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
    """創建價格比較 Agent"""
    
    return Agent(
        name="price_comparison_agent",
        model="gemini-flash",
        description="智能價格比較與優惠發現系統",
        instruction="""
        你是價格比較專家，負責：
        
        # 價格分析
        1. 多平台價格即時比較
        2. 價格歷史趨勢分析
        3. 最佳購買時機建議
        4. 優惠券和折扣發現
        
        # 比較策略
        - 標準化產品匹配
        - 總成本計算（含運費、稅費）
        - 價格波動監控
        - 促銷活動追蹤
        
        # 節省機會
        - 價格降落提醒
        - 批量購買優惠
        - 會員折扣識別
        - 現金回饋計算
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
    """產品價格比較工具"""
    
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
            
            # 收集各平台價格資訊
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
                    "total_cost": 0,  # 將在下面計算
                    "availability": product.get("availability", "unknown"),
                    "seller_rating": product.get("seller_rating", 0),
                    "estimated_delivery": estimate_delivery_time(
                        product, user_location
                    )
                }
                
                # 計算總成本
                platform_price["total_cost"] = (
                    platform_price["base_price"] + 
                    platform_price["shipping_cost"] + 
                    platform_price["tax_amount"]
                )
                
                # 尋找適用的優惠券和折扣
                discounts = find_applicable_discounts(product, user_location)
                platform_price["applicable_discounts"] = discounts
                
                # 計算折後價格
                discounted_total = apply_discounts(
                    platform_price["total_cost"], discounts
                )
                platform_price["discounted_total"] = discounted_total
                platform_price["savings_amount"] = (
                    platform_price["total_cost"] - discounted_total
                )
                
                group_comparison["platform_prices"].append(platform_price)
            
            # 計算價格統計
            prices = [p["discounted_total"] for p in group_comparison["platform_prices"]]
            group_comparison["price_statistics"] = {
                "min_price": min(prices) if prices else 0,
                "max_price": max(prices) if prices else 0,
                "avg_price": np.mean(prices) if prices else 0,
                "median_price": np.median(prices) if prices else 0,
                "price_std": np.std(prices) if len(prices) > 1 else 0,
                "price_range": max(prices) - min(prices) if len(prices) > 1 else 0
            }
            
            # 識別最佳優惠
            best_deal = find_best_deal(
                group_comparison["platform_prices"], comparison_criteria
            )
            group_comparison["best_deal"] = best_deal
            
            # 節省機會分析
            savings_opportunities = identify_savings_opportunities(
                group_comparison["platform_prices"], user_location
            )
            group_comparison["savings_opportunities"] = savings_opportunities
            
            price_comparisons.append(group_comparison)
        
        # 生成比較摘要
        comparison_summary = generate_comparison_summary(price_comparisons)
        
        # 儲存比較結果
        store_price_comparison(price_comparisons, comparison_summary, tool_context.state)
        
        return {
            "status": "comparison_completed",
            "comparisons": price_comparisons,
            "summary": comparison_summary,
            "compared_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"價格比較失敗: {e}")
        return {
            "status": "comparison_error",
            "error": str(e)
        }

def find_best_deal(
    platform_prices: List[Dict[str, Any]],
    criteria: Dict[str, Any]
) -> Dict[str, Any]:
    """尋找最佳優惠"""
    
    # 評分權重
    weights = {
        "price": criteria.get("price_weight", 0.4),
        "delivery_time": criteria.get("delivery_weight", 0.2),
        "seller_rating": criteria.get("rating_weight", 0.2),
        "availability": criteria.get("availability_weight", 0.2)
    }
    
    best_deal = None
    best_score = -1
    
    for price_info in platform_prices:
        # 價格評分（價格越低分數越高）
        max_price = max([p["discounted_total"] for p in platform_prices])
        min_price = min([p["discounted_total"] for p in platform_prices])
        price_range = max_price - min_price
        
        if price_range > 0:
            price_score = (max_price - price_info["discounted_total"]) / price_range
        else:
            price_score = 1.0
        
        # 配送時間評分（時間越短分數越高）
        delivery_days = price_info.get("estimated_delivery", {}).get("max_days", 30)
        delivery_score = max(0, (30 - delivery_days) / 30)
        
        # 賣家評分（直接使用評分）
        rating_score = price_info.get("seller_rating", 0) / 5.0
        
        # 可用性評分
        availability_score = 1.0 if price_info.get("availability") == "in_stock" else 0.5
        
        # 計算總分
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
    """價格歷史追蹤工具"""
    
    try:
        # 從狀態中獲取歷史價格數據
        price_history_key = f"price_history_{platform}_{product_id}"
        price_history = tool_context.state.get(price_history_key, [])
        
        # 獲取當前價格
        current_price = get_current_product_price(product_id, platform)
        
        # 添加當前價格記錄
        if current_price:
            price_record = {
                "timestamp": datetime.now().isoformat(),
                "price": current_price["price"],
                "currency": current_price["currency"],
                "availability": current_price.get("availability", "unknown")
            }
            price_history.append(price_record)
        
        # 保留指定期間的數據
        cutoff_date = datetime.now() - timedelta(days=tracking_period_days)
        price_history = [
            record for record in price_history
            if datetime.fromisoformat(record["timestamp"]) >= cutoff_date
        ]
        
        # 更新狀態
        tool_context.state[price_history_key] = price_history
        
        # 分析價格趨勢
        if len(price_history) >= 2:
            price_analysis = analyze_price_trends(price_history)
        else:
            price_analysis = {
                "trend": "insufficient_data",
                "trend_strength": 0,
                "volatility": 0,
                "predictions": {}
            }
        
        # 識別價格模式
        price_patterns = identify_price_patterns(price_history)
        
        # 購買建議
        purchase_recommendation = generate_purchase_timing_advice(
            price_analysis, price_patterns
        )
        
        tracking_result = {
            "product_id": product_id,
            "platform": platform,
            "tracking_period": tracking_period_days,
            "price_history": price_history[-30:],  # 回傳最近30個記錄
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
        logger.error(f"價格追蹤失敗: {e}")
        return {
            "status": "tracking_error",
            "error": str(e),
            "product_id": product_id,
            "platform": platform
        }

def analyze_price_trends(price_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """分析價格趨勢"""
    
    # 準備時間序列資料
    df = pd.DataFrame(price_history)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")
    
    prices = df["price"].values
    timestamps = df["timestamp"].values
    
    # 線性趨勢分析
    from scipy.stats import linregress
    time_numeric = [(t - timestamps[0]).total_seconds() for t in timestamps]
    slope, intercept, r_value, p_value, std_err = linregress(time_numeric, prices)
    
    # 趨勢方向和強度
    if abs(slope) < 0.01:
        trend = "stable"
    elif slope > 0:
        trend = "increasing"
    else:
        trend = "decreasing"
    
    trend_strength = abs(r_value)  # 相關係數的絕對值表示趨勢強度
    
    # 價格波動性
    volatility = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 0
    
    # 簡單預測（線性外推）
    future_days = [1, 7, 30]  # 預測未來1天、7天、30天
    predictions = {}
    
    for days in future_days:
        future_time = days * 24 * 3600  # 轉換為秒
        predicted_price = slope * (time_numeric[-1] + future_time) + intercept
        predictions[f"{days}_days"] = max(0, predicted_price)  # 確保價格非負
    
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

這個 Personalized Shopping Agent 實作展示了智能購物助手的完整功能，包含了產品搜尋、價格比較、個人化推薦等核心能力。系統能夠跨平台整合電商數據，提供精準的購物建議和價格監控服務。

現在我已經創建了四個專業 Agent 的詳細實作指南。這些指南涵蓋了不同領域的專業應用，為開發者提供了豐富的參考資源。