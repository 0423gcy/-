"""Import FAQ data from CSV"""
import csv
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.faq import FAQ

def import_faqs_from_csv(csv_file: str):
    """Import FAQs from CSV file"""
    db = SessionLocal()
    
    # Check existing count
    existing_count = db.query(FAQ).count()
    print(f"现有 FAQ 数量: {existing_count}")
    
    # Read CSV
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print(f"CSV 文件中共有 {len(rows)} 条 FAQ")
    
    # Import each FAQ
    imported = 0
    for row in rows:
        # Check if FAQ already exists
        existing = db.query(FAQ).filter(FAQ.question == row['question']).first()
        if existing:
            continue
        
        faq = FAQ(
            question=row['question'],
            answer=row['answer'],
            category=row.get('category', 'other'),
            keywords=row.get('keywords', ''),
            is_active=True
        )
        db.add(faq)
        imported += 1
    
    db.commit()
    new_count = db.query(FAQ).count()
    print(f"导入完成! 新增 {imported} 条, 总计 {new_count} 条")
    
    db.close()

if __name__ == "__main__":
    import_faqs_from_csv("../FAQ_knowledge_base.csv")
