from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class PlanningBlockOut(BaseModel):
    id: int
    block_type: str
    order_index: int
    start_time: str
    end_time: str
    objective: str
    supplies_links: str
    activity_description: str

    class Config:
        from_attributes = True


class PlanningFormOut(BaseModel):
    id: int
    goals_from_observation: str
    collaborated_with: str
    resources_used: str
    study_skill: str
    status: str
    submitted_at: Optional[datetime] = None
    blocks: List[PlanningBlockOut] = []

    class Config:
        from_attributes = True


class AttendanceIn(BaseModel):
    attendance_count: int
    notes: str = ""


class AttendanceOut(BaseModel):
    id: int
    attendance_count: int
    notes: str
    recorded_at: datetime

    class Config:
        from_attributes = True

class SessionOut(BaseModel):
    id: int
    title: str
    start_time: datetime
    end_time: datetime
    planning_form: Optional[PlanningFormOut] = None
    verification: Optional['VerificationOut'] = None
    attendance: Optional[AttendanceOut] = None

    class Config:
        from_attributes = True



class PlanningBlockIn(BaseModel):
    block_type: str  # icebreaker/warmup/main/closing
    order_index: int = 0
    start_time: str = ""
    end_time: str = ""
    objective: str = ""
    supplies_links: str = ""
    activity_description: str = ""


class PlanningFormIn(BaseModel):
    goals_from_observation: str = ""
    collaborated_with: str = ""
    resources_used: str = ""
    study_skill: str = ""
    blocks: List[PlanningBlockIn] = []

class MentorReviewIn(BaseModel):
    mentor_name: str = ""
    decision: str  # "approved" or "needs_revision"
    comment: str = ""

class VerificationRequestIn(BaseModel):
    notes: str = ""

class VerificationOut(BaseModel):
    id: int
    status: str
    notes: str
    requested_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None
    proof_file_path: str

    class Config:
        from_attributes = True


