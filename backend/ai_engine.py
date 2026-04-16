import os
import logging

logger = logging.getLogger(__name__)

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

# GPT4All model — small and fast, downloads automatically on first use
MODEL_NAME = "Phi-3-mini-4k-instruct.Q4_0.gguf"

_model = None


def _get_model():
    """Lazy-load the GPT4All model."""
    global _model
    if _model is None:
        try:
            from gpt4all import GPT4All

            logger.info("Loading AI model '%s' (first run will download ~2GB)...", MODEL_NAME)
            _model = GPT4All(MODEL_NAME, model_path=MODELS_DIR, allow_download=True)
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.warning("Could not load GPT4All model: %s. Using template fallback.", e)
            _model = None
    return _model


def generate_resume_text(
    name: str,
    skills: list[str],
    experience: list[dict],
    education: list[dict],
    summary: str,
    job_description: str,
) -> str:
    """Generate a polished professional summary using local AI."""
    model = _get_model()

    if model is None:
        return _fallback_summary(name, skills, summary, job_description)

    skills_str = ", ".join(skills) if skills else "various professional skills"
    exp_str = "; ".join(
        f"{e.get('title', '')} at {e.get('company', '')}" for e in experience
    ) if experience else "professional experience"

    prompt = f"""Write a concise, professional resume summary (3-4 sentences) for {name}.
Skills: {skills_str}.
Experience: {exp_str}.
{"Target job: " + job_description[:300] if job_description else ""}
Write ONLY the summary paragraph, no headers or labels."""

    try:
        with model.chat_session():
            response = model.generate(prompt, max_tokens=250, temp=0.7)
        return response.strip()
    except Exception as e:
        logger.warning("AI generation failed: %s", e)
        return _fallback_summary(name, skills, summary, job_description)


def generate_cover_letter(
    name: str,
    skills: list[str],
    experience: list[dict],
    job_description: str,
) -> str:
    """Generate a cover letter using local AI."""
    model = _get_model()

    if model is None:
        return _fallback_cover_letter(name, skills, job_description)

    skills_str = ", ".join(skills) if skills else "various professional skills"
    exp_str = "; ".join(
        f"{e.get('title', '')} at {e.get('company', '')}" for e in experience
    ) if experience else "professional experience"

    prompt = f"""Write a professional cover letter for {name} applying for the following position.
Skills: {skills_str}.
Experience: {exp_str}.
Job description: {job_description[:500]}
Write a complete cover letter with greeting, 2-3 body paragraphs, and sign-off.
Use a professional but personable tone. Do NOT include addresses or dates."""

    try:
        with model.chat_session():
            response = model.generate(prompt, max_tokens=600, temp=0.7)
        return response.strip()
    except Exception as e:
        logger.warning("AI cover letter generation failed: %s", e)
        return _fallback_cover_letter(name, skills, job_description)


def _fallback_summary(name: str, skills: list[str], summary: str, job_description: str) -> str:
    if summary:
        return summary
    skills_str = ", ".join(skills[:5]) if skills else "a broad skill set"
    base = f"Dedicated professional with expertise in {skills_str}."
    if job_description:
        base += f" Seeking to leverage experience to excel in a new role."
    return base


def _fallback_cover_letter(name: str, skills: list[str], job_description: str) -> str:
    skills_str = ", ".join(skills[:5]) if skills else "various professional skills"
    return f"""Dear Hiring Manager,

I am writing to express my strong interest in the position described. With expertise in {skills_str}, I am confident that I would be a valuable addition to your team.

Throughout my career, I have developed and refined skills that align closely with the requirements of this role. I am passionate about delivering high-quality work and continuously improving my craft.

I would welcome the opportunity to discuss how my background and skills can contribute to your organization's success. Thank you for considering my application.

Sincerely,
{name}"""
