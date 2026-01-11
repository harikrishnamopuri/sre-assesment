######################################
# General
######################################
output "aws_region" {
  description = "AWS region in which resources are created"
  value       = var.aws_region
}

output "project_name" {
  description = "Project name used for resource naming"
  value       = var.project_name
}

output "environment" {
  description = "Environment name (dev/stage/prod)"
  value       = var.environment
}

######################################
# VPC Outputs
######################################
output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.this.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = aws_subnet.private[*].id
}

######################################
# EKS Outputs
######################################
output "eks_cluster_name" {
  description = "EKS cluster name"
  value       = aws_eks_cluster.this.name
}

output "eks_cluster_endpoint" {
  description = "EKS cluster API server endpoint"
  value       = aws_eks_cluster.this.endpoint
}

output "eks_cluster_version" {
  description = "EKS Kubernetes version"
  value       = aws_eks_cluster.this.version
}

output "eks_cluster_oidc_issuer" {
  description = "OIDC issuer URL for the EKS cluster"
  value       = aws_eks_cluster.this.identity[0].oidc[0].issuer
}

######################################
# Node Group Outputs
######################################
output "node_group_name" {
  description = "EKS node group name"
  value       = aws_eks_node_group.this.node_group_name
}

output "node_group_role_arn" {
  description = "IAM role ARN used by EKS worker nodes"
  value       = aws_iam_role.node_group.arn
}

######################################
# IRSA Outputs
######################################
output "irsa_role_name" {
  description = "IAM role name used for IRSA"
  value       = aws_iam_role.app_irsa.name
}

output "irsa_role_arn" {
  description = "IAM role ARN used for IRSA"
  value       = aws_iam_role.app_irsa.arn
}

output "oidc_provider_arn" {
  description = "OIDC provider ARN associated with EKS"
  value       = aws_iam_openid_connect_provider.eks.arn
}

######################################
# S3 Outputs
######################################
output "s3_bucket_name" {
  description = "S3 bucket name used by the application"
  value       = aws_s3_bucket.app_bucket.bucket
}

output "s3_bucket_arn" {
  description = "S3 bucket ARN"
  value       = aws_s3_bucket.app_bucket.arn
}

output "s3_policy_arn" {
  description = "IAM policy ARN granting S3 access"
  value       = aws_iam_policy.s3_access.arn
}

######################################
# ECR Outputs
######################################
output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.app.repository_url
}

output "ecr_repository_arn" {
  description = "ECR repository ARN"
  value       = aws_ecr_repository.app.arn
}

######################################
# Redis (ElastiCache) Outputs
######################################

output "redis_replication_group_id" {
  description = "ElastiCache Redis replication group ID"
  value       = aws_elasticache_replication_group.redis.id
}

output "redis_primary_endpoint" {
  description = "Primary endpoint for Redis (read/write)"
  value       = aws_elasticache_replication_group.redis.primary_endpoint_address
}

output "redis_reader_endpoint" {
  description = "Reader endpoint for Redis (read-only)"
  value       = aws_elasticache_replication_group.redis.reader_endpoint_address
}

output "redis_port" {
  description = "Redis port"
  value       = aws_elasticache_replication_group.redis.port
}

output "redis_engine_version" {
  description = "Redis engine version"
  value       = aws_elasticache_replication_group.redis.engine_version_actual
}

output "redis_node_type" {
  description = "Redis node instance type"
  value       = aws_elasticache_replication_group.redis.node_type
}

output "redis_security_group_id" {
  description = "Security group ID associated with Redis"
  value       = aws_security_group.redis.id
}

output "redis_subnet_group_name" {
  description = "Subnet group name used by Redis"
  value       = aws_elasticache_subnet_group.redis.name
}
