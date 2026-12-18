"""
Ideal Team Player (Lencioni) and Core Values assessment models
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class IdealTeamPlayerAssessment(Base):
    """
    Ideal Team Player assessment based on Patrick Lencioni's framework.

    Assesses candidates across three core virtues:
    - Humble: lacks excessive ego, shares credit
    - Hungry: self-motivated, always looking to do more
    - Smart: people smart, good emotional intelligence
    """
    __tablename__ = "ideal_team_player_assessments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)
    assessor_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    assessment_date = Column(DateTime, nullable=False)
    assessment_type = Column(String(50), nullable=False)  # self, observer, interview
    assessor_name = Column(String(255))

    # Virtue scores (1-5 scale)
    humble_score = Column(Float, nullable=False)
    hungry_score = Column(Float, nullable=False)
    smart_score = Column(Float, nullable=False)
    overall_score = Column(Float, nullable=False)

    # Lencioni category based on virtue combination
    category = Column(String(50))  # ideal_team_player, accidental_mess_maker, lovable_slacker, ...

    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    candidate = relationship("Candidate", back_populates="ideal_team_player_assessments")
    assessor = relationship("User")
    virtue_ratings = relationship(
        "IdealTeamPlayerVirtueRating", back_populates="assessment", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<IdealTeamPlayerAssessment {self.id} - {self.category}>"


class IdealTeamPlayerVirtueRating(Base):
    """Detailed rating for a single virtue question."""
    __tablename__ = "ideal_team_player_virtue_ratings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_id = Column(UUID(as_uuid=True), ForeignKey("ideal_team_player_assessments.id", ondelete="CASCADE"), nullable=False)
    virtue = Column(String(20), nullable=False)  # humble, hungry, smart
    question_id = Column(String(10), nullable=False)
    question_text = Column(Text, nullable=False)
    response_value = Column(Integer, nullable=False)  # 1-5 scale
    evidence = Column(Text)

    # Relationships
    assessment = relationship("IdealTeamPlayerAssessment", back_populates="virtue_ratings")

    def __repr__(self):
        return f"<VirtueRating: {self.virtue} - {self.response_value}>"


class CoreValuesAssessment(Base):
    """
    Core Values assessment aligned with organizational values:
    1. Personal Growth
    2. Harmonious Relationships
    3. Problem Solving
    4. Positive Impact
    5. Financial Stewardship
    """
    __tablename__ = "core_values_assessments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)
    assessor_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    assessment_date = Column(DateTime, nullable=False)
    assessment_type = Column(String(50), nullable=False)  # interview, behavioral, reference
    assessor_name = Column(String(255))

    # Value scores (0-100 scale)
    personal_growth_score = Column(Float, nullable=False)
    harmonious_relationships_score = Column(Float, nullable=False)
    problem_solving_score = Column(Float, nullable=False)
    positive_impact_score = Column(Float, nullable=False)
    financial_stewardship_score = Column(Float, nullable=False)
    overall_alignment_score = Column(Float, nullable=False)

    # Alignment rating
    alignment_level = Column(String(50))  # strong_fit, good_fit, partial_fit, poor_fit

    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    candidate = relationship("Candidate", back_populates="core_values_assessments")
    assessor = relationship("User")
    value_ratings = relationship(
        "CoreValueRating", back_populates="assessment", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<CoreValuesAssessment {self.id} - {self.alignment_level}>"


class CoreValueRating(Base):
    """Detailed rating for a single core value question."""
    __tablename__ = "core_value_ratings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_id = Column(UUID(as_uuid=True), ForeignKey("core_values_assessments.id", ondelete="CASCADE"), nullable=False)
    value = Column(String(50), nullable=False)  # personal_growth, harmonious_relationships, ...
    question_id = Column(String(10), nullable=False)
    question_text = Column(Text, nullable=False)
    response_value = Column(Integer, nullable=False)  # 1-5 scale
    evidence = Column(Text)

    # Relationships
    assessment = relationship("CoreValuesAssessment", back_populates="value_ratings")

    def __repr__(self):
        return f"<ValueRating: {self.value} - {self.response_value}>"
