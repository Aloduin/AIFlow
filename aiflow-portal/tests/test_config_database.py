from app.core.config import get_settings


def test_settings_read_required_environment_values():
    settings = get_settings()

    assert settings.database_url == "sqlite+pysqlite:///:memory:"
    assert settings.keycloak_issuer_url == "http://keycloak/realms/aiflow"
    assert settings.keycloak_audience == "aiflow-portal"


def test_settings_include_local_postgres_and_rustfs_defaults():
    settings = get_settings()

    assert settings.database_url.startswith(
        "sqlite+pysqlite://"
    ) or "postgresql+psycopg://" in settings.database_url
    assert settings.s3_endpoint_url
    assert settings.s3_bucket == "ai-platform"
