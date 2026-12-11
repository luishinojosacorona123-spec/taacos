# ==============================================================================
# E2/E4 · POSTGRESQL ADMINISTRADO (RDS) PRIVADO Y CIFRADO
#  - Sin IP pública, en subredes privadas.
#  - Cifrado en reposo con la llave KMS del proyecto.
#  - TLS obligatorio (rds.force_ssl = 1).
#  - La contraseña maestra la genera RDS y la guarda en Secrets Manager:
#    nunca aparece en Terraform, en el estado ni en el repositorio.
#  - db.t4g.micro + 20 GB entran en la capa gratuita de RDS (750 h/mes).
# ==============================================================================

resource "aws_db_subnet_group" "privada" {
  count      = var.crear_base_datos ? 1 : 0
  name       = "${var.project_name}-db-subnets"
  subnet_ids = aws_subnet.privada[*].id
}

resource "aws_db_parameter_group" "tls" {
  count  = var.crear_base_datos ? 1 : 0
  name   = "${var.project_name}-pg16-tls"
  family = "postgres16"

  parameter {
    name  = "rds.force_ssl"
    value = "1"
  }
}

resource "aws_db_instance" "postgres" {
  count = var.crear_base_datos ? 1 : 0

  identifier        = "${var.project_name}-db"
  engine            = "postgres"
  engine_version    = "16"
  instance_class    = "db.t4g.micro"
  allocated_storage = 20
  storage_type      = "gp2"
  db_name           = "rentmetrics"
  username          = "rentmetrics_admin"

  manage_master_user_password   = true
  master_user_secret_kms_key_id = local.kms_key_arn

  storage_encrypted = true
  kms_key_id        = local.kms_key_arn

  db_subnet_group_name   = aws_db_subnet_group.privada[0].name
  vpc_security_group_ids = [aws_security_group.base_datos.id]
  parameter_group_name   = aws_db_parameter_group.tls[0].name
  publicly_accessible    = false
  multi_az               = false

  backup_retention_period    = 1
  auto_minor_version_upgrade = true
  copy_tags_to_snapshot      = true

  # Permite la prueba de terraform destroy / apply del proyecto.
  deletion_protection = false
  skip_final_snapshot = true
}
