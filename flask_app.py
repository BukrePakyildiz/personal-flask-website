import json
import os
import secrets
import sys
import time
from datetime import date, datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask, abort, jsonify, redirect, render_template, request, send_file, session, url_for,
)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=8 * 1024 * 1024)

DATA_DIR = Path.home() / "mysite"
DATA_PATH = DATA_DIR / "site_data.json"
WISH_PATH = DATA_DIR / "wishes.json"
CV_PATH = DATA_DIR / "Bukre_Pakyildiz_CV.pdf"

# Kitap çizimleri ve film sahneleri: anahtar -> paneldeki adı (çizimler templates/site.html içinde)
EMBLEMS = {
    "hat": "Hasır şapka", "tea": "Çay", "river": "Nehir ve güneş", "factory": "Fabrika",
    "house": "Ev", "cup": "Kahve fincanı", "moon": "Ay ve yıldız", "heart": "Kalp",
    "flower": "Çiçek", "key": "Anahtar", "boat": "Yelkenli", "bird": "Kuş", "star": "Yıldız", "eye": "Göz",
}
OLD_EMBLEMS = {6: "hat", 5: "tea", 4: "river", 3: "factory", 2: "house", 1: "cup"}
SCENES = {
    "savanna": "Gün batımında savan", "city": "Yağmurlu gece şehri", "space": "Uzay",
    "sea": "Deniz ve yelkenli", "mountain": "Karlı dağ ve kulübe",
}
DEFAULT_WISHES = [
    "Travel, a lot",
    "Visit my best friend in New York",
    "Start my first job",
    "Take my mum, dad and sister to dinner with my first salary",
    "Get my German to B2",
    "Learn Russian, then go to Russia",
    "Finish at least 30 books, read or listened to",
    "Take IELTS and earn a C1 certificate",
]


# ---------- veri ----------
def read_json(path, fallback):
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def load_site_data():
    data = read_json(DATA_PATH, {})
    data.setdefault("currently_reading", {"title": "", "author": "", "note": ""})
    data.setdefault("blog_posts", [])
    data.setdefault("projects", [])
    data.setdefault("films", [])
    data.setdefault("my_wishes", list(DEFAULT_WISHES))
    return data


def save_site_data(data):
    write_json(DATA_PATH, data)


def load_wishes():
    return read_json(WISH_PATH, [])


def to_iso(text):
    try:
        return datetime.strptime((text or "").strip(), "%B %d, %Y").date().isoformat()
    except ValueError:
        return ""


def from_iso(text):
    try:
        return date.fromisoformat(text).strftime("%B %d, %Y")
    except (TypeError, ValueError):
        return date.today().strftime("%B %d, %Y")


def sorted_posts(data):
    return sorted(data["blog_posts"], key=lambda p: (to_iso(p.get("date")), p.get("id", 0)), reverse=True)


def emblem_of(post):
    return post.get("emblem") or OLD_EMBLEMS.get(post.get("id"), "star")


# ---------- ziyaretçi sayfaları ----------
def site_page(start="", title="Bükre Pakyıldız"):
    data = load_site_data()
    public = {
        "start": start,
        "reading": data["currently_reading"],
        "books": [
            {
                "id": p.get("id"), "title": p.get("title", ""), "date": p.get("date", ""),
                "author": p.get("summary", ""), "content": p.get("content", ""),
                "emblem": emblem_of(p), "fav": bool(p.get("fav")),
            }
            for p in sorted_posts(data)
        ],
        "projects": [
            {k: p.get(k, "") for k in ("title", "category", "description", "link")} for p in data["projects"]
        ],
        "films": [
            {k: f.get(k, "") for k in ("title", "meta", "scene", "rating", "content")} for f in data["films"]
        ],
        "mywishes": data["my_wishes"],
        "wishes": [{"t": w["t"], "n": w.get("n", "")} for w in load_wishes() if w.get("ok")],
        "cv": CV_PATH.exists(),
    }
    return render_template("site.html", data=public, title=title)


