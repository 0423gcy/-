"""Priority Service - Multi-factor priority assessment"""
import re
from typing import Dict, Any, List
from app.core.config import settings
from app.services.llm_service import LLMService, get_llm_service


class PriorityService:
    """Ticket priority assessment service"""
    
    # Priority keywords with weights
    URGENT_KEYWORDS = {
        # P0 - Critical
        "P0": [
            "紧急", "急", "马上", "立刻", "立即", "现在",
            "严重", "崩溃", "宕机", "系统故障", "数据丢失",
            "安全漏洞", "泄露", "资金损失", "重大", "全局",
            "全体", "所有用户", "大量用户", "全面", "瘫痪"
        ],
        # P1 - High
        "P1": [
            "重要", "故障", "问题", "无法", "不能", "失败",
            "错误", "异常", "bug", "很多用户", "很多客户",
            "核心功能", "主要功能", "影响", "受阻", "中断"
        ],
        # P2 - Medium
        "P2": [
            "不正常", "有点", "一些用户", "偶尔", "有时",
            "不太", "不太正常", "慢", "卡", "延迟", "等待",
            "不太方便", "影响使用"
        ],
        # P3 - Low
        "P3": [
            "咨询", "询问", "了解", "建议", "希望", "能否",
            "可以", "帮忙", "请问", "想问一下", "了解一下"
        ]
    }
    
    # Emotion indicators
    EMOTION_PATTERNS = {
        "anger_high": ["!!!", "！！", "太过分", "太差", "垃圾", "坑人", "骗子", "投诉", "赔偿"],
        "anger_medium": ["!!", "！！", "不满", "生气", "着急", "急", "麻烦"],
        "frustration": ["一直", "总是", "反复", "多次", "已经", "还没", "都"]
    }
    
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or get_llm_service()
    
    def _count_exclamation(self, text: str) -> int:
        """Count exclamation marks as emotion indicator"""
        return text.count("!") + text.count("！")
    
    def _analyze_emotion(self, text: str) -> float:
        """Analyze emotional intensity (0-10)"""
        score = 0
        
        # Count exclamation marks
        score += min(3, self._count_exclamation(text) * 0.5)
        
        # Check high anger patterns
        for pattern in self.EMOTION_PATTERNS["anger_high"]:
            if pattern in text:
                score += 3
        
        # Check medium anger patterns
        for pattern in self.EMOTION_PATTERNS["anger_medium"]:
            if pattern in text:
                score += 1.5
        
        # Check frustration patterns
        for pattern in self.EMOTION_PATTERNS["frustration"]:
            if pattern in text:
                score += 1
        
        return min(10, score)
    
    def _analyze_keywords(self, text: str) -> Dict[str, float]:
        """Analyze keyword matches for each priority level"""
        text_lower = text.lower()
        scores = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
        matched = {"P0": [], "P1": [], "P2": [], "P3": []}
        
        for level, keywords in self.URGENT_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in text_lower:
                    scores[level] += 1
                    matched[level].append(kw)
        
        return {"scores": scores, "matched": matched}
    
    def _calculate_sla(self, priority: str) -> int:
        """Calculate SLA hours based on priority"""
        sla_map = {
            "P0": 1,   # 1 hour
            "P1": 4,   # 4 hours
            "P2": 24,  # 24 hours
            "P3": 72   # 72 hours (3 days)
        }
        return sla_map.get(priority, 24)
    
    def _rule_based_priority(self, text: str) -> Dict[str, Any]:
        """
        Rule-based priority assessment
        
        Returns:
            Priority result with scores breakdown
        """
        keyword_analysis = self._analyze_keywords(text)
        emotion_score = self._analyze_emotion(text)
        
        scores = keyword_analysis["scores"].copy()
        
        # Add emotion factor
        if emotion_score >= 7:
            scores["P0"] += 2
        elif emotion_score >= 4:
            scores["P1"] += 1
        
        # Determine final priority
        priority_scores = [
            ("P0", scores["P0"]),
            ("P1", scores["P1"]),
            ("P2", scores["P2"]),
            ("P3", scores["P3"])
        ]
        
        # Sort by score descending
        priority_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Get best priority
        best_priority, best_score = priority_scores[0]
        
        # If no clear winner, default to P2
        if best_score == 0:
            best_priority = "P2"
            best_score = 0.5
        
        # Calculate confidence based on score difference
        second_score = priority_scores[1][1] if len(priority_scores) > 1 else 0
        confidence = min(0.95, 0.5 + best_score * 0.15)
        
        # Generate reasoning
        all_matched = []
        for level, keywords in keyword_analysis["matched"].items():
            all_matched.extend(keywords)
        
        reasoning_parts = []
        if all_matched:
            reasoning_parts.append(f"关键词匹配: {', '.join(all_matched[:5])}")
        if emotion_score >= 5:
            reasoning_parts.append(f"情绪强度: {emotion_score:.1f}/10")
        if not reasoning_parts:
            reasoning_parts.append("基于工单类型默认优先级")
        
        return {
            "priority": best_priority,
            "confidence": confidence,
            "reasoning": "; ".join(reasoning_parts),
            "factors": {
                "keyword_score": best_score,
                "emotion_score": emotion_score,
                "keyword_details": keyword_analysis["scores"]
            },
            "sla_hours": self._calculate_sla(best_priority),
            "method": "rule"
        }
    
    async def assess_priority(self, title: str, content: str) -> Dict[str, Any]:
        """
        Assess ticket priority
        
        Args:
            title: Ticket title
            content: Ticket content
            
        Returns:
            Priority assessment with priority level, confidence, and reasoning
        """
        full_text = f"{title}\n{content}"
        
        # Rule-based assessment first (fast)
        rule_result = self._rule_based_priority(full_text)
        
        # If high confidence from rules, use it
        if rule_result["confidence"] >= 0.8:
            return rule_result
        
        # Try LLM for complex cases
        try:
            llm_result = await self.llm.assess_priority(full_text)
            
            # Combine results
            if llm_result.get("confidence", 0) > rule_result["confidence"]:
                llm_result["method"] = "llm"
                llm_result["factors"] = {
                    **llm_result.get("factors", {}),
                    "rule_score": rule_result["factors"]["keyword_score"],
                    "rule_emotion": rule_result["factors"]["emotion_score"]
                }
                return llm_result
            else:
                rule_result["factors"]["llm_priority"] = llm_result.get("priority")
                return rule_result
                
        except Exception:
            # Fallback to rule-based
            return rule_result
