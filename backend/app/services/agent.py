"""Agent Service - Main orchestration service"""
import asyncio
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.ticket import Ticket, TicketStatus
from app.models.faq import FAQ
from app.services.llm_service import LLMService, get_llm_service
from app.services.classifier import ClassifierService
from app.services.priority import PriorityService
from app.services.faq_service import FAQService
from app.services.router import RouterService
from app.services.feishu_notifier import feishu_notifier
from app.core.config import settings


class AgentService:
    """
    Main agent service that orchestrates all sub-services
    
    Coordinates:
    - Ticket classification
    - Priority assessment
    - FAQ matching and auto-reply
    - Team routing
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.llm = get_llm_service()
        self.classifier = ClassifierService(self.llm)
        self.priority_service = PriorityService(self.llm)
        self.faq_service = FAQService(db, self.llm)
        self.router = RouterService(db)
    
    async def analyze_ticket(
        self,
        ticket_id: int,
        auto_assign: bool = True
    ) -> Dict[str, Any]:
        """
        Full analysis of a ticket
        
        Args:
            ticket_id: Ticket ID to analyze
            auto_assign: Whether to auto-assign team
            
        Returns:
            Complete analysis result
        """
        start_time = time.time()
        
        # Get ticket
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return {"error": "工单不存在"}
        
        # Analysis results
        result = {
            "ticket_id": ticket_id,
            "timestamp": datetime.now().isoformat(),  # Convert to ISO string for JSON serialization
            "model_used": self.llm.model_name
        }
        
        # 并行执行所有LLM调用 - 优化性能
        async def classify_task():
            if settings.AUTO_CLASSIFY_ENABLED:
                return await self.classifier.classify(ticket.title, ticket.content)
            return None
        
        async def priority_task():
            if settings.AUTO_PRIORITY_ENABLED:
                return await self.priority_service.assess_priority(ticket.title, ticket.content)
            return None
        
        async def production_line_task():
            try:
                return await self.llm.detect_production_line(
                    f"{ticket.title}\n{ticket.content}",
                    settings.PRODUCTION_LINES
                )
            except Exception:
                return {"production_line": "其他", "confidence": 0.5, "reasoning": "检测失败，使用默认值"}
        
        async def faq_task():
            return await self.faq_service.answer_question(
                f"{ticket.title}\n{ticket.content}",
                use_llm=True,
                category=None  # 先不传category，等分类完成
            )
        
        # 并行执行所有任务
        category_result, priority_result, line_result, faq_result = await asyncio.gather(
            classify_task(),
            priority_task(),
            production_line_task(),
            faq_task()
        )
        
        # 处理分类结果
        if settings.AUTO_CLASSIFY_ENABLED and category_result:
            result["classification"] = {
                "category": category_result.get("category"),
                "confidence": category_result.get("confidence", 0),
                "reasoning": category_result.get("reasoning", ""),
                "keywords_matched": category_result.get("keywords_matched", []),
                "method": category_result.get("method", "unknown")
            }
            ticket.category = category_result.get("category")
            
            # 如果分类完成且FAQ尚未确定category，用分类结果重新匹配FAQ
            if ticket.category and not faq_result.get("matched"):
                faq_result = await self.faq_service.answer_question(
                    f"{ticket.title}\n{ticket.content}",
                    use_llm=True,
                    category=ticket.category
                )
        
        # 处理优先级结果
        if settings.AUTO_PRIORITY_ENABLED and priority_result:
            result["priority"] = {
                "priority": priority_result.get("priority"),
                "confidence": priority_result.get("confidence", 0),
                "reasoning": priority_result.get("reasoning", ""),
                "factors": priority_result.get("factors", {}),
                "sla_hours": priority_result.get("sla_hours"),
                "method": priority_result.get("method", "unknown")
            }
            ticket.priority = priority_result.get("priority")
            sla_hours = priority_result.get("sla_hours", 24)
            ticket.sla_due_time = datetime.now() + timedelta(hours=sla_hours)
        
        # 处理产线检测结果
        result["production_line"] = {
            "production_line": line_result.get("production_line", "其他"),
            "confidence": line_result.get("confidence", 0),
            "reasoning": line_result.get("reasoning", "")
        }
        ticket.production_line = line_result.get("production_line", "其他")
        
        # 处理FAQ匹配结果
        print(f"[DEBUG] faq_result = {faq_result}")
        result["faq_match"] = {
            "matched": faq_result.get("matched", False),
            "faq_id": faq_result.get("faq_id"),
            "answer": faq_result.get("answer"),
            "confidence": faq_result.get("confidence", 0),
            "matched_question": faq_result.get("matched_question"),
            "source": faq_result.get("source")
        }
        
        # 5. Determine if auto-reply is possible
        auto_reply = None
        needs_transfer = False
        transfer_reason = None
        suggested_action = "pending_review"
        
        # 只要FAQ匹配成功就自动回复
        matched = faq_result.get("matched", False)
        confidence = faq_result.get("confidence", 0)
        print(f"[DEBUG] matched={matched}, confidence={confidence}, threshold={settings.FAQ_CONFIDENCE_THRESHOLD}")
        
        if matched:
            auto_reply = faq_result.get("answer")
            suggested_action = "auto_reply"
            ticket.status = TicketStatus.AUTO_REPLIED.value
            ticket.auto_reply = auto_reply
            print(f"[DEBUG] Status updated to AUTO_REPLIED!")
        elif faq_result.get("confidence", 0) >= 0.5:
            # Medium confidence - offer as suggestion
            auto_reply = faq_result.get("answer")
            suggested_action = "suggested_reply"
        else:
            # Low confidence - needs human review
            needs_transfer = True
            transfer_reason = "FAQ匹配置信度过低，需要人工处理"
            suggested_action = "transfer"
        
        # Check priority for escalation
        if ticket.priority == "P0" and not auto_reply:
            needs_transfer = True
            transfer_reason = "紧急工单，需要立即人工处理"
            suggested_action = "escalate"
        
        result["routing"] = {
            "needs_transfer": needs_transfer,
            "transfer_reason": transfer_reason,
            "suggested_action": suggested_action,
            "auto_reply": auto_reply
        }
        
        # 6. Team Assignment
        if auto_assign:
            team_result = self.router.assign_ticket(ticket_id)
            if team_result.get("success"):
                result["routing"]["recommended_team_id"] = team_result.get("team_id")
                result["routing"]["recommended_team_name"] = team_result.get("team_name")
                result["routing"]["routing_reason"] = "自动分配"
            else:
                result["routing"]["assignment_error"] = team_result.get("error")
        
        # Save analysis result
        ticket.analysis_result = result
        ticket.confidence = str(result.get("classification", {}).get("confidence", 0))
        
        self.db.commit()
        
        # Calculate processing time
        result["processing_time_ms"] = (time.time() - start_time) * 1000
        
        # 发送飞书通知
        try:
            await feishu_notifier.send_ticket_notification(
                ticket={
                    "id": ticket.id,
                    "title": ticket.title,
                    "content": ticket.content,
                    "priority": ticket.priority,
                    "category": ticket.category,
                    "production_line": ticket.production_line,
                    "customer_name": ticket.customer_name,
                    "customer_id": ticket.customer_id,
                    "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
                    "status": ticket.status,
                },
                analysis_result=result
            )
        except Exception as e:
            # 飞书通知失败不影响主流程
            print(f"飞书通知发送失败: {e}")
        
        return result
    
    async def generate_reply(self, ticket_id: int) -> Optional[str]:
        """
        Generate reply for a ticket
        
        Args:
            ticket_id: Ticket ID
            
        Returns:
            Generated reply text or None
        """
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return None
        
        # Try FAQ first
        faq_result = await self.faq_service.answer_question(
            f"{ticket.title}\n{ticket.content}",
            use_llm=True,
            category=ticket.category
        )
        
        if faq_result.get("matched"):
            return faq_result.get("answer")
        
        # Fallback to pure LLM
        try:
            return await self.llm.generate_faq_answer(
                f"{ticket.title}\n{ticket.content}"
            )
        except Exception:
            return None
    
    def transfer_to_human(
        self,
        ticket_id: int,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Transfer ticket to human agent
        
        Args:
            ticket_id: Ticket ID
            reason: Transfer reason
            
        Returns:
            Transfer result
        """
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return {"success": False, "error": "工单不存在"}
        
        ticket.status = TicketStatus.TRANSFERRED.value
        
        # Update analysis result
        if ticket.analysis_result:
            ticket.analysis_result["routing"]["needs_transfer"] = True
            ticket.analysis_result["routing"]["transfer_reason"] = reason or "用户请求转人工"
            ticket.analysis_result["routing"]["suggested_action"] = "transfer"
        
        self.db.commit()
        
        return {
            "success": True,
            "ticket_id": ticket_id,
            "status": ticket.status,
            "reason": reason
        }
