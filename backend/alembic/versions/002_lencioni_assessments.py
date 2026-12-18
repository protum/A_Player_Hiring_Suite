"""Add candidates and Lencioni assessment tables

Revision ID: 002
Revises: 001
Create Date: 2026-12-01 18:00:00.000000

Adds:
- candidates (assessment subjects)
- ideal_team_player_assessments + ideal_team_player_virtue_ratings (Lencioni)
- core_values_assessments + core_value_ratings
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create candidates table
    op.create_table(
        'candidates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('current_title', sa.String(length=255), nullable=True),
        sa.Column('linkedin_url', sa.String(length=255), nullable=True),
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_by_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create ideal_team_player_assessments table
    op.create_table(
        'ideal_team_player_assessments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('candidate_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assessor_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('assessment_date', sa.DateTime(), nullable=False),
        sa.Column('assessment_type', sa.String(length=50), nullable=False),
        sa.Column('assessor_name', sa.String(length=255), nullable=True),
        sa.Column('humble_score', sa.Float(), nullable=False),
        sa.Column('hungry_score', sa.Float(), nullable=False),
        sa.Column('smart_score', sa.Float(), nullable=False),
        sa.Column('overall_score', sa.Float(), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assessor_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['candidate_id'], ['candidates.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create ideal_team_player_virtue_ratings table
    op.create_table(
        'ideal_team_player_virtue_ratings',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assessment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('virtue', sa.String(length=20), nullable=False),
        sa.Column('question_id', sa.String(length=10), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('response_value', sa.Integer(), nullable=False),
        sa.Column('evidence', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['assessment_id'], ['ideal_team_player_assessments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create core_values_assessments table
    op.create_table(
        'core_values_assessments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('candidate_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assessor_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('assessment_date', sa.DateTime(), nullable=False),
        sa.Column('assessment_type', sa.String(length=50), nullable=False),
        sa.Column('assessor_name', sa.String(length=255), nullable=True),
        sa.Column('personal_growth_score', sa.Float(), nullable=False),
        sa.Column('harmonious_relationships_score', sa.Float(), nullable=False),
        sa.Column('problem_solving_score', sa.Float(), nullable=False),
        sa.Column('positive_impact_score', sa.Float(), nullable=False),
        sa.Column('financial_stewardship_score', sa.Float(), nullable=False),
        sa.Column('overall_alignment_score', sa.Float(), nullable=False),
        sa.Column('alignment_level', sa.String(length=50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assessor_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['candidate_id'], ['candidates.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create core_value_ratings table
    op.create_table(
        'core_value_ratings',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assessment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('value', sa.String(length=50), nullable=False),
        sa.Column('question_id', sa.String(length=10), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('response_value', sa.Integer(), nullable=False),
        sa.Column('evidence', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['assessment_id'], ['core_values_assessments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('core_value_ratings')
    op.drop_table('core_values_assessments')
    op.drop_table('ideal_team_player_virtue_ratings')
    op.drop_table('ideal_team_player_assessments')
    op.drop_table('candidates')
