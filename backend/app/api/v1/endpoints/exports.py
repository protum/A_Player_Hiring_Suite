"""PDF export endpoints

Generates downloadable PDF reports for scorecards, interviews, leadership
assessments, Power Scores, and cultural (Lencioni) assessments.
"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.scorecard import Scorecard
from app.models.interview import Interview, InterviewCareerBlock
from app.models.leadership import LeadershipAssessment
from app.models.power_score import PowerScore
from app.models.lencioni import IdealTeamPlayerAssessment, CoreValuesAssessment
from app.services import pdf_service

router = APIRouter()


def _pdf_response(pdf_bytes: bytes, filename: str) -> Response:
    """Return PDF bytes as a downloadable file."""
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/scorecards/{scorecard_id}/pdf")
async def export_scorecard_pdf(
    scorecard_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export an A-Method Scorecard as PDF."""
    result = await db.execute(
        select(Scorecard)
        .where(Scorecard.id == scorecard_id)
        .options(
            selectinload(Scorecard.outcomes),
            selectinload(Scorecard.competencies),
        )
    )
    scorecard = result.scalar_one_or_none()

    if not scorecard:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scorecard not found")

    pdf_bytes = pdf_service.generate_scorecard_pdf(scorecard)
    return _pdf_response(pdf_bytes, f"scorecard-{scorecard_id}.pdf")


@router.get("/interviews/{interview_id}/pdf")
async def export_interview_pdf(
    interview_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export a Topgrading Interview report as PDF."""
    result = await db.execute(
        select(Interview)
        .where(Interview.id == interview_id)
        .options(
            selectinload(Interview.interviewer),
            selectinload(Interview.scorecard),
            selectinload(Interview.career_blocks).selectinload(InterviewCareerBlock.boss_ratings),
            selectinload(Interview.red_flags),
            selectinload(Interview.reference_checks),
        )
    )
    interview = result.scalar_one_or_none()

    if not interview:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview not found")

    pdf_bytes = pdf_service.generate_interview_pdf(interview)
    return _pdf_response(pdf_bytes, f"interview-{interview_id}.pdf")


@router.get("/leadership/{assessment_id}/pdf")
async def export_leadership_assessment_pdf(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export a CEO Behaviors leadership assessment as PDF."""
    result = await db.execute(
        select(LeadershipAssessment)
        .where(LeadershipAssessment.id == assessment_id)
        .options(
            selectinload(LeadershipAssessment.subject),
            selectinload(LeadershipAssessment.behavior_ratings),
            selectinload(LeadershipAssessment.development_plans),
        )
    )
    assessment = result.scalar_one_or_none()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leadership assessment not found")

    pdf_bytes = pdf_service.generate_leadership_assessment_pdf(assessment)
    return _pdf_response(pdf_bytes, f"leadership-assessment-{assessment_id}.pdf")


@router.get("/power-scores/{power_score_id}/pdf")
async def export_power_score_pdf(
    power_score_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export a Power Score (P x W x R) assessment as PDF."""
    result = await db.execute(
        select(PowerScore)
        .where(PowerScore.id == power_score_id)
        .options(
            selectinload(PowerScore.executive),
            selectinload(PowerScore.priority_assessment),
            selectinload(PowerScore.who_assessment),
            selectinload(PowerScore.relationship_assessment),
            selectinload(PowerScore.improvement_plans),
        )
    )
    power_score = result.scalar_one_or_none()

    if not power_score:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Power Score not found")

    pdf_bytes = pdf_service.generate_power_score_pdf(power_score)
    return _pdf_response(pdf_bytes, f"power-score-{power_score_id}.pdf")


@router.get("/assessments/ideal-team-player/{assessment_id}/pdf")
async def export_ideal_team_player_pdf(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export an Ideal Team Player (Lencioni) assessment as PDF."""
    result = await db.execute(
        select(IdealTeamPlayerAssessment)
        .where(IdealTeamPlayerAssessment.id == assessment_id)
        .options(selectinload(IdealTeamPlayerAssessment.candidate))
    )
    assessment = result.scalar_one_or_none()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ideal Team Player assessment not found")

    pdf_bytes = pdf_service.generate_ideal_team_player_pdf(assessment)
    return _pdf_response(pdf_bytes, f"ideal-team-player-{assessment_id}.pdf")


@router.get("/assessments/core-values/{assessment_id}/pdf")
async def export_core_values_pdf(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export a Core Values cultural fit assessment as PDF."""
    result = await db.execute(
        select(CoreValuesAssessment)
        .where(CoreValuesAssessment.id == assessment_id)
        .options(selectinload(CoreValuesAssessment.candidate))
    )
    assessment = result.scalar_one_or_none()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Core Values assessment not found")

    pdf_bytes = pdf_service.generate_core_values_pdf(assessment)
    return _pdf_response(pdf_bytes, f"core-values-{assessment_id}.pdf")
