from app.models import CompetitiveAnalysis, ImageAnalysis, TextAnalysisRequest


def test_scores_are_bounded():
    result = CompetitiveAnalysis(design_score=8, animation_potential=6)
    assert result.design_score == 8
    assert result.animation_potential == 6


def test_invalid_score_rejected():
    try:
        ImageAnalysis(design_score=11)
    except Exception:
        return
    raise AssertionError("design_score must be bounded 0..10")


def test_text_minimum_length():
    try:
        TextAnalysisRequest(text="short")
    except Exception:
        return
    raise AssertionError("text must contain at least 10 chars")
