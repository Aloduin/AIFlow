from app.services.projects import build_project_s3_prefix


def test_build_project_s3_prefix_uses_tenant_and_project_slug():
    prefix = build_project_s3_prefix("department-a", "invoice-ocr")

    assert prefix == "tenants/department-a/projects/invoice-ocr/"
