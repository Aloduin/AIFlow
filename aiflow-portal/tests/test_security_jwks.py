from app.core.security import user_from_claims, validate_claims


def test_validate_claims_accepts_expected_issuer_and_audience():
    claims = {
        "iss": "http://localhost:8080/realms/aiflow",
        "aud": "aiflow-portal",
        "preferred_username": "alice",
        "email": "alice@example.com",
        "groups": ["/platform/admins"],
    }

    validated = validate_claims(
        claims,
        issuer="http://localhost:8080/realms/aiflow",
        audience="aiflow-portal",
    )

    assert user_from_claims(validated).username == "alice"
