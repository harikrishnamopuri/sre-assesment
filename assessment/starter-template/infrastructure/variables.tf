######################################
# Global
######################################

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "678292441993"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "candidate_name" {
  description = "Candidate name for cost tracking"
  type        = string
}

######################################
# Networking
######################################

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "az_count" {
  description = "Number of availability zones"
  type        = number
  default     = 2
}

######################################
# EKS
######################################

variable "eks_cluster_name" {
  description = "EKS cluster name"
  type        = string
  default     = "text-similarity-eks"
}

variable "eks_version" {
  description = "Kubernetes version for EKS"
  type        = string
  default     = "1.29"
}

variable "node_instance_types" {
  description = "Instance types for EKS worker nodes"
  type        = list(string)
  default     = ["t2.medium"]
}

variable "node_desired_size" {
  type    = number
  default = 1
}

variable "node_min_size" {
  type    = number
  default = 1
}

variable "node_max_size" {
  type    = number
  default = 5
}

######################################
# IRSA
######################################

variable "k8s_namespace" {
  description = "Kubernetes namespace for application"
  type        = string
  default     = "default"
}

variable "k8s_service_account" {
  description = "Kubernetes ServiceAccount name for IRSA"
  type        = string
  default     = "document-service-sa"
}

######################################
# Terraform Backend
######################################

variable "tf_state_bucket" {
  description = "S3 bucket for Terraform remote state"
  type        = string
}

variable "tf_state_key" {
  description = "S3 key path for Terraform state file"
  type        = string
}

variable "tf_state_dynamodb_table" {
  description = "DynamoDB table for state locking"
  type        = string
}

variable "redis_engine_version" {
  default = "7.0"
}

variable "redis_node_type" {
  default = "cache.t3.micro"
}

variable "redis_port" {
  default = 6379
}

variable "redis_replica_count" {
  default = 1
}

######################################
# Fluent Bit / IRSA variables
######################################

variable "fluentbit_namespace" {
  description = "Kubernetes namespace for Fluent Bit service account"
  type        = string
  default     = "kube-system"
}

variable "fluentbit_service_account" {
  description = "Kubernetes ServiceAccount name for Fluent Bit (IRSA)"
  type        = string
  default     = "fluent-bit"
}