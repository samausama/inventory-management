output "ec2_instance_id" {
  value = aws_instance.inventory.id
}

output "ec2_public_ip" {
  value = aws_instance.inventory.public_ip
}

output "ec2_public_dns" {
  value = aws_instance.inventory.public_dns
}


output "s3_bucket_name" {
  value = aws_s3_bucket.inventory.bucket
}

output "s3_bucket_arn" {
  value = aws_s3_bucket.inventory.arn
}