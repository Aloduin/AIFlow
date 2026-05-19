import os

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("KEYCLOAK_ISSUER_URL", "http://keycloak/realms/aiflow")
os.environ.setdefault("KEYCLOAK_AUDIENCE", "aiflow-portal")

