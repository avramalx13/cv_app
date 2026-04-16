from pydantic import BaseModel


class Experience(BaseModel):
    title: str
    company: str
    start_date: str
    end_date: str = "Present"
    description: str = ""


class Education(BaseModel):
    degree: str
    institution: str
    year: str


class ResumeRequest(BaseModel):
    name: str
    email: str = ""
    phone: str = ""
    location: str = ""
    summary: str = ""
    skills: list[str] = []
    experience: list[Experience] = []
    education: list[Education] = []
    job_description: str = ""
    template: str = "classic"
    generate_cover_letter: bool = False


class GenerateResponse(BaseModel):
    resume_url: str
    cover_letter_url: str | None = None
    message: str
