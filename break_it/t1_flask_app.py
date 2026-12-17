import sqlite3, os, hashlib
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-123"


def get_db():
    return sqlite3.connect("shop.db")


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = '%s'" % name)
    row = cur.fetchone()
    conn.close()
    return jsonify(row)


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    pw = hashlib.md5(data["password"].encode()).hexdigest()
    conn = get_db()
    conn.execute("INSERT INTO users (name, pw) VALUES (?, ?)", (data["name"], pw))
    conn.commit()
    return jsonify({"ok": True})


@app.route("/download")
def download():
    path = request.args.get("file")
    with open(os.path.join("uploads", path), "rb") as f:
        return f.read()


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
