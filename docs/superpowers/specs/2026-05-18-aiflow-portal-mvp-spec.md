# AIFlow Portal MVP Specification

Date: 2026-05-18

## 1. Purpose

AIFlow Portal is a thin management system for the multi-tenant S3-compatible internal AI platform.

It does not replace Gitea, RustFS, MLflow, Label Studio, Harbor, JupyterHub, Loki, Prometheus, or Grafana. It coordinates their workflows, centralizes metadata, applies project-level permissions, and records audit events.

The MVP must make the first production pilot possible:

```text
Create tenant and project
  -> assign members and roles
  -> upload and register dataset
  -> annotate or prepare data
  -> submit GPU training job
  -> track experiment in MLflow
  -> register model
  -> query audit trail
```

## 2. MVP Principles

- Use mature open-source systems for core infrastructure.
- Keep the portal thin and workflow-oriented.
- Use Keycloak as the identity center.
- Use S3-compatible APIs for data and artifacts.
- Use Gitea as the code management system.
- Use PostgreSQL as the portal metadata and audit database.
- Do not give normal users direct GPU server access.
- Record every important workflow action as a structured audit event.

## 3. Recommended MVP Tech Stack

| Area | Selection |
|---|---|
| Backend | FastAPI |
| Frontend | React or Next.js |
| Database | PostgreSQL |
| Authentication | Keycloak OIDC |
| Authorization | Portal RBAC mapped from Keycloak groups and project roles |
| Async jobs | Redis + RQ or Celery |
| Object storage client | S3-compatible SDK, such as boto3 |
| Code integration | Gitea API |
| Experiment integration | MLflow API |
| Annotation integration | Label Studio API |
| Image registry integration | Harbor API |
| Notebook integration | JupyterHub link and later API integration |
| Logs | Loki |
| Metrics | Prometheus + Grafana |
| Deployment | Docker Compose in the first phase |
| Python environment | uv |

Backend decision:

- FastAPI is selected as the first-phase portal backend framework.
- uv is selected for Python environment and dependency management.
- Use SQLAlchemy 2.x for ORM.
- Use Alembic for database migrations.
- Use Pydantic v2 for request and response schemas.
- Use httpx for external service API calls.
- Use pytest for backend tests.
- Use boto3 or aioboto3 for S3-compatible storage access.

Odoo positioning:

- Odoo is not selected as the AIFlow Portal control-plane framework.
- Odoo can be evaluated later for business-side workflows such as approval forms, resource requests, IT tickets, asset management, or cost allocation.
- AIFlow Portal remains the system of record for AI platform tenants, projects, datasets, jobs, models, and audit events.

## 4. Scope

### 4.1 In Scope

- Tenant and project management.
- Project member and role management.
- Project resource initialization records.
- Dataset metadata management.
- Controlled dataset upload and download through presigned S3 URLs.
- Training job submission metadata and status tracking.
- Links to MLflow experiments and model versions.
- Links to Label Studio projects.
- Links to Gitea repositories.
- Links to Harbor projects.
- Audit event recording and query.
- Integration health status page.

### 4.2 Out of Scope

- Reimplementing Git hosting.
- Reimplementing object storage.
- Reimplementing annotation UI.
- Reimplementing MLflow experiment tracking.
- Reimplementing Harbor image registry.
- Reimplementing Jupyter notebook execution.
- Building a full workflow engine.
- Building Kubernetes scheduling in the MVP.
- Building advanced BI dashboards.

## 5. User Roles

| Role | Description |
|---|---|
| Platform Admin | Manages global platform settings, integrations, tenants, and emergency operations. |
| Tenant Admin | Manages department users and projects. |
| Project Admin | Manages project members, datasets, training jobs, and model approval workflow. |
| Researcher | Uploads datasets, submits training jobs, views experiments, and registers candidate models. |
| Annotator | Works on assigned annotation projects and can access only assigned data. |
| Auditor | Reads audit events, usage records, and release records without modifying resources. |

