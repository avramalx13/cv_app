"""
CLI fallback for generating resumes without the frontend.
Usage: python cli.py --name "John Doe" --skills "Python,React" --job "Software Engineer"
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from backend.ai_engine import generate_resume_text, generate_cover_letter
from backend.pdf_generator import generate_resume_pdf, generate_cover_letter_pdf


def main():
    parser = argparse.ArgumentParser(description="AI Resume Generator CLI")
    parser.add_argument("--name", required=True, help="Full name")
    parser.add_argument("--email", default="", help="Email address")
    parser.add_argument("--phone", default="", help="Phone number")
    parser.add_argument("--location", default="", help="Location")
    parser.add_argument("--summary", default="", help="Professional summary")
    parser.add_argument("--skills", default="", help="Comma-separated skills")
    parser.add_argument("--job", default="", help="Target job description")
    parser.add_argument("--template", default="classic", choices=["classic", "modern", "minimal"])
    parser.add_argument("--cover-letter", action="store_true", help="Also generate cover letter")
    parser.add_argument("--json-file", help="Load all fields from a JSON file")

    args = parser.parse_args()

    if args.json_file:
        with open(args.json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        skills = [s.strip() for s in args.skills.split(",") if s.strip()]
        data = {
            "name": args.name,
            "email": args.email,
            "phone": args.phone,
            "location": args.location,
            "summary": args.summary,
            "skills": skills,
            "experience": [],
            "education": [],
        }

    os.makedirs("output", exist_ok=True)

    print(f"Generating resume for {data['name']}...")

    ai_summary = generate_resume_text(
        name=data["name"],
        skills=data.get("skills", []),
        experience=data.get("experience", []),
        education=data.get("education", []),
        summary=data.get("summary", ""),
        job_description=args.job,
    )

    template = args.template
    resume_file = generate_resume_pdf(data, ai_summary, template)
    print(f"Resume saved: output/{resume_file}")

    if args.cover_letter and args.job:
        cl_text = generate_cover_letter(
            name=data["name"],
            skills=data.get("skills", []),
            experience=data.get("experience", []),
            job_description=args.job,
        )
        cl_file = generate_cover_letter_pdf(data, cl_text, template)
        print(f"Cover letter saved: output/{cl_file}")

    print("Done!")


if __name__ == "__main__":
    main()
