from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserProfile(BaseModel):
    id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class ResumeAnalysis(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    matching_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    ats_recommendations: List[str]


class ResumeAnalysisSummary(BaseModel):
    id: int
    filename: str
    overall_score: int = Field(ge=0, le=100)
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class ResumeAnalysisDetail(ResumeAnalysis):
    id: int
    filename: str
    created_at: str

    model_config = ConfigDict(from_attributes=True)
