terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws" # Where it's downloaded from.
      version = "~> 6.0"
    }
  }
    backend "s3" {
    bucket       = "diegobast1-monitor-tfstate"
    key          = "website-monitor/terraform.tfstate"
    region       = "us-east-2"
    use_lockfile = true
  }
}

variable "region" {
  default = "us-east-2"
}

variable "my_ip" {
  description = "Your public IP in CIDR format"
  type        = string
}

provider "aws" {
  region = var.region
}

# Latest Amazon Linux 2023 image
data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

# Firewall: HTTP only from my IP
resource "aws_security_group" "web" {
  name_prefix = "website-monitor-"

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# Role so the instance can be managed with SSM (no SSH)
resource "aws_iam_role" "ec2" {
  name_prefix = "website-monitor-"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.ec2.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "ec2" {
  name_prefix = "website-monitor-"
  role        = aws_iam_role.ec2.name
}

resource "aws_instance" "app" {
  ami                         = data.aws_ssm_parameter.al2023.value
  instance_type               = "t3.micro"
  vpc_security_group_ids      = [aws_security_group.web.id]
  iam_instance_profile        = aws_iam_instance_profile.ec2.name
  associate_public_ip_address = true

  metadata_options {
    http_tokens = "required"
  }

  user_data = <<-EOF
    #!/bin/bash
    dnf install -y docker git
    systemctl enable --now docker
  EOF

  tags = {
    Name = "website-monitor"
  }
}

output "url" {
  value = "http://${aws_instance.app.public_ip}"
}