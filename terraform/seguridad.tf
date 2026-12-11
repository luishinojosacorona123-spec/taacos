# ==============================================================================
# E4 · BLINDAJE: KMS, SECRETS MANAGER, CLOUDTRAIL Y AWS BUDGETS
# ==============================================================================

data "aws_caller_identity" "actual" {}
data "aws_partition" "actual" {}

# ------------------------------------------------------------------------------
# Llave KMS administrada por el cliente (cifrado en reposo de S3, RDS y secretos)
# Costo: ~1 USD/mes por llave + solicitudes. Rotación anual automática.
# ------------------------------------------------------------------------------
resource "aws_kms_key" "principal" {
  count                   = var.datalake_kms_key_arn == null ? 1 : 0
  description             = "${var.project_name}: cifrado de data lake, base de datos y secretos"
  enable_key_rotation     = true
  deletion_window_in_days = 7

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AdministracionPorLaCuenta"
        Effect    = "Allow"
        Principal = { AWS = "arn:${data.aws_partition.actual.partition}:iam::${data.aws_caller_identity.actual.account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
      },
      {
        Sid       = "CloudTrailCifraBitacoras"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = ["kms:GenerateDataKey*", "kms:DescribeKey"]
        Resource  = "*"
        Condition = {
          StringLike = {
            "kms:EncryptionContext:aws:cloudtrail:arn" = "arn:${data.aws_partition.actual.partition}:cloudtrail:*:${data.aws_caller_identity.actual.account_id}:trail/*"
          }
        }
      }
    ]
  })
}

resource "aws_kms_alias" "principal" {
  count         = var.datalake_kms_key_arn == null ? 1 : 0
  name          = "alias/${var.project_name}-datos"
  target_key_id = aws_kms_key.principal[0].key_id
}

locals {
  kms_key_arn = coalesce(var.datalake_kms_key_arn, try(aws_kms_key.principal[0].arn, null))
}

# ------------------------------------------------------------------------------
# Secretos de aplicación. El valor NO vive en Terraform ni en el repositorio:
# se carga una vez con
#   aws secretsmanager put-secret-value --secret-id <arn> --secret-string file://tokens.json
# La contraseña de PostgreSQL la genera y rota RDS (ver base_datos.tf).
# ------------------------------------------------------------------------------
resource "aws_secretsmanager_secret" "tokens_api" {
  name                    = "${var.project_name}/api-tokens"
  description             = "RENTMETRICS_API_TOKEN y RENTMETRICS_ADMIN_TOKEN de las API"
  kms_key_id              = local.kms_key_arn
  recovery_window_in_days = 0 # permite terraform destroy/apply sin esperar 7 días
}

# ------------------------------------------------------------------------------
# Auditoría: CloudTrail multirregión con validación de integridad
# (el primer trail de eventos de administración no tiene costo; S3 sí cobra almacenamiento)
# ------------------------------------------------------------------------------
resource "aws_s3_bucket" "auditoria" {
  bucket        = "${var.bucket_name}-cloudtrail"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "auditoria" {
  bucket                  = aws_s3_bucket.auditoria.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "auditoria" {
  bucket = aws_s3_bucket.auditoria.id
  rule {
    bucket_key_enabled = true
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = local.kms_key_arn
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "auditoria" {
  bucket = aws_s3_bucket.auditoria.id
  rule {
    id     = "expirar-bitacoras"
    status = "Enabled"
    filter {}
    expiration {
      days = var.dias_retencion_auditoria
    }
  }
}

resource "aws_s3_bucket_policy" "auditoria" {
  bucket = aws_s3_bucket.auditoria.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "CloudTrailAclCheck"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:GetBucketAcl"
        Resource  = aws_s3_bucket.auditoria.arn
        Condition = { StringEquals = { "aws:SourceArn" = local.trail_arn } }
      },
      {
        Sid       = "CloudTrailWrite"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.auditoria.arn}/AWSLogs/${data.aws_caller_identity.actual.account_id}/*"
        Condition = {
          StringEquals = {
            "s3:x-amz-acl"  = "bucket-owner-full-control"
            "aws:SourceArn" = local.trail_arn
          }
        }
      },
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.auditoria.arn, "${aws_s3_bucket.auditoria.arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      }
    ]
  })
}

locals {
  trail_nombre = "${var.project_name}-auditoria"
  trail_arn    = "arn:${data.aws_partition.actual.partition}:cloudtrail:${var.aws_region}:${data.aws_caller_identity.actual.account_id}:trail/${local.trail_nombre}"
}

resource "aws_cloudtrail" "auditoria" {
  name                          = local.trail_nombre
  s3_bucket_name                = aws_s3_bucket.auditoria.id
  kms_key_id                    = local.kms_key_arn
  is_multi_region_trail         = true
  include_global_service_events = true
  enable_log_file_validation    = true

  # Eventos de datos del data lake: quién leyó o escribió raw/ y clean/.
  event_selector {
    read_write_type           = "All"
    include_management_events = true
    data_resource {
      type   = "AWS::S3::Object"
      values = ["${aws_s3_bucket.datalake.arn}/"]
    }
  }

  depends_on = [aws_s3_bucket_policy.auditoria]
}

# ------------------------------------------------------------------------------
# FinOps: alerta de presupuesto (umbral en USD) con avisos al 50, 80 y 100 %
# ------------------------------------------------------------------------------
resource "aws_budgets_budget" "mensual" {
  count        = length(var.correos_alerta_presupuesto) > 0 ? 1 : 0
  name         = "${var.project_name}-presupuesto-mensual"
  budget_type  = "COST"
  limit_amount = var.presupuesto_mensual_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  dynamic "notification" {
    for_each = [50, 80, 100]
    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = notification.value
      threshold_type             = "PERCENTAGE"
      notification_type          = notification.value == 100 ? "FORECASTED" : "ACTUAL"
      subscriber_email_addresses = var.correos_alerta_presupuesto
    }
  }
}
