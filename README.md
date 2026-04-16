# AI Resume Generator

A fully local, AI-powered resume and cover letter generator. No paid APIs — powered by open-source AI models (GPT4All / Phi-3).

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                   Browser (React + Tailwind via CDN) │
│  ┌────────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │ User Form  │→ │ Template │→ │ Download Links   │ │
│  │ (info,     │  │ Selector │  │ (Resume + Cover  │ │
│  │  skills,   │  │          │  │  Letter PDFs)    │ │
│  │  job desc) │  │          │  │                  │ │
│  └────────────┘  └──────────┘  └──────────────────┘ │
└────────────────────────┬─────────────────────────────┘
                         │ POST /generate_resume
                         ▼
┌──────────────────────────────────────────────────────┐
│                   FastAPI Backend                    │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ AI Engine│→ │ PDF Generator│→ │ Static Files  │  │
│  │ (GPT4All │  │ (WeasyPrint  │  │ (serves PDFs) │  │
│  │  Phi-3)  │  │  + Jinja2)   │  │               │  │
│  └──────────┘  └──────────────┘  └───────────────┘  │
│                                                      │
│  ┌──────────────────────────────────────────────┐    │
│  │ SQLite Tracking (generations, templates)     │    │
│  └──────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────┘
```

## Setup

### Prerequisites

- Python 3.10+
- GTK3 runtime (required by WeasyPrint on Windows — see [WeasyPrint docs](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation))

### Install

```bash
pip install -r requirements.txt
```

On first run, the AI model (~2 GB) will download automatically.

### Run

```bash
python run.py
```

Then open **http://localhost:8000** in your browser.

### CLI Usage (no browser needed)

```bash
# Basic
python cli.py --name "Jane Smith" --skills "Python,React,AWS" --job "Senior Developer"

# With cover letter
python cli.py --name "Jane Smith" --skills "Python,React" --job "Developer role" --cover-letter --template modern

# From JSON file
python cli.py --name "Jane" --json-file my_data.json --template minimal
```

## Project Structure

```
cv_app/
├── run.py                  # Entry point (python run.py)
├── cli.py                  # CLI fallback (no browser needed)
├── requirements.txt
├── backend/
│   ├── app.py              # FastAPI routes
│   ├── models.py           # Pydantic schemas
│   ├── ai_engine.py        # GPT4All text generation
│   ├── pdf_generator.py    # WeasyPrint PDF rendering
│   └── database.py         # SQLite analytics
├── frontend/
│   └── index.html          # React + Tailwind (CDN, no npm)
├── templates/
│   ├── classic.css          # Traditional resume style
│   ├── modern.css           # Gradient header, pill tags
│   └── minimal.css          # Clean serif typography
├── output/                  # Generated PDFs
└── models/                  # Downloaded AI models
```

## Features

- **AI-powered summaries**: Generates professional summaries tailored to job descriptions
- **Cover letters**: Optional AI-generated cover letter matched to the position
- **3 templates**: Classic, Modern, Minimal — each with distinct CSS styling
- **Fully local**: No internet needed after initial model download
- **Analytics**: Tracks generation count and template usage (SQLite)
- **CLI mode**: Generate resumes from the command line
- **No npm/Node.js**: React served via CDN, Python-only backend

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Serve frontend |
| POST | `/generate_resume` | Generate resume (+ optional cover letter) |
| GET | `/stats` | Generation analytics |
| GET | `/templates` | List available templates |
| GET | `/output/{file}` | Download generated PDF |
