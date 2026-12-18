"""
Ideal Team Player (Lencioni) and Core Values assessment endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lencioni import (
    IdealTeamPlayerAssessment,
    IdealTeamPlayerVirtueRating,
    CoreValuesAssessment,
    CoreValueRating,
)
from app.schemas.lencioni import (
    IdealTeamPlayerAssessmentCreate,
    IdealTeamPlayerAssessmentResponse,
    CoreValuesAssessmentCreate,
    CoreValuesAssessmentResponse,
)
from app.services.lencioni_service import (
    IDEAL_TEAM_PLAYER_QUESTIONS,
    CORE_VALUES_QUESTIONS,
    calculate_ideal_team_player_scores,
    determine_ideal_team_player_category,
    get_ideal_team_player_insights,
    calculate_core_values_scores,
    determine_core_values_alignment,
    get_core_values_insights,
)

router = APIRouter()


# ---------------------------------------------------------------------------
# Ideal Team Player endpoints
# ---------------------------------------------------------------------------

@router.get("/ideal-team-player/questions")
async def get_ideal_team_player_questions():
    """Get the standard Ideal Team Player assessment questions."""
    return {"questions": IDEAL_TEAM_PLAYER_QUESTIONS}


@router.get("/ideal-team-player", response_model=List[IdealTeamPlayerAssessmentResponse])
async def list_ideal_team_player_assessments(
    skip: int = 0,
    limit: int = 100,
    candidate_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all Ideal Team Player assessments."""
    query = select(IdealTeamPlayerAssessment).options(
        selectinload(IdealTeamPlayerAssessment.virtue_ratings)
    )
    if candidate_id:
        query = query.where(IdealTeamPlayerAssessment.candidate_id == candidate_id)
    result = await db.execute(
        query.offset(skip).limit(limit).order_by(IdealTeamPlayerAssessment.created_at.desc())
    )
    return result.scalars().all()


