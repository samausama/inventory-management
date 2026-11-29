# System Architecture

> **Project:** Smart Inventory Management System  
> **Document status:** Architecture and implementation snapshot  
> **Last reviewed:** 2026-11-29

## 1. Purpose and scope

The Smart Inventory Management System provides a web-based interface and API for managing inventory. The application supports product/inventory operations and evaluates stock levels against a low-stock threshold. The project also demonstrates a DevOps delivery workflow using Docker, Jenkins, Kubernetes (K3s), Terraform, Ansible, and monitoring tools.

This document describes the architecture supported by the repository and the latest implementation evidence available to the team. It distinguishes implemented components from integrations that are still being completed or have not yet been verified.

## 2. Architecture overview

The current deployment target is a **single-node K3s cluster running on an Ubuntu EC2 instance** in an AWS VPC. The application workload is composed of a Flask application and PostgreSQL. Nginx is configured as the web entry/reverse-proxy component in the Kubernetes manifests.

```mermaid
flowchart TB
    USER["Manager / Staff<br/>Web Browser"]
    INTERNET["Internet"]

    subgraph AWS["AWS Cloud — us-east-1"]
        subgraph VPC["VPC — Public Subnet"]
            SG["EC2 Security Group<br/>SSH restricted to approved IPs<br/>HTTP dashboard access"]
            EC2["Ubuntu 24.04 EC2 Instance"]

            subgraph K3S["K3s Kubernetes — Single Node"]
                subgraph EDGE["Web Entry Layer"]
                    NGINX["Nginx Service / Pod"]
                end

                subgraph APP["Application Layer"]
                    FLASK["Flask Inventory App<br/>Web UI + API + Inventory Logic"]
                end

                subgraph DATA["Data Layer"]
                    PG_SVC["PostgreSQL Service"]
                    PG["PostgreSQL Pod"]
                    PVC["PersistentVolumeClaim<br/>Database Storage"]
                end

                subgraph OBS["Observability — In Progress"]
                    PROM["Prometheus"]
                    GRAF["Grafana"]
                end
            end
        end

        S3["Private S3 Bucket<br/>Encryption + Public Access Block"]
    end

    USER --> INTERNET --> SG --> EC2
    EC2 --> NGINX
    NGINX --> FLASK
    FLASK --> PG_SVC --> PG
    PG --- PVC
    PROM -. "metrics integration to be verified" .-> FLASK
    GRAF --> PROM
    FLASK -. "application integration not verified" .-> S3

    classDef inProgress stroke-dasharray: 5 5;
    class PROM,GRAF inProgress;
```

**Important interpretation:** the diagram shows the intended runtime arrangement, not proof that every Kubernetes workload is currently running. The K3s node has been verified as ready, and the Kubernetes manifests are present in the repository; a successful deployment of the complete application stack has not yet been confirmed. The Prometheus/Grafana and application-to-S3 connections are also not yet verified.

## 3. Main components

| Layer | Component | Responsibility | Current evidence / status |
|---|---|---|---|
| Presentation / entry | Nginx | Receives dashboard traffic and forwards requests to the application | Nginx Kubernetes manifests/configuration exist; an earlier cluster smoke test succeeded. Final application routing still needs verification. |
| Application | Flask | Serves the inventory web interface and API; implements inventory operations and low-stock logic | Application code exists. |
| Persistence | PostgreSQL | Stores application inventory data through SQLAlchemy | PostgreSQL deployment, service, and PVC manifests exist. Successful in-cluster application connectivity should be verified after deployment. |
| Containerization | Docker | Packages the Flask application into a repeatable container image | Dockerfile and Docker Compose configuration exist. |
| Orchestration | K3s / Kubernetes | Runs and manages the application, database, and supporting workloads | K3s is installed on the EC2 host and its node was verified as `Ready`. Full application rollout remains to be verified. |
| Infrastructure as Code | Terraform | Provisions AWS networking, EC2, security group, key pair, and S3 bucket | Terraform configuration has been formatted, validated, and planned/applied for the current infrastructure. |
| Configuration management | Ansible | Configures the EC2 host and installs K3s | The K3s installation playbook ran successfully. |
| CI/CD | Jenkins | Checks out the repository and builds the application image as defined in the pipeline | Jenkinsfile and Docker build stage exist. A complete automated image-publish-and-deploy flow has not been demonstrated yet. |
| Monitoring | Prometheus + Grafana | Collects metrics and provides dashboards | Integration is being worked on; successful scraping and dashboards are not yet confirmed. |
| Object storage | Amazon S3 | Provides private object storage for a future file/archive use case | A private encrypted bucket is provisioned. Application-level upload/read integration is not verified. |

## 4. Runtime request and data flow

1. A manager or staff member opens the inventory dashboard in a web browser.
2. Traffic reaches the EC2 host through the AWS network/security-group path and is handled by the Nginx entry component.
3. Nginx forwards the request to the Flask application.
4. Flask handles the requested inventory operation. The application uses SQLAlchemy to interact with PostgreSQL.
5. PostgreSQL persists the inventory records. The Kubernetes PVC is intended to provide persistent database storage across PostgreSQL pod restarts.
6. The Flask inventory logic evaluates stock quantities against the configured low-stock threshold. This is application-level logic; a separate notification/alert microservice has not been confirmed.
7. The application returns the result to the browser through Nginx.

