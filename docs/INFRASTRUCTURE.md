# Infrastructure Documentation

## 1. Overview

The infrastructure is provisioned using Terraform on AWS.
Ansible is used to configure the EC2 server and install K3s
as a lightweight Kubernetes distribution.

## 2. AWS Infrastructure

Region: us-east-1

Resources managed by Terraform:

- VPC: 10.10.0.0/16
- Public Subnet: 10.10.1.0/24
- Internet Gateway
- Public Route Table
- Security Group
- EC2 Instance running Ubuntu 24.04 LTS
- SSH Key Pair
- Private S3 Bucket with public access blocked
- S3 server-side encryption
- S3 ownership controls

EC2 configuration:
- Instance type: m7i-flex.large
- Root volume: 30 GB
- Kubernetes: K3s
- Container runtime: containerd

## 3. Terraform Setup

Requirements:
- Terraform CLI
- AWS CLI v2
- AWS credentials with sufficient permissions
- An SSH key pair

Authenticate with AWS:

    aws login --profile inventory-dev --region us-east-1

Verify identity:

    aws sts get-caller-identity --profile inventory-dev

Configure variables:

    cp terraform/terraform.tfvars.example terraform/terraform.tfvars

Update the following values:
- aws_profile
- ssh_allowed_cidr
- public_key_path
- ubuntu_ami_id (a valid pinned Ubuntu 24.04 AMI for the selected region)

The AMI ID in the example is specific to us-east-1.
Verify the appropriate AMI before using another AWS region.

Initialize and validate Terraform:

    terraform -chdir=terraform init
    terraform -chdir=terraform fmt -check -recursive
    terraform -chdir=terraform validate
    terraform -chdir=terraform plan

Review the plan before applying any changes.

## 4. Important Terraform State Notice

Terraform state is stored locally and intentionally excluded
from Git because it may contain sensitive infrastructure data.

The existing AWS environment is currently managed using
the state file on the original infrastructure owner's machine.

A fresh Git clone does not contain this state file.

Do not run terraform apply from a fresh clone against the
existing AWS environment until a shared remote state backend
has been configured and the existing state has been migrated
safely.

Only one agreed infrastructure owner should manage the
current environment until then.

## 5. Ansible Setup

From the repository root, enter the Ansible directory:

    cd ansible

Copy the example configuration files:

    cp ansible.cfg.example ansible.cfg
    cp inventory/hosts.ini.example inventory/hosts.ini

Update inventory/hosts.ini with:
- EC2 public IP address
- SSH username
- SSH private key path

Run Ansible commands from the ansible directory:

    ansible-inventory --graph
    ansible ec2 -m ping

Install K3s:

    ansible-playbook playbooks/install-k3s.yml

### WSL Note

When the repository is stored under /mnt/<drive> in WSL,
Ansible may ignore the repository-level ansible.cfg because
of Windows-mounted directory permissions.

In this case, use a user-level ~/.ansible.cfg with the
appropriate absolute inventory and SSH key paths, or move
the repository into the WSL Linux filesystem.

Never commit personal SSH key paths or private keys.

## 6. Kubernetes Verification

Check Kubernetes nodes:

    sudo k3s kubectl get nodes -o wide

Check system pods:

    sudo k3s kubectl get pods -A

Expected result:
- Kubernetes node status: Ready
- CoreDNS: Running
- Local Path Provisioner: Running
- Metrics Server: Running

K3s is configured as a single-node cluster.
Traefik is disabled to allow a separate Nginx configuration
as required by the project.

## 7. Security Notes

- SSH access should be restricted to a trusted public IP (/32).
- Do not expose Kubernetes API port 6443 publicly.
- S3 public access is blocked.
- S3 server-side encryption is enabled.
- Never commit private SSH keys.
- Never commit terraform.tfstate or terraform.tfvars.
- Local Ansible configuration and inventory files are excluded
  from Git.

## 8. Current Infrastructure Validation

The following checks have been completed successfully:

- Terraform formatting check
- Terraform initialization
- Terraform validation
- Terraform state inspection
- Terraform plan: No changes
- Ansible SSH connectivity test
- Ansible K3s installation playbook
- Kubernetes node readiness test
- Nginx container deployment smoke test

The temporary Nginx smoke-test deployment was removed
after successful validation.
