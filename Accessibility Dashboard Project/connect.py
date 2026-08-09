import csv
import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Bristol123",
    database="Accessibility_Dashboard"
)

cursor = conn.cursor(buffered=True)

with open("universities_full_scores.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        uni_url = row["URL"].strip()
        run_time = row["Run Time"].strip()

        # 1️ Get uni_id
        cursor.execute("SELECT uni_id FROM University WHERE uni_url=%s", (uni_url,))
        uni_id = cursor.fetchone()[0]

        # 2️ Get run_id
        cursor.execute("""
            SELECT run_id FROM Lighthouse_run
            WHERE uni_id=%s AND run_date=%s
        """, (uni_id, run_time))
        run_id = cursor.fetchone()[0]

        # 3️ Insert only failed accessibility audits
        category = row["Category"].strip().lower()
        audit_title = row.get("Audit Title", "").strip()
        result = row.get("Result", "").strip().lower()

        if category == "accessibility" and audit_title and result == "fail":
            cursor.execute("""
                INSERT INTO Audit_result (run_id, audits)
                VALUES (%s, %s)
            """, (run_id, audit_title))

conn.commit()
cursor.close()
conn.close()

print("Audit_result inserted successfully.")