## 5. Infrastructure and deployment architecture

### AWS infrastructure

Terraform manages the AWS infrastructure used by the project:

- VPC and public subnet.
- Internet Gateway and public route table.
- EC2 instance running Ubuntu 24.04.
- Security group with SSH access restricted to approved public IP CIDRs and HTTP access for the dashboard.
- EC2 key pair.
- Private S3 bucket with public-access blocking and server-side encryption configuration.

The current Kubernetes environment is hosted on one EC2 instance. This is a single-node learning/demo deployment, not a highly available multi-node Kubernetes cluster.

### Host configuration and Kubernetes

Ansible configures the EC2 host and installs K3s. Kubernetes manifests in `k8s/` describe the application, PostgreSQL, Nginx, services, ConfigMaps, and PostgreSQL persistent storage.

The manifests should be applied and verified in the intended namespace before the team describes the application as fully deployed. The namespace and final service exposure should match the actual deployment configuration.

## 6. CI/CD workflow

The intended delivery workflow is:

```mermaid
flowchart LR
    DEV["Developer"] -->|Push changes| GH["GitHub Repository"]
    GH --> JENKINS["Jenkins Pipeline"]
    JENKINS --> CHECKOUT["Checkout Source"]
    CHECKOUT --> BUILD["Build Docker Image"]
    BUILD -. "image publishing / distribution<br/>must be finalized and verified" .-> IMAGE["Container Image Destination"]
    IMAGE -. "automated rollout<br/>must be finalized and verified" .-> K8S["K3s Cluster"]
    K8S --> ROLLOUT["Kubernetes Workloads"]
```

The repository contains a Jenkins pipeline and a Docker image build stage. The following steps must not be considered complete until they are demonstrated end to end:

- The exact GitHub-to-Jenkins trigger mechanism (webhook, polling, or manual trigger).
- Publishing the built image to a registry or another defined image distribution mechanism.
- Updating the Kubernetes workload to use the new image.
- Verifying rollout success and providing a rollback path.

## 7. Monitoring and observability

Prometheus and Grafana are the planned monitoring components:

- **Prometheus** will collect metrics from the cluster and the workloads once the required scrape targets/exporters and access are configured.
- **Grafana** will visualize the collected metrics through dashboards.

The monitoring integration is currently in progress. Do not report metrics collection, alert rules, or dashboards as operational until the team verifies Prometheus targets and the corresponding Grafana dashboards.

Low-stock business logic and infrastructure monitoring are separate concerns. A low-stock threshold in the Flask application does not, by itself, prove that an alert notification service or Prometheus alerting rule exists.

## 8. Security considerations

- Keep SSH restricted to explicitly approved public IP addresses; do not open SSH to `0.0.0.0/0`.
- Do not expose the Kubernetes API server publicly just to allow team access. Prefer controlled administrative access, such as an SSH tunnel, together with appropriately scoped Kubernetes RBAC.
- Keep Kubernetes credentials, SSH private keys, Terraform state, and real `terraform.tfvars` files out of Git.
- Keep the PostgreSQL service internal to the cluster unless an explicit, secured external-access requirement exists.
- Preserve S3 public-access blocking and encryption settings.
- Use Kubernetes Secrets or a dedicated secrets manager for credentials; never commit passwords, tokens, or private keys.

## 9. Current limitations and next architecture milestones

1. **Single-node deployment:** the Kubernetes control plane and workloads depend on one EC2 instance. This is a single point of failure and is suitable for a project demo, not high availability.
2. **Database durability:** a PVC is defined, but a PVC alone is not a backup strategy. Database backup and restore should be tested.
3. **CI/CD completion:** finalize image distribution, deployment automation, rollout verification, and rollback.
4. **Monitoring completion:** verify Prometheus scrape targets and publish useful Grafana dashboards.
5. **S3 application integration:** decide whether S3 is actually needed by the application, then implement and test the upload/read workflow. Until then, S3 should be documented as provisioned infrastructure only.
6. **Low-stock notifications:** decide whether threshold evaluation in Flask is sufficient or whether the requirements need a separate notification component. Do not label it a microservice unless it is separately implemented and deployed.

## 10. Implementation status summary

| Capability | Status |
|---|---|
| Flask inventory application | Implemented in source code |
| Dockerfile and Docker Compose | Present |
| Terraform AWS infrastructure | Provisioned / validated for the current environment |
| Ansible K3s installation | Executed successfully |
| K3s node | Verified `Ready` |
| Kubernetes application manifests | Present in `k8s/`; full application rollout not yet verified |
| Nginx | Manifest/configuration present; final app routing needs verification |
| Jenkins | Pipeline and Docker build stage present; end-to-end deployment not verified |
| Prometheus and Grafana | Integration in progress; operation not yet verified |
| S3 application integration | Not verified |
| Database backup and restore | Not yet demonstrated |

---

**Documentation rule:** update this file whenever the deployed architecture changes. In particular, change an item from *in progress* or *not verified* to *implemented* only after checking the running environment and the relevant repository configuration.
