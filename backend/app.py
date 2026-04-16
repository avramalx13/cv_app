import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from .models import ResumeRequest, GenerateResponse
from .ai_engine import generate_resume_text, generate_cover_letter
from .pdf_generator import generate_resume_pdf, generate_cover_letter_pdf
from .database import init_db, log_generation, get_stats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    logger.info("CV Generator API ready")
    yield


app = FastAPI(title="AI Resume Generator", lifespan=lifespan)

# Serve generated PDFs
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")


@app.get("/")
async def serve_frontend():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.post("/generate_resume", response_model=GenerateResponse)
async def generate_resume(req: ResumeRequest):
    logger.info("Generating resume for %s (template=%s)", req.name, req.template)

    # Generate AI-enhanced summary
    ai_summary = generate_resume_text(
        name=req.name,
        skills=req.skills,
        experience=[e.model_dump() for e in req.experience],
        education=[e.model_dump() for e in req.education],
        summary=req.summary,
        job_description=req.job_description,
    )

    # Build data dict for PDF
    data = req.model_dump()

    # Generate resume PDF
    resume_filename = generate_resume_pdf(data, ai_summary, req.template)

    # Generate cover letter if requested
    cover_letter_url = None
    if req.generate_cover_letter and req.job_description:
        cl_text = generate_cover_letter(
            name=req.name,
            skills=req.skills,
            experience=[e.model_dump() for e in req.experience],
            job_description=req.job_description,
        )
        cl_filename = generate_cover_letter_pdf(data, cl_text, req.template)
        cover_letter_url = f"/output/{cl_filename}"

    # Track generation
    await log_generation(
        template=req.template,
        has_cover_letter=req.generate_cover_letter,
    )

    return GenerateResponse(
        resume_url=f"/output/{resume_filename}",
        cover_letter_url=cover_letter_url,
        message="Resume generated successfully!",
    )


@app.get("/stats")
async def stats():
    return JSONResponse(await get_stats())


@app.get("/templates")
async def list_templates():
    return ["classic", "modern", "minimal"]
