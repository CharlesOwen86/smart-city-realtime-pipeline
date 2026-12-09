output "s3_bucket" {
  value       = aws_s3_bucket.data.id
  description = "Data lake bucket (topics/, checkpoints/, athena-results/)"
}

output "glue_database" {
  value = aws_glue_catalog_database.smart_city.name
}

output "glue_crawler_name" {
  value = aws_glue_crawler.topics.name
}

output "glue_role_arn" {
  value = aws_iam_role.glue.arn
}

output "spark_role_arn" {
  value       = aws_iam_role.spark.arn
  description = "Attach this role to EMR/EC2, or attach spark_user_policy_arn to an IAM user"
}

output "spark_user_policy_arn" {
  value = aws_iam_policy.spark_user.arn
}

output "athena_workgroup" {
  value = aws_athena_workgroup.smart_city.name
}

output "athena_output" {
  value = "s3://${aws_s3_bucket.data.id}/athena-results/"
}

output "redshift_iam_role_arn" {
  value       = aws_iam_role.redshift.arn
  description = "COPY IAM_ROLE and CREATE EXTERNAL SCHEMA IAM_ROLE"
}

output "redshift_workgroup" {
  value       = try(aws_redshiftserverless_workgroup.this[0].workgroup_name, null)
  description = "Null unless enable_redshift is true"
}

output "topic_prefixes" {
  value = [for topic in var.topics : "s3://${aws_s3_bucket.data.id}/topics/${topic}/"]
}
