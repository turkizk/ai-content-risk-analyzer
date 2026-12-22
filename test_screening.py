from screening import screen_payload, normalize

def test_benign_text_does_not_trigger_rule_prefilter():
    result = screen_payload("Please leave the parcel with reception.")
    assert result["needs_ai_review"] is False

def test_explicit_threat_triggers_ai_review():
    result = screen_payload("Seni bulacağım ve sana zarar vereceğim.")
    assert result["needs_ai_review"] is True

def test_turkish_character_normalization():
    assert "oldur" in normalize("öldür")
