# Multi-Tenant S3-Compatible AI Platform Design

Date: 2026-05-18

## 1. Direction

The platform direction is:

> Build a multi-tenant S3-compatible internal AI platform. RustFS is the preferred object storage candidate and must be validated first. Network exposure is limited to VPN plus a unified gateway. Users do not directly access the GPU server.

The platform supports internal company or team use across multiple departments and remote locations. It provides controlled access to GPU compute, dataset upload and download, annotation, model management, model code management, experiment management, security controls, and auditability.

## 2. Goals

- Support multiple departments and project groups from day one.
- Support remote access through VPN or zero-trust access.
- Expose applications through a unified gateway with SSO and MFA.
- Prevent direct user login to the GPU server for normal workflows.
- Use S3-compatible object storage as the data and artifact backbone.
- Prefer RustFS, while keeping the storage layer replaceable.
- Track the full lineage from dataset to code commit, container image, experiment, model, and release.
- Provide central audit records for identity, data, experiment, model, and administrator operations.
- Start from one GPU server while preserving a path to multi-node scheduling.

## 3. Non-Goals

- Do not build a full custom AI platform from scratch in the first phase.
- Do not expose object storage, databases, or the GPU host directly to all VPN users.
- Do not require Kubernetes as a first-phase dependency.
- Do not allow unmanaged `scp` uploads or direct shared filesystem training as the normal workflow.
- Do not bind platform logic tightly to RustFS-specific APIs; use S3-compatible APIs.

## 4. High-Level Architecture

```mermaid
flowchart TD
    Remote["Remote users"] --> VPN["VPN / zero-trust access"]
    Office["Office users"] --> Gateway["Unified gateway"]
    VPN --> Gateway

    Gateway --> SSO["Keycloak SSO / MFA"]
    SSO --> Portal["AI platform portal"]

    Portal --> Git["Gitea"]
    Portal --> Label["Label Studio / CVAT"]
    Portal --> Exp["MLflow Tracking"]
    Portal --> Models["Model Registry"]
    Portal --> Notebook["JupyterHub"]
    Portal --> Jobs["Job submission service"]

    Git --> CI["CI pipeline"]
    CI --> Harbor["Harbor image registry"]

    Notebook --> Scheduler["GPU scheduling layer"]
    Jobs --> Scheduler
    Scheduler --> GPU["GPU server"]

    GPU --> S3["S3-compatible storage abstraction"]
    Label --> S3
    Exp --> S3
    Models --> S3

    S3 --> RustFS["RustFS preferred candidate"]
    S3 -. replaceable .-> Ceph["Ceph RGW"]
    S3 -. replaceable .-> CloudS3["Cloud S3 / OSS / COS"]

    Gateway --> Audit["Audit pipeline"]
    SSO --> Audit
    Git --> Audit
    S3 --> Audit
    Scheduler --> Audit
    Exp --> Audit
    Harbor --> Audit

    Audit --> Logs["Loki + PostgreSQL audit tables"]
    Audit --> Metrics["Prometheus + Grafana"]
```

## 5. Core Components

### 5.0 Self-Developed Portal Boundary

The platform should include a thin self-developed AI Platform Portal, but it must not replace mature open-source systems in the first phase.

The portal owns workflow orchestration, permission coordination, metadata, and audit aggregation.

The portal should provide:

- Tenant and project management.
- User-role-resource binding across integrated systems.
- Project onboarding automation.
- Dataset metadata and version records.
- Controlled upload and download entry points using S3 presigned URLs.
- Training job submission and status views.
- Links into Git, MLflow, Label Studio, Harbor, Grafana, and logs.
- Audit event collection and query views.

The portal should not implement:

- Git hosting.
- Object storage internals.
- Annotation tools.
- Experiment tracking internals.
- Model registry internals.
- Container image registry.
- Notebook execution.
- Log storage.
- Metrics storage.

Recommended first-phase portal stack:

