import difflib
import json
import re
from pathlib import Path

STOPWORDS = {
    "the", "and", "for", "who", "what", "when", "where", "why", "how",
    "are", "you", "your", "this", "that", "with", "from", "about", "does",
    "bir", "için", "ile", "gibi", "nasıl", "nedir", "kim", "kimdir", "var", "yok"
}

def build_reply(user_msg, blog_posts=None, projects=None):
    blog_posts = blog_posts or []
    projects = projects or []
    msg = (user_msg or "").strip()
    if not msg:
        return None, "Empty message."
    if len(msg) > 500:
        return None, "Message too long (max 500 chars)."

    q = msg.lower().strip()
    is_tr = bool(re.search(r"[çğıöşü]", q)) or any(
        w in q.split() for w in ("merhaba", "selam", "kim", "kimdir", "nedir", "proje", "projeler", "kitap", "oku", "okuyor", "iletişim", "adın", "nasılsın", "kedi")
    )

    faq_path = Path.home() / "mysite" / "faq.json"
    try:
        faq = json.loads(faq_path.read_text(encoding="utf-8")) if faq_path.exists() else {}
    except Exception:
        faq = {}

    owner = faq.get("isim") or "Bükre Pakyıldız"
    qn = re.sub(r"[^a-z0-9çğıöşü ]+", " ", q).strip()
    words = qn.split()

    def near(targets, cutoff=0.72):
        for w in words:
            if difflib.get_close_matches(w, targets, n=1, cutoff=cutoff):
                return True
        return any(t in qn for t in targets)

    # 1) Custom FAQ rules from faq.json (highest priority)
    for rule in faq.get("rules", []):
        kws = [k.lower() for k in rule.get("keywords", [])]
        if any(kw in qn for kw in kws):
            return (rule.get("tr") if is_tr else rule.get("en")) or rule.get("en"), None

    # 2) Greetings
    if any(w in words for w in ("hi", "hello", "hey", "merhaba", "selam", "yo")):
        return (
            "Merhaba! Projeler, kitap yorumları veya iletişim hakkında sorabilirsin."
            if is_tr else
            "Hi! Ask me about Bükre's projects, book reviews, reading list, or contact info."
        ), None

    # 3) Bot identity
    if any(p_str in qn for p_str in ("who are you", "what are you", "your name", "sen kimsin", "adın ne", "ne iş yaparsın")):
        return (
            f"Ben {owner}'nin kişisel sitesindeki asistanım; projeleri, yazıları ve iletişim bilgilerini tararım."
            if is_tr else
            f"I'm the assistant for {owner}'s personal site. I can help with projects, book reviews, and contact info."
        ), None

    # 4) About Bükre (with typo tolerance)
    if near(["bukre", "ukre", "tukre", "nukte", "owner", "author"], cutoff=0.72) and (
        any(w in words for w in ("who", "about", "kim", "kimdir", "nedir")) or len(words) <= 2
    ):
        role = faq.get("rol") or "Data Analytics & Software"
        return (
            f"{owner} bu sitenin sahibi ({role}). Detaylar için projeler, yazılar ve sertifikalar bölümlerine bakabilirsin."
            if is_tr else
            f"{owner} is the creator of this site ({role}). Check Projects, Blog, and Certifications for details."
        ), None

    # 5) Contact / LinkedIn / Email
    if any(k in qn for k in ("contact", "email", "mail", "linkedin", "github", "iletişim", "eposta", "ulaş")):
        contact = faq.get("iletisim") or "Check the contact links on the homepage."
        return (f"İletişim ve sosyal bağlantılar: {contact}" if is_tr else f"Contact & links: {contact}"), None

    # 6) Projects (avoid triggering on "working")
    if any(w in words for w in ("project", "projects", "portfolio", "proje", "projeler", "staj", "intern", "internship")):
        lines = []
        for item in projects[:3]:
            if isinstance(item, dict):
                title = item.get("title") or item.get("name") or "Project"
                desc = item.get("description") or item.get("summary") or ""
                lines.append(f"- {title}: {desc}".strip(": "))
        if lines:
            prefix = "Öne çıkan projeler:\n" if is_tr else "Featured projects:\n"
            return prefix + "\n".join(lines), None
        return ("Projeler için üst menüdeki Projects sayfasına bakabilirsin." if is_tr else "See the Projects page in the top menu."), None

    # 7) Books / Reading / Blog
    if any(k in qn for k in ("book", "books", "read", "reading", "review", "reviews", "blog", "kitap", "oku", "okuyor", "yazı", "yazılar")):
        if blog_posts:
            latest = blog_posts[0]
            if any(k in qn for k in ("latest", "last", "recent", "son", "en son")):
                return (
                    f"En son paylaşılan yazı: {latest.get('title')} ({latest.get('date','')}) — {latest.get('summary','')}"
                    if is_tr else
                    f"Most recent post: {latest.get('title')} ({latest.get('date','')}) — {latest.get('summary','')}"
                ), None
            lines = [f"- {item.get('title')} ({item.get('date','')}) — {item.get('summary','')}" for item in blog_posts[:4]]
            prefix = "Son yazılar ve kitap yorumları:\n" if is_tr else "Recent posts & book reviews:\n"
            return prefix + "\n".join(lines), None

    # 8) Clean whole-word keyword search (fixes "are" inside "warehouse")
    tokens = [w for w in re.findall(r"[a-z0-9çğıöşü]{4,}", qn) if w not in STOPWORDS]
    hits = []
    for item in projects:
        if isinstance(item, dict):
            title = str(item.get("title") or item.get("name") or "")
            desc = str(item.get("description") or item.get("summary") or "")
            hay_words = set(re.findall(r"[a-z0-9çğıöşü]{3,}", (title + " " + desc).lower()))
            score = sum(1 for t in tokens if t in hay_words)
            if score:
                hits.append((score, f"Project: {title} — {desc}"))
    for post in blog_posts:
        title = str(post.get("title") or "")
        summary = str(post.get("summary") or "")
        hay_words = set(re.findall(r"[a-z0-9çğıöşü]{3,}", (title + " " + summary).lower()))
        score = sum(1 for t in tokens if t in hay_words)
        if score:
            hits.append((score, f"Post: {title} ({post.get('date','')}) — {summary}"))

    if hits:
        hits.sort(key=lambda x: x[0], reverse=True)
        prefix = "Eşleşen kayıtlar:\n" if is_tr else "Matching items:\n"
        return prefix + "\n".join(h[1] for h in hits[:2]), None

    return (
        "Bu konuda net bir kayıt bulamadım. Projeler, kitap yorumları, son yazı veya iletişim diye sorabilirsin."
        if is_tr else
        "I couldn't find an exact match for that. Try asking about projects, book reviews, latest post, or contact."
    ), None
