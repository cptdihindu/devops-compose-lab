import os

import psycopg
from flask import Flask, request

app = Flask(__name__)

def connect_db():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3
    )

@app.route("/", methods=["GET", "POST"])
def home():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS visits (
                id SERIAL PRIMARY KEY
            )
        """)

        if request.method == "POST":
            conn.execute("INSERT INTO visits DEFAULT VALUES")

        count = conn.execute(
            "SELECT COUNT(*) FROM visits"
        ).fetchone()[0]

    return {
        "application": "Docker Compose Lab",
        "database": "connected",
        "visits": count
    }

@app.route("/health")
def health():
    try:
        with connect_db() as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy"}, 200
    except psycopg.Error:
        return {"status": "unhealthy"}, 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
