data "aws_caller_identity" "current" {}

output "aws_account_id" {
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}

output "aws_caller_arn" {
  description = "Authenticated AWS Identity"
  value       = data.aws_caller_identity.current.arn
}