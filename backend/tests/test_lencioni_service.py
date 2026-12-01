"""Unit tests for the Lencioni service layer (scoring and categorization logic).

These tests cover the pure scoring functions - no database required.
"""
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
from app.schemas.lencioni import VirtueRatingCreate, CoreValueRatingCreate


def _virtue_ratings(value: int):
    """Build a full set of virtue ratings at a constant score."""
    ratings = []
    for virtue, questions in IDEAL_TEAM_PLAYER_QUESTIONS.items():
        for q in questions:
            ratings.append(VirtueRatingCreate(
                virtue=virtue,
                question_id=q["id"],
                question_text=q["text"],
                response_value=value,
            ))
    return ratings


def _value_ratings(value: int):
    """Build a full set of core value ratings at a constant score."""
    ratings = []
    for val, questions in CORE_VALUES_QUESTIONS.items():
        for q in questions:
            ratings.append(CoreValueRatingCreate(
                value=val,
                question_id=q["id"],
                question_text=q["text"],
                response_value=value,
            ))
    return ratings


class TestIdealTeamPlayerScoring:
    def test_perfect_scores(self):
        scores = calculate_ideal_team_player_scores(_virtue_ratings(5))
        assert scores["humble_score"] == 5.0
        assert scores["hungry_score"] == 5.0
        assert scores["smart_score"] == 5.0
        assert scores["overall_score"] == 5.0

    def test_minimum_scores(self):
        scores = calculate_ideal_team_player_scores(_virtue_ratings(1))
        assert scores["overall_score"] == 1.0

    def test_empty_ratings(self):
        scores = calculate_ideal_team_player_scores([])
        assert scores["overall_score"] == 0.0

    def test_mixed_scores(self):
        ratings = _virtue_ratings(3)
        # Make all humble questions a 5
        for r in ratings:
            if r.virtue == "humble":
                r.response_value = 5
        scores = calculate_ideal_team_player_scores(ratings)
        assert scores["humble_score"] == 5.0
        assert scores["hungry_score"] == 3.0
        assert scores["smart_score"] == 3.0


class TestIdealTeamPlayerCategorization:
    def test_ideal_team_player(self):
        assert determine_ideal_team_player_category(4.5, 4.5, 4.5) == "ideal_team_player"

    def test_skillful_politician(self):
        assert determine_ideal_team_player_category(3.0, 4.5, 4.5) == "skillful_politician"

    def test_lovable_slacker(self):
        assert determine_ideal_team_player_category(4.5, 3.0, 4.5) == "lovable_slacker"

    def test_accidental_mess_maker(self):
        assert determine_ideal_team_player_category(4.5, 4.5, 3.0) == "accidental_mess_maker"

    def test_ideal_mismatch(self):
        assert determine_ideal_team_player_category(2.0, 2.0, 2.0) == "ideal_mismatch"

    def test_pawn(self):
        assert determine_ideal_team_player_category(4.2, 2.0, 2.0) == "pawn"

    def test_bulldozer(self):
        assert determine_ideal_team_player_category(2.0, 4.2, 2.0) == "bulldozer"

    def test_charmer(self):
        assert determine_ideal_team_player_category(2.0, 2.0, 4.2) == "charmer"

    def test_insights_known_category(self):
        insights = get_ideal_team_player_insights("ideal_team_player")
        assert insights["label"] == "Ideal Team Player"
        assert insights["hiring_recommendation"] == "Strong Hire"

    def test_insights_unknown_category(self):
        insights = get_ideal_team_player_insights("nonexistent")
        assert insights["label"] == "Unknown Category"


class TestCoreValuesScoring:
    def test_perfect_scores(self):
        scores = calculate_core_values_scores(_value_ratings(5))
        assert scores["personal_growth_score"] == 100.0
        assert scores["overall_alignment_score"] == 100.0

    def test_minimum_scores(self):
        scores = calculate_core_values_scores(_value_ratings(1))
        assert scores["overall_alignment_score"] == 0.0

    def test_midpoint_scores(self):
        scores = calculate_core_values_scores(_value_ratings(3))
        assert scores["overall_alignment_score"] == 50.0


class TestCoreValuesAlignment:
    def test_strong_fit(self):
        assert determine_core_values_alignment(90) == "strong_fit"

    def test_good_fit(self):
        assert determine_core_values_alignment(75) == "good_fit"

    def test_partial_fit(self):
        assert determine_core_values_alignment(55) == "partial_fit"

    def test_poor_fit(self):
        assert determine_core_values_alignment(30) == "poor_fit"

    def test_boundary_85(self):
        assert determine_core_values_alignment(85) == "strong_fit"

    def test_insights_identifies_strongest_and_weakest(self):
        scores = {
            "personal_growth_score": 90.0,
            "harmonious_relationships_score": 40.0,
            "problem_solving_score": 60.0,
            "positive_impact_score": 70.0,
            "financial_stewardship_score": 50.0,
            "overall_alignment_score": 62.0,
        }
        insights = get_core_values_insights("partial_fit", scores)
        assert insights["strongest_value"]["name"] == "Personal Growth"
        assert insights["weakest_value"]["name"] == "Harmonious Relationships"