## 6. Permission Model

The portal uses project-scoped RBAC.

```text
User
  -> Keycloak identity
  -> Keycloak group
  -> AIFlow tenant membership
  -> AIFlow project role
  -> resource permissions
```

Permissions should be evaluated in the portal before creating presigned URLs, submitting jobs, or showing integration links.

Resource permissions:

| Resource | View | Create | Update | Delete | Approve |
|---|---:|---:|---:|---:|---:|
| Tenant | Platform Admin, Tenant Admin | Platform Admin | Platform Admin, Tenant Admin | Platform Admin | Platform Admin |
| Project | Project members | Tenant Admin | Project Admin | Tenant Admin | Tenant Admin |
| Dataset | Project members | Researcher, Project Admin | Project Admin | Project Admin | Project Admin |
| Training Job | Project members | Researcher, Project Admin | Job owner, Project Admin | Project Admin | Project Admin |
| Model | Project members | Researcher, Project Admin | Project Admin | Project Admin | Project Admin |
| Audit Event | Auditor, Project Admin scoped | Portal system | No | No | No |

## 7. Unified Authentication Design

### 7.1 Recommended Choice

Use Keycloak as the internal identity provider and OIDC issuer for platform services.

Keycloak responsibilities:

- User login.
- MFA policy.
- OIDC clients for AIFlow Portal, Gitea, Grafana, JupyterHub, and other supported services.
- Optional LDAP/AD federation.
- Group and role source of truth.
- Session and token policy.

### 7.2 Integration Pattern

```mermaid
flowchart TD
    User["User browser"] --> Gateway["Unified gateway"]
    Gateway --> Portal["AIFlow Portal"]
    Portal --> Keycloak["Keycloak OIDC"]
    Keycloak --> Portal
    Portal --> Services["Integrated services"]
    Services --> Keycloak
```

Recommended OIDC clients:

| Client | Type | Notes |
|---|---|---|
| `aiflow-portal` | confidential | Main portal login. |
| `gitea` | confidential | Gitea OAuth/OIDC login. |
| `grafana` | confidential | Grafana login and role mapping. |
| `jupyterhub` | confidential | Notebook access. |
| `label-studio` | confidential or proxy-integrated | Depends on deployed edition and auth mode. |
| `harbor` | OIDC | Harbor supports OIDC integration. |

### 7.3 Group Naming

Keycloak groups should mirror the tenant and project model:

```text
/tenants/department-a/admins
/tenants/department-a/projects/invoice-ocr/admins
/tenants/department-a/projects/invoice-ocr/researchers
/tenants/department-a/projects/invoice-ocr/annotators
/tenants/department-a/projects/invoice-ocr/auditors
```

The portal stores its own project role bindings to support auditability and stable permission evaluation. Keycloak groups remain the identity and login source.

### 7.4 MFA Policy

MFA is required for:

- Platform Admin.
- Tenant Admin.
- Project Admin.
- All VPN or remote access users.

MFA is recommended for all users once onboarding is stable.

### 7.5 Service Account Policy

Each integration uses a dedicated service account:

- `svc-gitea-provisioner`
- `svc-rustfs-provisioner`
- `svc-mlflow-reader`
- `svc-labelstudio-provisioner`
- `svc-harbor-provisioner`
- `svc-job-runner`

Service accounts must:

- Have minimal permissions.
- Use separate credentials.
- Rotate credentials on a defined schedule.
- Emit audit events when they act on behalf of a user.

## 8. VPN and Remote Access Design

### 8.1 Recommendation

The company does not currently have a mature VPN solution. Use Headscale as the recommended first-phase remote access control plane, with Tailscale-compatible clients on user devices.

Headscale/Tailscale-style access is easier to manage for users, devices, ACLs, subnet routing, and remote access than raw WireGuard alone.