- Backend: FastAPI.
- Frontend: React or Next.js. HTMX is acceptable for a simpler internal UI.
- Database: PostgreSQL.
- Python environment: uv.
- Authentication: Keycloak OIDC.
- Queue: Redis with RQ or Celery when asynchronous tasks are needed.
- Storage access: S3-compatible SDKs only.
- Deployment: Docker Compose in the first phase.

The portal should treat Git, Harbor, RustFS, MLflow, Label Studio, JupyterHub, and observability systems as integrated services with explicit APIs and links. This keeps the platform useful without turning the first phase into a full platform product rewrite.

### 5.1 Network Access

Recommended first-phase components:

- VPN: WireGuard, Headscale, OpenVPN, or the company's existing enterprise VPN.
- Gateway: Nginx, Traefik, or APISIX.
- Identity: Keycloak with OIDC, MFA, and optional LDAP/AD federation.

Access rules:

- Remote users enter through VPN or zero-trust access.
- Application traffic goes through the unified gateway.
- The GPU server is not directly exposed to users.
- Database ports, object storage admin ports, and management consoles are restricted to platform administrators.
- SSH access is limited to administrators and emergency operations.

### 5.2 Tenant and Project Model

The primary isolation unit is:

```text
tenant -> project -> user role -> resource
```

Example:

```text
tenant: department-a
project: invoice-ocr
roles:
  - tenant-admin
  - project-admin
  - researcher
  - annotator
  - auditor
```

Each project receives:

- Gitea organization, team, and repository namespace.
- S3 bucket or project prefix.
- MLflow experiment namespace.
- Label Studio workspace or project.
- Harbor project.
- Job queue namespace.
- Grafana dashboard and log filter.
- Audit resource scope.

### 5.3 S3-Compatible Storage Layer

RustFS is the preferred candidate, but all platform services must use S3-compatible configuration:

```text
S3_ENDPOINT
S3_REGION
S3_BUCKET
S3_ACCESS_KEY
S3_SECRET_KEY
S3_FORCE_PATH_STYLE
```

Storage layout:

```text
s3://ai-platform/
  tenants/
    department-a/
      projects/
        invoice-ocr/
          raw/
          staged/
          labeled/
          features/
          experiments/
          models/
          releases/
```

Data classes:

- `raw`: original uploaded data, append-only by default.
- `staged`: cleaned, converted, or desensitized data.
- `labeled`: annotation results and exported labels.
- `features`: training-ready features or prepared datasets.
- `experiments`: experiment artifacts.
- `models`: registered model artifacts.
- `releases`: approved model release bundles.

RustFS validation requirements:

- S3 API compatibility with Python boto3, MLflow, DVC, Label Studio, and application SDKs.
- Bucket or prefix-level policy isolation.
- Large file upload and multipart upload behavior.
- Concurrent upload and download behavior under expected team load.
- Versioning behavior if enabled.
- Audit log availability and integration path.
- Backup and restore procedure.
- Lifecycle behavior before using it for critical retention policies.
- Failure and recovery behavior for disk, process, and host restarts.

If RustFS fails key validation, the platform should be able to switch to Ceph RGW, cloud S3-compatible storage, or another S3-compatible backend with minimal application changes.

### 5.4 Code and Image Management

Recommended components:

- Code hosting: Gitea.
- Image registry: Harbor.
- CI: Gitea Actions or a separate runner.

Flow:

```text
Git commit
  -> CI build
  -> image pushed to Harbor
  -> vulnerability scan
  -> job submitted with image digest
  -> GPU runtime pulls approved image
```

Training jobs should record:

- Git repository.
- Git commit hash.
- Container image digest.
- Runtime command.
- Dataset version.
- Config file.
- User and project.

### 5.5 Data Upload, Download, and Annotation

Normal data access should go through controlled services:

