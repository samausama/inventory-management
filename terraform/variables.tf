variable "aws_region" {
  description = "AWS region for project resources"
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "AWS CLI profile"
  type        = string
  default     = "inventory-dev"
}

variable "project_name" {
  description = "Project identifier"
  type        = string
  default     = "smart-inventory"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "VPC IPv4 CIDR"
  type        = string
  default     = "10.10.0.0/16"
}

variable "public_subnet_cidr" {
  description = "Public subnet IPv4 CIDR"
  type        = string
  default     = "10.10.1.0/24"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "m7i-flex.large"
}

variable "root_volume_size" {
  description = "EC2 root volume size in GB"
  type        = number
  default     = 30
}

variable "ssh_allowed_cidr" {
  description = "Public IP allowed to connect through SSH"
  type        = string
}

variable "public_key_path" {
  description = "Path to the SSH public key"
  type        = string
  default     = "~/.ssh/inventory-dev-ec2.pub"
}
variable "ubuntu_ami_id" {
  description = "Pinned Ubuntu 24.04 LTS AMI ID for the selected AWS region"
  type        = string
}