Use plain WireGuard only when the team wants the smallest technical footprint and accepts more manual user, device, and ACL operations.

### 8.2 Option Comparison

| Option | Recommendation | Strengths | Risks |
|---|---|---|---|
| Existing enterprise VPN | Not available now | Central policy, familiar operations, compliance support | Not applicable unless the company later adopts one |
| Headscale | Recommended first-phase choice | Tailscale-compatible control plane, device identity, ACL-friendly, good for distributed teams, self-hosted control | More moving parts than plain WireGuard |
| Tailscale SaaS | Acceptable if SaaS is approved | Fastest setup, strong device/user model, SSO support | External dependency and compliance review needed |
| WireGuard | Lightweight fallback | Simple, fast, stable | Manual key management, weaker built-in user/device governance |
| OpenVPN | Acceptable legacy option | Familiar enterprise pattern | Heavier client and server management |

### 8.3 Network Exposure Rule

VPN users should not get broad layer-3 access to every internal service.

Allowed broad access:

- Unified gateway: HTTPS.

Restricted access:

- GPU server SSH.
- RustFS admin console.
- PostgreSQL.
- Redis.
- Harbor admin endpoints.
- Internal service admin ports.
- Node exporter and metrics endpoints.

Recommended flow:

```text
Remote user
  -> Tailscale client connected to Headscale
  -> unified gateway
  -> Keycloak login
  -> AIFlow Portal
  -> integrated service links and APIs
```

Recommended first-phase exposure:

```text
Remote device
  -> Headscale coordination
  -> subnet router or exit node inside the platform network
  -> gateway HTTPS only
  -> Keycloak-authenticated applications
```

Headscale should expose only the gateway route to normal users. Administrator routes to management networks must be assigned to a separate administrator group.

### 8.4 Network Zones

```text
vpn-clients
gateway-zone
identity-zone
app-zone
storage-zone
gpu-zone
observability-zone
management-zone
backup-zone
```

Default rule:

- Deny cross-zone access.
- Allow only explicit service-to-service flows.
- Log denied access attempts from VPN clients.

### 8.5 VPN Audit Events

The platform should ingest or reference these VPN events:

- User login.
- User logout.
- Failed login.
- Device added.
- Device removed.
- ACL changed.
- Subnet route changed.
- Admin operation.
- Source IP and assigned VPN IP.

The portal audit records should include `vpn_user`, `source_ip`, and `device_id` when available.

## 9. Main Portal Modules

### 9.1 Tenant Management

Purpose:

- Manage departments and their project spaces.

MVP fields:

- Tenant name.
- Slug.
- Description.
- Status.
- Tenant admins.
- Created by.
- Created at.

Actions:

- Create tenant.
- Update tenant metadata.
- Assign tenant admins.
- Disable tenant.

Audit actions:

- `tenant.create`
- `tenant.update`
- `tenant.disable`
- `tenant.admin.assign`

### 9.2 Project Management

Purpose:

- Create project spaces and bind resources across integrated systems.

MVP fields:

- Project name.
- Tenant.
- Slug.
- Description.
- Status.
- Project admins.
- Researchers.
- Annotators.
- Auditors.
- S3 prefix.
- Gitea organization or repository.
- MLflow experiment ID.
- Label Studio project ID.
- Harbor project name.

Actions:

- Create project.
- Assign members.
- Create integration resource records.
- Disable project.

MVP automation:

- Create portal project record.
- Create or link Gitea repository.
- Create or link S3 prefix.
- Create or link MLflow experiment.
- Create or link Label Studio project.
- Create or link Harbor project.

Audit actions:

- `project.create`
- `project.update`
- `project.disable`
- `project.member.add`
- `project.member.remove`
- `project.integration.link`

### 9.3 Dataset Management

Purpose:

- Register dataset metadata and control upload/download.
- Support remote data collection teams uploading datasets through VPN plus HTTPS without direct storage console access.

