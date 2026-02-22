from app.pii.regex_redactor import redact_regex
def test_regex_redacts_email_and_ssn():
    text = "Email alice@example.com SSN 123-45-6789"
    r = redact_regex(text)
    assert "alice@example.com" not in r.redacted_text
    assert "123-45-6789" not in r.redacted_text
    assert r.summary.total_entities >= 2
