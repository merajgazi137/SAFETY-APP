import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, g
from datetime import date, datetime
import hashlib

DATABASE = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "app.db"))
SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-in-.env")
APP_TITLE = os.environ.get("APP_TITLE", "Safety Access")

def sha256(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = get_db()
        with app.open_resource("schema.sql", mode="r") as f:
            db.executescript(f.read())
        db.commit()

    def seed_db():
        db = get_db()
        cnt = db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        if cnt == 0:
            # injected users will be inserted here
            pass  # replaced dynamically

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("Initialized the database.")

    @app.cli.command("seed-db")
    def seed_db_command():
        seed_db()
        print("Seeded the database.")

    def auth_user(user_id=None, key=None):
        db = get_db()
        if key and not user_id:
            row = db.execute("SELECT * FROM users WHERE PasswordKeyHash = ?", (sha256(key),)).fetchone()
            return row
        if user_id and key:
            row = db.execute("SELECT * FROM users WHERE UserID = ? AND PasswordKeyHash = ?", (user_id, sha256(key))).fetchone()
            return row
        return None

    @app.route("/", methods=["GET", "POST"])
    def index():
        qkey = request.args.get("key")
        if qkey:
            user = auth_user(key=qkey)
            if user:
                session["user_id"] = user["UserID"]
                return redirect(url_for("content_page"))
            else:
                return render_template("login.html", title=APP_TITLE, error="Invalid Key")

        if request.method == "POST":
            user_id = request.form.get("userId", "").strip()
            key = request.form.get("key", "").strip()
            if not user_id and not key:
                return render_template("login.html", title=APP_TITLE, error="Enter UserID or Key")
            user = auth_user(user_id if user_id else None, key if key else None)
            if user:
                session["user_id"] = user["UserID"]
                return redirect(url_for("content_page"))
            else:
                return render_template("login.html", title=APP_TITLE, error="Invalid UserID or Key")
        return render_template("login.html", title=APP_TITLE)

    @app.route("/content", methods=["GET"])
    def content_page():
        user_id = session.get("user_id")
        if not user_id:
            return redirect(url_for("index"))
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE UserID = ?", (user_id,)).fetchone()
        if not user:
            return redirect(url_for("index"))
        today = date.today().isoformat()
        content = db.execute("SELECT * FROM content WHERE ContentID = ? AND Date = ?", (user["ContentID"], today)).fetchone()
        return render_template("content.html", user=user, content=content, today=today, title=APP_TITLE)

    @app.route("/submit", methods=["POST"])
    def submit():
        user_id = session.get("user_id")
        if not user_id:
            return redirect(url_for("index"))
        note = request.form.get("userInput", "").strip()
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE UserID = ?", (user_id,)).fetchone()
        content_id = user["ContentID"] if user else ""
        today = date.today().isoformat()
        ts = datetime.now().isoformat(timespec="seconds")
        db.execute("INSERT INTO data(Timestamp, Date, UserID, ContentID, UserInput) VALUES(?,?,?,?,?)",
                   (ts, today, user_id, content_id, note))
        db.commit()
        return redirect(url_for("content_page"))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
