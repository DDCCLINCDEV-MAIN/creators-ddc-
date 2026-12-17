from app.services.matching import compute_matches


def test_matches_mention_case_insensitive():
    result = compute_matches("Adorei a @DDC.Fisioativa hoje!", ["ddc.fisioativa"], [])
    assert result.matched
    assert result.matched_mention == "ddc.fisioativa"


def test_matches_hashtag():
    result = compute_matches("Treino de hoje #ddcclinic", [], ["ddcclinic"])
    assert result.matched
    assert result.matched_hashtags == ["ddcclinic"]


def test_does_not_confuse_similar_usernames():
    result = compute_matches("Hoje com @ddc.fisioativaoficial", ["ddc.fisioativa"], [])
    assert not result.matched


def test_empty_caption_does_not_match():
    result = compute_matches(None, ["ddc.fisioativa"], ["ddcclinic"])
    assert not result.matched

    result = compute_matches("", ["ddc.fisioativa"], ["ddcclinic"])
    assert not result.matched


def test_no_match_without_mention_or_hashtag():
    result = compute_matches("Dia lindo de treino", ["ddc.fisioativa"], ["ddcclinic"])
    assert not result.matched
