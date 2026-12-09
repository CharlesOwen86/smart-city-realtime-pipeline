-- Redshift Spectrum: query Glue tables in place (no COPY).
-- The Redshift IAM role needs Glue catalog read + S3 GetObject/ListBucket
-- on the lake bucket. Terraform attaches both.
--
-- IAM notes:
--   * Trust redshift.amazonaws.com AND redshift-serverless.amazonaws.com
--   * glue:GetDatabase, GetTables, GetPartitions, GetTable
--   * s3:GetObject, s3:ListBucket on the data lake
--   * Attach the same role ARN to the Serverless namespace (iam_roles)
-- Common 4000 / "unauthorized" failures are a missing Glue grant or the
-- role not listed on the namespace — not a SQL syntax issue.

CREATE EXTERNAL SCHEMA IF NOT EXISTS smart_city
FROM DATA CATALOG
DATABASE 'smart_city_catalog'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
REGION 'us-east-1';

-- After CREATE EXTERNAL SCHEMA, Glue tables appear as smart_city.<table>
SELECT COUNT(*) FROM smart_city.vehicle_data;
SELECT COUNT(*) FROM smart_city.emergency_data WHERE type <> 'none';
