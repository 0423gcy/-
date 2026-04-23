"""Classifier Service - Rule-based + LLM hybrid classification"""
import re
from typing import Dict, List, Any, Optional
from app.core.config import settings
from app.services.llm_service import LLMService, get_llm_service


class ClassifierService:
    """Hybrid ticket classifier using rules and LLM"""
    
    # Keyword mappings for rule-based classification
    KEYWORD_CATEGORIES = {
        "consult": ["咨询", "询问", "请问", "怎么", "如何", "介绍一下", "想知道"],
        "complaint": ["投诉", "不满", "太差", "垃圾", "坑", "骗", "赔偿"],
        "suggestion": ["建议", "希望", "改进", "优化", "增加", "能不能"],
        "tech_support": ["bug", "错误", "闪退", "打不开", "无法登录", "网络错误", "500", "404"],
        "refund": ["退款", "退货", "取消订单", "退款金额", "退款时间"],
        "account": ["账号", "密码", "登录", "注册", "账户", "冻结", "封号"],
        "payment": ["支付", "付款", "扣款", "账单", "发票", "充值"],
        "product": ["产品质量", "损坏", "瑕疵", "假货", "过期", "包装"],
        "logistics": ["快递", "物流", "发货", "收货", "配送", "签收", "物流信息"]
    }
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        self.llm = llm_service or get_llm_service()
        self.categories = settings.TICKET_CATEGORIES
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        text = text.lower()
        keywords = []
        for category, kws in self.KEYWORD_CATEGORIES.items():
            for kw in kws:
                if kw.lower() in text:
                    keywords.append(kw)
        return list(set(keywords))
    
    def _rule_based_classify(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Rule-based classification using keywords
        
        Returns:
            Dict with 'category' and 'confidence', or None if uncertain
        """
        text_lower = text.lower()
        
        # Score each category
        scores = {}
        for category, keywords in self.KEYWORD_CATEGORIES.items():
            score = sum(1 for kw in keywords if kw.lower() in text_lower)
            if score > 0:
                scores[category] = score
        
        if not scores:
            return None
        
        # Get best match
        best_category = max(scores, key=scores.get)
        confidence = min(0.9, 0.5 + scores[best_category] * 0.2)  # Cap at 0.9
        
        matched_keywords = [kw for kw in self.KEYWORD_CATEGORIES[best_category] 
                           if kw.lower() in text_lower]
        
        return {
            "category": best_category,
            "confidence": confidence,
            "reasoning": f"关键词匹配: {', '.join(matched_keywords)}",
            "keywords_matched": matched_keywords,
            "method": "rule"
        }
    
    async def classify(self, title: str, content: str) -> Dict[str, Any]:
        """
        Classify ticket into category
        
        Args:
            title: Ticket title
            content: Ticket content
            
        Returns:
            Classification result with category, confidence, reasoning
        """
        full_text = f"{title}\n{content}"
        
        # First try rule-based classification
        rule_result = self._rule_based_classify(full_text)
        
        # If rule-based has high confidence (>0.7), use it
        if rule_result and rule_result["confidence"] >= 0.7:
            return rule_result
        
        # Otherwise, use LLM for better accuracy
        try:
            llm_result = await self.llm.classify(
                full_text,
                self.categories
            )
            
            # If LLM has higher confidence, use it
            if rule_result:
                if llm_result.get("confidence", 0) > rule_result["confidence"]:
                    llm_result["method"] = "llm"
                    llm_result["keywords_matched"] = rule_result.get("keywords_matched", [])
                    return llm_result
                else:
                    # Combine results
                    rule_result["confidence"] = max(
                        rule_result["confidence"],
                        llm_result.get("confidence", 0.5)
                    )
                    return rule_result
            else:
                llm_result["method"] = "llm"
                llm_result["keywords_matched"] = self._extract_keywords(full_text)
                return llm_result
                
        except Exception as e:
            # Fallback to rule-based if LLM fails
            if rule_result:
                return rule_result
            return {
                "category": "other",
                "confidence": 0.5,
                "reasoning": f"分类失败，使用默认分类: {str(e)}",
                "keywords_matched": [],
                "method": "fallback"
            }
    
    async def batch_classify(
        self,
        tickets: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Batch classify multiple tickets
        
        Args:
            tickets: List of dicts with 'title' and 'content'
            
        Returns:
            List of classification results
        """
        results = []
        for ticket in tickets:
            result = await self.classify(
                ticket.get("title", ""),
                ticket.get("content", "")
            )
            results.append(result)
        return results