MVP fields:

- Dataset name.
- Project.
- Version.
- Storage URI.
- Data class: raw, staged, labeled, features.
- Source description.
- Sensitivity level.
- Owner.
- Status: draft, uploaded, validated, archived.
- File count.
- Total bytes.
- Created at.

Actions:

- Create dataset record.
- Generate upload URL.
- Mark upload complete.
- Generate download URL.
- Archive dataset version.
- Verify uploaded object manifest and checksums.

Audit actions:

- `dataset.create`
- `dataset.upload_url.create`
- `dataset.upload.complete`
- `dataset.upload.verify`
- `dataset.upload.fail`
- `dataset.download_url.create`
- `dataset.archive`

### 9.3.1 Remote Dataset Transfer Design

Remote personnel may collect data outside the office and upload it to the platform through VPN plus HTTPS. The portal must support this workflow without turning the FastAPI backend into the large-file data path.

Recommended upload path:

```text
Remote user
  -> Tailscale client connected to Headscale
  -> unified gateway HTTPS
  -> AIFlow Portal
  -> request upload session
  -> portal creates S3 presigned upload or multipart upload URLs
  -> client uploads directly to RustFS through the gateway-approved S3 endpoint
  -> portal verifies manifest, size, checksum, and object count
  -> dataset version marked uploaded or failed
```

The portal controls authorization and audit. RustFS handles object bytes. FastAPI should not proxy large file bodies except for small administrative files.

Upload modes:

| Mode | Use Case | MVP Recommendation |
|---|---|---|
| Browser presigned upload | Small files and simple uploads | Support in MVP |
| S3 multipart presigned upload | Large files, unstable networks, resumable chunks | Support for large dataset MVP |
| CLI uploader using S3 SDK | Field teams and batch uploads | Provide early |
| rclone S3 profile | Power users and bulk transfer | Provide documented option |
| tus resumable upload | Browser-native resumable uploads | Evaluate later if browser uploads become central |

Dataset upload session fields:

```text
id uuid primary key
dataset_version_id uuid not null
created_by uuid not null
upload_mode text not null
target_prefix text not null
status text not null
expires_at timestamptz not null
expected_file_count bigint
expected_total_bytes bigint
manifest_json jsonb
created_at timestamptz not null
updated_at timestamptz not null
```

Remote upload requirements:

- Upload sessions expire automatically.
- Presigned URLs are scoped to a project dataset prefix.
- Large files use multipart upload.
- Upload clients generate a manifest with path, size, checksum, and content type.
- Portal verifies object existence, size, and checksum when available.
- Upload completion requires explicit user confirmation or CLI completion callback.
- Failed or expired sessions are visible to project admins.
- Upload bandwidth can be limited at gateway, client, or documented CLI level.
- All upload URL creation, upload completion, verification, and failure events are audited.

Recommended first-phase CLI behavior:

```text
aiflow upload \
  --project invoice-ocr \
  --dataset raw-invoices \
  --version v1 \
  --path ./collected-data \
  --mode multipart
```

The CLI should:

- Authenticate through device/browser login or a short-lived token issued by the portal.
- Request an upload session.
- Walk local files and create a manifest.
- Upload directly to S3-compatible storage.
- Retry failed parts.
- Submit completion status and manifest to the portal.

Download path:

```text
Remote user
  -> VPN plus HTTPS
  -> portal permission check
  -> short-lived presigned download URL or CLI download session
  -> direct S3-compatible download through approved endpoint
  -> audit event written
```

Direct RustFS console access is not required for normal users.

### 9.4 Training Job Management

Purpose:

- Submit and track GPU jobs without direct GPU server access.
- Control deep learning runtime environments, dependency sources, model caches, and network proxy behavior for reproducible training in the China network environment.

MVP fields:

