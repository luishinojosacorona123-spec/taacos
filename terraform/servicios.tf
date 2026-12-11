# ==============================================================================
# E3/E4 · SERVICIOS EN CONTENEDORES (ECS FARGATE) DETRÁS DE HTTPS
#
#  Internet ──HTTPS 443──▶ CloudFront (certificado *.cloudfront.net, sin dominio)
#                              │  cabecera secreta X-Origen-Verificado
#                              ▼
#                     ALB (SG: solo prefijos de CloudFront)
#            ┌───────────────┼───────────────────────────┐
#   /api/v1/pronostico*      /api/v1/*                    /* (por defecto)
#   /api/v1/clasificar*      ingesta :8000                tablero :8501
#   /api/v1/modelos/*
#   modelos :8001 (autoescala 1→3 por CPU)
#
# Se activa con desplegar_servicios = true y las tres imágenes en ECR.
# Costo: Fargate y ALB no son gratuitos fuera de créditos; ver docs/E5.
# ==============================================================================

locals {
  servicios_activos = var.desplegar_servicios ? 1 : 0
  servicios = {
    tablero = { puerto = 8501, salud = "/_stcore/health", imagen = var.imagen_tablero, cpu = 512, memoria = 1024 }
    ingesta = { puerto = 8000, salud = "/health", imagen = var.imagen_ingesta, cpu = 256, memoria = 512 }
    modelos = { puerto = 8001, salud = "/health", imagen = var.imagen_modelos, cpu = 512, memoria = 1024 }
  }
  servicios_desplegados = var.desplegar_servicios ? local.servicios : {}
  url_publica           = try("https://${aws_cloudfront_distribution.publica[0].domain_name}", null)
}

resource "random_password" "cabecera_origen" {
  length  = 40
  special = false
}

resource "aws_ecs_cluster" "principal" {
  count = local.servicios_activos
  name  = "${var.project_name}-cluster"

  setting {
    name  = "containerInsights"
    value = "disabled" # habilitar solo durante la prueba de carga (costo)
  }
}

resource "aws_cloudwatch_log_group" "servicios" {
  for_each          = local.servicios_desplegados
  name              = "/ecs/${var.project_name}-${each.key}"
  retention_in_days = 14
}

# ------------------------------------------------------------------------------
# Roles: ejecución (descargar imagen, leer secretos) y de tarea (permisos de app)
# ------------------------------------------------------------------------------
resource "aws_iam_role" "ejecucion_ecs" {
  count = local.servicios_activos
  name  = "${var.project_name}-ecs-ejecucion"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ejecucion_ecs_base" {
  count      = local.servicios_activos
  role       = aws_iam_role.ejecucion_ecs[0].name
  policy_arn = "arn:${data.aws_partition.actual.partition}:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "ejecucion_ecs_secretos" {
  count = local.servicios_activos
  name  = "leer-secretos-de-la-app"
  role  = aws_iam_role.ejecucion_ecs[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = ["secretsmanager:GetSecretValue"]
        Resource = compact([
          aws_secretsmanager_secret.tokens_api.arn,
          try(aws_db_instance.postgres[0].master_user_secret[0].secret_arn, ""),
        ])
      },
      {
        Effect   = "Allow"
        Action   = ["kms:Decrypt"]
        Resource = local.kms_key_arn
      }
    ]
  })
}

# Tablero y modelos solo leen clean/.
resource "aws_iam_role" "lectura_clean" {
  count = local.servicios_activos
  name  = "${var.project_name}-lectura-clean"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lectura_clean" {
  count = local.servicios_activos
  name  = "leer-clean"
  role  = aws_iam_role.lectura_clean[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject"]
        Resource = "${aws_s3_bucket.datalake.arn}/clean/*"
      },
      {
        Effect   = "Allow"
        Action   = ["kms:Decrypt"]
        Resource = local.kms_key_arn
      }
    ]
  })
}

