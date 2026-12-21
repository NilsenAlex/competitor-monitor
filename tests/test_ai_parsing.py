from app.models import ImageAnalysis
from app.services.ai_service import AIService


def test_parse_json_with_fences_and_score_string():
    raw = '''```json
{"summary":"Visual","design_score":"8/10","animation_potential":11,"description":"A banner"}
```'''
    result = AIService._parse_json(raw, ImageAnalysis)
    assert result.design_score == 8
    assert result.animation_potential == 10


def test_parse_json_with_intro_text():
    raw = 'Here is the result: {"summary":"ok","design_score":6,"animation_potential":4}'
    result = AIService._parse_json(raw, ImageAnalysis)
    assert result.design_score == 6
    assert result.animation_potential == 4


def test_normalizes_string_lists_and_null_fields():
    raw = '{"summary":null,"description":"Banner","visual_style":"minimal","marketing_insights":"Good color","strengths":null,"weaknesses":"Low contrast","design_score":"high","animation_potential":"7/10"}'
    result = AIService._parse_json(raw, ImageAnalysis)
    assert result.summary == ""
    assert result.marketing_insights == ["Good color"]
    assert result.weaknesses == ["Low contrast"]
    assert result.design_score == 0
    assert result.animation_potential == 7
