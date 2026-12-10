# Personal Flask Website

A personal website built with **Flask**, **HTML/CSS**, and **Bootstrap 5** for Bükre Pakyıldız, showcasing an about section, experience, congress publication, skills, projects, certifications, and a journal/book notes section[span_1](start_span)[span_1](end_span)[span_2](start_span)[span_2](end_span)[span_3](start_span)[span_3](end_span).

## Overview

The application uses server-side routing in `flask_app.py` and Jinja2 templates under `templates/`, with static assets served from `static/`[span_4](start_span)[span_4](end_span)[span_5](start_span)[span_5](end_span)[span_6](start_span)[span_6](end_span):

- **About (`/`)**: Personal introduction, publications, internship experience, skills, and quick links[span_7](start_span)[span_7](end_span)[span_8](start_span)[span_8](end_span)[span_9](start_span)[span_9](end_span).
- **Projects (`/projects`)**: Project list driven by `PROJECTS` in `flask_app.py`[span_10](start_span)[span_10](end_span)[span_11](start_span)[span_11](end_span)[span_12](start_span)[span_12](end_span).
- **Certifications (`/certifications`)**: Courses, hackathons, workshops, and earlier certificates[span_13](start_span)[span_13](end_span).
- **Journal & Books (`/blog` and `/blog/<int:post_id>`)**: Book reviews and journal entries with detail views[span_14](start_span)[span_14](end_span)[span_15](start_span)[span_15](end_span).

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