# ------------------------------------------------------------------------------
# Definiciones de tarea
# ------------------------------------------------------------------------------
locals {
  secreto_db = try(aws_db_instance.postgres[0].master_user_secret[0].secret_arn, null)

  entorno_comun = [
    { name = "AWS_DEFAULT_REGION", value = var.aws_region },
    { name = "AWS_S3_BUCKET", value = aws_s3_bucket.datalake.id },
    { name = "RENTMETRICS_REQUIRE_API_AUTH", value = "1" },
    { name = "RENTMETRICS_REQUESTS_PER_MINUTE", value = tostring(var.peticiones_por_minuto) },
  ]

  secretos_tokens = [
    { name = "RENTMETRICS_API_TOKEN", valueFrom = "${aws_secretsmanager_secret.tokens_api.arn}:RENTMETRICS_API_TOKEN::" },
  ]

  contenedores = {
    tablero = {
      entorno = concat(local.entorno_comun, [
        { name = "MODELOS_API_URL", value = local.url_publica == null ? "" : local.url_publica },
        { name = "STREAMLIT_SERVER_PORT", value = "8501" },
        { name = "STREAMLIT_SERVER_ADDRESS", value = "0.0.0.0" },
        { name = "STREAMLIT_SERVER_HEADLESS", value = "true" },
      ])
      secretos = local.secretos_tokens
      rol      = try(aws_iam_role.lectura_clean[0].arn, null)
    }
    ingesta = {
      entorno = concat(local.entorno_comun, [
        { name = "AWS_SQS_QUEUE_URL", value = aws_sqs_queue.ingesta_queue.id },
        { name = "AWS_SQS_DLQ_URL", value = aws_sqs_queue.dlq.id },
        { name = "DB_HOST", value = try(aws_db_instance.postgres[0].address, "") },
        { name = "DB_NAME", value = "rentmetrics" },
      ])
      secretos = concat(
        local.secretos_tokens,
        [{ name = "RENTMETRICS_ADMIN_TOKEN", valueFrom = "${aws_secretsmanager_secret.tokens_api.arn}:RENTMETRICS_ADMIN_TOKEN::" }],
        local.secreto_db == null ? [] : [
          { name = "DB_USER", valueFrom = "${local.secreto_db}:username::" },
          { name = "DB_PASSWORD", valueFrom = "${local.secreto_db}:password::" },
        ],
      )
      rol = aws_iam_role.api_role.arn
    }
    modelos = {
      entorno  = concat(local.entorno_comun, [{ name = "MODELOS_ACTUALIZAR_BITACORA", value = "1" }])
      secretos = concat(local.secretos_tokens, [{ name = "RENTMETRICS_ADMIN_TOKEN", valueFrom = "${aws_secretsmanager_secret.tokens_api.arn}:RENTMETRICS_ADMIN_TOKEN::" }])
      rol      = try(aws_iam_role.lectura_clean[0].arn, null)
    }
  }
}

resource "aws_ecs_task_definition" "servicio" {
  for_each                 = local.servicios_desplegados
  family                   = "${var.project_name}-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = each.value.cpu
  memory                   = each.value.memoria
  execution_role_arn       = aws_iam_role.ejecucion_ecs[0].arn
  task_role_arn            = local.contenedores[each.key].rol

  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "X86_64"
  }

  container_definitions = jsonencode([{
    name                   = each.key
    image                  = each.value.imagen
    essential              = true
    readonlyRootFilesystem = false
    portMappings           = [{ containerPort = each.value.puerto, protocol = "tcp" }]
    environment            = local.contenedores[each.key].entorno
    secrets                = local.contenedores[each.key].secretos
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.servicios[each.key].name
        "awslogs-region"        = var.aws_region
        "awslogs-stream-prefix" = each.key
      }
    }
  }])
}

# ------------------------------------------------------------------------------
# Balanceador interno al ecosistema: solo CloudFront puede llegar a él
# ------------------------------------------------------------------------------
resource "aws_lb" "principal" {
  count                      = local.servicios_activos
  name                       = "${var.project_name}-alb"
  load_balancer_type         = "application"
  security_groups            = [aws_security_group.alb.id]
  subnets                    = aws_subnet.publica[*].id
  drop_invalid_header_fields = true
}

resource "aws_lb_target_group" "servicio" {
  for_each    = local.servicios_desplegados
  name        = "${var.project_name}-${each.key}"
  port        = each.value.puerto
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.principal.id

  health_check {
    path                = each.value.salud
    matcher             = "200"
    interval            = 30
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }

  dynamic "stickiness" {
    for_each = each.key == "tablero" ? [1] : []
    content {
      type    = "lb_cookie"
      enabled = true
    }
  }
}

resource "aws_lb_listener" "http" {
  count             = local.servicios_activos
  load_balancer_arn = aws_lb.principal[0].arn
  port              = 80
  protocol          = "HTTP"

  # Sin la cabecera secreta de CloudFront, el ALB responde 403.
  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "text/plain"
      message_body = "Acceso solo por HTTPS a traves de CloudFront"
      status_code  = "403"
    }
  }
}

