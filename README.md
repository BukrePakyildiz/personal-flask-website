# Personal Flask Website

The portfolio of Bükre Pakyıldız, built with **Flask**, plain **HTML/CSS** and vanilla **JavaScript**: https://bukrep.pythonanywhere.com

## Pages

- **Home (`/`)**: introduction, featured SAP Order-to-Cash project, experience, publication and a 2027 wish line. A snow globe of Istanbul can be shaken, and snow piles up on the cards.
- **Projects (`/projects`)** and **Certificates (`/certifications`)**.
- **Books & films (`/blog`, `/blog/<id>`)**: books drop onto a shelf for the year they were finished and open into reviews. Film tickets open the curtains on an illustrated scene.
- **Kuzey, the site assistant (`POST /api/chat`)**: a bilingual (EN/TR) rule-based helper in `chat_helper.py`, with extra answers in `chat_assistant/faq.json`. No paid API is needed.
- **Visitor wishes (`POST /api/wish`)**: shown only after approval in the admin panel.

## Admin panel

`/admin` manages books, films, wishes, projects and the CV without touching the code. It needs an `ADMIN_PASSWORD` environment variable; `FLASK_SECRET_KEY` is optional. Content lives in `~/mysite/site_data.json` and `~/mysite/wishes.json`, and is not part of this repository.

## Structure

```text
flask_app.py             routes, data and admin panel
chat_helper.py           chat replies (deployed to ~/mysite)
chat_assistant/faq.json  custom chat answers (deployed to ~/mysite)
static/kuzey.svg         site icon
templates/site.html      the whole public site
templates/admin.html     admin panel
templates/admin_login.html
```
