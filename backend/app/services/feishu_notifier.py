"""飞书 (Lark) 机器人推送服务"""
import httpx
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)


class FeishuNotifier:
    """飞书群机器人通知器"""
    
    # 优先级颜色映射
    PRIORITY_COLORS = {
        "P0": "red",
        "P1": "orange", 
        "P2": "blue",
        "P3": "green",
    }
    
    # 分类标签映射
    CATEGORY_LABELS = {
        "consult": "咨询",
        "complaint": "投诉",
        "suggestion": "建议",
        "tech_support": "技术支持",
        "refund": "退款",
        "account": "账号问题",
        "payment": "支付问题",
        "product": "产品问题",
        "logistics": "物流问题",
        "other": "其他",
    }
    
    def __init__(self):
        self.webhook_url = settings.FEISHU_WEBHOOK_URL
        self.enabled = settings.FEISHU_WEBHOOK_ENABLED and bool(self.webhook_url)
    
    def _get_category_label(self, category: str) -> str:
        """获取分类中文标签"""
        return self.CATEGORY_LABELS.get(category, category or "未分类")
    
    def _get_priority_color(self, priority: str) -> str:
        """获取优先级颜色"""
        return self.PRIORITY_COLORS.get(priority, "grey")
    
    def _format_content(self, content: str, max_length: int = 200) -> str:
        """截断内容"""
        if not content:
            return "无"
        if len(content) <= max_length:
            return content
        return content[:max_length] + "..."
    
    async def send_ticket_notification(self, ticket: dict, analysis_result: dict = None) -> bool:
        """
        发送工单通知到飞书群
        
        Args:
            ticket: 工单信息
            analysis_result: AI分析结果
            
        Returns:
            bool: 发送是否成功
        """
        if not self.enabled:
            logger.info("飞书推送未启用，跳过通知")
            return False
        
        try:
            # 构建卡片消息
            card = self._build_ticket_card(ticket, analysis_result)
            
            # 发送请求
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    self.webhook_url,
                    json=card,
                    headers={"Content-Type": "application/json"}
                )
                
            if response.status_code == 200:
                logger.info(f"飞书通知发送成功: 工单 #{ticket.get('id', '?')}")
                return True
            else:
                logger.error(f"飞书通知发送失败: {response.status_code} - {response.text}")
                return False
                
        except httpx.TimeoutException:
            logger.error("飞书通知发送超时")
            return False
        except Exception as e:
            logger.error(f"飞书通知发送异常: {str(e)}")
            return False
    
    def _build_ticket_card(self, ticket: dict, analysis_result: dict = None) -> dict:
        """构建飞书卡片消息"""
        priority = ticket.get("priority") or analysis_result.get("priority", {}).get("priority") if analysis_result else ticket.get("priority")
        category = ticket.get("category") or analysis_result.get("classification", {}).get("category") if analysis_result else ticket.get("category")
        
        # 构建卡片元素
        elements = [
            # 工单标题
            {
                "tag": "markdown",
                "content": f"**📋 工单标题**\n{ticket.get('title', '无标题')}"
            },
            {"tag": "hr"},
            
            # 基本信息
            {
                "tag": "markdown",
                "content": self._build_info_section(ticket, priority, category, analysis_result)
            },
            {"tag": "hr"},
            
            # 工单内容
            {
                "tag": "markdown", 
                "content": f"**📝 工单内容**\n{self._format_content(ticket.get('content', ''))}"
            },
        ]
        
        # 底部信息
        elements.append({"tag": "hr"})
        elements.append({
            "tag": "markdown",
            "content": f"🕐 **创建时间**: {ticket.get('created_at', '未知')[:19] if ticket.get('created_at') else '未知'}"
        })
        
        card = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": f"🔔 新工单待处理 - {priority or 'P3'}"
                    },
                    "template": self._get_priority_color(priority or "P3")
                },
                "elements": elements
            }
        }
        
        return card
    
    def _build_info_section(self, ticket: dict, priority: str, category: str, analysis_result: dict = None) -> str:
        """构建信息区域"""
        lines = []
        
        # 优先级
        priority_text = priority or "未评估"
        lines.append(f"⚡ **优先级**: `{priority_text}`")
        
        # 分类
        category_text = self._get_category_label(category)
        lines.append(f"🏷️ **分类**: `{category_text}`")
        
        # 分配团队
        team_name = None
        if analysis_result and analysis_result.get("routing"):
            team_name = analysis_result["routing"].get("recommended_team_name")
        if not team_name:
            team_name = ticket.get("assigned_team_name") or "-"
        lines.append(f"👥 **分配团队**: `{team_name}`")
        
        # 客户信息
        customer_name = ticket.get("customer_name") or "-"
        customer_id = ticket.get("customer_id") or "-"
        lines.append(f"👤 **客户名称**: {customer_name}")
        lines.append(f"🔑 **客户ID**: {customer_id}")
        
        return "\n".join(lines)


# 全局实例
feishu_notifier = FeishuNotifier()
