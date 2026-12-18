"""
Candidate model - a person being assessed or interviewed for a role
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Candidate(Base):
    """
    Candidate entity representing a person being assessed.
    Subject of Ideal Team Player and Core Values assessments.
    """
    __tablename__ = "candidates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255))
    phone = Column(String(50))
    current_title = Column(String(255))
    linkedin_url = Column(String(255))

    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    organization = relationship("Organization")
    created_by = relationship("User")
    ideal_team_player_assessments = relationship(
        "IdealTeamPlayerAssessment", back_populates="candidate", cascade="all, delete-orphan"
    )
    core_values_assessments = relationship(
        "CoreValuesAssessment", back_populates="candidate", cascade="all, delete-orphan"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Candidate {self.first_name} {self.last_name}>"
