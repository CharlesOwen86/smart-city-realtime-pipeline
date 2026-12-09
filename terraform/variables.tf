variable "project_name" {
  type        = string
  description = "Name prefix for AWS resources"
  default     = "smart-city"
}

variable "environment" {
  type        = string
  description = "Environment tag (dev, staging, prod)"
  default     = "dev"
}

variable "aws_region" {
  type        = string
  description = "AWS region for all resources"
  default     = "us-east-1"
}

variable "bucket_name" {
  type        = string
  description = "Optional S3 bucket name. Leave empty to generate a unique name."
  default     = ""
}

variable "glue_database" {
  type        = string
  default     = "smart_city_catalog"
}

variable "glue_crawler_name" {
  type        = string
  default     = "smart-city-topics-crawler"
}

variable "enable_redshift" {
  type        = bool
  description = "Create Redshift Serverless namespace + workgroup (needs VPC/subnets)"
  default     = false
}

variable "vpc_id" {
  type        = string
  description = "VPC for Redshift Serverless"
  default     = ""
}

variable "subnet_ids" {
  type        = list(string)
  description = "Subnets for Redshift Serverless (at least 2 AZs recommended)"
  default     = []
}

variable "redshift_database" {
  type        = string
  default     = "analytics"
}

variable "redshift_admin_username" {
  type        = string
  default     = "smartcityadmin"
}

variable "redshift_admin_password" {
  type        = string
  description = "Required when enable_redshift is true. Do not commit this value."
  default     = ""
  sensitive   = true
}

variable "redshift_base_capacity" {
  type        = number
  description = "Redshift Serverless RPU base capacity"
  default     = 8
}

variable "topics" {
  type        = list(string)
  description = "Kafka topic folders under topics/"
  default     = ["vehicle_data", "gps_data", "traffic_data", "weather_data", "emergency_data"]
}

variable "tags" {
  type        = map(string)
  default     = {}
}
