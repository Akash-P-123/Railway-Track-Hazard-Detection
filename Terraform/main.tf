terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-2"
}

variable "allowed_ip" {
  description = "Public IPv4 address allowed to access SSH and Jenkins"
  type        = string
}

resource "aws_security_group" "security" {
  name        = "jenkins-temporary-security"
  description = "Temporary Jenkins EC2 access"

  ingress {
    description = "SSH from allowed IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.allowed_ip}/32"]
  }

  ingress {
    description = "Jenkins from allowed IP"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["${var.allowed_ip}/32"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "app_server" {
  ami           = "ami-0dbe68f1cff5aae17"
  instance_type = "c7i-flex.large"

  key_name                    = "login"
  associate_public_ip_address = true

  vpc_security_group_ids = [
    aws_security_group.security.id
  ]

  root_block_device {
    volume_type = "gp3"
    volume_size = 30
  }

}

output "instance_public_ip" {
  value = aws_instance.app_server.public_ip
}
