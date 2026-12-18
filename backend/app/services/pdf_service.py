"""PDF generation service for reports and exports.

Ported from the local-first branch (claude/build-aplayer-hiring-suite-01F75mv8rvMLJuWA4bCrZ2Z5)
and adapted to the SaaS data model: the API layer eager-loads the object graph and
passes it in, so no database access happens in this module.
"""

from datetime import datetime
from io import BytesIO
from typing import Any, Iterable, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.services.lencioni_service import (
    get_core_values_insights,
    get_ideal_team_player_insights,
)

BRAND_BLUE = colors.HexColor('#1e40af')


def _get_styles():
    """Get standard PDF styles."""
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=BRAND_BLUE,
        spaceAfter=30,
        alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        name='CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=BRAND_BLUE,
        spaceAfter=12,
        spaceBefore=12
    ))
    styles.add(ParagraphStyle(
        name='CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=8
    ))
    return styles


def _enum_value(value: Any) -> str:
    """Return the string value of a SQLAlchemy enum member (or the value itself)."""
    if value is None:
        return '-'
    return str(getattr(value, 'value', value)).replace('_', ' ').title()


def _num(value: Any, decimals: int = 1) -> str:
    """Format a Numeric/Float/Int safely for display."""
    if value is None:
        return '-'
    return f"{float(value):.{decimals}f}"


def _text_items(items: Optional[Iterable]) -> list:
    """Normalise a JSONB list (strings or dicts) into printable strings."""
    if not items:
        return []
    result = []
    for item in items:
        if isinstance(item, dict):
            result.append('; '.join(f"{k}: {v}" for k, v in item.items()))
        else:
            result.append(str(item))
    return result


def _footer(story: list, styles, prefix: str = 'A-Player Hiring Suite') -> None:
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(
        f"{prefix} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        styles['Normal']
    ))


def _header_table_style(header_bg=BRAND_BLUE, body_bg=colors.beige):
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), header_bg),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), body_bg),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ])