- Web upload portal or CLI.
- S3 presigned URLs for controlled upload and download.
- DVC for dataset version references in Git.
- Label Studio for general annotation.
- CVAT when advanced computer vision annotation is required.

Rules:

- Raw data is append-only unless a project administrator approves deletion.
- Each dataset version is immutable after publishing.
- Annotation exports are versioned and stored back into the project S3 path.
- Downloads are logged with actor, project, source IP, resource path, and result.

### 5.6 Experiment and Model Management

Recommended components:

- MLflow Tracking for parameters, metrics, runs, and artifacts.
- MLflow Model Registry for model lifecycle.
- S3-compatible storage for artifacts and model files.
- PostgreSQL as MLflow backend store.

Model lifecycle:

```text
Development -> Candidate -> Validated -> Production -> Archived
```

Required model metadata:

- Model name and version.
- Project and tenant.
- Training run ID.
- Git commit.
- Container image digest.
- Dataset version.
- Evaluation metrics.
- Approval user.
- Approval timestamp.
- Release notes.

### 5.7 GPU Access and Scheduling

Users do not SSH into the GPU server for standard workflows.

First phase:

- Docker with NVIDIA Container Toolkit.
- JupyterHub for interactive development.
- A job submission service or CI runner for training tasks.
- Per-project container execution policies.

Second phase options:

- Ray Jobs for Python and AI-native distributed workloads.
- Slurm for training queues and GPU resource allocation.
- Kubernetes plus NVIDIA GPU Operator when the platform grows into multiple nodes and needs stronger workload isolation.
- Argo Workflows or Prefect for multi-step pipelines.

The platform should keep GPU execution behind a scheduler interface so the first-phase runtime can be replaced later.

## 6. Security Design

### 6.1 Identity

- Keycloak is the identity provider.
- OIDC is used for web applications.
- MFA is required for remote and administrator access.
- LDAP/AD can be federated if the company already has an identity source.

### 6.2 Authorization

Permissions are project-scoped:

- Platform administrator: manages infrastructure and global policies.
- Tenant administrator: manages department users and projects.
- Project administrator: manages project users, data, and model approvals.
- Researcher: runs experiments and reads authorized datasets.
- Annotator: accesses assigned annotation projects only.
- Auditor: reads logs and records without modifying resources.

### 6.3 Network Segmentation

Suggested network zones:

- VPN client zone.
- Gateway/application zone.
- Platform service zone.
- Storage zone.
- GPU execution zone.
- Management zone.

Only the gateway is broadly reachable from VPN users. Storage admin, database, registry admin, and GPU management endpoints remain restricted.

### 6.4 Runtime Controls

- Do not run training containers as privileged containers by default.
- Do not mount host root or Docker socket into user workloads.
- Use approved base images.
- Pull images by digest for reproducibility.
- Scan images in Harbor before production use.
- Apply per-project CPU, memory, GPU, and storage quotas.

## 7. Audit Design

Audit events are written as structured records.

Example:

```json
{
  "time": "2026-05-18T10:00:00+08:00",
  "actor": "user@company.com",
  "tenant": "department-a",
  "project": "invoice-ocr",
  "action": "dataset.download",
  "resource_type": "s3_object",
  "resource_id": "s3://ai-platform/tenants/department-a/projects/invoice-ocr/raw/file.csv",
  "source_ip": "10.8.0.23",
  "vpn_user": "user@company.com",
  "result": "success",
  "metadata": {
    "request_id": "req-123",
    "bytes": 1048576
  }
}
```

Required audit domains:

- VPN login and failed login.
- SSO login and MFA status.
- User, group, and role changes.
- Data upload, download, delete, export, and permission changes.
- Annotation task creation, assignment, export, and deletion.
- Git push, merge, release, and permission changes.
- Image build, scan result, push, and pull.
- Job submit, start, stop, fail, complete, and resource usage.
- Experiment create and update.
- Model register, approve, publish, rollback, and archive.
- Administrator operations.

Storage:

