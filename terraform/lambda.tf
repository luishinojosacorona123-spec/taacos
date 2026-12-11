# ==============================================================================
# E3 · WORKER SERVERLESS: LAMBDA DISPARADA POR CADA MENSAJE DE SQS
# La imagen se construye con docker/Dockerfile.lambda y se sube a ECR:
#   docker build -f docker/Dockerfile.lambda -t <ecr>/rentmetrics-worker:v1 .
#   docker push <ecr>/rentmetrics-worker:v1
# Se crea solo cuando var.imagen_lambda tiene valor.
# ==============================================================================

resource "aws_cloudwatch_log_group" "worker" {
  name              = "/aws/lambda/${var.project_name}-worker"
  retention_in_days = 14
}

resource "aws_lambda_function" "worker" {
  count         = var.imagen_lambda == null ? 0 : 1
  function_name = "${var.project_name}-worker"
  role          = aws_iam_role.worker_role.arn
  package_type  = "Image"
  image_uri     = var.imagen_lambda
  architectures = ["x86_64"]
  memory_size   = 1024
  timeout       = 120

  # Límite de concurrencia: evita que un abuso de la ingesta dispare costos.
  reserved_concurrent_executions = 5

  environment {
    variables = {
      AWS_S3_BUCKET     = aws_s3_bucket.datalake.id
      AWS_SQS_QUEUE_URL = aws_sqs_queue.ingesta_queue.id
      AWS_SQS_DLQ_URL   = aws_sqs_queue.dlq.id
    }
  }

  depends_on = [aws_cloudwatch_log_group.worker]
}

resource "aws_lambda_event_source_mapping" "cola_a_worker" {
  count                   = var.imagen_lambda == null ? 0 : 1
  event_source_arn        = aws_sqs_queue.ingesta_queue.arn
  function_name           = aws_lambda_function.worker[0].arn
  batch_size              = 5
  function_response_types = ["ReportBatchItemFailures"]
}
