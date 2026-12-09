# Redshift COPY / Spectrum IAM notes

The video hits two IAM traps: Spark cannot write `_spark_metadata` without `s3:DeleteObject`, and Redshift cannot see Glue tables unless its role is both trusted and attached.

## Spark / producer user or role

```
s3:ListBucket, s3:GetBucketLocation on arn:aws:s3:::BUCKET
s3:GetObject, s3:PutObject, s3:DeleteObject on arn:aws:s3:::BUCKET/*
```

`DeleteObject` is required for Structured Streaming checkpoints.

## Glue crawler role

Managed `AWSGlueServiceRole` plus S3 read on `topics/`. Terraform creates this.

## Redshift COPY role

Trust:

- `redshift.amazonaws.com`
- `redshift-serverless.amazonaws.com`

Allow `s3:GetObject` + `s3:ListBucket` on the lake. Attach the role ARN to the Serverless **namespace** (`iam_roles`) and pass the same ARN in `COPY ... IAM_ROLE 'arn:...'`.

## Redshift Spectrum extra grants

COPY-only roles fail Spectrum with catalog errors. Also allow:

```
glue:GetDatabase
glue:GetDatabases
glue:GetTable
glue:GetTables
glue:GetPartition
glue:GetPartitions
glue:BatchGetPartition
```

on `*` (or scoped catalog ARNs). Then:

```sql
CREATE EXTERNAL SCHEMA smart_city
FROM DATA CATALOG
DATABASE 'smart_city_catalog'
IAM_ROLE 'arn:aws:iam::ACCOUNT:role/smart-city-dev-redshift'
REGION 'us-east-1';
```

If DBeaver connects but Spectrum SELECT fails, check: role on namespace, Glue database name, Lake Formation default permissions (in new accounts Grant `IAMAllowedPrincipals` Super on the database).
