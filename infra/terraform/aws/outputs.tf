output "lakehouse_bucket_name" {
  value = aws_s3_bucket.lakehouse.bucket
}

output "postgres_endpoint" {
  value = aws_db_instance.postgres.address
}
