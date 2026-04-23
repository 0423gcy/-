"""Database initialization script"""
import sys
import os
import io

# 设置输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, Base, SessionLocal
from app.models import Ticket, FAQ, Team, User
from app.core.config import settings
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def init_database():
    """Initialize database with tables and sample data"""
    print("📦 初始化数据库...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ 数据表创建完成")
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Team).count() > 0:
            print("⚠️ 数据已存在，跳过初始化")
            return
        
        # Create sample teams
        teams = [
            Team(
                name="技术支持组",
                description="负责技术问题和故障处理",
                categories="tech_support,product",
                production_lines="支付系统,客服系统",
                max_capacity=20,
                current_load=0
            ),
            Team(
                name="售后客服组",
                description="负责退款、投诉等售后问题",
                categories="refund,complaint,account",
                production_lines="电商平台",
                max_capacity=30,
                current_load=0
            ),
            Team(
                name="咨询解答组",
                description="负责产品咨询和使用指导",
                categories="consult,suggestion",
                production_lines="电商平台,物流系统",
                max_capacity=25,
                current_load=0
            ),
            Team(
                name="物流跟进组",
                description="负责物流问题和配送咨询",
                categories="logistics",
                production_lines="物流系统",
                max_capacity=15,
                current_load=0
            ),
            Team(
                name="综合处理组",
                description="负责其他类型工单",
                categories="payment,other",
                production_lines="其他",
                max_capacity=20,
                current_load=0
            )
        ]
        
        for team in teams:
            db.add(team)
        db.commit()
        print(f"✅ 创建了 {len(teams)} 个客服组")
        
        # Create admin user
        admin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=pwd_context.hash("admin123"),
            full_name="系统管理员",
            role="admin",
            is_active=True
        )
        db.add(admin)
        
        # Create sample agents
        agents = [
            User(
                username="agent1",
                email="agent1@example.com",
                hashed_password=pwd_context.hash("agent123"),
                full_name="张三",
                role="agent",
                team_id=1,
                is_active=True
            ),
            User(
                username="agent2",
                email="agent2@example.com",
                hashed_password=pwd_context.hash("agent123"),
                full_name="李四",
                role="agent",
                team_id=2,
                is_active=True
            ),
            User(
                username="manager1",
                email="manager1@example.com",
                hashed_password=pwd_context.hash("manager123"),
                full_name="王经理",
                role="manager",
                team_id=1,
                is_active=True
            )
        ]
        
        for agent in agents:
            db.add(agent)
        db.commit()
        print(f"✅ 创建了 1 个管理员和 {len(agents)} 个客服账号")
        
        # Create sample FAQs
        faqs = [
            FAQ(
                question="如何修改密码？",
                answer="您可以通过以下步骤修改密码：1. 登录账号；2. 进入【个人中心】-【账号设置】；3. 点击【修改密码】；4. 输入原密码和新密码；5. 点击确认完成修改。如有其他问题，请联系客服。",
                category="account",
                keywords="密码,修改,忘记密码,重置",
                is_active=True
            ),
            FAQ(
                question="如何申请退款？",
                answer="退款申请流程：1. 登录账号，进入【我的订单】；2. 找到需要退款的订单，点击【申请退款】；3. 选择退款原因；4. 提交申请后，我们的客服将在1-3个工作日内处理。退款将原路返回至您的支付账户。",
                category="refund",
                keywords="退款,退货,取消订单,退款流程",
                is_active=True
            ),
            FAQ(
                question="订单什么时候发货？",
                answer="正常情况下，订单付款成功后，我们将在24小时内安排发货。发货后，您可以通过订单详情查看物流信息。如遇特殊情况（如缺货、节假日），可能会有延迟，请您谅解。",
                category="logistics",
                keywords="发货,物流,配送,发货时间,发货速度",
                is_active=True
            ),
            FAQ(
                question="如何联系人工客服？",
                answer="您可以通过以下方式联系人工客服：1. 在APP内点击【在线客服】；2. 拨打客服热线：400-XXX-XXXX（工作日9:00-18:00）；3. 关注微信公众号留言。人工客服将尽快为您解答。",
                category="consult",
                keywords="人工客服,联系客服,客服电话,在线客服,转人工",
                is_active=True
            ),
            FAQ(
                question="支付失败了怎么办？",
                answer="支付失败可能有以下原因：1. 网络不稳定，请检查网络后重试；2. 银行卡限额，请联系银行调整限额；3. 支付密码错误；4. 账户余额不足。请根据具体情况处理，如仍有问题，请联系客服协助解决。",
                category="payment",
                keywords="支付,付款,支付失败,扣款,银行卡",
                is_active=True
            ),
            FAQ(
                question="App无法登录怎么办？",
                answer="App无法登录的解决方法：1. 检查网络连接是否正常；2. 确认账号密码是否正确；3. 清除App缓存后重新登录；4. 更新到最新版本的App；5. 如忘记密码，点击【忘记密码】进行重置。如果以上方法都无效，请联系技术支持。",
                category="tech_support",
                keywords="登录,无法登录,闪退,app问题,打不开",
                is_active=True
            ),
            FAQ(
                question="产品有质量问题怎么处理？",
                answer="如果您收到的产品存在质量问题，请按以下步骤处理：1. 拍照留证；2. 在订单中提交【质量问题反馈】；3. 我们的客服人员将在24小时内与您联系。根据情况，我们将为您提供退换货服务。",
                category="product",
                keywords="产品质量,损坏,瑕疵,假货,质量问题",
                is_active=True
            ),
            FAQ(
                question="如何查看物流信息？",
                answer="查看物流信息的方法：1. 登录App，进入【我的订单】-【订单详情】；2. 点击【查看物流】即可看到实时物流信息。您也可以通过物流单号在快递100等平台查询。",
                category="logistics",
                keywords="物流信息,快递查询,签收,物流状态",
                is_active=True
            )
        ]
        
        for faq in faqs:
            db.add(faq)
        db.commit()
        print(f"✅ 创建了 {len(faqs)} 条FAQ知识库")
        
        # Create sample tickets
        tickets = [
            Ticket(
                title="支付后订单显示未支付",
                content="我刚才用银行卡支付了199元，但是订单状态一直显示未支付，已经等了10分钟了。银行卡已经扣钱了，这是什么情况？非常着急！！",
                category="payment",
                priority="P1",
                production_line="支付系统",
                status="pending",
                customer_id="C001",
                customer_name="测试用户"
            ),
            Ticket(
                title="APP登录不了，一直闪退",
                content="今天打开APP就闪退，版本是最新的，重新安装也没用。安卓手机，系统版本13。严重影响使用了！",
                category="tech_support",
                priority="P1",
                production_line="客服系统",
                status="pending",
                customer_id="C002",
                customer_name="李先生"
            ),
            Ticket(
                title="咨询会员权益问题",
                content="你好，我想问一下会员有什么权益？月卡和年卡有什么区别？有没有优惠活动？",
                category="consult",
                priority="P3",
                production_line="电商平台",
                status="pending",
                customer_id="C003",
                customer_name="王女士"
            ),
            Ticket(
                title="产品质量问题投诉",
                content="太差了！买的产品有明显的瑕疵，外壳还有划痕！这不是我第一次购买了，之前质量还可以，这次太失望了！",
                category="complaint",
                priority="P2",
                production_line="电商平台",
                status="pending",
                customer_id="C004",
                customer_name="张先生"
            )
        ]
        
        for ticket in tickets:
            db.add(ticket)
        db.commit()
        print(f"✅ 创建了 {len(tickets)} 条示例工单")
        
        print("\n🎉 数据库初始化完成！")
        print("\n📋 默认账号信息：")
        print("   管理员: admin / admin123")
        print("   客服: agent1 / agent123")
        print("   主管: manager1 / manager123")
        
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
