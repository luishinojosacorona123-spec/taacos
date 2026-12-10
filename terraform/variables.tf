variable "aws_region" {
  description = "Region de despliegue en AWS"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Nombre base del proyecto"
  type        = string
  default     = "rentmetrics"
}

variable "environment" {
  description = "Ambiente de despliegue"
  type        = string
  default     = "production"
}

variable "bucket_name" {
  description = "Nombre unico del bucket S3 para el Data Lake"
  type        = string
  default     = "rentmetrics-datalake-prod-2026"
}


variable "datalake_kms_key_arn" {
  description = "ARN de una llave KMS simétrica existente en la región del data lake."
  type        = string
  default     = null
  nullable    = true
}