- Job name.
- Project.
- Submitter.
- Git repository.
- Git commit.
- Container image digest.
- Dataset version.
- Command.
- Parameters JSON.
- GPU count.
- CPU limit.
- Memory limit.
- Status: queued, running, succeeded, failed, cancelled.
- MLflow run ID.
- Log URL.

Actions:

- Submit job.
- View job status.
- Cancel job.
- Link MLflow run.
- Link logs.
- Select approved runtime environment.
- Select approved network profile.

Audit actions:

- `job.submit`
- `job.start`
- `job.cancel`
- `job.complete`
- `job.fail`
- `job.mlflow.link`
- `job.runtime.select`
- `job.network_profile.select`

### 9.4.1 Training Runtime and Network Access Design

The training module must account for the China network environment. Public dependency sources, Docker registries, model hubs, and package indexes may be slow, blocked, unstable, or unsuitable for audited production use.

The platform should not let every training container freely configure arbitrary proxies. Instead, the portal should expose approved runtime environments and approved network profiles.

Recommended principles:

- Prefer prebuilt, scanned, and cached training images from Harbor.
- Prefer internal mirrors and caches over direct public internet access.
- Allow outbound proxy only through a controlled proxy service.
- Record the selected runtime image, dependency source, model cache, and proxy profile in the training job.
- Support offline or semi-offline training when datasets and model weights are already available in RustFS.
- Make training reproducible by pinning image digests, package lock files, and dataset versions.

Recommended network and dependency architecture:

```text
Training job
  -> approved Harbor image digest
  -> internal Python/Conda/package mirrors when needed
  -> internal model/cache storage in RustFS
  -> controlled HTTP/HTTPS proxy for approved external fetches
  -> no unrestricted direct outbound access by default
```

Approved network profiles:

| Profile | Access | Use Case |
|---|---|---|
| `offline` | No outbound internet. RustFS, MLflow, Gitea, Harbor only. | Reproducible production training. |
| `mirror-only` | Internal mirrors and internal model cache only. | Normal development and repeatable training. |
| `proxy-approved` | Controlled HTTP/HTTPS proxy with audit logs. | Fetching approved external dependencies or model weights. |
| `admin-debug` | Temporary administrator-approved broader access. | Emergency troubleshooting only. |

Runtime environment records:

```text
id uuid primary key
name text not null
description text
image_digest text not null
cuda_version text
python_version text
pytorch_version text
tensorflow_version text
base_os text
status text not null
created_by uuid not null
created_at timestamptz not null
```

Training jobs should store:

```text
runtime_environment_id uuid
network_profile text
proxy_profile_id uuid
dependency_lock_uri text
model_cache_uri text
```

Recommended internal dependency services:

- Harbor for approved training images.
- Optional PyPI mirror or cache for Python packages.
- Optional Conda channel mirror or cache for Conda environments.
- Optional npm mirror only if frontend or Node-based tooling is needed in jobs.
- RustFS path for approved pretrained weights and model artifacts.
- Controlled HTTP/HTTPS proxy for exceptional external downloads.

Recommended environment variables injected by profile:

```text
HTTP_PROXY
HTTPS_PROXY
NO_PROXY
PIP_INDEX_URL
PIP_EXTRA_INDEX_URL
CONDA_CHANNELS
HF_HOME
HF_HUB_CACHE
TRANSFORMERS_CACHE
TORCH_HOME
```

`NO_PROXY` must include internal services such as:

```text
localhost,127.0.0.1,.svc,.local,gitea,harbor,rustfs,mlflow,keycloak,aiflow-portal
```

Proxy service requirements:

- Only platform administrators can configure proxy endpoints.
- Project admins can choose from approved proxy profiles, not arbitrary proxy URLs.
- Proxy logs are retained and linked to job IDs when possible.
- Credentials are injected as short-lived secrets, not stored in job command text.
- External domains can be allowlisted for the `proxy-approved` profile.
- Jobs using the proxy profile emit audit events.