@router.post(
    "/ideal-team-player",
    response_model=IdealTeamPlayerAssessmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_ideal_team_player_assessment(
    assessment: IdealTeamPlayerAssessmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new Ideal Team Player assessment with automatic scoring and categorization."""
    # Calculate scores from question-level ratings
    scores = calculate_ideal_team_player_scores(assessment.virtue_ratings)

    # Determine Lencioni category
    category = determine_ideal_team_player_category(
        scores["humble_score"], scores["hungry_score"], scores["smart_score"]
    )

    db_assessment = IdealTeamPlayerAssessment(
        candidate_id=assessment.candidate_id,
        assessor_id=current_user.id,
        assessment_date=assessment.assessment_date or datetime.utcnow(),
        assessment_type=assessment.assessment_type,
        assessor_name=assessment.assessor_name,
        notes=assessment.notes,
        humble_score=scores["humble_score"],
        hungry_score=scores["hungry_score"],
        smart_score=scores["smart_score"],
        overall_score=scores["overall_score"],
        category=category,
    )

    db.add(db_assessment)
    await db.flush()

    # Store question-level ratings
    for rating in assessment.virtue_ratings:
        db.add(IdealTeamPlayerVirtueRating(
            assessment_id=db_assessment.id, **rating.model_dump()
        ))

    await db.commit()

    result = await db.execute(
        select(IdealTeamPlayerAssessment)
        .options(selectinload(IdealTeamPlayerAssessment.virtue_ratings))
        .where(IdealTeamPlayerAssessment.id == db_assessment.id)
    )
    return result.scalar_one()


@router.get(
    "/ideal-team-player/{assessment_id}",
    response_model=IdealTeamPlayerAssessmentResponse,
)
async def get_ideal_team_player_assessment(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific Ideal Team Player assessment."""
    result = await db.execute(
        select(IdealTeamPlayerAssessment)
        .options(selectinload(IdealTeamPlayerAssessment.virtue_ratings))
        .where(IdealTeamPlayerAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )
    return assessment


@router.get("/ideal-team-player/{assessment_id}/insights")
async def get_ideal_team_player_assessment_insights(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get insights and recommendations for an Ideal Team Player assessment."""
    result = await db.execute(
        select(IdealTeamPlayerAssessment).where(IdealTeamPlayerAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )

    insights = get_ideal_team_player_insights(assessment.category)
    return {
        "assessment_id": str(assessment_id),
        "category": assessment.category,
        "scores": {
            "humble": assessment.humble_score,
            "hungry": assessment.hungry_score,
            "smart": assessment.smart_score,
            "overall": assessment.overall_score,
        },
        "insights": insights,
    }


@router.delete("/ideal-team-player/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ideal_team_player_assessment(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an Ideal Team Player assessment."""
    result = await db.execute(
        select(IdealTeamPlayerAssessment).where(IdealTeamPlayerAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )

    await db.delete(assessment)
    await db.commit()
    return None


# ---------------------------------------------------------------------------
# Core Values endpoints
# ---------------------------------------------------------------------------

@router.get("/core-values/questions")
async def get_core_values_questions():
    """Get the standard Core Values assessment questions."""
    return {"questions": CORE_VALUES_QUESTIONS}


@router.get("/core-values", response_model=List[CoreValuesAssessmentResponse])
async def list_core_values_assessments(
    skip: int = 0,
    limit: int = 100,
    candidate_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all Core Values assessments."""
    query = select(CoreValuesAssessment).options(
        selectinload(CoreValuesAssessment.value_ratings)
    )
    if candidate_id:
        query = query.where(CoreValuesAssessment.candidate_id == candidate_id)
    result = await db.execute(
        query.offset(skip).limit(limit).order_by(CoreValuesAssessment.created_at.desc())
    )
    return result.scalars().all()


@router.post(
    "/core-values",
    response_model=CoreValuesAssessmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_core_values_assessment(
    assessment: CoreValuesAssessmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new Core Values assessment with automatic scoring and alignment rating."""
    # Calculate scores from question-level ratings
    scores = calculate_core_values_scores(assessment.value_ratings)

    # Determine alignment level
    alignment_level = determine_core_values_alignment(scores["overall_alignment_score"])

    db_assessment = CoreValuesAssessment(
        candidate_id=assessment.candidate_id,
        assessor_id=current_user.id,
        assessment_date=assessment.assessment_date or datetime.utcnow(),
        assessment_type=assessment.assessment_type,
        assessor_name=assessment.assessor_name,
        notes=assessment.notes,
        personal_growth_score=scores["personal_growth_score"],
        harmonious_relationships_score=scores["harmonious_relationships_score"],
        problem_solving_score=scores["problem_solving_score"],
        positive_impact_score=scores["positive_impact_score"],
        financial_stewardship_score=scores["financial_stewardship_score"],
        overall_alignment_score=scores["overall_alignment_score"],
        alignment_level=alignment_level,
    )

    db.add(db_assessment)
    await db.flush()

    # Store question-level ratings
    for rating in assessment.value_ratings:
        db.add(CoreValueRating(
            assessment_id=db_assessment.id, **rating.model_dump()
        ))

    await db.commit()

    result = await db.execute(
        select(CoreValuesAssessment)
        .options(selectinload(CoreValuesAssessment.value_ratings))
        .where(CoreValuesAssessment.id == db_assessment.id)
    )
    return result.scalar_one()


@router.get("/core-values/{assessment_id}", response_model=CoreValuesAssessmentResponse)
async def get_core_values_assessment(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific Core Values assessment."""
    result = await db.execute(
        select(CoreValuesAssessment)
        .options(selectinload(CoreValuesAssessment.value_ratings))
        .where(CoreValuesAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )
    return assessment


@router.get("/core-values/{assessment_id}/insights")
async def get_core_values_assessment_insights(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get insights and recommendations for a Core Values assessment."""
    result = await db.execute(
        select(CoreValuesAssessment).where(CoreValuesAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )

    scores_dict = {
        "personal_growth_score": assessment.personal_growth_score,
        "harmonious_relationships_score": assessment.harmonious_relationships_score,
        "problem_solving_score": assessment.problem_solving_score,
        "positive_impact_score": assessment.positive_impact_score,
        "financial_stewardship_score": assessment.financial_stewardship_score,
        "overall_alignment_score": assessment.overall_alignment_score,
    }

    insights = get_core_values_insights(assessment.alignment_level, scores_dict)
    return {
        "assessment_id": str(assessment_id),
        "alignment_level": assessment.alignment_level,
        "scores": scores_dict,
        "insights": insights,
    }


@router.delete("/core-values/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_core_values_assessment(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a Core Values assessment."""
    result = await db.execute(
        select(CoreValuesAssessment).where(CoreValuesAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found"
        )

    await db.delete(assessment)
    await db.commit()
    return None