@app.route("/")
def home():
    return site_page()


@app.route("/projects")
def projects():
    return site_page("#work", "Projects | Bükre Pakyıldız")


@app.route("/certifications")
def certifications():
    return site_page("#certs", "Certificates | Bükre Pakyıldız")


@app.route("/publications")
def publications():
    return site_page("#path")


@app.route("/blog")
def blog():
    return site_page("#library", "Books & films | Bükre Pakyıldız")


@app.route("/blog/<int:post_id>")
def post_detail(post_id):
    post = next((p for p in load_site_data()["blog_posts"] if p.get("id") == post_id), None)
    if post is None:
        abort(404)
    return site_page(f"#book-{post_id}", f"{post.get('title')} | Bükre Pakyıldız")


@app.route("/cv")
def cv():
    if not CV_PATH.exists():
        abort(404)
    response = send_file(CV_PATH, mimetype="application/pdf", as_attachment=True, download_name=CV_PATH.name)
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


@app.post("/api/chat")
def api_chat():
    if str(DATA_DIR) not in sys.path:
        sys.path.insert(0, str(DATA_DIR))
    from chat_helper import build_reply

    data = load_site_data()
    payload = request.get_json(silent=True) or {}
    reply, err = build_reply(
        str(payload.get("message", "")),
        blog_posts=sorted_posts(data),
        projects=data["projects"],
        currently_reading=data["currently_reading"],
    )
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"reply": reply})


recent_wishes = []


@app.post("/api/wish")
def api_wish():
    payload = request.get_json(silent=True) or {}
    text = " ".join(str(payload.get("t") or "").split())[:90]
    name = " ".join(str(payload.get("n") or "").split())[:24]
    if not text:
        return jsonify({"error": "empty"}), 400
    if payload.get("site"):  # insanların görmediği tuzak alan: dolduran bottur
        return jsonify({"ok": True})
    now = time.time()
    recent_wishes[:] = [t for t in recent_wishes if now - t < 3600]
    wishes = load_wishes()
    if len(recent_wishes) >= 20 or sum(not w.get("ok") for w in wishes) >= 100:
        return jsonify({"error": "busy"}), 429
    recent_wishes.append(now)
    wishes.insert(0, {
        "id": secrets.token_hex(6), "t": text, "n": name, "ok": False, "date": date.today().isoformat(),
    })
    write_json(WISH_PATH, wishes)
    return jsonify({"ok": True})


# ---------- yönetim paneli ----------
def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    expected = os.environ.get("ADMIN_PASSWORD", "")
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if expected and secrets.compare_digest(password.encode("utf-8"), expected.encode("utf-8")):
            session["is_admin"] = True
            session["csrf"] = secrets.token_hex(16)
            return redirect(url_for("admin_panel"))
        error = "Parola hatalı veya ADMIN_PASSWORD tanımlı değil."
    return render_template("admin_login.html", error=error)


