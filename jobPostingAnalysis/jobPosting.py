from pathlib import Path
from typing import Optional,Literal
from dotenv import load_dotenv,find_dotenv,dotenv_values
from pydantic import BaseModel, Field, field_validator
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
import os
from pypdf import  PdfReader

#load_dotenv(Path(__file__).with_name(".env"))

#path = Path(__file__).with_name(".env")

#for key, value in dotenv_values(path).items():
# print(key,value)

# 1. Read a file or site
# 2. Get the Job Description
# 3. Read through a skill
#

# Loading file
BASE = Path(__file__).parent
load_dotenv(BASE / ".env")

model = init_chat_model("claude-sonnet-5-5", model_provider="anthropic")

# Read PDF file and extract text
def read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

resume_text = read_pdf(BASE / "Mohanraj_Subramaniam_TPM_AI_December 08 2026.pdf")
print(resume_text)

job_text = (BASE / "job_posting.txt").read_text(encoding="utf-8")

#2. Define schemas

class CleanModel(BaseModel):
    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, v):
        if isinstance(v, str) and v.strip().lower() in {"null", "none", "n/a", "unknown", ""}:
            return None
        return v


class JobRequirements(CleanModel):
        """Requirements extracted from a job posting."""
        title: Optional[str] = Field(default=None, description="Job title")
        must_have_skills: list[str] = Field(default_factory=list, description="Required skills and technologies")
        nice_to_have_skills: list[str] = Field(default_factory=list, description="Preferred or bonus skills")
        min_years_experience: Optional[int] = Field(default=None,
                                                    description="Minimum years of experience, only if stated")
        education: Optional[str] = Field(default=None, description="Education requirement, only if stated")

class MatchReport(CleanModel):
        """How well a resume fits a job's requirements."""
        candidate_name: Optional[str] = Field(default=None, description="Name from the resume, if present")
        match_score: int = Field(ge=0, le=100, description="Overall fit from 0 to 100")
        recommendation: Literal["strong match", "possible match", "weak match"]
        matched_skills: list[str] = Field(default_factory=list,
                                          description="Required skills clearly shown in the resume")
        missing_skills: list[str] = Field(default_factory=list,
                                          description="Required skills with no evidence in the resume")
        strengths: list[str] = Field(default_factory=list, description="Notable strengths for this role")
        concerns: list[str] = Field(default_factory=list, description="Gaps or risks for this role")
        summary: str = Field(description="Two or three sentence summary of the fit")

job_prompt_template = ChatPromptTemplate.from_messages([("system","Extract the requirements from this posting"
                                                         "Only include what is explicitly stated. If a field is not mentioned, omit it."),
                                                        ("human","{job_text}")])

job_prompt_chain = job_prompt_template | model.with_structured_output(JobRequirements,method="json_schema")
requirements =  job_prompt_chain.invoke({"job_text": job_text})

print("=== JOB REQUIREMENTS ===")
print(requirements.model_dump_json(indent=2))


match_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You compare a resume to job requirements. Use only evidence that appears "
     "in the resume. Do not assume skills that are not stated. "
     "Score against the must-have skills first, then nice-to-haves. "
     "If a field cannot be determined, omit it."),
    ("human", "JOB REQUIREMENTS:\n{requirements}\n\nRESUME:\n{resume}"),
])
match_chain = match_prompt | model.with_structured_output(MatchReport, method="json_schema")
report = match_chain.invoke({
    "requirements": requirements.model_dump_json(indent=2),
    "resume": resume_text,
})

print("\n=== MATCH REPORT ===")
print(report.model_dump_json(indent=2))

