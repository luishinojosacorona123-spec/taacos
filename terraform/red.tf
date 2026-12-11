# ==============================================================================
# E4 · RED PRIVADA: VPC, SUBREDES Y GRUPOS DE SEGURIDAD
#
# Decisiones de costo ($0):
#  - Sin NAT Gateway (~32 USD/mes). Las tareas ECS viven en subredes públicas
#    con IP pública para poder descargar imágenes de ECR, pero su grupo de
#    seguridad SOLO acepta tráfico desde el balanceador.
#  - La base de datos vive en subredes privadas sin ruta a internet.
#  - El único puerto expuesto a internet es 443 en CloudFront (servicios.tf).
#  - SSH: ningún grupo abre el puerto 22.
# ==============================================================================

data "aws_availability_zones" "disponibles" {
  state = "available"
}

locals {
  zonas = slice(data.aws_availability_zones.disponibles.names, 0, 2)
}

resource "aws_vpc" "principal" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.project_name}-vpc" }
}

resource "aws_internet_gateway" "principal" {
  vpc_id = aws_vpc.principal.id
  tags   = { Name = "${var.project_name}-igw" }
}

resource "aws_subnet" "publica" {
  count                   = 2
  vpc_id                  = aws_vpc.principal.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = local.zonas[count.index]
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.project_name}-publica-${count.index}", Tier = "publica" }
}

resource "aws_subnet" "privada" {
  count             = 2
  vpc_id            = aws_vpc.principal.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, count.index + 10)
  availability_zone = local.zonas[count.index]
  tags              = { Name = "${var.project_name}-privada-${count.index}", Tier = "privada" }
}

resource "aws_route_table" "publica" {
  vpc_id = aws_vpc.principal.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.principal.id
  }
  tags = { Name = "${var.project_name}-rt-publica" }
}

resource "aws_route_table_association" "publica" {
  count          = 2
  subnet_id      = aws_subnet.publica[count.index].id
  route_table_id = aws_route_table.publica.id
}

# Las subredes privadas usan la tabla principal de la VPC: solo tráfico local.

# Endpoint de S3 tipo gateway (sin costo): el tráfico a S3 no sale a internet.
resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.principal.id
  service_name      = "com.amazonaws.${var.aws_region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.publica.id, aws_vpc.principal.main_route_table_id]
}

# Restringe el grupo por defecto de la VPC (CIS AWS 5.4): sin reglas.
resource "aws_default_security_group" "cerrado" {
  vpc_id = aws_vpc.principal.id
}

# ------------------------------------------------------------------------------
# Grupos de seguridad
# ------------------------------------------------------------------------------

# Prefijos de IP de CloudFront hacia el origen (lista administrada por AWS).
data "aws_ec2_managed_prefix_list" "cloudfront" {
  name = "com.amazonaws.global.cloudfront.origin-facing"
}

resource "aws_security_group" "alb" {
  name        = "${var.project_name}-alb-sg"
  description = "Balanceador: solo acepta trafico de CloudFront"
  vpc_id      = aws_vpc.principal.id

  ingress {
    description     = "HTTP desde CloudFront (el usuario final entra por HTTPS 443)"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    prefix_list_ids = [data.aws_ec2_managed_prefix_list.cloudfront.id]
  }

  egress {
    description = "Hacia las tareas dentro de la VPC"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [var.vpc_cidr]
  }
}

resource "aws_security_group" "servicios" {
  name        = "${var.project_name}-servicios-sg"
  description = "Tareas ECS: solo aceptan trafico del balanceador"
  vpc_id      = aws_vpc.principal.id

  ingress {
    description     = "Puertos de tablero y API desde el ALB"
    from_port       = 8000
    to_port         = 8501
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    description = "HTTPS saliente (ECR, S3, SQS, Secrets Manager)"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "PostgreSQL dentro de la VPC"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
  }
}

resource "aws_security_group" "base_datos" {
  name        = "${var.project_name}-db-sg"
  description = "PostgreSQL: solo desde las tareas de la aplicacion"
  vpc_id      = aws_vpc.principal.id

  ingress {
    description     = "PostgreSQL desde los servicios"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.servicios.id]
  }
}
