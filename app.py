from flask import Flask, request, jsonify
import re
from difflib import SequenceMatcher
import pyodbc

app = Flask(__name__)

# ====== SQL SERVER CONNECTION ======
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=chatbot_db;"
    "Trusted_Connection=yes;"
)

# ====== CLEAN TEXT ======
def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^\w\sก-๙]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()

# ====== FIND ANSWER FROM SQL SERVER ======
def find_answer(user_question: str) -> str:
    uq = normalize(user_question)

    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    cursor.execute("SELECT question, answer FROM qa")
    rows = cursor.fetchall()

    best_answer = None
    best_score = 0

    for row in rows:
        q = normalize(row.question)
        score = similarity(uq, q)

        if score > best_score:
            best_score = score
            best_answer = row.answer

    conn.close()

    if best_score >= 0.45:
        return best_answer

    # ถ้าไม่เจอ บันทึก unanswered
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO unanswered (question) VALUES (?)",
        user_question
    )
    conn.commit()
    conn.close()

    return "ขออภัย ระบบยังไม่มีคำตอบสำหรับคำถามนี้ เจ้าหน้าที่จะติดต่อกลับภายหลัง"

# ====== API ======
@app.route('/ask', methods=['POST'])
def ask():
    data = request.json or {}
    question = data.get('question', '').strip()

    if not question:
        return jsonify({"answer": "กรุณาพิมพ์คำถาม"}), 400

    answer = find_answer(question)
    return jsonify({"answer": answer})

import os

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
