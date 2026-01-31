from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    start_time = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    end_time = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    planning_form = relationship(
        "PlanningForm",
        back_populates="session",
        uselist=False,
        cascade="all, delete-orphan",
    )

    attendance = relationship(
    "Attendance",
    uselist=False,
    cascade="all, delete-orphan",
    primaryjoin="Session.id==Attendance.session_id",
    )

    verification = relationship(
    "Verification",
    uselist=False,
    cascade="all, delete-orphan",
    primaryjoin="Session.id==Verification.session_id",
    )



class PlanningForm(Base):
    __tablename__ = "planning_forms"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True)

    goals_from_observation = Column(Text, default="")
    collaborated_with = Column(Text, default="")
    resources_used = Column(Text, default="")
    study_skill = Column(String(200), default="")

    status = Column(String(30), default="draft")  # draft/submitted/approved/needs_revision
    submitted_at = Column(DateTime(timezone=True), nullable=True)

    session = relationship("Session", back_populates="planning_form")
    blocks = relationship(
        "PlanningBlock",
        back_populates="planning_form",
        cascade="all, delete-orphan",
        order_by="PlanningBlock.order_index",
    )


class PlanningBlock(Base):
    __tablename__ = "planning_blocks"

    id = Column(Integer, primary_key=True, index=True)
    planning_form_id = Column(Integer, ForeignKey("planning_forms.id", ondelete="CASCADE"), nullable=False)

    block_type = Column(String(30), nullable=False)  # icebreaker/warmup/main/closing
    order_index = Column(Integer, default=0)

    start_time = Column(String(20), default="")
    end_time = Column(String(20), default="")

    objective = Column(Text, default="")
    supplies_links = Column(Text, default="")
    activity_description = Column(Text, default="")

    planning_form = relationship("PlanningForm", back_populates="blocks")

class MentorFeedback(Base):
    __tablename__ = "mentor_feedback"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)

    mentor_name = Column(String(200), default="")  # MVP: just a name string
    decision = Column(String(30), nullable=False)  # approved / needs_revision
    comment = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Verification(Base):
    __tablename__ = "verifications"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True)

    status = Column(String(30), default="not_requested")  # not_requested/pending/approved/needs_changes
    notes = Column(Text, default="")

    requested_at = Column(DateTime(timezone=True), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)

    proof_file_path = Column(String(500), default="")

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True)

    attendance_count = Column(Integer, nullable=False, default=0)
    notes = Column(Text, default="")
    recorded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