Recommended runtime workflow:

```text
1. Platform admin builds and scans a base image.
2. Harbor stores the approved image digest.
3. Project admin selects the runtime environment.
4. Researcher submits a job using the approved runtime.
5. Portal injects network profile environment variables.
6. Runner starts the container without unrestricted outbound access.
7. Job logs selected runtime, network profile, dataset version, and image digest.
```

The first-phase MVP should support `offline`, `mirror-only`, and `proxy-approved` as metadata and environment injection policies. Strict network egress enforcement can start at host firewall, Docker network, or proxy routing level and become more robust in later scheduling phases.

### 9.5 Model Management

Purpose:

- Track model registration and approval metadata while MLflow remains the model registry.

MVP fields:

- Model name.
- Project.
- MLflow model URI.
- Version.
- Source run ID.
- Dataset version.
- Metrics JSON.
- Status: development, candidate, validated, production, archived.
- Submitted by.
- Approved by.
- Approved at.

Actions:

- Register candidate model.
- Request validation.
- Approve model.
- Archive model.
- Open in MLflow.

Audit actions:

- `model.register`
- `model.validation.request`
- `model.approve`
- `model.archive`

### 9.6 Audit Query

Purpose:

- Provide scoped, structured audit search.

Filters:

- Time range.
- Actor.
- Tenant.
- Project.
- Action.
- Resource type.
- Result.
- Source IP.

Actions:

- Search audit events.
- Export scoped audit events for administrators.

MVP storage:

- PostgreSQL `audit_events` table.
- Loki links for raw logs when available.

## 10. Data Model

Core tables:

```text
tenants
projects
users
project_memberships
datasets
dataset_versions
training_jobs
models
integration_resources
audit_events
```

### 10.1 `tenants`

```text
id uuid primary key
name text not null
slug text unique not null
description text
status text not null
created_by uuid
created_at timestamptz not null
updated_at timestamptz not null
```

### 10.2 `projects`

```text
id uuid primary key
tenant_id uuid not null
name text not null
slug text not null
description text
status text not null
s3_prefix text not null
created_by uuid
created_at timestamptz not null
updated_at timestamptz not null
unique tenant_id, slug
```

### 10.3 `project_memberships`

```text
id uuid primary key
project_id uuid not null
user_id uuid not null
role text not null
created_by uuid
created_at timestamptz not null
unique project_id, user_id, role
```

### 10.4 `datasets`

```text
id uuid primary key
project_id uuid not null
name text not null
description text
sensitivity_level text not null
owner_id uuid not null
created_at timestamptz not null
updated_at timestamptz not null
```

### 10.5 `dataset_versions`

```text
id uuid primary key
dataset_id uuid not null
version text not null
data_class text not null
storage_uri text not null
status text not null
file_count bigint not null default 0
total_bytes bigint not null default 0
created_by uuid not null
created_at timestamptz not null
unique dataset_id, version
```

### 10.6 `training_jobs`

```text
id uuid primary key
project_id uuid not null
name text not null
submitted_by uuid not null
git_repo text not null
git_commit text not null
image_digest text not null
dataset_version_id uuid
command text not null
parameters_json jsonb not null
gpu_count int not null
cpu_limit text
memory_limit text
status text not null
mlflow_run_id text
log_url text
created_at timestamptz not null
updated_at timestamptz not null
```

### 10.7 `models`

```text
id uuid primary key
project_id uuid not null
name text not null
mlflow_model_uri text not null
version text not null
source_run_id text
dataset_version_id uuid
metrics_json jsonb not null
status text not null
submitted_by uuid not null
approved_by uuid
approved_at timestamptz
created_at timestamptz not null
updated_at timestamptz not null
unique project_id, name, version
```

### 10.8 `audit_events`

