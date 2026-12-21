
import os
import time

from flask import Flask, jsonify
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)


def get_db_connection():
    """Connect to MySQL with retry logic."""
    for attempt in range(10):
        try:
            connection = mysql.connector.connect(
                host=os.environ["DB_HOST"],
                port=int(os.environ.get("DB_PORT", "3306")),
                user=os.environ["DB_USER"],
                password=os.environ["DB_PASSWORD"],
                database=os.environ["DB_NAME"],
                connection_timeout=5
            )
            return connection

        except Error as error:
            print(f"MySQL connection attempt {attempt + 1}/10 failed: {error}")
            if attempt == 9:
                raise
            time.sleep(5)


@app.route("/")
def home():
    return jsonify({
        "message": "Python application is running",
        "status": "success"
    })


@app.route("/health")
def health():
    try:
        connection = get_db_connection()
        connection.close()

        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200

    except (Error, KeyError, ValueError) as error:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(error)
        }), 503


@app.route("/employees")
def employees():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, name, salary FROM employees ORDER BY id"
        )

        return jsonify(cursor.fetchall()), 200

    except (Error, KeyError, ValueError) as error:
        app.logger.exception("Failed to fetch employees")
        return jsonify({
            "error": "Unable to fetch employees",
            "details": str(error)
        }), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
