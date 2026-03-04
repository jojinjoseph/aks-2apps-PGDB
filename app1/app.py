from flask import Flask, request
import psycopg2
import os
import logging

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

def get_connection():
    logging.info("inside the connection")
    return psycopg2.connect(
        host=os.environ['DB_HOST'],
        database=os.environ['DB_NAME'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
        sslmode='require'
    )

@app.route("/app1/add_user/<name>")
def add_user(name):   # <--- must match the <name> in route
    logging.info("inside the add")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (name) VALUES (%s)", (name,))
    conn.commit()
    cur.close()
    conn.close()
    return {"message": f"User '{name}' added successfully"}

@app.route("/")
def home():
    logging.info("inside the default")
    return "App1 v7 Running"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)