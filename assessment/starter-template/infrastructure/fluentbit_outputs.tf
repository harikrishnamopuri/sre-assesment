output "fluentbit_irsa_role_name" {
  description = "IAM role name used for Fluent Bit IRSA"
  value       = aws_iam_role.fluentbit_irsa.name
}

output "fluentbit_irsa_role_arn" {
  description = "IAM role ARN used for Fluent Bit IRSA"
  value       = aws_iam_role.fluentbit_irsa.arn
}