```text
id uuid primary key
event_time timestamptz not null
actor_user_id uuid
actor_username text not null
tenant_id uuid
project_id uuid
action text not null
resource_type text not null
resource_id text not null
source_ip inet
vpn_user text
device_id text
result text not null
metadata_json jsonb not null
created_at timestamptz not null
```

Indexes:

```text
audit_events(event_time)
audit_events(actor_username, event_time)
audit_events(project_id, event_time)
audit_events(action, event_time)
audit_events(resource_type, resource_id)
```

## 11. MVP Pages

| Page | MVP Content |
|---|---|
| Login | Keycloak redirect. |
| Home | User projects, recent datasets, recent jobs, important links. |
| Tenants | Tenant list and tenant admin assignment. |
| Projects | Project list, create project, member management, integration status. |
| Dataset Detail | Versions, storage URI, upload/download actions, audit links. |
| Training Jobs | Submit job, job list, job detail, MLflow/log links. |
| Models | Candidate and approved model list, MLflow links. |
| Audit | Filter and inspect audit events. |
| Integrations | Health status for Gitea, RustFS, MLflow, Label Studio, Harbor, JupyterHub, Loki, Prometheus. |

## 12. External System Integrations

### 12.1 Gitea

MVP integration:

- Link project to Gitea organization or repository.
- Store repository URL in portal.
- Optional first-phase automation: create repository through Gitea API.

### 12.2 RustFS

MVP integration:

- Generate project S3 prefixes.
- Generate presigned upload and download URLs.
- Store dataset version storage URIs.
- Validate access through S3-compatible SDK.

### 12.3 MLflow

MVP integration:

- Store MLflow experiment link.
- Store MLflow run ID for training jobs.
- Store MLflow model URI for models.

### 12.4 Label Studio

MVP integration:

- Link project to Label Studio project.
- Store Label Studio project ID.
- Link annotation exports back to dataset versions.

### 12.5 Harbor

MVP integration:

- Link project to Harbor project.
- Store approved image digest on training jobs.

### 12.6 JupyterHub

MVP integration:

- Provide project-scoped launch link.
- Later add API-based server spawning with project environment variables.

## 13. Audit Event Contract

Every portal mutation emits an audit event.

Required fields:

```json
{
  "event_time": "2026-05-18T10:00:00+08:00",
  "actor_username": "user@company.com",
  "tenant_id": "uuid",
  "project_id": "uuid",
  "action": "dataset.download_url.create",
  "resource_type": "dataset_version",
  "resource_id": "uuid",
  "source_ip": "10.8.0.23",
  "vpn_user": "user@company.com",
  "device_id": "device-001",
  "result": "success",
  "metadata": {
    "storage_uri": "s3://ai-platform/tenants/department-a/projects/invoice-ocr/raw/v1/"
  }
}
```

## 14. First Pilot Acceptance Criteria

The MVP is acceptable when:

- A platform admin can create a tenant.
- A tenant admin can create a project.
- A project admin can assign researchers and annotators.
- A researcher can register a dataset and generate an upload URL.
- A researcher can submit a training job without SSH access to the GPU server.
- The training job can reference a Gitea commit, Harbor image digest, and dataset version.
- The training job can store or link an MLflow run ID.
- A candidate model can be registered with MLflow model URI and dataset version.
- An auditor can query dataset, job, model, and project membership audit events.
- VPN users can access only the unified gateway and approved application paths.
- Direct GPU server access is unavailable to normal users.

## 15. Recommended Next Decisions

1. Confirm whether Headscale should use Keycloak OIDC immediately or start with simpler administrator-managed user onboarding.
2. Confirm whether company LDAP/AD exists.
3. Decide whether Label Studio OIDC integration is available in the intended deployment mode or whether it should sit behind gateway-level authentication.
4. Decide whether the first job runner is a simple Docker runner or Ray Jobs.
5. Decide whether the portal UI should use React/Next.js or a simpler FastAPI + HTMX-style internal UI.
