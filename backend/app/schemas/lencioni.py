"""
Ideal Team Player (Lencioni) and Core Values assessment schemas
"""
from pydantic import BaseModel, UUID4, Field
from typing import Optional, List
from datetime import datetime


# ---------------------------------------------------------------------------
# Virtue / value rating schemas (question-level)
# ---------------------------------------------------------------------------

class VirtueRatingCreate(BaseModel):
    """Single Ideal Team Player question response (1-5 scale)."""
    virtue: str = Field(..., description="humble, hungry, or smart")
    question_id: str
    question_text: str
    response_value: int = Field(..., ge=1, le=5)
    evidence: Optional[str] = None


class VirtueRating(VirtueRatingCreate):
    id: UUID4
    assessment_id: UUID4

    class Config:
        from_attributes = True


class CoreValueRatingCreate(BaseModel):
    """Single Core Values question response (1-5 scale)."""
    value: str = Field(..., description="personal_growth, harmonious_relationships, problem_solving, positive_impact, or financial_stewardship")
    question_id: str
    question_text: str
    response_value: int = Field(..., ge=1, le=5)
    evidence: Optional[str] = None


class CoreValueRating(CoreValueRatingCreate):
    id: UUID4
    assessment_id: UUID4

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Ideal Team Player assessment schemas
# ---------------------------------------------------------------------------

class IdealTeamPlayerAssessmentCreate(BaseModel):
    candidate_id: UUID4
    assessment_date: Optional[datetime] = None
    assessment_type: str = Field(default="interview", description="self, observer, or interview")
    assessor_name: Optional[str] = None
    notes: Optional[str] = None
    virtue_ratings: List[VirtueRatingCreate]


class IdealTeamPlayerAssessmentResponse(BaseModel):
    id: UUID4
    candidate_id: UUID4
    assessor_id: Optional[UUID4] = None
    assessment_date: datetime
    assessment_type: str
    assessor_name: Optional[str] = None
    humble_score: float
    hungry_score: float
    smart_score: float
    overall_score: float
    category: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    virtue_ratings: List[VirtueRating] = []

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Core Values assessment schemas
# ---------------------------------------------------------------------------

class CoreValuesAssessmentCreate(BaseModel):
    candidate_id: UUID4
    assessment_date: Optional[datetime] = None
    assessment_type: str = Field(default="interview", description="interview, behavioral, or reference")
    assessor_name: Optional[str] = None
    notes: Optional[str] = None
    value_ratings: List[CoreValueRatingCreate]


class CoreValuesAssessmentResponse(BaseModel):
    id: UUID4
    candidate_id: UUID4
    assessor_id: Optional[UUID4] = None
    assessment_date: datetime
    assessment_type: str
    assessor_name: Optional[str] = None
    personal_growth_score: float
    harmonious_relationships_score: float
    problem_solving_score: float
    positive_impact_score: float
    financial_stewardship_score: float
    overall_alignment_score: float
    alignment_level: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    value_ratings: List[CoreValueRating] = []

    class Config:
        from_attributes = True
