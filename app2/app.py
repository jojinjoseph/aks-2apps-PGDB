from flask import Flask, request
import psycopg2
import os

app = Flask(__name__)

def get_connection():
    return psycopg2.connect(
        host=os.environ['DB_HOST'],
        database=os.environ['DB_NAME'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
        sslmode='require'
    )

@app.route("/add", methods=["POST"])
def add_order():
    product = request.json["product"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO orders (product) VALUES (%s)", (product,))
    conn.commit()
    cur.close()
    conn.close()

    return {"message": "Order added successfully"}

@app.route("/")
def home():
    return "App2 Running"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)