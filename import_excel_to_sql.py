import pandas as pd
import pyodbc

# อ่าน Excel
df = pd.read_excel("data.xlsx")

# เชื่อม SQL Server
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=chatbot_db;"
    "Trusted_Connection=yes;"
)

cursor = conn.cursor()

# ล้างข้อมูลเก่า (ถ้าต้องการ)
cursor.execute("DELETE FROM qa")
conn.commit()

# ใส่ข้อมูลใหม่
for _, row in df.iterrows():
    cursor.execute(
        "INSERT INTO qa (question, answer) VALUES (?, ?)",
        row["question"],
        row["answer"],
    )

conn.commit()
conn.close()

print("Import เสร็จแล้ว")
