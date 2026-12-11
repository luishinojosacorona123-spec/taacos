variable "aws_region" {
  description = "Region de despliegue en AWS (Ohio, donde opera el servicio ECS del proyecto)"
  type        = string
  default     = "us-east-2"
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
  description = "ARN de una llave KMS existente. Si es null, Terraform crea una llave propia con rotación."
  type        = string
  default     = null
  nullable    = true
}

variable "vpc_cidr" {
  description = "Rango de direcciones de la VPC"
  type        = string
  default     = "10.20.0.0/16"
}

variable "crear_base_datos" {
  description = "Crea PostgreSQL en RDS (db.t4g.micro, capa gratuita)"
  type        = bool
  default     = true
}

variable "desplegar_servicios" {
  description = "Crea ECS Fargate, ALB y CloudFront para tablero, ingesta y modelos"
  type        = bool
  default     = false
}

variable "imagen_tablero" {
  description = "URI de la imagen del tablero en ECR"
  type        = string
  default     = null
}

variable "imagen_ingesta" {
  description = "URI de la imagen de la API de ingesta en ECR"
  type        = string
  default     = null
}

variable "imagen_modelos" {
  description = "URI de la imagen de la API de modelos en ECR"
  type        = string
  default     = null
}

variable "imagen_lambda" {
  description = "URI de la imagen del worker Lambda en ECR (docker/Dockerfile.lambda)"
  type        = string
  default     = null
}

variable "modelos_min_tareas" {
  description = "Tareas mínimas del servicio de modelos"
  type        = number
  default     = 1
}

variable "modelos_max_tareas" {
  description = "Tareas máximas del servicio de modelos"
  type        = number
  default     = 3
}

variable "peticiones_por_minuto" {
  description = "Cuota de peticiones por credencial y réplica en las API"
  type        = number
  default     = 60
}

variable "presupuesto_mensual_usd" {
  description = "Umbral mensual de la alerta de AWS Budgets"
  type        = string
  default     = "1"
}

variable "correos_alerta_presupuesto" {
  description = "Correos que reciben la alerta de presupuesto (uno por integrante)"
  type        = list(string)
  default     = []
}

variable "dias_retencion_auditoria" {
  description = "Días que se conservan las bitácoras de CloudTrail"
  type        = number
  default     = 90
}

variable "modelos_cpu_objetivo" {
  description = "CPU promedio objetivo del autoescalado de modelos. Con un solo proceso de uvicorn la tarea se satura cerca de 50 %, por eso 40 %."
  type        = number
  default     = 40
}
