"""FAQ Service - Knowledge base and intelligent Q&A"""
import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.faq import FAQ
from app.core.config import settings
from app.services.llm_service import LLMService, get_llm_service


class FAQService:
    """FAQ intelligent matching and answering service"""
    
    # Simple keyword matching threshold
    KEYWORD_MATCH_THRESHOLD = 0.2
    
    def __init__(self, db: Session, llm_service: LLMService = None):
        self.db = db
        self.llm = llm_service or get_llm_service()
        self.confidence_threshold = settings.FAQ_CONFIDENCE_THRESHOLD
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        text = text.lower().strip()
        # Remove punctuation
        text = re.sub(r'[^\w\s]', ' ', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def _calculate_keyword_similarity(
        self,
        query: str,
        faq_keywords: str
    ) -> tuple[float, List[str]]:
        """
        Calculate similarity based on keywords
        
        Returns:
            (similarity_score, matched_keywords)
        """
        if not faq_keywords:
            return 0.0, []
        
        query_norm = self._normalize_text(query)
        keywords = [kw.strip() for kw in faq_keywords.split(',')]
        
        matched = []
        for kw in keywords:
            kw_norm = self._normalize_text(kw)
            if kw_norm in query_norm or query_norm in kw_norm:
                matched.append(kw)
            # Partial match
            elif len(kw_norm) > 2:
                for word in query_norm.split():
                    if kw_norm[:2] in word or word[:2] in kw_norm:
                        matched.append(kw)
                        break
        
        # Calculate score
        if not keywords:
            return 0.0, []
        
        score = len(set(matched)) / len(keywords)
        return min(1.0, score), list(set(matched))
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        Simple text similarity using word overlap
        
        Returns:
            Similarity score 0-1
        """
        # Normalize texts
        words1 = set(self._normalize_text(text1).split())
        words2 = set(self._normalize_text(text2).split())
        
        if not words1 or not words2:
            return 0.0
        
        # Jaccard similarity
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0
    
    def search_faqs(
        self,
        query: str,
        category: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search FAQs by query
        
        Args:
            query: Search query
            category: Optional category filter
            limit: Maximum number of results
            
        Returns:
            List of matching FAQs with scores
        """
        # Build query
        db_query = self.db.query(FAQ).filter(FAQ.is_active == True)
        
        if category:
            db_query = db_query.filter(FAQ.category == category)
        
        faqs = db_query.all()
        
        results = []
        for faq in faqs:
            # Calculate keyword match
            keyword_score, matched_kw = self._calculate_keyword_similarity(
                query, faq.keywords or ""
            )
            
            # Calculate text similarity
            text_score = self._calculate_text_similarity(query, faq.question)
            
            # Combined score (weighted)
            combined_score = keyword_score * 0.6 + text_score * 0.4
            
            results.append({
                "faq_id": faq.id,
                "question": faq.question,
                "answer": faq.answer,
                "category": faq.category,
                "keywords": faq.keywords,
                "keyword_score": keyword_score,
                "text_score": text_score,
                "combined_score": combined_score,
                "keywords_matched": matched_kw,
                "view_count": faq.view_count,
                "success_rate": faq.success_rate
            })
        
        # Sort by combined score
        results.sort(key=lambda x: x["combined_score"], reverse=True)
        
        return results[:limit]
    
    def find_best_match(
        self,
        query: str,
        category: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Find the best matching FAQ for a query
        
        Returns:
            Best match dict or None if no good match
        """
        matches = self.search_faqs(query, category, limit=5)
        
        if not matches or matches[0]["combined_score"] < self.KEYWORD_MATCH_THRESHOLD:
            return None
        
        return matches[0]
    
    async def answer_question(
        self,
        question: str,
        use_llm: bool = True,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Answer a user question
        
        Args:
            question: User question
            use_llm: Whether to use LLM for enhanced answering
            category: Optional category filter
            
        Returns:
            Answer result with match info
        """
        # Search for matching FAQs
        matches = self.search_faqs(question, category, limit=3)
        
        best_match = matches[0] if matches else None
        
        if not best_match or best_match["combined_score"] < self.KEYWORD_MATCH_THRESHOLD:
            # No good match found
            if use_llm:
                # Try LLM without FAQ context
                try:
                    answer = await self.llm.generate_faq_answer(question)
                    return {
                        "matched": False,
                        "faq_id": None,
                        "answer": answer,
                        "confidence": 0.5,
                        "matched_question": None,
                        "source": "llm"
                    }
                except Exception:
                    pass
            
            return {
                "matched": False,
                "faq_id": None,
                "answer": None,
                "confidence": 0.0,
                "matched_question": None,
                "source": None
            }
        
        # Good match found
        if use_llm and best_match["combined_score"] < 0.7:
            # Enhance answer with LLM
            try:
                llm_answer = await self.llm.generate_faq_answer(
                    question,
                    matched_faqs=[{"question": best_match["question"], "answer": best_match["answer"]}]
                )
                
                # Update FAQ stats
                self._update_faq_stats(best_match["faq_id"], success=True)
                
                return {
                    "matched": True,
                    "faq_id": best_match["faq_id"],
                    "answer": llm_answer,
                    "confidence": best_match["combined_score"],
                    "matched_question": best_match["question"],
                    "source": "llm_enhanced"
                }
            except Exception:
                pass
        
        # Return FAQ answer directly
        self._update_faq_stats(best_match["faq_id"], success=True)
        
        return {
            "matched": True,
            "faq_id": best_match["faq_id"],
            "answer": best_match["answer"],
            "confidence": best_match["combined_score"],
            "matched_question": best_match["question"],
            "source": "faq"
        }
    
    def _update_faq_stats(self, faq_id: int, success: bool = True):
        """Update FAQ statistics"""
        faq = self.db.query(FAQ).filter(FAQ.id == faq_id).first()
        if faq:
            faq.match_count += 1
            if success:
                faq.success_count += 1
            if faq.match_count > 0:
                faq.success_rate = faq.success_count / faq.match_count
            self.db.commit()
    
    def increment_view(self, faq_id: int):
        """Increment FAQ view count"""
        faq = self.db.query(FAQ).filter(FAQ.id == faq_id).first()
        if faq:
            faq.view_count += 1
            self.db.commit()
