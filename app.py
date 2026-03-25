# Sadman Sakib Hassan

from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)


def connect():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="portal"
    )


@app.route("/")
def dashboard():
    con = connect()
    cur = con.cursor(dictionary=True)

    # Compliance Score
    cur.execute("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN Status='Compliant' THEN 1 ELSE 0 END) as compliant
        FROM Records
    """)
    score_data = cur.fetchone()

    total = score_data["total"] or 0
    compliant = score_data["compliant"] or 0
    score = int((compliant / total) * 100) if total else 0

    # Findings (non-compliant)
    cur.execute("""
        SELECT a.Name, r.Status
        FROM Records r
        JOIN Assets a ON r.AssetID = a.AssetID
        WHERE r.Status != 'Compliant'
    """)
    findings = cur.fetchall()

    # Security Summary
    cur.execute("""
        SELECT 
            SUM(Status='Critical') as critical,
            SUM(Status='High') as high,
            SUM(Status='Medium') as medium,
            SUM(Status='Low') as low
        FROM Records
    """)
    summary = cur.fetchone()

    summary = {
        "critical": summary["critical"] or 0,
        "high": summary["high"] or 0,
        "medium": summary["medium"] or 0,
        "low": summary["low"] or 0
    }

    # Recommended Actions
    actions = []

    if summary["critical"] > 0:
        actions.append("Resolve critical issues immediately")

    if summary["high"] > 0:
        actions.append("Review high severity issues")

    if score < 85:
        actions.append("Improve overall compliance")

    con.close()

    return render_template("dashboard.html",
                           score=score,
                           findings=findings,
                           summary=summary,
                           actions=actions)


if __name__ == "__main__":
    app.run(debug=True)
































