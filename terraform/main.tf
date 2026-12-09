locals {
  name = "${var.project_name}-${var.environment}"
  tags = merge(
    {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
    },
    var.tags,
  )
  topics_prefix      = "topics/"
  checkpoints_prefix = "checkpoints/"
  cameras_prefix     = "cameras/"
  athena_prefix      = "athena-results/"
  scripts_prefix     = "scripts/"
}

resource "random_id" "bucket_suffix" {
  count       = var.bucket_name == "" ? 1 : 0
  byte_length = 4
}

resource "aws_s3_bucket" "data" {
  bucket = var.bucket_name != "" ? var.bucket_name : "${local.name}-${random_id.bucket_suffix[0].hex}"
  tags   = local.tags
}

resource "aws_s3_bucket_public_access_block" "data" {
  bucket                  = aws_s3_bucket.data.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "data" {
  bucket = aws_s3_bucket.data.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_versioning" "data" {
  bucket = aws_s3_bucket.data.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_object" "prefixes" {
  for_each = toset(concat(
    [
      local.topics_prefix,
      local.checkpoints_prefix,
      local.cameras_prefix,
      local.athena_prefix,
      local.scripts_prefix,
    ],
    [for topic in var.topics : "${local.topics_prefix}${topic}/"],
  ))
  bucket  = aws_s3_bucket.data.id
  key     = each.value
  content = ""
}

# --- IAM: Glue ---

data "aws_iam_policy_document" "glue_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["glue.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "glue" {
  name               = "${local.name}-glue"
  assume_role_policy = data.aws_iam_policy_document.glue_assume.json
  tags               = local.tags
}

data "aws_iam_policy_document" "glue_data" {
  statement {
    sid = "S3Data"
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:ListBucket",
      "s3:GetBucketLocation",
    ]
    resources = [
      aws_s3_bucket.data.arn,
      "${aws_s3_bucket.data.arn}/*",
    ]
  }
  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "glue_data" {
  name   = "${local.name}-glue-data"
  role   = aws_iam_role.glue.id
  policy = data.aws_iam_policy_document.glue_data.json
}

resource "aws_iam_role_policy_attachment" "glue_service" {
  role       = aws_iam_role.glue.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSGlueServiceRole"
}

# --- IAM: Spark streaming (user/instance profile writes parquet + checkpoints) ---

data "aws_iam_policy_document" "spark_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com", "emr-serverless.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "spark" {
  name               = "${local.name}-spark"
  assume_role_policy = data.aws_iam_policy_document.spark_assume.json
  tags               = local.tags
}

data "aws_iam_policy_document" "spark_s3" {
  statement {
    sid = "LakeReadWrite"
    actions = [
      "s3:ListBucket",
      "s3:GetBucketLocation",
    ]
    resources = [aws_s3_bucket.data.arn]
  }
  statement {
    sid = "LakeObjects"
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
    ]
    resources = ["${aws_s3_bucket.data.arn}/*"]
  }
}

resource "aws_iam_role_policy" "spark_s3" {
  name   = "${local.name}-spark-s3"
  role   = aws_iam_role.spark.id
  policy = data.aws_iam_policy_document.spark_s3.json
}

resource "aws_iam_policy" "spark_user" {
  name   = "${local.name}-spark-user"
  policy = data.aws_iam_policy_document.spark_s3.json
  tags   = local.tags
}

# --- Glue catalog / crawler ---

resource "aws_glue_catalog_database" "smart_city" {
  name        = var.glue_database
  description = "Smart City IoT lake (one table per Kafka topic)"
}

resource "aws_glue_crawler" "topics" {
  name          = var.glue_crawler_name
  role          = aws_iam_role.glue.arn
  database_name = aws_glue_catalog_database.smart_city.name
  s3_target {
    path       = "s3://${aws_s3_bucket.data.id}/${local.topics_prefix}"
    exclusions = ["**/_spark_metadata/**", "**/checkpoints/**", "**/*_SUCCESS", "**/tmp/**"]
  }
  configuration = jsonencode({
    Version = 1.0
    Grouping = {
      TableLevelConfiguration = 4
    }
    CrawlerOutput = {
      Partitions = { AddOrUpdateBehavior = "InheritFromTable" }
    }
  })
  schema_change_policy {
    delete_behavior = "LOG"
    update_behavior = "UPDATE_IN_DATABASE"
  }
  tags = local.tags
}

# --- Athena ---

resource "aws_athena_workgroup" "smart_city" {
  name = "${local.name}-athena"
  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    result_configuration {
      output_location = "s3://${aws_s3_bucket.data.id}/${local.athena_prefix}"
      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }
  tags = local.tags
}

# --- IAM: Redshift COPY + Spectrum ---

data "aws_iam_policy_document" "redshift_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["redshift.amazonaws.com", "redshift-serverless.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "redshift" {
  name               = "${local.name}-redshift"
  assume_role_policy = data.aws_iam_policy_document.redshift_assume.json
  tags               = local.tags
}

data "aws_iam_policy_document" "redshift" {
  statement {
    sid     = "S3Read"
    actions = ["s3:GetObject", "s3:ListBucket", "s3:GetBucketLocation"]
    resources = [
      aws_s3_bucket.data.arn,
      "${aws_s3_bucket.data.arn}/*",
    ]
  }
  statement {
    sid = "GlueCatalog"
    actions = [
      "glue:GetDatabase",
      "glue:GetDatabases",
      "glue:GetTable",
      "glue:GetTables",
      "glue:GetPartition",
      "glue:GetPartitions",
      "glue:BatchGetPartition",
    ]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "redshift" {
  name   = "${local.name}-redshift"
  role   = aws_iam_role.redshift.id
  policy = data.aws_iam_policy_document.redshift.json
}

resource "aws_security_group" "redshift" {
  count       = var.enable_redshift ? 1 : 0
  name        = "${local.name}-redshift"
  description = "Redshift Serverless workgroup"
  vpc_id      = var.vpc_id
  ingress {
    from_port   = 5439
    to_port     = 5439
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
    description = "Allow VPC-local SQL clients; tighten in production"
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = local.tags
}

resource "aws_redshiftserverless_namespace" "this" {
  count               = var.enable_redshift ? 1 : 0
  namespace_name      = "${local.name}-ns"
  db_name             = var.redshift_database
  admin_username      = var.redshift_admin_username
  admin_user_password = var.redshift_admin_password
  iam_roles           = [aws_iam_role.redshift.arn]
  tags                = local.tags
}

resource "aws_redshiftserverless_workgroup" "this" {
  count               = var.enable_redshift ? 1 : 0
  workgroup_name      = "${local.name}-wg"
  namespace_name      = aws_redshiftserverless_namespace.this[0].namespace_name
  base_capacity       = var.redshift_base_capacity
  publicly_accessible = false
  subnet_ids          = var.subnet_ids
  security_group_ids  = [aws_security_group.redshift[0].id]
  tags                = local.tags
}
