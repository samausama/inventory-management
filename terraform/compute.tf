
# Get the latest Ubuntu 24.04 LTS AMI
data "aws_ssm_parameter" "ubuntu_2404" {
  name = "/aws/service/canonical/ubuntu/server/noble/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

# Import our local SSH public key into AWS
resource "aws_key_pair" "inventory" {
  key_name = "${var.project_name}-${var.environment}-key"

  public_key = file(
    pathexpand(var.public_key_path)
  )

  tags = {
    Name = "${var.project_name}-${var.environment}-key"
  }
}

# EC2 Instance
resource "aws_instance" "inventory" {
  ami                    = data.aws_ssm_parameter.ubuntu_2404.value
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.ec2.id]

  key_name                    = aws_key_pair.inventory.key_name
  associate_public_ip_address = true


  # Encrypted root disk
  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_size
    encrypted             = true
    delete_on_termination = true
  }

  # Require IMDSv2
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-server"
    Role = "Kubernetes-Node"
  }
}
