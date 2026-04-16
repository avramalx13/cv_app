import os
import uuid
import logging
from io import BytesIO
from jinja2 import Template
from xhtml2pdf import pisa

logger = logging.getLogger(__name__)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")

RESUME_HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
{{ css }}
</style>
</head>
<body>
<div class="resume-container">
    <div class="resume-header">
        <h1>{{ name }}</h1>
        <p class="contact-info">
            {% if email %}{{ email }}{% endif %}
            {% if phone %} &nbsp;|&nbsp; {{ phone }}{% endif %}
            {% if location %} &nbsp;|&nbsp; {{ location }}{% endif %}
        </p>
    </div>

    {% if ai_summary %}
    <div class="section">
        <h2>Professional Summary</h2>
        <p class="summary">{{ ai_summary }}</p>
    </div>
    {% endif %}

    {% if skills %}
    <div class="section">
        <h2>Skills</h2>
        <p class="skills-text">{{ skills | join(', ') }}</p>
    </div>
    {% endif %}

    {% if experience %}
    <div class="section">
        <h2>Experience</h2>
        {% for exp in experience %}
        <div class="entry">
            <table class="entry-header" width="100%"><tr>
                <td align="left"><strong>{{ exp.title }}</strong></td>
                <td align="right" class="date">{{ exp.start_date }} &ndash; {{ exp.end_date }}</td>
            </tr></table>
            <p class="entry-sub">{{ exp.company }}</p>
            {% if exp.description %}<p class="entry-desc">{{ exp.description }}</p>{% endif %}
        </div>
        {% endfor %}
    </div>
    {% endif %}

    {% if education %}
    <div class="section">
        <h2>Education</h2>
        {% for edu in education %}
        <div class="entry">
            <table class="entry-header" width="100%"><tr>
                <td align="left"><strong>{{ edu.degree }}</strong></td>
                <td align="right" class="date">{{ edu.year }}</td>
            </tr></table>
            <p class="entry-sub">{{ edu.institution }}</p>
        </div>
        {% endfor %}
    </div>
    {% endif %}
</div>
</body>
</html>
"""

COVER_LETTER_HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
{{ css }}
</style>
</head>
<body>
<div class="resume-container">
    <div class="resume-header">
        <h1>{{ name }}</h1>
        <p class="contact-info">
            {% if email %}{{ email }}{% endif %}
            {% if phone %} &nbsp;|&nbsp; {{ phone }}{% endif %}
            {% if location %} &nbsp;|&nbsp; {{ location }}{% endif %}
        </p>
    </div>
    <div class="letter-body">
        {% for paragraph in paragraphs %}
        <p>{{ paragraph }}</p>
        {% endfor %}
    </div>
</div>
</body>
</html>
"""


def _load_template_css(template_name: str) -> str:
    css_path = os.path.join(TEMPLATES_DIR, f"{template_name}.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read()
    css_path = os.path.join(TEMPLATES_DIR, "classic.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def _html_to_pdf(html_content: str, filepath: str):
    """Convert HTML string to PDF file using xhtml2pdf."""
    with open(filepath, "wb") as f:
        status = pisa.CreatePDF(html_content, dest=f)
    if status.err:
        raise RuntimeError(f"PDF generation failed with {status.err} errors")


def generate_resume_pdf(data: dict, ai_summary: str, template: str = "classic") -> str:
    """Generate a resume PDF and return the filename."""
    css = _load_template_css(template)
    tmpl = Template(RESUME_HTML_TEMPLATE)
    html_content = tmpl.render(
        css=css,
        name=data.get("name", ""),
        email=data.get("email", ""),
        phone=data.get("phone", ""),
        location=data.get("location", ""),
        ai_summary=ai_summary,
        skills=data.get("skills", []),
        experience=data.get("experience", []),
        education=data.get("education", []),
    )

    filename = f"resume_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(OUTPUT_DIR, filename)
    _html_to_pdf(html_content, filepath)
    logger.info("Resume PDF generated: %s", filename)
    return filename


def generate_cover_letter_pdf(data: dict, cover_letter_text: str, template: str = "classic") -> str:
    """Generate a cover letter PDF and return the filename."""
    css = _load_template_css(template)
    paragraphs = [p.strip() for p in cover_letter_text.split("\n") if p.strip()]
    tmpl = Template(COVER_LETTER_HTML_TEMPLATE)
    html_content = tmpl.render(
        css=css,
        name=data.get("name", ""),
        email=data.get("email", ""),
        phone=data.get("phone", ""),
        location=data.get("location", ""),
        paragraphs=paragraphs,
    )

    filename = f"cover_letter_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(OUTPUT_DIR, filename)
    _html_to_pdf(html_content, filepath)
    logger.info("Cover letter PDF generated: %s", filename)
    return filename
