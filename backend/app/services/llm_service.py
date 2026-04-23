"""LLM Service - Unified interface for LLM providers"""
import os
from typing import Optional, List, Dict, Any
from app.core.config import settings
import httpx


class LLMService:
    """Unified LLM service supporting OpenAI and local models"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.model_name = settings.MODEL_NAME
        self._client = None
    
    @property
    def client(self):
        """Lazy initialization of LLM client"""
        if self._client is None:
            if self.provider == "openai":
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY"),
                    base_url=settings.OPENAI_BASE_URL
                )
            else:
                # Local model via OpenAI-compatible API
                from openai import OpenAI
                self._client = OpenAI(
                    base_url=settings.LOCAL_MODEL_URL,
                    api_key="dummy"  # Local models usually don't require API key
                )
        return self._client
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """
        Send chat request to LLM
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated response text
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False,  # Disable streaming for compatibility
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            raise LLMError(f"Failed to get LLM response: {str(e)}")
    
    async def classify(
        self,
        text: str,
        categories: List[str],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Classify text into categories
        
        Args:
            text: Text to classify
            categories: List of category options
            system_prompt: Optional system prompt
            
        Returns:
            Dict with 'category', 'confidence', and 'reasoning'
        """
        if system_prompt is None:
            system_prompt = f"""你是一个专业的客服工单分类助手。
请根据工单内容，将其分类到最合适的类别中。
可选类别：{', '.join(categories)}

请以JSON格式返回结果：
{{
    "category": "分类名称",
    "confidence": 0.0-1.0之间的置信度,
    "reasoning": "分类理由",
    "keywords_matched": ["匹配的关键词列表"]
}}

只返回JSON，不要有其他内容。"""
        
        user_prompt = f"工单标题和内容：\n{text}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self.chat(messages, temperature=0.3)
        
        # Parse JSON response
        try:
            import json
            # Extract JSON from response
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            result = json.loads(response.strip())
            return result
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "category": categories[0] if categories else "other",
                "confidence": 0.5,
                "reasoning": response,
                "keywords_matched": []
            }
    
    async def assess_priority(
        self,
        text: str,
        priority_levels: List[str] = ["P0", "P1", "P2", "P3"]
    ) -> Dict[str, Any]:
        """
        Assess ticket priority
        
        Args:
            text: Ticket text
            priority_levels: Priority level options
            
        Returns:
            Dict with 'priority', 'confidence', 'reasoning', and 'factors'
        """
        system_prompt = """你是一个专业的客服工单优先级评估助手。
请根据工单内容，评估其紧急程度。

优先级定义：
- P0（紧急）：系统崩溃、数据丢失、安全漏洞、影响大量用户
- P1（高）：核心功能故障、业务受阻、用户无法完成主要操作
- P2（中）：功能异常但有替代方案、非核心问题、部分用户受影响
- P3（低）：咨询、建议、轻微问题、个别用户体验问题

请分析以下因素并给出评分：
1. 关键词（紧急、严重、崩溃等）
2. 用户情绪（叹号数量、感叹词、态度）
3. 问题影响范围（单一用户、多个用户、大量用户）
4. 业务重要性

请以JSON格式返回：
{
    "priority": "P0/P1/P2/P3",
    "confidence": 0.0-1.0,
    "reasoning": "评估理由",
    "factors": {
        "keyword_score": 0-10,
        "emotion_score": 0-10,
        "impact_score": 0-10,
        "urgency_score": 0-10
    },
    "sla_hours": 建议的SLA处理小时数
}

只返回JSON，不要有其他内容。"""
        
        user_prompt = f"工单内容：\n{text}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self.chat(messages, temperature=0.3)
        
        try:
            import json
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            result = json.loads(response.strip())
            return result
        except json.JSONDecodeError:
            return {
                "priority": "P2",
                "confidence": 0.5,
                "reasoning": response,
                "factors": {},
                "sla_hours": 24
            }
    
    async def generate_faq_answer(
        self,
        question: str,
        context: Optional[str] = None,
        matched_faqs: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate answer for a question
        
        Args:
            question: User question
            context: Additional context
            matched_faqs: Matched FAQ entries for reference
            
        Returns:
            Generated answer
        """
        system_prompt = """你是一个专业、友好的客服助手。请根据以下信息，用专业且亲切的语气回答用户的问题。

回答要求：
1. 语言简洁明了，易于理解
2. 如果有参考的FAQ内容，优先使用FAQ内容
3. 如果无法回答，说明会转接人工处理
4. 保持专业、耐心的服务态度
5. 如果涉及隐私或敏感信息，请谨慎处理"""
        
        user_content = f"用户问题：{question}\n\n"
        
        if matched_faqs:
            user_content += "参考知识库内容：\n"
            for i, faq in enumerate(matched_faqs[:3], 1):
                user_content += f"[FAQ {i}]\n问题：{faq.get('question', '')}\n答案：{faq.get('answer', '')}\n\n"
        
        if context:
            user_content += f"\n附加上下文：{context}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        return await self.chat(messages, temperature=0.7)
    
    async def detect_production_line(
        self,
        text: str,
        production_lines: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Detect which production line a ticket belongs to
        
        Args:
            text: Ticket text
            production_lines: List of production line options
            
        Returns:
            Dict with 'production_line', 'confidence', 'reasoning'
        """
        if production_lines is None:
            production_lines = settings.PRODUCTION_LINES
        
        system_prompt = f"""你是一个业务线识别助手。
请根据工单内容，识别它属于哪个业务线/产品线。

可选业务线：{', '.join(production_lines)}

请以JSON格式返回：
{{
    "production_line": "识别的业务线",
    "confidence": 0.0-1.0,
    "reasoning": "识别理由"
}}

只返回JSON，不要有其他内容。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"工单内容：\n{text}"}
        ]
        
        response = await self.chat(messages, temperature=0.3)
        
        try:
            import json
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            return json.loads(response.strip())
        except json.JSONDecodeError:
            return {
                "production_line": "其他",
                "confidence": 0.5,
                "reasoning": response
            }


class LLMError(Exception):
    """LLM service error"""
    pass


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get LLM service singleton"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
