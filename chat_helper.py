import difflib
import json
import re
from pathlib import Path

STOPWORDS = {
    "the", "and", "for", "who", "what", "when", "where", "why", "how",
    "are", "you", "your", "this", "that", "with", "from", "about", "does",
    "bir", "için", "ile", "gibi", "nasıl", "nedir", "kim", "kimdir", "var", "yok"
}

TR_PATTERN = re.compile(
    r"\b(hangi|nedir|ne|neler\w*|neden|kim\w*|nasil|nerede|var mi|kitap\w*|proje(?!ct)\w*|mezun|selam|merhaba|"
    r"deneyim\w*|sertifika\w*|iletisim\w*|oku(du|yor|mus)\w*|staj\w*|kedi|tesekkur\w*|sagol|bilgi|hakkinda)\b"
)


def is_turkish(text):
    # "Bükre Pakyıldız" adı İngilizce cümlede de geçebilir; dili belirlerken sayma
    t = re.sub(r"\b(bükre|pakyıldız)\b", " ", text.lower())
    return bool(re.search(r"[çğıöşü]", t)) or bool(TR_PATTERN.search(t))


def has_word(text, *keys):
    return any(re.search(rf"\b{re.escape(k)}\b", text) for k in keys)


def build_reply(user_msg, blog_posts=None, projects=None, currently_reading=None):
    _msg_low = (user_msg or "").lower().strip()
    _is_tr = is_turkish(_msg_low)

    # 1) Şu an okunan kitap (sadece "şu an / currently" sorularında)
    _is_past_book = any(k in _msg_low for k in ["okumuş", "bitir", "yorum", "review", "last book", "finished"])
    _is_current_book = (not _is_past_book) and any(k in _msg_low for k in [
        "currently reading", "reading now", "şu an", "okuduğun kitap",
        "hangi kitabı okuyor", "ne okuyorsun", "gece komodini", "nightstand"
    ])
    if _is_current_book and isinstance(currently_reading, dict):
        _title = (currently_reading.get("title") or "").strip()
        _author = (currently_reading.get("author") or "").strip()
        _note = (currently_reading.get("note") or "").strip().rstrip(".")
        if _title:
            author_part = f" ({_author})" if _author else ""
            note_part = f" — {_note}" if _note else ""
            if _is_tr:
                return f"Şu an okuduğum kitap: {_title}{author_part}{note_part}.", None
            return f"Currently reading: {_title}{author_part}{note_part}.", None

    # 1b) SAP & ERP deneyimi
    if has_word(_msg_low, "sap", "erp", "btp", "s/4", "sd", "fiori"):
        if _is_tr:
            return (
                "Bükre'nin ana odak alanlarından biri SAP ve ERP süreçleri: SAP Modül Temelleri, "
                "SAP BTP Temelleri, ERP destekli muhasebe/fatura-ödeme akışları ve süreç analizi "
                "üzerinde çalışıyor; ayrıca SAP Order-to-Cash analiz projesi bulunuyor."
            ), None
        return (
            "SAP and ERP processes are a core focus for Bükre: SAP Module Fundamentals, "
            "SAP BTP Fundamentals, ERP-supported invoice-to-payment workflows, and process analysis "
            "(including her SAP Order-to-Cash analysis project)."
        ), None

    # 1c) Sertifikalar
    if any(k in _msg_low for k in ["certification", "certifications", "certificate", "sertifika", "sertifikalar"]):
        if _is_tr:
            return (
                "Sertifikaların tam listesi /certifications sayfasında yer alıyor; öne çıkan odakları "
                "SAP Modül ve BTP Temelleri, veri analitiği ve süreç/ERP araçları."
            ), None
        return (
            "You can see the full list on /certifications; key areas include SAP Module & BTP "
            "Fundamentals, analytics, and ERP/process tooling."
        ), None

    # 1d) İletişim
    if any(k in _msg_low for k in ["contact", "email", "mail", "reach", "iletisim", "iletişim", "ulaş", "linkedin"]):
        if _is_tr:
            return "Bükre'ye doğrudan şu kanallardan ulaşabilirsin: pakyildiz.bukre@gmail.com | linkedin.com/in/bukrepakyildiz", None
        return "You can reach Bükre directly at: pakyildiz.bukre@gmail.com | linkedin.com/in/bukrepakyildiz", None

    # 1e) Deneyim / stajlar
    if has_word(_msg_low, "work", "worked", "job", "experience", "intern", "internship", "internships") or any(
        k in _msg_low for k in ["staj", "deneyim", "çalıştı", "calisti"]
    ):
        if _is_tr:
            return (
                "Bükre 2026 yazında Yeditepe Taahhüt'te Muhasebe ve İş Operasyonları stajı, "
                "2025 yazında Happy Center'da Bilgi Teknolojileri stajı yaptı. Detaylar ana sayfada."
            ), None
        return (
            "Bükre interned in Accounting & Business Operations at Yeditepe Taahhüt (summer 2026) and in "
            "Information Technology at Happy Center (summer 2025). See the homepage for details."
        ), None

    # 1f) Yayın
    if any(k in _msg_low for k in ["publish", "publication", "yayın", "bildiri", "makale"]):
        if _is_tr:
            return "Bükre'nin bildiri özeti 20. İstanbul Bilişim Kongresi'nde (2026) yayımlandı. PDF linki ana sayfada.", None
        return "Bükre's abstract was published at the 20th Istanbul Informatics Congress (2026). The PDF link is on the homepage.", None

    # 1g) Diller
    if has_word(_msg_low, "speak", "english", "turkish", "ingilizce") or "hangi dil" in _msg_low:
        return ("Bükre'nin ana dili Türkçe, İngilizcesi C1 seviyesinde." if _is_tr
                else "Bükre is a native Turkish speaker with C1 English."), None

    # 1h) Teşekkür
    if has_word(_msg_low, "thanks", "thank", "thx", "sağol", "sagol") or "teşekkür" in _msg_low or "tesekkur" in _msg_low:
        return ("Rica ederim! 🐱" if _is_tr else "You're welcome! 🐱"), None

    # 2) Projeler
    if any(k in _msg_low for k in ["proje", "project", "github", "çalışma"]):
        projs = projects or []
        if not projs:
            return ("Henüz kayıtlı proje görünmüyor." if _is_tr else "No projects found."), None
        if any(k in _msg_low for k in ["son proje", "latest project", "newest project"]):
            top = projs[0]
            link = f" — {top.get('link')}" if top.get("link") else ""
            return (f"Son proje: {top.get('title')}{link}" if _is_tr else f"Latest project: {top.get('title')}{link}"), None
        lines = [f"- {pr.get('title')}" for pr in projs[:7] if pr.get("title")]
        header = "Projeler:" if _is_tr else "Projects:"
        return header + "\n" + "\n".join(lines), None

    # 3) Kimlik / eğitim / özgeçmiş
    if any(k in _msg_low for k in ["kimsin", "who are you", "mezun", "üniversite", "marmara", "bamberg", "education", "degree"]):
        if _is_tr:
            return (
                "Bükre Pakyıldız'ın site asistanıyım. Bükre Marmara Üniversitesi Yönetim Bilişim Sistemleri "
                "(MIS, onur derecesi) mezunu; Bamberg Üniversitesi'nde Erasmus+ deneyimi var. "
                "SAP/ERP süreçleri, veri analitiği ve Python projeleriyle ilgileniyor."
            ), None
        return (
            "I'm Bükre's site assistant. Bükre is an MIS honor graduate from Marmara University "
            "(with Erasmus+ at the University of Bamberg), focused on SAP/ERP processes, analytics, and Python."
        ), None


    blog_posts = blog_posts or []
    projects = projects or []
    msg = (user_msg or "").strip()
    if not msg:
        return None, "Empty message."
    if len(msg) > 500:
        return None, "Message too long (max 500 chars)."

    q = msg.lower().strip()
    is_tr = is_turkish(q)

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
        if has_word(qn, *kws):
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

