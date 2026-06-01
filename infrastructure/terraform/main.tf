terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws        = { source = "hashicorp/aws",        version = "~> 5.0" }
    kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.24" }
  }
  backend "s3" {
    bucket         = "devops-ai-tfstate"
    key            = "global/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = { Project = "devops-ai-platform", Environment = var.environment, ManagedBy = "terraform" }
  }
}

module "vpc" {
  source      = "./modules/vpc"
  environment = var.environment
  cidr_block  = var.vpc_cidr
}

module "eks" {
  source          = "./modules/eks"
  environment     = var.environment
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnet_ids
  cluster_version = var.k8s_version
  node_groups = {
    general = { instance_types = ["m5.xlarge"], min_size = 2, max_size = 10, desired_size = 3 }
    gpu     = { instance_types = ["g4dn.xlarge"], min_size = 0, max_size = 5, desired_size = 1,
                taints = [{ key = "nvidia.com/gpu", value = "true", effect = "NO_SCHEDULE" }] }
  }
}

module "rds" {
  source         = "./modules/rds"
  environment    = var.environment
  vpc_id         = module.vpc.vpc_id
  subnet_ids     = module.vpc.private_subnet_ids
  instance_class = var.db_instance_class
  db_name        = "mlflow_metadata"
}

resource "aws_ecr_repository" "services" {
  for_each             = toset(["api-server", "model-training", "data-ingestion"])
  name                 = "devops-ai/${each.key}"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

resource "aws_msk_cluster" "data_stream" {
  cluster_name           = "${var.environment}-data-stream"
  kafka_version          = "3.5.1"
  number_of_broker_nodes = 3
  broker_node_group_info {
    instance_type  = "kafka.m5.large"
    client_subnets = module.vpc.private_subnet_ids
    storage_info { ebs_storage_info { volume_size = 100 } }
  }
  encryption_info { encryption_in_transit { client_broker = "TLS" } }
}
