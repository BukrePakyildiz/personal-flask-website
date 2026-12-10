# Personal Flask Website

A personal website built with **Flask**, **HTML/CSS**, and **Bootstrap 5** for Bükre Pakyıldız, showcasing an introduction, experience, publications, projects, certifications, and a journal/book notes section[span_0](start_span)[span_0](end_span)[span_1](start_span)[span_1](end_span)[span_2](start_span)[span_2](end_span).

## Overview

The application is structured around clean server-side routing in `flask_app.py` and modular Jinja2 HTML templates under `templates/`, with static assets served from `static/`[span_3](start_span)[span_3](end_span)[span_4](start_span)[span_4](end_span):

- **About (`/`)**: Personal introduction, experience highlights, congress publication note, skills, and quick links[span_5](start_span)[span_5](end_span)[span_6](start_span)[span_6](end_span)[span_7](start_span)[span_7](end_span).
- **Projects (`/projects`)**: Project cards driven dynamically by the `PROJECTS` list in `flask_app.py`[span_8](start_span)[span_8](end_span)[span_9](start_span)[span_9](end_span)[span_10](start_span)[span_10](end_span).
- **Certifications (`/certifications`)**: Courses, hackathons, workshops, and earlier certificates[span_11](start_span)[span_11](end_span).
- **Journal & Books (`/blog` and `/blog/<int:post_id>`)**: Dynamic book reviews and journal entries with individual detail views[span_12](start_span)[span_12](end_span)[span_13](start_span)[span_13](end_span).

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


