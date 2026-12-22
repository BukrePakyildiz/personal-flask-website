# Personal Flask Website

A personal website built with **Flask**, **HTML/CSS**, and **Bootstrap 5** for Bükre Pakyıldız, showcasing an about section, experience, congress publication, skills, projects, certifications, a journal/book notes section, and a bilingual (EN/TR) site assistant widget.

## Overview

The application uses server-side routing in `flask_app.py` and Jinja2 templates under `templates/`, with static assets served from `static/`:

- **About (`/`)**: Personal introduction, publications, internship experience, skills, and quick links.
- **Projects (`/projects`)**: Project list driven by `PROJECTS` in `flask_app.py`.
- **Certifications (`/certifications`)**: Courses, hackathons, workshops, and earlier certificates.
- **Journal & Books (`/blog` and `/blog/<int:post_id>`)**: Book reviews and journal entries with detail views.
- **Site Assistant (`POST /api/chat`)**: A floating EN/TR chat widget (`templates/cat_widget.html`) with quick-action buttons (*Projects*, *Latest Book*, *Contact*), backed by an intent-based helper (`chat_assistant/chat_helper.py`) and custom rules (`chat_assistant/faq.json`). No external paid API key is required.

## Updating Content

- **Projects:** Add a dictionary item to `PROJECTS` in `flask_app.py` (`title`, `category`, `description`, `link`).
- **Journal & Book Notes:** Add a dictionary item to `BLOG_POSTS` in `flask_app.py` (`id`, `title`, `category`, `date`, `image`, `summary`, `content`) and place referenced images inside `static/`.
- **Chat Assistant FAQ:** Edit `chat_assistant/faq.json` to add or update custom bilingual answers (bio, currently reading, LinkedIn, contact, etc.) without changing Python code.
- **Deployment:** After updating files on PythonAnywhere, reload the app from the **Web** tab.

## Project Structure

```text
/
├── flask_app.py
├── chat_assistant/
│   ├── chat_helper.py
│   └── faq.json
├── static/
└── templates/
    ├── index.html
    ├── projects.html
    ├── certifications.html
    ├── blog.html
    ├── post_detail.html
    └── cat_widget.html
