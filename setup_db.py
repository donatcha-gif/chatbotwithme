import sqlite3
import pandas as pd
import glob
import os

def init_database():
    # 1) เช็คว่า Python อยู่โฟลเดอร์ไหน
    current_dir = os.getcwd()
    print(f"📍 ตอนนี้ Python อยู่ที่: {current_dir}")

    # 2) ค้นหาไฟล์ Excel (.xlsx)
    excel_files = glob.glob("*.xlsx")

    if not excel_files:
        print("❌ ไม่เจอไฟล์ .xlsx เลย!")
        print(f"ไฟล์ที่เจอในโฟลเดอร์นี้: {os.listdir()}")
        return

    # 3) เลือกไฟล์แรกที่เจอ
    target_file = excel_files[0]
    print(f"🔍 เจอไฟล์ Excel แล้ว: {target_file}")

    try:
        # อ่านไฟล์ Excel
        df = pd.read_excel(target_file)

        # เชื่อมต่อ Database
        conn = sqlite3.connect('chatbot.db')

        # บันทึกลงตาราง qa
        df.to_sql('qa', conn, if_exists='replace', index=False)

        # ตารางสำรองคำถามที่ตอบไม่ได้
        conn.execute("""
            CREATE TABLE IF NOT EXISTS unanswered (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT
            )
        """)

        conn.commit()
        conn.close()

        print(f"✅ บันทึกข้อมูล {len(df)} แถว ลง chatbot.db สำเร็จ!")

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")

if __name__ == "__main__":
    init_database()
