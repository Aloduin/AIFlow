from app.core.security import user_from_claims


def test_user_from_claims_extracts_username_email_and_groups():
    claims = {
        "preferred_username": "alice",
        "email": "alice@example.com",
        "groups": ["/tenants/dept-a/projects/invoice-ocr/researchers"],
    }

    user = user_from_claims(claims)

    assert user.username == "alice"
    assert user.email == "alice@example.com"
    assert user.groups == ["/tenants/dept-a/projects/invoice-ocr/researchers"]
