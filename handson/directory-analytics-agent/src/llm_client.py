"""
LiteLLM Client for Ollama Integration

使用 LiteLLM 與本地 Ollama 服務進行通信的客戶端
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
import json

import litellm
from litellm import acompletion


class LiteLLMClient:
    """LiteLLM 客戶端，用於與 Ollama 交互"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = config.get("model", "ollama/qwen2.5:20b")
        self.base_url = config.get("base_url", "http://localhost:11434")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 4000)
        
        # 設置 LiteLLM 的 Ollama 配置
        self._setup_litellm()
        
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def _setup_litellm(self):
        """設置 LiteLLM 配置"""
        # 設置 Ollama 基礎 URL
        litellm.api_base = self.base_url
        
        # 禁用日誌以減少噪音
        litellm.set_verbose = False
        
        self.logger.info(f"LiteLLM 已配置，模型: {self.model}, 基礎URL: {self.base_url}")
    
    async def generate_completion(self, prompt: str, 
                                system_prompt: Optional[str] = None,
                                **kwargs) -> str:
        """生成基本完成"""
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            response = await acompletion(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", self.temperature),
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                **kwargs
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            self.logger.error(f"LLM 完成生成失敗: {e}")
            raise
    
    async def generate_report(self, analysis_data: str) -> str:
        """生成目錄分析報告"""
        system_prompt = """
你是一個專業的數據分析師，專門分析文件系統和目錄結構。
請基於提供的數據生成專業、詳細且實用的分析報告。

報告應包含：
1. 執行摘要
2. 詳細分析
3. 發現和洞察
4. 建議和行動項目

使用清晰的 Markdown 格式，並確保內容專業且易於理解。
"""
        
        try:
            report = await self.generate_completion(
                prompt=analysis_data,
                system_prompt=system_prompt,
                temperature=0.3  # 較低溫度以獲得更一致的結果
            )
            
            return report
            
        except Exception as e:
            self.logger.error(f"報告生成失敗: {e}")
            raise
    
    async def analyze_file_patterns(self, file_data: Dict[str, Any]) -> str:
        """分析文件模式和趨勢"""
        system_prompt = """
你是一個文件系統專家，擅長識別文件組織模式和潛在問題。
分析提供的文件數據，識別：
1. 文件命名模式
2. 目錄結構模式
3. 潛在的組織問題
4. 優化建議
"""
        
        prompt = f"""
請分析以下文件數據並提供洞察：

{json.dumps(file_data, indent=2, ensure_ascii=False)}

請提供詳細的模式分析和建議。
"""
        
        try:
            analysis = await self.generate_completion(
                prompt=prompt,
                system_prompt=system_prompt
            )
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"文件模式分析失敗: {e}")
            raise
    
    async def generate_cleanup_suggestions(self, stats: Dict[str, Any]) -> List[str]:
        """生成清理建議"""
        system_prompt = """
你是一個存儲優化專家。基於目錄統計數據，提供具體的清理和優化建議。
返回 JSON 格式的建議列表，每個建議包含行動和理由。
"""
        
        prompt = f"""
基於以下目錄統計數據，提供清理和優化建議：

{json.dumps(stats, indent=2, ensure_ascii=False)}

請返回 JSON 格式：
{{
  "suggestions": [
    {{
      "action": "具體行動",
      "reason": "行動理由",
      "priority": "high/medium/low",
      "estimated_savings": "預估節省空間"
    }}
  ]
}}
"""
        
        try:
            response = await self.generate_completion(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.2
            )
            
            # 嘗試解析 JSON 響應
            try:
                suggestions_data = json.loads(response)
                return suggestions_data.get("suggestions", [])
            except json.JSONDecodeError:
                # 如果 JSON 解析失敗，返回文本響應
                return [{"action": response, "reason": "LLM提供的建議", "priority": "medium"}]
            
        except Exception as e:
            self.logger.error(f"清理建議生成失敗: {e}")
            raise
    
    async def explain_chart(self, chart_type: str, data_summary: Dict[str, Any]) -> str:
        """解釋圖表含義"""
        system_prompt = f"""
你是一個數據可視化專家。請解釋 {chart_type} 圖表的含義和洞察。
使用簡潔、清晰的語言，幫助用戶理解數據故事。
"""
        
        prompt = f"""
請解釋以下 {chart_type} 圖表的數據含義：

{json.dumps(data_summary, indent=2, ensure_ascii=False)}

請提供：
1. 圖表顯示的主要信息
2. 重要的數據模式或趨勢
3. 值得注意的異常或特點
4. 對用戶的實際意義
"""
        
        try:
            explanation = await self.generate_completion(
                prompt=prompt,
                system_prompt=system_prompt
            )
            
            return explanation
            
        except Exception as e:
            self.logger.error(f"圖表解釋生成失敗: {e}")
            raise
    
    async def health_check(self) -> bool:
        """檢查 LLM 服務健康狀態"""
        try:
            test_response = await self.generate_completion(
                prompt="請回答：健康檢查",
                max_tokens=50
            )
            
            return len(test_response.strip()) > 0
            
        except Exception as e:
            self.logger.error(f"LLM 健康檢查失敗: {e}")
            return False
    
    async def batch_analysis(self, tasks: List[Dict[str, Any]]) -> List[str]:
        """批量分析任務"""
        results = []
        
        for i, task in enumerate(tasks):
            try:
                self.logger.info(f"處理批量任務 {i+1}/{len(tasks)}")
                
                result = await self.generate_completion(
                    prompt=task["prompt"],
                    system_prompt=task.get("system_prompt"),
                    **task.get("kwargs", {})
                )
                
                results.append(result)
                
                # 添加小延遲以避免過載
                await asyncio.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"批量任務 {i+1} 失敗: {e}")
                results.append(f"錯誤: {str(e)}")
        
        return results


# 測試函數
async def test_llm_client():
    """測試 LLM 客戶端"""
    config = {
        "model": "ollama/qwen2.5:20b",
        "base_url": "http://localhost:11434",
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    client = LiteLLMClient(config)
    
    # 健康檢查
    print("執行健康檢查...")
    is_healthy = await client.health_check()
    print(f"LLM 服務狀態: {'正常' if is_healthy else '異常'}")
    
    if is_healthy:
        # 測試基本完成
        print("\n測試基本完成...")
        response = await client.generate_completion(
            prompt="請簡要介紹什麼是目錄分析？"
        )
        print(f"響應: {response}")
        
        # 測試報告生成
        print("\n測試報告生成...")
        test_data = {
            "total_files": 150,
            "total_size": 1024*1024*100,  # 100MB
            "file_types": {"py": 50, "txt": 30, "jpg": 20}
        }
        
        report = await client.generate_report(json.dumps(test_data))
        print(f"生成的報告: {report[:200]}...")


if __name__ == "__main__":
    asyncio.run(test_llm_client())