from cardagent.evals.backfill import card_from


def test_card_comes_from_the_last_stage_change_then_the_recommended_list():
    assert card_from([None, "hdfc-millennia", "hdfc-regalia-gold"], []) == "hdfc-regalia-gold"
    assert card_from([None, ""], ["hdfc-freedom", "hdfc-infinia"]) == "hdfc-infinia"
    assert card_from([], []) is None
    assert card_from([], None) is None