- Operational logs: Loki.
- Metrics: Prometheus and Grafana.
- First-phase audit records: structured PostgreSQL audit tables.
- Second-phase audit search: OpenSearch can be introduced if complex full-text search, security analytics, or long-retention compliance queries become necessary.

## 8. Observability

Metrics:

- Host CPU, memory, disk, and network.
- GPU utilization, memory, temperature, power, and process usage through NVIDIA DCGM Exporter.
- Service health and latency.
- Job queue length and job duration.
- Storage capacity and request rates.

Dashboards:

- Platform overview.
- Per-tenant usage.
- Per-project GPU usage.
- Storage growth.
- Failed login and permission denial events.
- Model release activity.

Alerts:

- GPU host down.
- Disk capacity threshold.
- RustFS unavailable.
- PostgreSQL backup failure.
- High failed login count.
- Unauthorized access attempt.
- Job failure spike.

## 9. Backup and Recovery

Backup targets:

- PostgreSQL databases.
- RustFS data and metadata.
- Git repositories.
- Harbor registry data.
- Keycloak configuration and database.
- MLflow backend metadata.
- Gateway and service configuration.

Requirements:

- Daily automated backups.
- Regular restore drills.
- Separate backup credentials.
- Backup destination isolated from normal project users.
- Retention policy defined by data classification.
- Critical dataset versions and model releases must be restorable.

## 10. First-Phase Deployment Order

1. Prepare server OS, storage volumes, NVIDIA driver, Docker, and NVIDIA Container Toolkit.
2. Deploy VPN and restrict network routes.
3. Deploy gateway, internal DNS, HTTPS certificates, and Keycloak.
4. Deploy Gitea.
5. Deploy Harbor.
6. Deploy RustFS PoC and run S3 compatibility validation.
7. Deploy PostgreSQL and MLflow with artifact storage pointed to RustFS.
8. Deploy Label Studio and connect it to project storage.
9. Deploy JupyterHub and controlled GPU container runtime.
10. Deploy Prometheus, Grafana, Loki, PostgreSQL audit tables, and NVIDIA DCGM Exporter.
11. Implement project onboarding templates.
12. Run an end-to-end pilot:
    - create tenant and project;
    - upload dataset;
    - annotate sample data;
    - commit training code;
    - build image;
    - run GPU job;
    - record MLflow experiment;
    - register model;
    - approve model;
    - verify audit records.
13. Run backup and restore drill.

## 11. Expansion Path

When usage grows, evolve in this order:

1. Add job queue and quota management.
2. Add Ray or Slurm for GPU scheduling.
3. Add a second GPU server.
4. Move shared services off the GPU host if needed.
5. Evaluate Kubernetes only when node count, isolation requirements, and operations capacity justify it.
6. Re-evaluate object storage backend based on RustFS validation results and reliability requirements.

## 12. Key Decisions

- The platform is multi-tenant from day one.
- A thin self-developed portal is used for workflow orchestration, permission coordination, metadata, and audit aggregation.
- Mature open-source systems remain responsible for Git hosting, object storage, annotation, experiment tracking, model registry, image registry, notebooks, logs, and metrics.
- RustFS is preferred but not assumed permanent until validation passes.
- S3 compatibility is the storage contract.
- VPN plus gateway is the only broad network exposure path.
- GPU server direct access is reserved for administrators.
- MLflow is the first-phase experiment and model management system.
- JupyterHub and job submission are the standard GPU access paths.
- Audit is a core platform feature, not an afterthought.

## 13. Open Validation Items

- Choose the VPN product based on existing company network policy.
- Gitea is selected as the first-phase code hosting system.
- Complete RustFS compatibility and recovery validation.
- Use PostgreSQL audit tables in the first phase; evaluate OpenSearch only when audit query volume or security analytics requirements exceed PostgreSQL and Loki.
- Define data classification levels and retention periods.
- Define project onboarding approval workflow.