@app.post("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


def field(name, limit=20000):
    return request.form.get(name, "").replace("\r\n", "\n").strip()[:limit]


def next_id(items):
    return max((i.get("id", 0) for i in items), default=0) + 1


def apply_action(action, data):
    """Formu uygular, kullanıcıya gösterilecek mesajı döndürür."""
    item_id = int(field("id") or 0)

    if action == "reading":
        data["currently_reading"] = {k: field(k) for k in ("title", "author", "note")}
        return "Şu an okuduğun kitap güncellendi."

    if action == "save_book":
        posts = data["blog_posts"]
        author = field("author")
        values = {
            "title": field("title"), "date": from_iso(field("date")), "content": field("content"),
            "summary": author if not author or author.lower().startswith("by ") else f"by {author}",
            "emblem": field("emblem") if field("emblem") in EMBLEMS else "star",
            "fav": bool(request.form.get("fav")),
        }
        if not values["title"]:
            raise ValueError("Kitabın adı boş olamaz.")
        post = next((p for p in posts if p.get("id") == item_id), None)
        if post:
            post.update(values)
            return f"“{values['title']}” güncellendi."
        posts.insert(0, {"id": next_id(posts), "category": "Book Review", "image": "", **values})
        reading = data["currently_reading"]
        if reading.get("title", "").casefold() == values["title"].casefold():
            data["currently_reading"] = {"title": "", "author": "", "note": ""}
            return f"“{values['title']}” rafa eklendi, komodinden kaldırıldı. Yeni okuduğun kitabı yazabilirsin."
        return f"“{values['title']}” rafa eklendi."

    if action == "save_film":
        films = data["films"]
        rating = field("rating")
        values = {
            "title": field("title"), "meta": field("meta"), "content": field("content"),
            "scene": field("scene") if field("scene") in SCENES else "city",
            "rating": int(rating) if rating in {"1", "2", "3", "4", "5"} else 0,
        }
        if not values["title"]:
            raise ValueError("Filmin adı boş olamaz.")
        film = next((f for f in films if f.get("id") == item_id), None)
        if film:
            film.update(values)
            return f"“{values['title']}” güncellendi."
        films.insert(0, {"id": next_id(films), **values})
        return f"“{values['title']}” için bilet kesildi."

    if action == "save_project":
        values = {k: field(k) for k in ("title", "category", "description", "link")}
        if not values["title"]:
            raise ValueError("Projenin adı boş olamaz.")
        if values["link"] and not values["link"].startswith(("https://", "http://")):
            raise ValueError("Proje linki https:// ile başlamalı.")
        index = int(field("index") or -1)
        if 0 <= index < len(data["projects"]):
            data["projects"][index].update(values)
            return f"“{values['title']}” güncellendi."
        data["projects"].insert(0, values)
        return f"“{values['title']}” eklendi."

    if action == "delete_book":
        data["blog_posts"] = [p for p in data["blog_posts"] if p.get("id") != item_id]
        return "Kitap silindi."
    if action == "delete_film":
        data["films"] = [f for f in data["films"] if f.get("id") != item_id]
        return "Film silindi."
    if action == "delete_project":
        index = int(field("index") or -1)
        if 0 <= index < len(data["projects"]):
            data["projects"].pop(index)
        return "Proje silindi."

    if action == "my_wishes":
        data["my_wishes"] = [w.strip() for w in field("wishes").split("\n") if w.strip()]
        return "Dileklerin güncellendi."
    raise ValueError("Bilinmeyen işlem.")


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin_panel():
    message = error = None
    if request.method == "POST":
        if not secrets.compare_digest(field("csrf").encode(), session.get("csrf", "-").encode()):
            abort(400)
        action = field("action")
        try:
            if action in ("wish_ok", "wish_delete"):
                wishes = load_wishes()
                if action == "wish_ok":
                    for wish in wishes:
                        if wish["id"] == field("id"):
                            wish["ok"] = True
                    message = "Dilek ipe asıldı."
                else:
                    wishes = [w for w in wishes if w["id"] != field("id")]
                    message = "Dilek silindi."
                write_json(WISH_PATH, wishes)
            elif action == "cv":
                upload = request.files.get("cv")
                content = upload.read() if upload else b""
                if not content.startswith(b"%PDF"):
                    raise ValueError("CV bir PDF dosyası olmalı.")
                CV_PATH.write_bytes(content)
                message = "CV güncellendi."
            else:
                data = load_site_data()
                message = apply_action(action, data)
                save_site_data(data)
        except ValueError as exc:
            message, error = None, str(exc)

    data = load_site_data()
    books = [{**p, "iso": to_iso(p.get("date")), "emblem": emblem_of(p)} for p in sorted_posts(data)]
    return render_template(
        "admin.html", data=data, books=books, wishes=load_wishes(), emblems=EMBLEMS, scenes=SCENES,
        today=date.today().isoformat(), cv=CV_PATH.exists(), csrf=session.get("csrf", ""),
        message=message, error=error,
    )


if __name__ == "__main__":
    app.run()
