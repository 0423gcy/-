import os
import sys
sys.path.insert(0, 'D:/CodeBuddy/Finally_Project/backend')
os.chdir('D:/CodeBuddy/Finally_Project/backend')

import asyncio
from app.core.database import get_db, engine, Base
from app.models.ticket import Ticket, TicketStatus
from app.services.agent import AgentService

async def test_ticket_creation():
    # Create test ticket
    from sqlalchemy.orm import Session
    
    with Session(engine) as db:
        ticket = Ticket(
            title="测试工单",
            content="这是一个测试工单",
            customer_id="1001",
            customer_name="test",
            customer_email="test@example.com",
            status=TicketStatus.PENDING.value
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        
        print(f"Ticket created: ID={ticket.id}")
        
        # Test AI analysis
        try:
            agent = AgentService(db)
            print("Starting AI analysis...")
            result = await agent.analyze_ticket(ticket.id, auto_assign=True)
            print(f"AI Analysis Success!")
            print(f"Category: {result.get('classification', {}).get('category')}")
            print(f"Priority: {result.get('priority', {}).get('priority')}")
        except Exception as e:
            print(f"AI Analysis Error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ticket_creation())
