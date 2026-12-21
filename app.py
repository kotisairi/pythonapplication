import os
    from flask import Flask, jsonify
    import mysql.connector

    app = Flask(__name__)

    @app.route("/")
    def home():
        return "Python application is running"

    @app.route("/employees")
    def employees():
        connection = mysql.connector.connect(
            host=os.environ["DB_HOST"],
            port=int(os.environ.get("DB_PORT", "3306")),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            connection_timeout=5
        )
        try:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, name, salary FROM employees ORDER BY id")
                return jsonify(cursor.fetchall())
            finally:
                cursor.close()
        finally:
            connection.close()

    if __name__ == "__main__":
        app.run(host="0.0.0.0", port=8000)
