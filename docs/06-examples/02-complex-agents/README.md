# 複雜 Agent 範例詳解

> 多 Agent 協作系統與企業級應用實作指南

## 📑 目錄

1. [複雜 Agent 概覽](#-複雜-agent-概覽)
2. [Data Science Agent](./data-science.md)
3. [Academic Research Agent](./academic-research.md)
4. [Machine Learning Engineering Agent](./machine-learning-engineering.md)
5. [Marketing Agency Agent](./marketing-agency.md)
6. [Gemini Fullstack Agent](./gemini-fullstack.md)

---

## 🎯 複雜 Agent 概覽

複雜 Agent 系統的特點是具備多 Agent 協作、複雜工作流程和企業級功能。這些 Agent 展示了 ADK 在構建生產級應用方面的強大能力。

### 架構複雜度對比

| Agent | 架構模式 | 子 Agent 數量 | 工具數量 | 適用場景 |
|-------|----------|-------------|----------|----------|
| **Data Science** | 協作式多 Agent | 2個主要 + 多個專業 | 15+ | 企業數據分析 |
| **Academic Research** | 層次化多 Agent | 3個專業 Agent | 8+ | 學術研究自動化 |
| **ML Engineering** | 工作流程式 | 單 Agent + 複雜工具 | 12+ | MLOps 自動化 |
| **Marketing Agency** | 人機協作式 | 多個創意 Agent | 10+ | 數位行銷 |
| **Gemini Fullstack** | 全端架構 | 前後端分離 | 6+ | 生產級研究平台 |

### 共同特徵

#### 🏗️ 多層架構
```python
# 典型的複雜 Agent 架構
root_coordinator = Agent(
    name="main_coordinator",
    instruction="協調整個工作流程",
    sub_agents=[
        specialist_agent_1,    # 專業領域 Agent 1
        specialist_agent_2,    # 專業領域 Agent 2
        quality_control_agent  # 品質控制 Agent
    ],
    tools=[
        orchestration_tools,   # 編排工具
        monitoring_tools,      # 監控工具
        integration_tools      # 整合工具
    ]
)
```

#### 🔄 複雜工作流程
```python
class ComplexWorkflow:
    """複雜工作流程管理"""
    
    def __init__(self):
        self.stages = [
            "requirement_analysis",    # 需求分析
            "task_decomposition",     # 任務分解
            "parallel_execution",     # 並行執行
            "result_integration",     # 結果整合
            "quality_validation",     # 品質驗證
            "final_delivery"          # 最終交付
        ]
    
    def execute_workflow(self, request):
        """執行複雜工作流程"""
        context = WorkflowContext()
        
        for stage in self.stages:
            context = self.execute_stage(stage, context)
            if not self.validate_stage_output(stage, context):
                return self.handle_stage_failure(stage, context)
        
        return context.final_result
```

#### 🤝 Agent 間通訊
```python
class AgentCommunication:
    """Agent 間通訊機制"""
    
    @staticmethod
    def delegate_to_specialist(
        task: Dict[str, Any],
        specialist_agent: Agent,
        context: ToolContext
    ) -> Dict[str, Any]:
        """委派任務給專業 Agent"""
        
        # 準備子任務上下文
        sub_context = prepare_sub_context(task, context.state)
        
        # 調用專業 Agent
        result = specialist_agent.process(task["description"], sub_context)
        
        # 整合結果到主上下文
        integrate_sub_result(result, context.state)
        
        return result
    
    @staticmethod
    def coordinate_parallel_tasks(
        tasks: List[Dict],
        agents: List[Agent],
        context: ToolContext
    ) -> List[Dict]:
        """協調並行任務執行"""
        
        results = []
        
        # 並行執行任務
        for task, agent in zip(tasks, agents):
            result = AgentCommunication.delegate_to_specialist(
                task, agent, context
            )
            results.append(result)
        
        return results
```

---

## 📊 實作複雜度指標

### 開發時間估算

| 複雜度等級 | 開發時間 | 主要挑戰 | 推薦經驗 |
|------------|----------|----------|----------|
| **🟡 中高級** | 2-4 週 | 多工具整合、狀態管理 | 6個月+ ADK 經驗 |
| **🔴 高級** | 4-8 週 | 多 Agent 協作、複雜邏輯 | 1年+ ADK 經驗 |
| **⚫ 專家級** | 8-12 週 | 企業級功能、生產部署 | 2年+ ADK 經驗 |

### 技能需求矩陣

| 技能領域 | Data Science | Academic Research | ML Engineering | Marketing | Fullstack |
|----------|-------------|------------------|----------------|-----------|-----------|
| **Python 進階** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **多 Agent 設計** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **API 整合** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **資料庫設計** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| **雲端部署** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **前端開發** | ⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🛠️ 通用實作模式

### 1. 協調者模式

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import List, Dict, Any

class CoordinatorAgent:
    """協調者 Agent 模式"""
    
    def __init__(self, specialist_agents: List[Agent]):
        self.specialists = {
            agent.name: agent for agent in specialist_agents
        }
        
        self.coordinator = Agent(
            name="workflow_coordinator",
            instruction=self._create_coordinator_prompt(),
            sub_agents=specialist_agents,
            tools=[
                self.delegate_task,
                self.aggregate_results,
                self.validate_workflow
            ]
        )
    
    def _create_coordinator_prompt(self) -> str:
        specialist_descriptions = []
        for name, agent in self.specialists.items():
            specialist_descriptions.append(
                f"- {name}: {agent.description}"
            )
        
        return f"""
        你是工作流程協調者，負責：
        1. 分析用戶需求
        2. 分解複雜任務
        3. 分配給合適的專業 Agent
        4. 整合最終結果
        
        可用的專業 Agent：
        {chr(10).join(specialist_descriptions)}
        
        請根據任務需求選擇合適的 Agent 並協調執行。
        """
    
    def delegate_task(
        self,
        task_description: str,
        specialist_name: str,
        task_context: Dict,
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """委派任務工具"""
        
        if specialist_name not in self.specialists:
            return {
                "status": "error",
                "error": f"未找到專業 Agent: {specialist_name}"
            }
        
        specialist = self.specialists[specialist_name]
        
        try:
            # 執行專業任務
            result = specialist.process(task_description, task_context)
            
            # 記錄任務執行
            self._log_task_execution(
                specialist_name, task_description, result, tool_context
            )
            
            return {
                "status": "success",
                "specialist": specialist_name,
                "result": result
            }
            
        except Exception as e:
            return {
                "status": "error",
                "specialist": specialist_name,
                "error": str(e)
            }
    
    def aggregate_results(
        self,
        results: List[Dict],
        aggregation_strategy: str,
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """聚合結果工具"""
        
        if aggregation_strategy == "sequential":
            return self._sequential_aggregation(results)
        elif aggregation_strategy == "parallel":
            return self._parallel_aggregation(results)
        elif aggregation_strategy == "weighted":
            return self._weighted_aggregation(results)
        else:
            return {
                "status": "error", 
                "error": f"不支援的聚合策略: {aggregation_strategy}"
            }
```

### 2. 管道模式

```python
class PipelineAgent:
    """管道式 Agent 模式"""
    
    def __init__(self, pipeline_stages: List[Agent]):
        self.stages = pipeline_stages
        
        self.pipeline = Agent(
            name="pipeline_processor",
            instruction="按順序處理管道中的每個階段",
            tools=[
                self.execute_pipeline,
                self.handle_stage_failure,
                self.get_pipeline_status
            ]
        )
    
    def execute_pipeline(
        self,
        input_data: Dict[str, Any],
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """執行管道處理"""
        
        current_data = input_data
        pipeline_state = {
            "stages_completed": 0,
            "total_stages": len(self.stages),
            "stage_results": []
        }
        
        for i, stage in enumerate(self.stages):
            try:
                # 執行當前階段
                stage_result = stage.process(
                    f"處理數據: {current_data}",
                    {"pipeline_stage": i, "previous_result": current_data}
                )
                
                # 更新數據和狀態
                current_data = stage_result
                pipeline_state["stages_completed"] = i + 1
                pipeline_state["stage_results"].append({
                    "stage": stage.name,
                    "result": stage_result
                })
                
                # 保存檢查點
                tool_context.state[f"pipeline_checkpoint_{i}"] = {
                    "data": current_data,
                    "timestamp": time.time()
                }
                
            except Exception as e:
                return {
                    "status": "pipeline_failed",
                    "failed_stage": stage.name,
                    "stage_index": i,
                    "error": str(e),
                    "partial_results": pipeline_state
                }
        
        return {
            "status": "pipeline_completed",
            "final_result": current_data,
            "pipeline_state": pipeline_state
        }
```

### 3. 事件驅動模式

```python
class EventDrivenAgent:
    """事件驅動 Agent 模式"""
    
    def __init__(self):
        self.event_handlers = {}
        self.event_queue = []
        
        self.agent = Agent(
            name="event_processor",
            instruction="處理事件驅動的工作流程",
            tools=[
                self.emit_event,
                self.handle_event,
                self.get_event_status
            ]
        )
    
    def register_handler(self, event_type: str, handler_agent: Agent):
        """註冊事件處理器"""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler_agent)
    
    def emit_event(
        self,
        event_type: str,
        event_data: Dict[str, Any],
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """發出事件"""
        
        event = {
            "type": event_type,
            "data": event_data,
            "timestamp": time.time(),
            "id": f"event_{int(time.time() * 1000)}"
        }
        
        # 添加到事件佇列
        if "event_queue" not in tool_context.state:
            tool_context.state["event_queue"] = []
        tool_context.state["event_queue"].append(event)
        
        # 立即處理事件
        return self.process_event(event, tool_context)
    
    def process_event(
        self,
        event: Dict[str, Any],
        tool_context: ToolContext
    ) -> Dict[str, Any]:
        """處理事件"""
        
        event_type = event["type"]
        handlers = self.event_handlers.get(event_type, [])
        
        if not handlers:
            return {
                "status": "no_handlers",
                "event_type": event_type
            }
        
        results = []
        for handler in handlers:
            try:
                result = handler.process(
                    f"處理 {event_type} 事件",
                    {"event": event}
                )
                results.append({
                    "handler": handler.name,
                    "status": "success",
                    "result": result
                })
            except Exception as e:
                results.append({
                    "handler": handler.name,
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "status": "event_processed",
            "event_id": event["id"],
            "handler_results": results
        }
```

---

## 🎯 學習路徑建議

### 初學複雜系統 (4-6 週)

**Week 1-2: 理論基礎**
1. 深入理解多 Agent 架構理論
2. 學習設計模式：協調者、管道、事件驅動
3. 閱讀 [Data Science Agent](./data-science.md) 架構分析

**Week 3-4: 實踐入門**  
1. 實作簡化版的 [Academic Research Agent](./academic-research.md)
2. 掌握 Agent 間通訊機制
3. 學習工作流程管理

**Week 5-6: 進階功能**
1. 挑戰 [ML Engineering Agent](./machine-learning-engineering.md)
2. 學習錯誤處理和恢復機制
3. 實作監控和日誌系統

### 企業級開發 (6-10 週)

**Week 1-3: 架構設計**
1. 研究 [Gemini Fullstack Agent](./gemini-fullstack.md) 架構
2. 學習微服務設計模式
3. 掌握 API 設計和文檔

**Week 4-6: 開發實作**
1. 實作 [Marketing Agency Agent](./marketing-agency.md)
2. 學習人機協作模式
3. 整合外部服務和 API

**Week 7-10: 生產部署**
1. 學習容器化和編排
2. 實作監控和告警系統
3. 性能優化和擴展性設計

### 專家級掌握 (10+ 週)

**持續學習重點**：
1. **架構創新**：設計全新的 Agent 協作模式
2. **性能優化**：大規模系統的性能調優
3. **安全強化**：企業級安全和合規要求
4. **生態整合**：與現有企業系統的深度整合

---

## 🔗 相關資源

### 技術文檔
- **[編程實戰指南](../programming-guide.md)** - 核心編程模式
- **[編程模式指南](../../07-best-practices/programming-patterns.md)** - 進階模式
- **[部署指南](../../05-deployment/README.md)** - 生產部署

### 範例程式庫
- **[ADK Python 官方範例](https://github.com/google/adk-samples/tree/main/python/agents)**
- **[Google Cloud ADK 文檔](https://cloud.google.com/vertex-ai/docs/agent-builder)**

### 社群資源
- **[ADK GitHub Discussions](https://github.com/google/adk-samples/discussions)**
- **[Stack Overflow ADK 標籤](https://stackoverflow.com/questions/tagged/google-adk)**

---

## 💡 成功秘訣

1. **循序漸進**：從簡單的多 Agent 系統開始，逐步增加複雜度
2. **模式優先**：先理解架構模式，再關注實作細節
3. **測試驅動**：複雜系統更需要完善的測試策略
4. **監控為王**：複雜系統的可觀測性至關重要
5. **文檔齊全**：複雜系統需要詳細的架構和 API 文檔

選擇適合您當前水平的複雜 Agent 開始學習，並逐步向更高級的企業級應用挑戰！