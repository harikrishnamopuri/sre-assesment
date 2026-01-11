project_name             = "document-service"
environment              = "prod"
candidate_name           = "harikrishna"
aws_region               = "us-east-1"

eks_cluster_name          = "document-service-eks"

tf_state_bucket          = "document-service-storage-sleek"
tf_state_key             = "eks/document-service/terraform.tfstate"
tf_state_dynamodb_table  = "terraform-state-lock"
