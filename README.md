# AI Resume Analyzer

A beginner-friendly backend project built with FastAPI, SQLite, SQLAlchemy, Pydantic, PDF parsing, JWT authentication, and an AI API.

This application allows a user to:
- upload a resume PDF
- enter a job description
- extract resume text from the PDF
- analyze resume-to-job match using an AI model
- store results in SQLite
- view only their own analysis history
- access protected endpoints using JWT tokens

---

## Project Overview

The app follows a simple workflow:

1. User registers and logs in
2. User uploads a PDF resume
3. Resume text is extracted using PyMuPDF
4. Job description is provided
5. AI analyzes the match between the resume and the job
6. Result is saved in SQLite
7. User can view or delete only their own analysis records

---

## Features

- PDF resume upload
- Resume text extraction using PyMuPDF
- AI-based ATS resume analysis
- Match score calculation
- Matching and missing skills detection
- Strengths and weaknesses analysis
- Improvement suggestions
- ATS recommendations
- User registration
- User login
- JWT-based authentication
- Protected API endpoints
- SQLite database storage
- User-specific analysis history

---

## Tech Stack

- Python 3.11+
- FastAPI
- Uvicorn
- SQLite
- SQLAlchemy
- Pydantic
- PyMuPDF
- OpenAI-compatible API client
- Python-dotenv
- JWT authentication with PyJWT
- Password hashing with bcrypt

---

## Project Structure

```text
resume-analyzer/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── auth.py
├── resume_parser.py
├── ai_service.py
├── prompts.py
├── requirements.txt
├── .env
├── .env.example
├── README.md
├── .gitignore
├── uploads/
└── resume_analyzer.db
```

---

## Installation

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate the virtual environment:

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment Setup

Create a `.env` file in the project root using `.env.example` as a reference.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.6-flash
SECRET_KEY=change-this-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Notes:
- `GEMINI_API_KEY` is the API key from Google AI Studio / Gemini
- `SECRET_KEY` is used for signing JWT tokens
- `ACCESS_TOKEN_EXPIRE_MINUTES` defines the token lifetime

---

## Run the Application

```bash
uvicorn main:app --reload
```

If port `8000` is already being used, run the project on port `8001`:

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

The app will run at:

```text
http://127.0.0.1:8001
```

## Deploy on Render

This repository includes `render.yaml` with a Python 3.12 runtime. Python 3.12 is pinned because the selected PyMuPDF version provides a compatible wheel for that runtime.

1. Push the repository to GitHub.
2. In Render, choose **New > Blueprint** and select the repository.
3. Set the `GEMINI_API_KEY` environment variable when Render prompts for it.
4. Deploy the blueprint. Render will install `requirements.txt` and run the port-aware Uvicorn command from `render.yaml`.

The default SQLite database and uploaded files use Render's ephemeral filesystem. Use a Render persistent disk or migrate `DATABASE_URL` to a managed PostgreSQL database before relying on this service for permanent data.

---

## Swagger Documentation

FastAPI provides built-in Swagger UI here:

```text
http://127.0.0.1:8001/docs
```

This is the easiest place to test the project manually.

---

## Authentication Flow

### 1. Register a user

Endpoint:

```http
POST /auth/register
```

Request body:

```json
{
  "name": "Rahul",
  "email": "rahul@example.com",
  "password": "password123"
}
```

### 2. Login

Endpoint:

```http
POST /auth/login
```

Request body:

```json
{
  "email": "rahul@example.com",
  "password": "password123"
}
```

Response:

```json
{
  "access_token": "your_jwt_token",
  "token_type": "bearer"
}
```

### 3. Use the token in Swagger

Click the Authorize button in Swagger and add:

```text
Bearer <your_access_token>
```

Then protected endpoints can be used.

---

## API Endpoints

### Health

```http
GET /
```

### Auth

```http
POST /auth/register
POST /auth/login
GET /auth/me
```

### Resume Analysis

```http
POST /analyze
GET /analyses
GET /analyses/{analysis_id}
DELETE /analyses/{analysis_id}
```

---

## Example Request for Analysis

```http
POST /analyze
```

Request format:
- `resume` = PDF file
- `job_description` = text field

Example job description:

```text
We are looking for a Python developer with experience in
FastAPI, REST APIs, SQL, Git, and Docker.
```

---

## Response Example

```json
{
  "id": 1,
  "filename": "resume.pdf",
  "job_description": "We are looking for a Python developer...",
  "resume_text": "...resume text...",
  "overall_score": 82,
  "matching_skills": [
    "Python",
    "FastAPI",
    "REST API"
  ],
  "missing_skills": [
    "Docker",
    "PostgreSQL"
  ],
  "strengths": [
    "Good Python experience",
    "Relevant backend development experience"
  ],
  "weaknesses": [
    "Few measurable achievements",
    "Docker experience is not mentioned"
  ],
  "suggestions": [
    "Add measurable achievements",
    "Mention more relevant projects"
  ],
  "ats_recommendations": [
    "Add relevant keywords naturally",
    "Use clear section headings"
  ],
  "created_at": "2026-08-24T10:30:00"
}
```

---

## Database

The project uses SQLite with the database file:

```text
resume_analyzer.db
```

The main table is:

```text
resume_analyses
```

and it stores the analysis results for each user.

---

## JWT Authentication in Simple Terms

JWT (JSON Web Token) is used to identify the logged-in user.

Flow:

1. User signs up or logs in
2. Server checks the password
3. Server creates a token containing the user ID
4. Client sends token in the Authorization header
5. Server verifies the token before allowing access
6. Only that user’s data is returned

This keeps the app simple and secure for a beginner-friendly project.

---

## Important Notes

- Passwords are never stored in plain text
- User passwords are hashed before saving
- Each analysis belongs to a logged-in user
- Users can only access their own resume analysis history
- Invalid or expired JWT tokens return 401 Unauthorized

---

## GitHub / Portfolio Notes

This project is suitable for:
- backend portfolio project
- college assignment
- API development demo
- resume analyzer proof of concept

It is intentionally simple and easy to explain in an interview.

---

## License

This project is for educational purposes and can be modified as needed.
