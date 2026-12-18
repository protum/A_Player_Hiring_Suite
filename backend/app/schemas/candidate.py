"""
Candidate schemas
"""
from pydantic import BaseModel, UUID4
from typing import Optional
from datetime import datetime


class CandidateBase(BaseModel):
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    current_title: Optional[str] = None
    linkedin_url: Optional[str] = None


class CandidateCreate(CandidateBase):
    pass


class CandidateUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    current_title: Optional[str] = None
    linkedin_url: Optional[str] = None


class Candidate(CandidateBase):
    id: UUID4
    organization_id: UUID4
    created_by_id: UUID4
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