def generate_scorecard_pdf(scorecard: Any) -> bytes:
    """Generate PDF for an A-Method Scorecard."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    # Title
    story.append(Paragraph("A-Method Role Scorecard", styles['CustomTitle']))
    story.append(Spacer(1, 0.2 * inch))

    # Role information
    story.append(Paragraph(f"<b>Role:</b> {scorecard.role_title}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Status:</b> {_enum_value(scorecard.status)}", styles['CustomBody']))
    story.append(Spacer(1, 0.2 * inch))

    # Mission
    story.append(Paragraph("Mission", styles['CustomHeading']))
    story.append(Paragraph(scorecard.role_mission, styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Outcomes
    outcomes = sorted(scorecard.outcomes or [], key=lambda o: o.priority or 0)
    if outcomes:
        story.append(Paragraph("Key Outcomes", styles['CustomHeading']))
        outcome_data = [['Priority', 'Outcome', 'Metric', 'Target', 'Timeframe']]
        for outcome in outcomes:
            outcome_data.append([
                str(outcome.priority or '-'),
                outcome.description,
                outcome.metric or '-',
                outcome.target_value or '-',
                outcome.timeframe or '-',
            ])

        outcome_table = Table(
            outcome_data,
            colWidths=[0.6 * inch, 2.9 * inch, 1.4 * inch, 1 * inch, 1.1 * inch],
        )
        outcome_table.setStyle(_header_table_style())
        story.append(outcome_table)
        story.append(Spacer(1, 0.3 * inch))

    # Competencies
    if scorecard.competencies:
        story.append(Paragraph("Required Competencies", styles['CustomHeading']))
        for comp in scorecard.competencies:
            weight = f" (weight {_num(comp.weight, 2)})" if comp.weight else ''
            story.append(Paragraph(f"<b>{comp.competency_name}</b>{weight}", styles['CustomBody']))
            if comp.description:
                story.append(Paragraph(comp.description, styles['CustomBody']))

            anchors = comp.behavioral_anchors or {}
            if anchors:
                story.append(Paragraph("<i>Behavioral Anchors:</i>", styles['CustomBody']))
                for anchor_label, anchor_value in anchors.items():
                    for line in _text_items(anchor_value if isinstance(anchor_value, list) else [anchor_value]):
                        story.append(Paragraph(
                            f"• <b>{str(anchor_label).title()}:</b> {line}",
                            styles['CustomBody'],
                        ))

            story.append(Spacer(1, 0.15 * inch))

    _footer(story, styles)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_interview_pdf(interview: Any) -> bytes:
    """Generate PDF for a Topgrading Interview report."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    # Title
    story.append(Paragraph("Topgrading Interview Report", styles['CustomTitle']))
    story.append(Spacer(1, 0.2 * inch))

    # Candidate information
    story.append(Paragraph(f"<b>Candidate:</b> {interview.candidate_name}", styles['CustomBody']))
    if interview.scorecard:
        story.append(Paragraph(f"<b>Role:</b> {interview.scorecard.role_title}", styles['CustomBody']))
    interview_date = interview.interview_date.strftime('%Y-%m-%d') if interview.interview_date else 'Not scheduled'
    story.append(Paragraph(f"<b>Interview Date:</b> {interview_date}", styles['CustomBody']))
    interviewer_name = interview.interviewer.full_name if interview.interviewer else 'Not specified'
    story.append(Paragraph(f"<b>Interviewer:</b> {interviewer_name}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Status:</b> {_enum_value(interview.status)}", styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Career blocks (chronological)
    career_blocks = sorted(interview.career_blocks or [], key=lambda b: b.order_index or 0)
    if career_blocks:
        story.append(Paragraph("Career History", styles['CustomHeading']))
        for block in career_blocks:
            story.append(Paragraph(
                f"<b>{block.role_title}</b> at {block.company_name}",
                styles['CustomBody'],
            ))
            story.append(Paragraph(
                f"{block.start_date} to {block.end_date or 'Present'}",
                styles['CustomBody'],
            ))

            for achievement in _text_items(block.achievements):
                story.append(Paragraph(f"• <b>Achievement:</b> {achievement}", styles['CustomBody']))
            for failure in _text_items(block.failures):
                story.append(Paragraph(f"• <b>Challenge:</b> {failure}", styles['CustomBody']))

            if block.boss_name:
                boss_line = f"<b>Manager:</b> {block.boss_name}"
                if block.boss_rating is not None:
                    boss_line += f" — candidate predicts {block.boss_rating}/10 rating"
                story.append(Paragraph(boss_line, styles['CustomBody']))

            for rating in block.boss_ratings or []:
                story.append(Paragraph(
                    f"<b>TORC:</b> predicted {rating.predicted_rating}/10"
                    + (f", actual {rating.actual_rating}/10" if rating.actual_rating is not None else ', actual pending'),
                    styles['CustomBody'],
                ))
                if rating.boss_strengths_feedback:
                    story.append(Paragraph(f"<i>Strengths:</i> {rating.boss_strengths_feedback}", styles['CustomBody']))
                if rating.boss_weaknesses_feedback:
                    story.append(Paragraph(f"<i>Weaknesses:</i> {rating.boss_weaknesses_feedback}", styles['CustomBody']))

            if block.reason_for_leaving:
                story.append(Paragraph(f"<i>Reason for leaving:</i> {block.reason_for_leaving}", styles['CustomBody']))

            story.append(Spacer(1, 0.2 * inch))

    # Red flags
    if interview.red_flags:
        story.append(PageBreak())
        story.append(Paragraph("Red Flags & Concerns", styles['CustomHeading']))
        flag_data = [['Type', 'Severity', 'Description']]
        for flag in interview.red_flags:
            flag_data.append([
                flag.flag_type,
                _enum_value(flag.severity),
                flag.description,
            ])

        flag_table = Table(flag_data, colWidths=[1.5 * inch, 1 * inch, 4.5 * inch])
        flag_table.setStyle(_header_table_style(header_bg=colors.HexColor('#dc2626'), body_bg=colors.white))
        story.append(flag_table)

    # Reference checks
    if interview.reference_checks:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Reference Checks", styles['CustomHeading']))
        for ref in interview.reference_checks:
            ref_line = f"<b>{ref.reference_name}</b>"
            if ref.reference_title or ref.reference_company:
                ref_line += f" ({', '.join(filter(None, [ref.reference_title, ref.reference_company]))})"
            story.append(Paragraph(ref_line, styles['CustomBody']))
            if ref.actual_rating is not None:
                story.append(Paragraph(f"<b>Rating:</b> {ref.actual_rating}/10", styles['CustomBody']))
            if ref.would_rehire:
                story.append(Paragraph(f"<b>Would rehire:</b> {ref.would_rehire}", styles['CustomBody']))
            if ref.strengths_mentioned:
                story.append(Paragraph(f"<i>Strengths:</i> {ref.strengths_mentioned}", styles['CustomBody']))
            if ref.weaknesses_mentioned:
                story.append(Paragraph(f"<i>Weaknesses:</i> {ref.weaknesses_mentioned}", styles['CustomBody']))
            story.append(Spacer(1, 0.1 * inch))

    # Overall assessment
    if interview.overall_rating is not None or interview.cqi_score is not None or interview.recommendation:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Overall Assessment", styles['CustomHeading']))
        if interview.overall_rating is not None:
            story.append(Paragraph(f"<b>Rating:</b> {_num(interview.overall_rating, 2)}/5.0", styles['CustomBody']))
        if interview.cqi_score is not None:
            story.append(Paragraph(f"<b>Candidate Quality Index:</b> {interview.cqi_score}/100", styles['CustomBody']))
        if interview.recommendation:
            story.append(Paragraph(f"<b>Recommendation:</b> {_enum_value(interview.recommendation)}", styles['CustomBody']))
        if interview.notes:
            story.append(Paragraph(f"<b>Notes:</b> {interview.notes}", styles['CustomBody']))

    _footer(story, styles)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_leadership_assessment_pdf(assessment: Any) -> bytes:
    """Generate PDF for a CEO Behaviors (CEO Next Door) leadership assessment."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    behavior_names = {
        'decisiveness': 'Decide with Speed & Conviction',
        'reliability': 'Relentless Reliability',
        'bold_adaptation': 'Adapt Boldly',
        'engaging_impact': 'Engage for Impact',
    }

    # Title
    story.append(Paragraph("CEO Behaviors Leadership Assessment", styles['CustomTitle']))
    story.append(Spacer(1, 0.2 * inch))

    # Subject information
    if assessment.subject:
        story.append(Paragraph(f"<b>Subject:</b> {assessment.subject.full_name}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Assessment Period:</b> {assessment.assessment_period}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Status:</b> {_enum_value(assessment.status)}", styles['CustomBody']))
    if assessment.overall_score is not None:
        story.append(Paragraph(f"<b>Overall Score:</b> {_num(assessment.overall_score, 2)}/10.0", styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Aggregate behavior scores
    story.append(Paragraph("The Four CEO Behaviors", styles['CustomHeading']))
    behavior_data = [['Behavior', 'Score (0-10)']]
    for behavior, label in behavior_names.items():
        behavior_data.append([label, _num(getattr(assessment, f"{behavior}_score"), 2)])

    behavior_table = Table(behavior_data, colWidths=[4 * inch, 2 * inch])
    behavior_table.setStyle(_header_table_style())
    story.append(behavior_table)

    # Detailed ratings (360-degree evidence)
    if assessment.behavior_ratings:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Rater Feedback & Evidence", styles['CustomHeading']))
        rating_data = [['Behavior', 'Dimension', 'Score', 'Evidence']]
        for rating in assessment.behavior_ratings:
            key = getattr(rating.behavior_type, 'value', rating.behavior_type)
            rating_data.append([
                behavior_names.get(key, str(key)),
                rating.dimension,
                f"{rating.score}/10",
                rating.evidence or '-',
            ])

        rating_table = Table(rating_data, colWidths=[1.6 * inch, 1.4 * inch, 0.7 * inch, 3.3 * inch])
        rating_table.setStyle(_header_table_style(body_bg=colors.white))
        story.append(rating_table)

    # Development plans
    if assessment.development_plans:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Development Plan", styles['CustomHeading']))
        for plan in assessment.development_plans:
            key = getattr(plan.behavior_type, 'value', plan.behavior_type)
            story.append(Paragraph(
                f"<b>{behavior_names.get(key, str(key))}:</b> {plan.goal}",
                styles['CustomBody'],
            ))
            for action in _text_items(plan.action_items):
                story.append(Paragraph(f"• {action}", styles['CustomBody']))
            if plan.timeline:
                story.append(Paragraph(f"<i>Timeline:</i> {plan.timeline}", styles['CustomBody']))
            story.append(Spacer(1, 0.1 * inch))

    _footer(story, styles, prefix="Based on 'The CEO Next Door' methodology")

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_power_score_pdf(power_score: Any) -> bytes:
    """Generate PDF for a Power Score (P x W x R) assessment."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    # Title
    story.append(Paragraph("Power Score Leadership Assessment", styles['CustomTitle']))
    story.append(Spacer(1, 0.2 * inch))

    # Executive information
    if power_score.executive:
        story.append(Paragraph(f"<b>Executive:</b> {power_score.executive.full_name}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Assessment Date:</b> {power_score.assessment_date}", styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Overall Power Score
    story.append(Paragraph(
        f"Overall Power Score: {_num(power_score.total_power_score, 1)} / 1000 (P x W x R)",
        styles['CustomHeading'],
    ))
    if power_score.weakest_dimension:
        story.append(Paragraph(
            f"<b>Weakest Link:</b> {power_score.weakest_dimension.title()} — improving this dimension multiplies the total score.",
            styles['CustomBody'],
        ))
    story.append(Spacer(1, 0.2 * inch))

    # Dimension scores with sub-components
    score_data = [['Dimension', 'Score (0-10)', 'Sub-components']]

    def _sub(dim_assessment, fields):
        if not dim_assessment:
            return '-'
        parts = []
        for field, label in fields:
            value = getattr(dim_assessment, field, None)
            if value is not None:
                parts.append(f"{label} {value}")
        return ', '.join(parts) if parts else '-'

    score_data.append([
        'P - Priorities',
        _num(power_score.priorities_score, 2),
        _sub(power_score.priority_assessment, [
            ('clarity_score', 'Clarity'),
            ('focus_score', 'Focus'),
            ('alignment_score', 'Alignment'),
            ('resource_consistency_score', 'Resources'),
        ]),
    ])
    score_data.append([
        'W - Who',
        _num(power_score.who_score, 2),
        _sub(power_score.who_assessment, [
            ('bench_strength_score', 'Bench'),
            ('a_player_ratio_score', 'A-Players'),
            ('team_gaps_score', 'Gaps'),
            ('delegation_efficiency_score', 'Delegation'),
        ]),
    ])
    score_data.append([
        'R - Relationships',
        _num(power_score.relationships_score, 2),
        _sub(power_score.relationship_assessment, [
            ('board_alignment_score', 'Board'),
            ('cross_team_collaboration_score', 'Cross-team'),
            ('market_trust_score', 'Market'),
            ('culture_health_score', 'Culture'),
        ]),
    ])

    score_table = Table(score_data, colWidths=[1.4 * inch, 1.1 * inch, 4.5 * inch])
    score_table.setStyle(_header_table_style())
    story.append(score_table)

    # Improvement plans
    if power_score.improvement_plans:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Improvement Plan", styles['CustomHeading']))
        for plan in power_score.improvement_plans:
            story.append(Paragraph(
                f"<b>{plan.target_dimension.title()}:</b> {plan.goal}",
                styles['CustomBody'],
            ))
            for action in _text_items(plan.action_items):
                story.append(Paragraph(f"• {action}", styles['CustomBody']))
            if plan.expected_impact:
                story.append(Paragraph(f"<i>Expected impact:</i> {plan.expected_impact}", styles['CustomBody']))
            if plan.timeline:
                story.append(Paragraph(f"<i>Timeline:</i> {plan.timeline}", styles['CustomBody']))
            story.append(Spacer(1, 0.1 * inch))

    if power_score.notes:
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(f"<b>Notes:</b> {power_score.notes}", styles['CustomBody']))

    _footer(story, styles, prefix="Based on 'Power Score' methodology")

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_ideal_team_player_pdf(assessment: Any) -> bytes:
    """Generate PDF for an Ideal Team Player (Lencioni) assessment."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    # Title
    story.append(Paragraph("Ideal Team Player Assessment", styles['CustomTitle']))
    story.append(Paragraph("Based on Patrick Lencioni's Framework", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Subject information
    if assessment.candidate:
        story.append(Paragraph(f"<b>Candidate:</b> {assessment.candidate.full_name}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Assessment Type:</b> {assessment.assessment_type}", styles['CustomBody']))
    story.append(Paragraph(
        f"<b>Assessment Date:</b> {assessment.assessment_date.strftime('%Y-%m-%d')}",
        styles['CustomBody'],
    ))
    if assessment.assessor_name:
        story.append(Paragraph(f"<b>Assessor:</b> {assessment.assessor_name}", styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Category and insights
    insights = get_ideal_team_player_insights(assessment.category)

    story.append(Paragraph(f"<b>Category:</b> {insights['label']}", styles['CustomHeading']))
    story.append(Paragraph(insights['description'], styles['CustomBody']))
    story.append(Spacer(1, 0.2 * inch))

    # Three virtues scores
    story.append(Paragraph("The Three Virtues", styles['CustomHeading']))
    virtue_data = [
        ['Virtue', 'Score', 'Rating'],
        ['Humble', f"{_num(assessment.humble_score, 2)}/5.0", _get_virtue_rating(assessment.humble_score)],
        ['Hungry', f"{_num(assessment.hungry_score, 2)}/5.0", _get_virtue_rating(assessment.hungry_score)],
        ['Smart (People Smart)', f"{_num(assessment.smart_score, 2)}/5.0", _get_virtue_rating(assessment.smart_score)],
        ['Overall Score', f"{_num(assessment.overall_score, 2)}/5.0", ''],
    ]

    virtue_table = Table(virtue_data, colWidths=[2.5 * inch, 1.5 * inch, 3 * inch])
    virtue_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(virtue_table)
    story.append(Spacer(1, 0.3 * inch))

    # Recommendation
    story.append(Paragraph("Assessment Summary", styles['CustomHeading']))
    story.append(Paragraph(f"<b>Hiring Recommendation:</b> {insights['hiring_recommendation']}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Development Focus:</b> {insights['development']}", styles['CustomBody']))

    if assessment.notes:
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(f"<b>Additional Notes:</b> {assessment.notes}", styles['CustomBody']))

    # Framework explanation
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("About the Three Virtues", styles['CustomHeading']))
    story.append(Paragraph("<b>Humble:</b> Lacks excessive ego, shares credit, defines success collectively", styles['CustomBody']))
    story.append(Paragraph("<b>Hungry:</b> Self-motivated, diligent, always looking to do more", styles['CustomBody']))
    story.append(Paragraph("<b>Smart (People Smart):</b> Has common sense about people and good emotional intelligence", styles['CustomBody']))

    _footer(story, styles, prefix="Based on 'The Ideal Team Player' by Patrick Lencioni")

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_core_values_pdf(assessment: Any) -> bytes:
    """Generate PDF for a Core Values cultural fit assessment."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = _get_styles()

    # Title
    story.append(Paragraph("Core Values Assessment", styles['CustomTitle']))
    story.append(Paragraph("Organizational Cultural Fit Evaluation", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Subject information
    if assessment.candidate:
        story.append(Paragraph(f"<b>Candidate:</b> {assessment.candidate.full_name}", styles['CustomBody']))
    story.append(Paragraph(f"<b>Assessment Type:</b> {assessment.assessment_type}", styles['CustomBody']))
    story.append(Paragraph(
        f"<b>Assessment Date:</b> {assessment.assessment_date.strftime('%Y-%m-%d')}",
        styles['CustomBody'],
    ))
    if assessment.assessor_name:
        story.append(Paragraph(f"<b>Assessor:</b> {assessment.assessor_name}", styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Overall alignment
    scores_dict = {
        "personal_growth_score": assessment.personal_growth_score,
        "harmonious_relationships_score": assessment.harmonious_relationships_score,
        "problem_solving_score": assessment.problem_solving_score,
        "positive_impact_score": assessment.positive_impact_score,
        "financial_stewardship_score": assessment.financial_stewardship_score,
        "overall_alignment_score": assessment.overall_alignment_score,
    }
    insights = get_core_values_insights(assessment.alignment_level, scores_dict)

    story.append(Paragraph(f"<b>Alignment Level:</b> {insights.get('label', 'Unknown')}", styles['CustomHeading']))
    story.append(Paragraph(f"<b>Overall Score:</b> {_num(assessment.overall_alignment_score)}/100", styles['CustomBody']))
    if insights.get('description'):
        story.append(Paragraph(insights['description'], styles['CustomBody']))
    story.append(Spacer(1, 0.3 * inch))

    # Five core values scores
    story.append(Paragraph("Core Values Scores", styles['CustomHeading']))
    values_data = [
        ['Core Value', 'Score', 'Rating'],
        ['Personal Growth', f"{_num(assessment.personal_growth_score)}/100", _get_rating_label(assessment.personal_growth_score)],
        ['Harmonious Relationships', f"{_num(assessment.harmonious_relationships_score)}/100", _get_rating_label(assessment.harmonious_relationships_score)],
        ['Problem Solving', f"{_num(assessment.problem_solving_score)}/100", _get_rating_label(assessment.problem_solving_score)],
        ['Positive Impact', f"{_num(assessment.positive_impact_score)}/100", _get_rating_label(assessment.positive_impact_score)],
        ['Financial Stewardship', f"{_num(assessment.financial_stewardship_score)}/100", _get_rating_label(assessment.financial_stewardship_score)],
    ]

    values_table = Table(values_data, colWidths=[2.5 * inch, 1.2 * inch, 3.3 * inch])
    values_table.setStyle(_header_table_style())
    story.append(values_table)
    story.append(Spacer(1, 0.3 * inch))

    # Key insights
    story.append(Paragraph("Key Insights", styles['CustomHeading']))
    if insights.get('hiring_recommendation'):
        story.append(Paragraph(f"<b>Hiring Recommendation:</b> {insights['hiring_recommendation']}", styles['CustomBody']))

    if 'strongest_value' in insights:
        story.append(Paragraph(
            f"<b>Strongest Value:</b> {insights['strongest_value']['name']} ({insights['strongest_value']['score']:.1f}/100)",
            styles['CustomBody'],
        ))
    if 'weakest_value' in insights:
        story.append(Paragraph(
            f"<b>Development Opportunity:</b> {insights['weakest_value']['name']} ({insights['weakest_value']['score']:.1f}/100)",
            styles['CustomBody'],
        ))
    if insights.get('onboarding_focus'):
        story.append(Paragraph(f"<b>Onboarding Focus:</b> {insights['onboarding_focus']}", styles['CustomBody']))

    if assessment.notes:
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(f"<b>Additional Notes:</b> {assessment.notes}", styles['CustomBody']))

    # Core values definitions
    story.append(PageBreak())
    story.append(Paragraph("Core Values Definitions", styles['CustomHeading']))

    core_values_defs = [
        ("Personal Growth", "We pursue mastery, learn continuously, and improve our capabilities every day."),
        ("Harmonious Relationships", "We foster trust, communicate with respect, and collaborate effectively."),
        ("Problem Solving", "We face challenges with clarity, creativity, and discipline, always fixing root causes."),
        ("Positive Impact", "We aim to elevate every person we serve - clients, colleagues, and communities."),
        ("Financial Stewardship", "We create value, drive revenue, and build long-term financial strength."),
    ]

    for value_name, definition in core_values_defs:
        story.append(Paragraph(f"<b>{value_name}:</b> {definition}", styles['CustomBody']))
        story.append(Spacer(1, 0.1 * inch))

    _footer(story, styles, prefix="Organizational Core Values Assessment")

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def _get_rating_label(score: Any) -> str:
    """Get rating label based on a 0-100 score."""
    if score is None:
        return '-'
    score = float(score)
    if score >= 85:
        return "Exceptional"
    elif score >= 70:
        return "Strong"
    elif score >= 50:
        return "Adequate"
    elif score >= 30:
        return "Needs Development"
    else:
        return "Critical Gap"


def _get_virtue_rating(score: Any) -> str:
    """Get rating label for a 1-5 virtue score."""
    if score is None:
        return '-'
    score = float(score)
    if score >= 4.5:
        return "Exceptional"
    elif score >= 4.0:
        return "Strong"
    elif score >= 3.5:
        return "Good"
    elif score >= 3.0:
        return "Adequate"
    elif score >= 2.0:
        return "Needs Development"
    else:
        return "Weak"
