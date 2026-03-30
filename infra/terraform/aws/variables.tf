variable "aws_region" {
  type        = string
  description = "AWS region for deployment."
  default     = "us-east-1"
}

variable "lakehouse_bucket_name" {
  type        = string
  description = "S3 bucket for Delta Lake tables."
}

variable "postgres_username" {
  type        = string
  description = "RDS admin username."
}

variable "postgres_password" {
  type        = string
  description = "RDS admin password."
  sensitive   = true
}
