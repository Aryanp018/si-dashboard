import os
import shutil
from datetime import datetime, timedelta

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from sqlalchemy.orm import Session as OrmSession

from . import models  # noqa: F401 (register models)
from .db import Base, engine, get_db
from .schemas import (
    AttendanceIn,
    MentorReviewIn,
    PlanningFormIn,
    SessionOut,
    VerificationRequestIn,
)

# Storage path for verification screenshots
VERIFICATION_UPLOAD_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "storage", "uploads", "verification")
)
os.makedirs(VERIFICATION_UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="SI Dashboard API")

# NOTE: For MVP. Later we'll replace this with Alembic migrations.
Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


def seed_if_empty(db: OrmSession):
    """Seed initial sessions if DB is empty."""
    if db.query(models.Session).count() > 0:
        return

    now = datetime.now()  # local time (naive) for MVP

    # Session 1 is in the past so attendance can be tested
    s1 = models.Session(
        title="CSCI 217 SI Session (PAST)",
        start_time=now - timedelta(hours=2),
        end_time=now - timedelta(hours=1),
    )

    # Future sessions
    s2 = models.Session(
        title="Walk-in Hours",
        start_time=now + timedelta(days=2, hours=1),
        end_time=now + timedelta(days=2, hours=2),
    )
    s3 = models.Session(
        title="Mentor Training Workshop",
        start_time=now + timedelta(days=3, hours=4),
        end_time=now + timedelta(days=3, hours=5),
    )

    db.add_all([s1, s2, s3])
    db.commit()


@app.get("/sessions", response_model=list[SessionOut])
def list_sessions(db: OrmSession = Depends(get_db)):
    seed_if_empty(db)
    return db.query(models.Session).order_by(models.Session.start_time.asc()).all()


@app.get("/sessions/{session_id}", response_model=SessionOut)
def get_session(session_id: int, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)
    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.put("/sessions/{session_id}/plan", response_model=SessionOut)
def save_plan(session_id: int, payload: PlanningFormIn, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Create planning form if missing
    if session.planning_form is None:
        pf = models.PlanningForm(session_id=session.id, status="draft")
        db.add(pf)
        db.flush()  # ensures pf.id exists
        session.planning_form = pf
    else:
        pf = session.planning_form

    # Update top-level fields
    pf.goals_from_observation = payload.goals_from_observation
    pf.collaborated_with = payload.collaborated_with
    pf.resources_used = payload.resources_used
    pf.study_skill = payload.study_skill

    # Draft stays draft when saving (unless already submitted)
    if pf.status != "submitted":
        pf.status = "draft"

    # Replace blocks
    pf.blocks.clear()
    for b in payload.blocks:
        pf.blocks.append(
            models.PlanningBlock(
                block_type=b.block_type,
                order_index=b.order_index,
                start_time=b.start_time,
                end_time=b.end_time,
                objective=b.objective,
                supplies_links=b.supplies_links,
                activity_description=b.activity_description,
            )
        )

    db.commit()
    db.refresh(session)
    return session


@app.post("/sessions/{session_id}/plan/submit", response_model=SessionOut)
def submit_plan(session_id: int, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session or not session.planning_form:
        raise HTTPException(status_code=404, detail="Planning form not found for session")

    pf = session.planning_form
    pf.status = "submitted"
    pf.submitted_at = datetime.now()

    db.commit()
    db.refresh(session)
    return session


@app.post("/sessions/{session_id}/mentor-review", response_model=SessionOut)
def mentor_review(session_id: int, payload: MentorReviewIn, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session or not session.planning_form:
        raise HTTPException(status_code=404, detail="Planning form not found for session")

    if payload.decision not in ("approved", "needs_revision"):
        raise HTTPException(status_code=400, detail="decision must be 'approved' or 'needs_revision'")

    fb = models.MentorFeedback(
        session_id=session.id,
        mentor_name=payload.mentor_name,
        decision=payload.decision,
        comment=payload.comment,
    )
    db.add(fb)

    session.planning_form.status = payload.decision

    db.commit()
    db.refresh(session)
    return session


@app.post("/sessions/{session_id}/verification/request", response_model=SessionOut)
def request_verification(session_id: int, payload: VerificationRequestIn, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    v = db.query(models.Verification).filter(models.Verification.session_id == session.id).first()
    if v is None:
        v = models.Verification(session_id=session.id)
        db.add(v)
        db.flush()

    v.status = "pending"
    v.notes = payload.notes
    v.requested_at = datetime.now()

    db.commit()
    db.refresh(session)
    return session


@app.post("/sessions/{session_id}/verification/proof", response_model=SessionOut)
def upload_verification_proof(
    session_id: int,
    file: UploadFile = File(...),
    db: OrmSession = Depends(get_db),
):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    v = db.query(models.Verification).filter(models.Verification.session_id == session.id).first()
    if v is None:
        v = models.Verification(session_id=session.id, status="pending", requested_at=datetime.now())
        db.add(v)
        db.flush()

    safe_name = file.filename.replace("/", "_").replace("\\", "_")
    save_name = f"session_{session.id}_{int(datetime.now().timestamp())}_{safe_name}"
    save_path = os.path.join(VERIFICATION_UPLOAD_DIR, save_name)

    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    v.proof_file_path = save_path
    v.status = "approved"
    v.approved_at = datetime.now()

    db.commit()
    db.refresh(session)
    return session


@app.post("/sessions/{session_id}/attendance", response_model=SessionOut)
def record_attendance(session_id: int, payload: AttendanceIn, db: OrmSession = Depends(get_db)):
    seed_if_empty(db)

    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # MVP time-lock: compare naive local times to avoid UTC/local mismatches
    now = datetime.now()
    session_start = session.start_time
    if session_start.tzinfo is not None:
        session_start = session_start.replace(tzinfo=None)

    if now < session_start:
        raise HTTPException(status_code=400, detail="Attendance can only be recorded after the session starts")

    a = db.query(models.Attendance).filter(models.Attendance.session_id == session.id).first()
    if a is None:
        a = models.Attendance(session_id=session.id)
        db.add(a)
        db.flush()

    a.attendance_count = payload.attendance_count
    a.notes = payload.notes
    a.recorded_at = now

    db.commit()
    db.refresh(session)
    return session
