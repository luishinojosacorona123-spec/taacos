output "s3_bucket_name" {
  description = "Nombre del bucket S3 creado"
  value       = aws_s3_bucket.datalake.id
}

output "s3_bucket_arn" {
  description = "ARN del bucket S3"
  value       = aws_s3_bucket.datalake.arn
}

output "sqs_queue_url" {
  description = "URL de la cola principal de ingesta"
  value       = aws_sqs_queue.ingesta_queue.id
}

output "sqs_queue_arn" {
  description = "ARN de la cola principal"
  value       = aws_sqs_queue.ingesta_queue.arn
}

output "sqs_dlq_url" {
  description = "URL de la Dead Letter Queue (DLQ)"
  value       = aws_sqs_queue.dlq.id
}

output "api_role_arn" {
  description = "ARN del Rol IAM asignado a la API de Ingesta"
  value       = aws_iam_role.api_role.arn
}

output "worker_role_arn" {
  description = "ARN del Rol IAM asignado al Worker asincrono"
  value       = aws_iam_role.worker_role.arn
}

output "kms_key_arn" {
  description = "Llave KMS usada para S3, RDS, secretos y CloudTrail"
  value       = local.kms_key_arn
}

output "secreto_tokens_api_arn" {
  description = "Secreto donde se cargan los tokens de las API"
  value       = aws_secretsmanager_secret.tokens_api.arn
}

output "rds_endpoint" {
  description = "Host privado de PostgreSQL (sin IP pública)"
  value       = try(aws_db_instance.postgres[0].address, null)
}

output "rds_secreto_arn" {
  description = "Secreto administrado por RDS con usuario y contraseña"
  value       = try(aws_db_instance.postgres[0].master_user_secret[0].secret_arn, null)
}

output "cloudtrail_arn" {
  description = "Trail de auditoría"
  value       = aws_cloudtrail.auditoria.arn
}

output "url_publica_https" {
  description = "URL pública del tablero y las API (HTTPS por CloudFront)"
  value       = local.url_publica
}

output "lambda_worker" {
  description = "Nombre de la función Lambda del worker"
  value       = try(aws_lambda_function.worker[0].function_name, null)
}