locals {
  reglas = var.desplegar_servicios ? {
    modelos = { prioridad = 10, rutas = ["/api/v1/pronostico*", "/api/v1/clasificar*", "/api/v1/modelos/*"] }
    ingesta = { prioridad = 20, rutas = ["/api/v1/*"] }
    tablero = { prioridad = 30, rutas = ["/*"] }
  } : {}
}

resource "aws_lb_listener_rule" "ruta" {
  for_each     = local.reglas
  listener_arn = aws_lb_listener.http[0].arn
  priority     = each.value.prioridad

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.servicio[each.key].arn
  }

  condition {
    path_pattern {
      values = each.value.rutas
    }
  }

  condition {
    http_header {
      http_header_name = "X-Origen-Verificado"
      values           = [random_password.cabecera_origen.result]
    }
  }
}

resource "aws_ecs_service" "servicio" {
  for_each        = local.servicios_desplegados
  name            = "${var.project_name}-${each.key}"
  cluster         = aws_ecs_cluster.principal[0].id
  task_definition = aws_ecs_task_definition.servicio[each.key].arn
  desired_count   = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.publica[*].id
    security_groups  = [aws_security_group.servicios.id]
    assign_public_ip = true # sin NAT; el SG bloquea toda entrada que no venga del ALB
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.servicio[each.key].arn
    container_name   = each.key
    container_port   = each.value.puerto
  }

  health_check_grace_period_seconds = 90

  lifecycle {
    ignore_changes = [desired_count] # lo controla el autoescalado
  }

  depends_on = [aws_lb_listener_rule.ruta]
}

# ------------------------------------------------------------------------------
# Autoescalado del servicio de modelos (mínimo 1, máximo 3, CPU objetivo variable)
# ------------------------------------------------------------------------------
resource "aws_appautoscaling_target" "modelos" {
  count              = local.servicios_activos
  service_namespace  = "ecs"
  resource_id        = "service/${aws_ecs_cluster.principal[0].name}/${aws_ecs_service.servicio["modelos"].name}"
  scalable_dimension = "ecs:service:DesiredCount"
  min_capacity       = var.modelos_min_tareas
  max_capacity       = var.modelos_max_tareas
}

resource "aws_appautoscaling_policy" "modelos_cpu" {
  count              = local.servicios_activos
  name               = "${var.project_name}-modelos-cpu${var.modelos_cpu_objetivo}"
  policy_type        = "TargetTrackingScaling"
  service_namespace  = aws_appautoscaling_target.modelos[0].service_namespace
  resource_id        = aws_appautoscaling_target.modelos[0].resource_id
  scalable_dimension = aws_appautoscaling_target.modelos[0].scalable_dimension

  target_tracking_scaling_policy_configuration {
    target_value       = var.modelos_cpu_objetivo
    scale_in_cooldown  = 120
    scale_out_cooldown = 30
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
  }
}

# ------------------------------------------------------------------------------
# CloudFront: entrada pública HTTPS (TLS 1.2+) sin comprar dominio
# ------------------------------------------------------------------------------
data "aws_cloudfront_cache_policy" "sin_cache" {
  name = "Managed-CachingDisabled"
}

data "aws_cloudfront_origin_request_policy" "todo_el_visitante" {
  name = "Managed-AllViewer"
}

resource "aws_cloudfront_distribution" "publica" {
  count           = local.servicios_activos
  enabled         = true
  comment         = "${var.project_name}: tablero y API por HTTPS"
  price_class     = "PriceClass_100"
  is_ipv6_enabled = true

  origin {
    domain_name = aws_lb.principal[0].dns_name
    origin_id   = "alb"

    custom_header {
      name  = "X-Origen-Verificado"
      value = random_password.cabecera_origen.result
    }

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "http-only"
      origin_ssl_protocols   = ["TLSv1.2"]
      origin_read_timeout    = 60
    }
  }

  default_cache_behavior {
    target_origin_id         = "alb"
    viewer_protocol_policy   = "redirect-to-https"
    allowed_methods          = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods           = ["GET", "HEAD"]
    cache_policy_id          = data.aws_cloudfront_cache_policy.sin_cache.id
    origin_request_policy_id = data.aws_cloudfront_origin_request_policy.todo_el_visitante.id
    compress                 = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    # Con el certificado por defecto (*.cloudfront.net) AWS fija la política TLS.
    cloudfront_default_certificate = true
  }
}
