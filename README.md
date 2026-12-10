# Personal Flask Website

A personal website built with **Flask**, **HTML/CSS**, and **Bootstrap 5** for Bükre Pakyıldız, showcasing an about section, experience, congress publication, skills, projects, certifications, and a journal/book notes section.

## Overview

The application uses server-side routing in `flask_app.py` and Jinja2 templates under `templates/`, with static assets served from `static/`:

- **About (`/`)**: Personal introduction, publications, internship experience, skills, and quick links
- **Projects (`/projects`)**: Project list driven by `PROJECTS` in `flask_app.py`.
- **Certifications (`/certifications`)**: Courses, hackathons, workshops, and earlier certificates.
- **Journal & Books (`/blog` and `/blog/<int:post_id>`)**: Book reviews and journal entries with detail views.

Updating Content
• Projects: Add a dictionary item to PROJECTS in flask_app.py (title, category, description, link). 
• Journal & Book Notes: Add a dictionary item to BLOG_POSTS in flask_app.py (id, title, category, date, image, summary, content) and place referenced images inside static/. 
• Deployment: After updating files on PythonAnywhere, reload the app from the Web tab. 

## Project Structure

```text
/
├── flask_app.py
├── static/
└── templates/
    ├── index.html
    ├── projects.html
    ├── certifications.html
    ├── blog.html
    └── post_detail.html
