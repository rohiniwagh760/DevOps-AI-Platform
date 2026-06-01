variable "aws_region"      { default = "us-east-1" }
variable "environment"     { type = string }
variable "vpc_cidr"        { default = "10.0.0.0/16" }
variable "k8s_version"     { default = "1.29" }
variable "db_instance_class" { default = "db.r6g.large" }
