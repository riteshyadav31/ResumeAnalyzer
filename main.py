import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from dotenv import load_dotenv

load_dotenv()

from ai_service import analyze_resume_with_ai
from auth import create_access_token, get_current_user, get_db, hash_password, verify_password
from database import SessionLocal, init_db
from models import ResumeAnalysis as ResumeAnalysisModel, User
from resume_parser import extract_text_from_pdf
from schemas import TokenResponse, UserLogin, UserProfile, UserRegister

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="AI Resume Analyzer API",
    version="1.0.0",
    description="A simple backend for resume analysis using FastAPI, PDF parsing, AI, and SQLite.",
)


init_db()


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.post("/auth/register", tags=["Authentication"], summary="Register a new user")
def register_user(user: UserRegister, db: Session = Depends(get_db)) -> dict[str, str]:
    existing_user = db.query(User).filter(User.email == user.email.lower()).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=user.name,
        email=user.email.lower(),
        password_hash=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}


@app.post("/auth/login", tags=["Authentication"], response_model=TokenResponse, summary="Login and get JWT token")
def login_user(user: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    existing_user = db.query(User).filter(User.email == user.email.lower()).first()
    if not existing_user or not verify_password(user.password, existing_user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token({"sub": str(existing_user.id)})
    return TokenResponse(access_token=access_token, token_type="bearer")


@app.get("/auth/me", tags=["Authentication"], response_model=UserProfile, summary="Get current user profile")
def get_me(current_user: User = Depends(get_current_user)) -> UserProfile:
    return UserProfile(id=current_user.id, name=current_user.name, email=current_user.email)


@app.get("/", tags=["Health"], summary="Health check")
def health_check() -> dict[str, str]:
    return {"message": "AI Resume Analyzer API is running"}


@app.post(
    "/analyze",
    tags=["Resume Analysis"],
    summary="Analyze a resume against a job description",
    status_code=status.HTTP_200_OK,
)
async def analyze_resume(
    resume: UploadFile = File(..., description="Upload a PDF resume file"),
    job_description: str = Form(..., description="The job description to compare against the resume"),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    if not resume.filename:
        raise HTTPException(status_code=400, detail="Resume file is required")

    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    safe_filename = Path(resume.filename).name
    temp_file_path = os.path.join(UPLOAD_DIR, f"{uuid4().hex}_{safe_filename}")

    try:
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(resume.file, buffer)

        try:
            resume_text = extract_text_from_pdf(temp_file_path)
        except ValueError:
            raise HTTPException(status_code=400, detail="Could not extract text from the resume")
    finally:
        try:
            os.remove(temp_file_path)
        except FileNotFoundError:
            pass

    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from the resume")

    try:
        analysis = analyze_resume_with_ai(resume_text, job_description)
    except RuntimeError:
        raise HTTPException(status_code=500, detail="AI analysis failed. Please try again later.")

    db: Session = SessionLocal()
    try:
        record = ResumeAnalysisModel(
            user_id=current_user.id,
            filename=safe_filename,
            job_description=job_description,
            resume_text=resume_text,
            overall_score=analysis.overall_score,
            matching_skills=json.dumps(analysis.matching_skills),
            missing_skills=json.dumps(analysis.missing_skills),
            strengths=json.dumps(analysis.strengths),
            weaknesses=json.dumps(analysis.weaknesses),
            suggestions=json.dumps(analysis.suggestions),
            ats_recommendations=json.dumps(analysis.ats_recommendations),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to save analysis result")
    finally:
        db.close()

    result = {
        "id": record.id,
        "filename": record.filename,
        "job_description": record.job_description,
        "resume_text": record.resume_text,
        "overall_score": record.overall_score,
        "matching_skills": analysis.matching_skills,
        "missing_skills": analysis.missing_skills,
        "strengths": analysis.strengths,
        "weaknesses": analysis.weaknesses,
        "suggestions": analysis.suggestions,
        "ats_recommendations": analysis.ats_recommendations,
        "created_at": record.created_at.isoformat() if record.created_at else datetime.utcnow().isoformat(),
    }

    return result


@app.get("/analyses", tags=["Resume Analysis"], summary="Get analysis history")
def get_analyses(current_user: User = Depends(get_current_user)) -> list[dict[str, Any]]:
    db: Session = SessionLocal()
    try:
        records = (
            db.query(ResumeAnalysisModel)
            .filter(ResumeAnalysisModel.user_id == current_user.id)
            .order_by(ResumeAnalysisModel.id.desc())
            .all()
        )
    finally:
        db.close()

    return [
        {
            "id": record.id,
            "filename": record.filename,
            "overall_score": record.overall_score,
            "created_at": record.created_at.isoformat() if record.created_at else None,
        }
        for record in records
    ]


@app.get("/analyses/{analysis_id}", tags=["Resume Analysis"], summary="Get a single analysis")
def get_analysis_by_id(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    db: Session = SessionLocal()
    try:
        record = (
            db.query(ResumeAnalysisModel)
            .filter(ResumeAnalysisModel.id == analysis_id, ResumeAnalysisModel.user_id == current_user.id)
            .first()
        )
    finally:
        db.close()

    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis with id {analysis_id} not found")

    return {
        "id": record.id,
        "filename": record.filename,
        "job_description": record.job_description,
        "resume_text": record.resume_text,
        "overall_score": record.overall_score,
        "matching_skills": json.loads(record.matching_skills or "[]"),
        "missing_skills": json.loads(record.missing_skills or "[]"),
        "strengths": json.loads(record.strengths or "[]"),
        "weaknesses": json.loads(record.weaknesses or "[]"),
        "suggestions": json.loads(record.suggestions or "[]"),
        "ats_recommendations": json.loads(record.ats_recommendations or "[]"),
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }


@app.delete("/analyses/{analysis_id}", tags=["Resume Analysis"], summary="Delete an analysis")
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    db: Session = SessionLocal()
    try:
        record = (
            db.query(ResumeAnalysisModel)
            .filter(ResumeAnalysisModel.id == analysis_id, ResumeAnalysisModel.user_id == current_user.id)
            .first()
        )
        if not record:
            raise HTTPException(status_code=404, detail=f"Analysis with id {analysis_id} not found")
        db.delete(record)
        db.commit()
    finally:
        db.close()

    return {"message": "Analysis deleted successfully"}
