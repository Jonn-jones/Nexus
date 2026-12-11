from pydantic import BaseModel, Field
from typing import Literal, Optional


# ==========================================
# ALLOWED VALUES
# ==========================================

PriorityType = Literal[
    "Normal",
    "High",
    "Urgent"
]

SampleStatus = Literal[
    "In Progress",
    "Pending",
    "Completed",
    "Rejected"
]


# ==========================================
# SAMPLE REGISTRATION
# ==========================================

class SampleCreate(BaseModel):

    sample_id: str = Field(
        min_length=2,
        max_length=50
    )

    sample_type: str = Field(
        min_length=2,
        max_length=50
    )

    priority: PriorityType = "Normal"

    expected_turnaround_minutes: int = Field(
        gt=0
    )


# ==========================================
# SAMPLE STATUS UPDATE
# ==========================================

class StatusUpdate(BaseModel):

    final_status: SampleStatus


# ==========================================
# SAMPLE MOVEMENT
# ==========================================

class MovementCreate(BaseModel):

    department: str = Field(
        min_length=2,
        max_length=100
    )

    notes: Optional[str] = None