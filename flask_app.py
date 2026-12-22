import json
import os
import secrets
import sys
from functools import wraps
from pathlib import Path
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

DATA_PATH = Path.home() / "mysite" / "site_data.json"

DEFAULT_BLOG_POSTS = [
    {
        "id": 6,
        "title": "Anne of Green Gables",
        "category": "Book Review",
        "date": "December 12, 2026",
        "image": "anne-with-an-e.jpeg",
        "summary": "by L. M. Montgomery",
        "content": "When you read a book matters a great deal...",
    },
]

DEFAULT_PROJECTS = [
    {
        "category": "SAP SD · Python · SQL (DuckDB) · Looker Studio",
        "title": "SAP Order-to-Cash Analysis: All You Need Cosmetics",
        "description": (
            "Investigated O2C delivery, warehouse, and return delays across ~34,000 orders "
            "and 638M TL revenue on SAP SD tables (VBAK, VBAP, LIKP, VBRK) via Python & "
            "DuckDB SQL, delivering Looker Studio insights and ~6.5M TL/year refund savings."
        ),
        "link": "https://github.com/BukrePakyildiz/sap-order-to-cash-analysis",
    },
]

DEFAULT_DATA = {
    "currently_reading": {
        "title": "Kitap Adı",
        "author": "Yazar Adı",
        "note": "",
    },
    "blog_posts": DEFAULT_BLOG_POSTS,
    "projects": DEFAULT_PROJECTS,
}


def load_site_data() -> dict:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_PATH.exists():
        save_site_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))
    try:
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except Exception:
        return json.loads(json.dumps(DEFAULT_DATA))

    data.setdefault("currently_reading", {"title": "", "author": "", "note": ""})
    data.setdefault("blog_posts", [])
    data.setdefault("projects", [])
    return data


def save_site_data(data: dict) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = DATA_PATH.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_path.replace(DATA_PATH)


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@app.route("/")
def home():
    data = load_site_data()
    return render_template(
        "index.html",
        currently_reading=data["currently_reading"],
    )


@app.route("/blog")
def blog():
    data = load_site_data()
    return render_template("blog.html", posts=data["blog_posts"])


@app.route("/projects")
def projects():
    data = load_site_data()
    return render_template("projects.html", projects=data["projects"])


@app.route("/blog/<int:post_id>")
def post_detail(post_id):
    data = load_site_data()
    post = next((p for p in data["blog_posts"] if p.get("id") == post_id), None)
    if post is None:
        abort(404)
    return render_template("post_detail.html", post=post)


@app.route("/publications")
def publications():
    data = load_site_data()
    return render_template("index.html", currently_reading=data["currently_reading"])


@app.route("/certifications")
def certifications():
    return render_template("certifications.html")


@app.post("/api/chat")
def api_chat():
    if "/home/bukrep/mysite" not in sys.path:
        sys.path.insert(0, "/home/bukrep/mysite")
    from chat_helper import build_reply

    data = load_site_data()
    payload = request.get_json(silent=True) or {}
    reply, err = build_reply(
        payload.get("message", ""),
        blog_posts=data["blog_posts"],
        projects=data["projects"],
        currently_reading=data["currently_reading"],
    )
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"reply": reply})


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    expected = os.environ.get("ADMIN_PASSWORD", "")
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if expected and secrets.compare_digest(password, expected):
            session["is_admin"] = True
            next_url = request.args.get("next") or url_for("admin_panel")
            return redirect(next_url)
        error = "Parola hatalı veya ADMIN_PASSWORD tanımlı değil."
    return render_template("admin_login.html", error=error)


@app.post("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin_panel():
    data = load_site_data()
    message = None
    error = None

    if request.method == "POST":
        action = request.form.get("action")

        if action == "reading":
            data["currently_reading"] = {
                "title": request.form.get("reading_title", "").strip(),
                "author": request.form.get("reading_author", "").strip(),
                "note": request.form.get("reading_note", "").strip(),
            }
            save_site_data(data)
            message = "Şu an okunan kitap güncellendi."

        elif action == "add_post":
            posts = data["blog_posts"]
            next_id = max((p.get("id", 0) for p in posts), default=0) + 1
            new_post = {
                "id": next_id,
                "title": request.form.get("post_title", "").strip(),
                "category": request.form.get("post_category", "Book Review").strip(),
                "date": request.form.get("post_date", "").strip(),
                "image": request.form.get("post_image", "").strip(),
                "summary": request.form.get("post_summary", "").strip(),
                "content": request.form.get("post_content", "").strip(),
            }
            posts.insert(0, new_post)
            save_site_data(data)
            message = f"Yazı eklendi (#{next_id})."

        elif action == "delete_post":
            post_id = int(request.form.get("post_id", "0"))
            data["blog_posts"] = [p for p in data["blog_posts"] if p.get("id") != post_id]
            save_site_data(data)
            message = f"Yazı silindi (#{post_id})."

        elif action == "add_project":
            new_project = {
                "title": request.form.get("proj_title", "").strip(),
                "category": request.form.get("proj_category", "").strip(),
                "description": request.form.get("proj_description", "").strip(),
                "link": request.form.get("proj_link", "").strip(),
            }
            data["projects"].insert(0, new_project)
            save_site_data(data)
            message = "Proje eklendi."

        elif action == "delete_project":
            idx = int(request.form.get("proj_index", "-1"))
            if 0 <= idx < len(data["projects"]):
                data["projects"].pop(idx)
                save_site_data(data)
                message = "Proje silindi."

        elif action == "raw_json":
            raw = request.form.get("raw_json", "")
            try:
                parsed = json.loads(raw)
                if not isinstance(parsed, dict):
                    raise ValueError("Kök yapı JSON nesnesi olmalı.")
                save_site_data(parsed)
                data = load_site_data()
                message = "site_data.json doğrudan güncellendi."
            except Exception as exc:
                error = f"JSON hatası: {exc}"

    return render_template(
        "admin.html",
        data=data,
        raw_json=json.dumps(data, ensure_ascii=False, indent=2),
        message=message,
        error=error,
    )


if __name__ == "__main__":
    app.run()
