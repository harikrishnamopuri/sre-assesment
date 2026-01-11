######################################
# Fluent Bit IRSA for CloudWatch Logs
######################################

# Caller identity (for potential scoping in future)
data "aws_caller_identity" "current" {}

# Assume role policy for Fluent Bit service account
data "aws_iam_policy_document" "fluentbit_irsa_assume_role" {
  statement {
    effect = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.eks.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "${replace(aws_eks_cluster.this.identity[0].oidc[0].issuer, \"https://\", \"\")} :sub"
      values   = ["system:serviceaccount:${var.fluentbit_namespace}:${var.fluentbit_service_account}"]
    }
  }
}

resource "aws_iam_role" "fluentbit_irsa" {
  name               = "${var.project_name}-fluentbit-irsa-role"
  assume_role_policy = data.aws_iam_policy_document.fluentbit_irsa_assume_role.json

  tags = {
    Project   = var.project_name
    Candidate = var.candidate_name
  }
}

resource "aws_iam_policy" "fluentbit_cloudwatch" {
  name        = "${var.project_name}-fluentbit-cloudwatch-policy"
  description = "Allow Fluent Bit to create streams and put log events in CloudWatch Logs"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:DescribeLogGroups",
          "logs:DescribeLogStreams",
          "logs:PutLogEvents",
          "logs:PutRetentionPolicy"
        ]
        Resource = "*"
      }
    ]
  })

  tags = {
    Project   = var.project_name
    Candidate = var.candidate_name
  }
}

resource "aws_iam_role_policy_attachment" "fluentbit_policy_attach" {
  role       = aws_iam_role.fluentbit_irsa.name
  policy_arn = aws_iam_policy.fluentbit_cloudwatch.arn
}