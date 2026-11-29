# Smart Inventory Management System

A cloud-hosted inventory management application built with **Python, Flask, and PostgreSQL**, supported by an AWS-based infrastructure and a DevOps toolchain. The project demonstrates the path from application containerization to infrastructure provisioning, configuration management, Kubernetes deployment, CI/CD, and observability.

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" />
  <img alt="Flask" src="https://img.shields.io/badge/Flask-Backend-000000?logo=flask&logoColor=white" />
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" />
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white" />
  <img alt="Kubernetes" src="https://img.shields.io/badge/Kubernetes-Orchestration-326CE5?logo=kubernetes&logoColor=white" />
  <img alt="AWS" src="https://img.shields.io/badge/AWS-Cloud-232F3E?logo=amazonaws&logoColor=white" />
  <img alt="Terraform" src="https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform&logoColor=white" />
  <img alt="Ansible" src="https://img.shields.io/badge/Ansible-Configuration-EE0000?logo=ansible&logoColor=white" />
  <img alt="Jenkins" src="https://img.shields.io/badge/Jenkins-CI-D24939?logo=jenkins&logoColor=white" />
</p>

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Component Catalog](#component-catalog)
- [Infrastructure and Deployment](#infrastructure-and-deployment)
- [CI/CD Pipeline](#cicd-pipeline)
- [Monitoring and Observability](#monitoring-and-observability)
- [Implementation Status](#implementation-status)
- [Repository Structure](#repository-structure)
- [Local Development](#local-development)
- [Documentation](#documentation)
- [Security Notes](#security-notes)

## Project Overview

The Smart Inventory Management System is designed to help users manage product records and stock levels through a web-based interface and API. The project also serves as a practical DevOps implementation: the application is containerized, infrastructure is defined as code, server configuration is automated, and Kubernetes manifests describe the application deployment.

### Project Objectives

- Provide an application for managing inventory records and stock quantities.
- Expose application functionality through a web dashboard and JSON API.
- Identify products whose stock falls below a configured threshold.
- Package the application and its database using Docker.
- Provision cloud infrastructure on AWS using Terraform.
- Configure the server and install K3s using Ansible.
- Define Kubernetes resources for the application, database, and Nginx access layer.
- Build a CI/CD workflow and add monitoring through Prometheus and Grafana.

## Key Features

- **Inventory management:** Create, view, update, and delete product records.
- **Dashboard:** View inventory information through a web interface.
- **JSON API:** Access application functionality through API endpoints.
- **Health endpoint:** Provide an endpoint for basic application health checks.
- **Low-stock logic:** Identify items whose available quantity is below the configured threshold.
- **Containerized runtime:** Run the Flask application and PostgreSQL with Docker Compose.
- **Infrastructure as Code:** Define AWS networking, compute, and storage resources using Terraform.
- **Automated server configuration:** Use Ansible to configure the EC2 host and install K3s.
- **Kubernetes manifests:** Keep deployment, service, configuration, and persistent-volume definitions under version control.

## System Architecture

The diagram below shows the intended deployment topology and the DevOps workflow. The status table later in this README distinguishes resources that have been provisioned or tested from integrations that are still being completed.

```mermaid
flowchart TB
    user([User / Browser])

    subgraph aws[Amazon Web Services]
        subgraph vpc[VPC - Public Subnet]
            ec2["EC2 Instance<br/>Ubuntu 24.04"]
            subgraph k3s[K3s - Single Node Kubernetes]
                nginx["Nginx Service<br/>Access / Reverse Proxy"]
                app["Flask Inventory Application<br/>Dashboard + JSON API"]
                db[(PostgreSQL)]
                pvc[(Persistent Volume Claim)]
                nginx --> app
                app --> db
                db --- pvc
            end
        end
        s3[(Private Encrypted S3 Bucket)]
    end

    user -->|HTTP / HTTPS| nginx

    subgraph provisioning[Infrastructure Provisioning]
        terraform[Terraform]
        ansible[Ansible]
        terraform -->|Creates AWS resources| ec2
        ansible -->|Configures host and installs K3s| ec2
    end

    subgraph delivery[Build and Delivery]
        github[GitHub Repository]
        jenkins[Jenkins Pipeline]
        docker[Docker Image Build]
        github --> jenkins --> docker
        docker -.->|Image delivery / deployment automation<br/>in progress| app
    end

    monitoring["Prometheus + Grafana<br/>Monitoring integration in progress"]
    monitoring -.->|Metrics collection / dashboards| k3s
    app -.->|S3 application integration<br/>not yet verified| s3

    classDef pending stroke-dasharray: 5 5,opacity:0.85;
    class monitoring pending;
```

**Architecture notes**

- The current cloud Kubernetes environment is a **single-node K3s cluster on an EC2 instance**. It is suitable for a project demonstration, but it is not a highly available production cluster.
- Terraform provisions the AWS infrastructure. Ansible configures the host and installs K3s.
- Kubernetes manifests are maintained in `k8s/`. Their presence in the repository does not, by itself, mean that every workload is currently deployed and healthy.
- The S3 bucket is provisioned as a private, encrypted resource. Application-level S3 usage has not yet been verified.
- Prometheus and Grafana integration is being worked on; it should not be treated as fully operational until the deployment and dashboards are tested.

## Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Application | Python, Flask | Inventory business logic, dashboard, and API |
| ORM / Data access | SQLAlchemy | Application database interaction |
| Database | PostgreSQL | Persistent inventory data |
| Containerization | Docker, Docker Compose | Reproducible application and database runtime |
| Orchestration | Kubernetes (K3s) | Workload and service definitions on the EC2 host |
| Web access | Nginx | Front-facing access layer / reverse-proxy configuration |
| Cloud | AWS EC2, VPC, S3 | Compute, networking, and object storage infrastructure |
| Infrastructure as Code | Terraform | AWS resource provisioning |
| Configuration Management | Ansible | Host setup and K3s installation |
| CI/CD | Jenkins, GitHub | Source-controlled pipeline and image build workflow |
| Monitoring | Prometheus, Grafana | Metrics collection and dashboards (integration in progress) |

## Component Catalog

| Component | Main responsibility | Repository location / artifact |
|---|---|---|
| Flask application | Inventory CRUD, dashboard, JSON API, health endpoint, and low-stock logic | Application source code |
| PostgreSQL | Persistent application database | `docker-compose.yml`, `k8s/postgres-*.yaml` |
| Docker | Package the application into a container image | `Dockerfile`, `docker-compose.yml` |
| Nginx | Provide the configured web access layer | `k8s/nginx-*.yaml`, `k8s/nginx-configmap.yaml` |
| Kubernetes application workload | Describe the Flask deployment and service | `k8s/app-deployment.yaml`, `k8s/app-service.yaml` |
| Kubernetes configuration | Store application and Nginx configuration | `k8s/configmap.yaml`, `k8s/nginx-configmap.yaml` |
| Persistent storage | Request persistent storage for PostgreSQL | `k8s/postgres-pvc.yaml` |
| Terraform | Define AWS networking, EC2, security group, and S3 resources | `terraform/` |
| Ansible | Configure the EC2 host and install K3s | Ansible inventory and `install-k3s.yml` playbook |
| Jenkins | Run the CI pipeline and Docker build stage | `Jenkinsfile` |
| Prometheus / Grafana | Collect and visualize metrics | Monitoring configuration / work in progress |

## Infrastructure and Deployment

### AWS Infrastructure

The Terraform configuration defines the core AWS environment, including:

- A VPC and public subnet.
- An Internet Gateway and public route table.
- A security group with SSH access restricted to the configured allowlist.
- An Ubuntu 24.04 EC2 instance used to host K3s.
- A private S3 bucket with public access blocked and server-side encryption enabled.

> **State management:** The current Terraform workflow uses local state. Keep Terraform operations coordinated through one infrastructure owner and do not run concurrent applies from separate working copies. A remote state backend with locking should be considered before expanding team-based infrastructure changes.

### Server Configuration

Ansible is used to configure the EC2 instance and install K3s. The `install-k3s.yml` playbook has been executed successfully, and the single K3s node has previously reported `Ready` status.

### Kubernetes Resources

The `k8s/` directory contains manifests for:

- Flask application Deployment and Service.
- PostgreSQL Deployment, Service, and PersistentVolumeClaim.
- Application ConfigMap.
- Nginx Deployment, Service, and ConfigMap.

Review image names, configuration values, storage settings, and namespaces before applying the manifests to a cluster. A successful `kubectl apply` only confirms that Kubernetes accepted the resources; verify that Pods become Ready and that the application can reach PostgreSQL before considering the deployment complete.

Example inspection commands:

```bash
kubectl get nodes -o wide
kubectl get pods,deployments,services,pvc -A
kubectl get events -A --sort-by=.metadata.creationTimestamp
```

## CI/CD Pipeline

The repository includes a `Jenkinsfile` for the CI workflow, and a Docker image build stage has been added. The intended delivery flow is:

1. A change is pushed to the GitHub repository.
2. Jenkins checks out the source and runs the configured pipeline stages.
3. The pipeline builds the Docker image.
4. Image publishing and automated rollout to Kubernetes are the next integration points to verify.

**Current limitation:** Do not describe the workflow as end-to-end continuous deployment until image publishing, deployment credentials, rollout, and post-deployment verification have all been demonstrated successfully.

## Monitoring and Observability

Prometheus and Grafana are part of the planned monitoring stack. The goal is to collect infrastructure / container metrics and present them through dashboards.

The monitoring integration is still in progress. Before marking it complete, verify that:

- Prometheus is running and scraping the intended targets.
- Grafana can reach Prometheus as a data source.
- At least one dashboard displays live metrics from the project environment.
- Any required Kubernetes permissions are scoped appropriately.

## Implementation Status

This table is intentionally conservative: it records the latest verified state rather than treating every repository manifest as a deployed service.

| Deliverable | Current status | Evidence / note |
|---|---|---|
| Flask inventory application | Implemented | CRUD, dashboard, JSON API, health endpoint, and low-stock logic are present in the application. |
| PostgreSQL integration | Implemented locally / deployment pending verification | PostgreSQL is included in the Docker Compose setup and Kubernetes manifests. |
| Docker containerization | Implemented | Dockerfile and Docker Compose configuration are present. |
| AWS infrastructure | Provisioned | Terraform configuration and an EC2-based environment are in place. |
| Terraform validation | Verified | Formatting, validation, and plan checks were completed. |
| Ansible configuration | Verified | K3s installation playbook ran successfully. |
| K3s cluster | Provisioned | Single node previously reported `Ready`; core K3s system workloads were running. |
| Kubernetes application manifests | Added | App, PostgreSQL, Nginx, services, ConfigMaps, and PVC manifests are in `k8s/`; full application rollout needs verification. |
| Jenkins CI / Docker build | Partially implemented | Jenkinsfile and Docker build stage are present; full automated delivery is not yet verified. |
| Prometheus and Grafana | In progress | Integration and dashboard validation are pending. |
| Nginx access layer | Manifest / smoke test | Nginx manifest is present and a basic K3s smoke test previously succeeded; final application routing needs verification. |
| S3 application integration | Pending | A private encrypted bucket is provisioned; application integration is not verified. |
| Automated rollback | Not verified | Requires a demonstrated rollback workflow and validation. |

## Repository Structure

```text
inventory-management/
├── ansible/                 # Host configuration and K3s installation
├── docs/
│   ├── INFRASTRUCTURE.md    # Infrastructure notes
│   └── SYSTEM_ARCHITECTURE.md
├── k8s/                     # Kubernetes manifests
│   ├── app-deployment.yaml
│   ├── app-service.yaml
│   ├── configmap.yaml
│   ├── nginx-configmap.yaml
│   ├── nginx-deployment.yaml
│   ├── nginx-service.yaml
│   ├── postgres-deployment.yaml
│   ├── postgres-pvc.yaml
│   └── postgres-service.yaml
├── terraform/               # AWS infrastructure as code
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

> This is a high-level map of the main DevOps artifacts. Application source files and any additional scripts are omitted here to keep the overview readable.

## Local Development

### Prerequisites

- Git
- Docker Engine or Docker Desktop with the Docker Compose plugin

### Run with Docker Compose

1. Clone the repository:

   ```bash
   git clone https://github.com/samausama/inventory-management.git
   cd inventory-management
   ```

2. Review `docker-compose.yml` and the application configuration. Set any required environment variables using the variable names expected by the repository. Do not commit real credentials or `.env` files.

3. Build and start the services:

   ```bash
   docker compose up --build -d
   ```

4. Check service status and logs:

   ```bash
   docker compose ps
   docker compose logs -f
   ```

5. Stop the services:

   ```bash
   docker compose down
   ```

The exact application URL and exposed ports are defined by the current Compose configuration. Check `docker-compose.yml` rather than assuming a default port.

## Documentation

| Document | Description |
|---|---|
| [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | Detailed architecture, components, and data flow |
| [Infrastructure Guide](docs/INFRASTRUCTURE.md) | Infrastructure setup and operational notes |
| [`terraform/`](terraform/) | AWS infrastructure definitions |
| [`k8s/`](k8s/) | Kubernetes workload and service manifests |

## Security Notes

- Do not commit AWS access keys, private SSH keys, Terraform state files, passwords, or production environment files.
- Keep SSH ingress restricted to trusted source IP addresses; do not use `0.0.0.0/0` for administrative access.
- Do not expose the Kubernetes API server publicly just to provide team access. Prefer controlled access such as an SSH tunnel or a properly secured private access path.
- Avoid distributing the default K3s administrator kubeconfig. Create scoped Kubernetes identities and RBAC permissions for team members.
- Keep S3 Block Public Access enabled unless a documented requirement explicitly calls for otherwise.
- Review IAM permissions, security-group rules, Kubernetes RBAC, and application secrets before any production deployment.

---

<p align="center">
  Built as a hands-on DevOps project demonstrating application delivery, cloud infrastructure, container orchestration, and operational practices.
</p>
