from app.services.upload_sessions import build_upload_target_prefix


def test_build_upload_target_prefix_scopes_to_dataset_version():
    prefix = build_upload_target_prefix(
        project_s3_prefix="tenants/dept-a/projects/invoice-ocr/",
        dataset_name="raw-invoices",
        version="v1",
        data_class="raw",
    )

    assert prefix == "tenants/dept-a/projects/invoice-ocr/raw/raw-invoices/v1/"
