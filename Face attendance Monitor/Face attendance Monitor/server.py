from flask import Flask, request
import sqlite3
from datetime import datetime

app = Flask(__name__)

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    data = request.json
    name = data['name']

    date = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attendance (name, date, status)
        VALUES (?, ?, 'Present')
    """, (name, date))

    conn.commit()
    conn.close()

    return {"message": "Attendance Marked"}

if __name__ == "__main__":
    app.run(port=5001, debug=True)