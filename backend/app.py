from fastapi import FastAPI

from routes.rag_routes import router as rag_router
from routes.interview_routes import router as interview_router
from routes.email_routes import router as email_router
from models.screening import Screening
from config.database import Base, engine, run_light_migrations
from routes.screening_routes import router as screening_router
from routes.candidate_routes import router as candidate_router
from routes.dashboard_routes import router as dashboard_router
from ai.startup import load_candidates
from routes.analysis_routes import router as analysis_router
from routes.report_routes import router as report_router
from models.interview import Interview
from models.interviewer import Interviewer
from routes.interviewer_routes import router as interviewer_router
from routes.candidate_timeline import router as timeline_router
from models.offer_letter import OfferLetter
from routes.offer_routes import router as offer_router
from models.user import User
from models.notification import Notification
from models.application import Application
from routes.auth_routes import router as auth_router
from routes.application_routes import router as application_router
from routes.notification_routes import router as notification_router
from routes.job_management_routes import router as job_management_router

from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)
run_light_migrations()


app = FastAPI(title="AI Recruitment Assistant")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
def startup_event():

    load_candidates()

    try:
        from services.rag_service import load_documents
        load_documents()
    except Exception as e:
        print("RAG knowledge base load skipped:", e)
app.include_router(rag_router)
app.include_router(interview_router)
app.include_router(interviewer_router)
app.include_router(email_router)
app.include_router(screening_router)
app.include_router(candidate_router)
app.include_router(dashboard_router)
app.include_router(analysis_router)
app.include_router(report_router)
app.include_router(timeline_router)
app.include_router(offer_router)
app.include_router(auth_router)
app.include_router(application_router)
app.include_router(notification_router)
app.include_router(job_management_router)


@app.get("/")
def home():
    return {"message": "AI Recruitment Assistant Running"}

