# E5 · Documento técnico de RentMetrics

**Actualizado el 10 de diciembre de 2026. Código evaluado en GitHub: `bcf3744`.**

RentMetrics presenta cartera, ingresos y proyecciones de renta a administradores de inmuebles. El producto combina una bitácora sintética de operaciones diarias y datos de referencia del portafolio. El origen y uso de los datos se describen en la [propuesta](E0-propuesta.md).

## Instalación y comprobaciones

Desde la raíz, instalar las dependencias con `python -m pip install -r requirements.txt` y ejecutar `python -m streamlit run taacos.py`. Con Docker activo, `docker compose up --build` levanta los servicios locales. El tablero escucha en 8501, la API de ingesta en 8000 y la API de modelos en 8001. Las rutas `/health` de ambas API y `/_stcore/health` del tablero permiten comprobar que responden. Ejecutar las pruebas con `python -m pytest -q`.

## Arquitectura y decisiones

- FastAPI valida y persiste el archivo de entrada. La cola desacopla la petición del procesamiento. PostgreSQL es la opción para un despliegue compartido y SQLite facilita el desarrollo local.
- En AWS, configurar el bucket y la cola mediante `AWS_S3_BUCKET`, `AWS_SQS_QUEUE_URL` y `AWS_SQS_DLQ_URL`. El rol de ingesta debe escribir en `raw/` y publicar a SQS. El rol de Lambda debe leer `raw/`, escribir `clean/` y consumir mensajes.
- Enlazar SQS con Lambda y habilitar `ReportBatchItemFailures`. En el modo local, Compose ejecuta el worker con sus volúmenes compartidos.
- Configurar `MODELOS_API_URL` en Streamlit para que el tablero use la API que sirve el SARIMA y el clasificador. Las bandas de confianza aparecen en la gráfica del pronóstico.
- Consultar el [reporte E3](E3-modelos-produccion.md) y los metadatos en `models/` para los resultados históricos. El [E4 de blindaje](E4-blindaje.md) contiene la matriz de riesgos y el diseño del backtesting.

## Costo por cliente

**Propuesta comercial:** 499 MXN al mes por negocio. Los escenarios estiman una infraestructura compartida en Ohio durante 730 horas. Se usa un tipo de cambio supuesto de 18 MXN/USD para comparar los escenarios, sin descuentos ni impuestos. La capacidad se eligió para presupuestar; la escala de 100 clientes requiere su propia prueba.

| Negocios | Tareas Fargate | LCU-h del ALB | Subtotal mensual (USD) | Costo por negocio (MXN) | Margen sobre el subtotal por negocio (MXN) |
|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 10 | 94.16 | 1,694.92 | -1,195.92 |
| 10 | 3 | 100 | 95.94 | 172.68 | 326.32 |
| 100 | 6 | 500 | 163.73 | 29.47 | 469.53 |

**Supuestos y tarifas de referencia.** Cada tarea Linux/x86 usa 0.5 vCPU y 1 GiB. Se presupuestan un balanceador con dos IPv4 públicas, una instancia PostgreSQL `db.t4g.micro` Single-AZ con 20 GB estimados de almacenamiento, una llave KMS y tres secretos. Por negocio se estiman 1 GB en S3, 100,000 solicitudes SQS, 1,000 invocaciones Lambda de 0.5 GB durante medio segundo y 0.1 GB de registros ingeridos. El escenario mantiene una sola instancia de PostgreSQL. [Fargate](https://aws.amazon.com/fargate/pricing/) · [Balanceador e IPv4](https://aws.amazon.com/blogs/networking-and-content-delivery/identify-and-optimize-public-ipv4-address-usage-on-aws/) · [RDS PostgreSQL](https://aws.amazon.com/rds/postgresql/pricing/) · [Referencia de almacenamiento RDS](https://aws.amazon.com/blogs/aws/rds-with-ssd-storage/) · [S3, Lambda, SQS y registros](https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/cost.html) · [KMS](https://aws.amazon.com/kms/pricing/) · [Secrets Manager](https://aws.amazon.com/secrets-manager/pricing/)

**Alcance del subtotal.** Quedan por cotizar la conectividad privada elegida, la salida a internet, las copias adicionales, las operaciones de S3 y las llamadas a KMS y Secrets Manager. El escenario de un cliente ya pierde dinero con el subtotal. Antes de presentar un margen definitivo, cargar los supuestos en AWS Pricing Calculator y adjuntar el enlace exportado. Los valores son una estimación presupuestaria y el presupuesto real del proyecto debe contrastarse con Facturación. [AWS Pricing Calculator](https://calculator.aws/)

## Evidencia de ejecución

| Comprobación | Resultado |
|---|---|
| Suite local | 14 pruebas aprobadas. El CSV inválido se rechazó, el válido pasó por la cola y el worker, quedó en SQLite y la primera fecha del pronóstico avanzó un día. |
| Tablero local | RentMetrics y ValoraColima se renderizaron en Streamlit sin excepciones. Compose validó su configuración. |
| Carga HTTP local | Locust ejecutó 50 usuarios, 268 solicitudes y cero fallos en una instancia. p95 global: 4,300 ms. Clasificación: 6,600 ms. [CSV de la prueba](../reports/e3-carga-local.csv). |
| Evaluación del pronóstico | 56 días en ocho ventanas. MAE/RMSE en MXN: ingenuo semanal 10,120.71/12,886.33, SARIMA 10,239.21/12,316.84 y GRU 9,230.96/11,359.37. El tablero sirve SARIMA y la GRU quedó como evaluación comparativa. [Resultados reproducibles](../reports/e4-backtesting.json). |
| Markov | 121 transiciones mensuales observadas. Las 22 salidas desde sin cobro y las 99 desde con cobro conservaron su estado. El modelo estima permanencia en estos datos y tiene evidencia insuficiente para anticipar cambios. [Análisis E4](E4-blindaje.md). |

## Despliegue verificado en AWS (11 de diciembre de 2026)

Cuenta 939762010179, región `us-east-2`. Todo se creó con `terraform/`; PostgreSQL quedó apagado (`crear_base_datos = false`) para cuidar los créditos del plan gratuito.

**URL pública:** https://d1hshx9a7djkbn.cloudfront.net. El tablero responde en `/` y las API en `/api/v1/...` con token.

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Infraestructura base | 41 recursos creados: data lake cifrado con KMS, SQS con DLQ, roles, VPC, grupos de seguridad, CloudTrail, Budgets y Secrets Manager | `terraform_apply_fase1.txt` |
| `terraform destroy` y `apply` | Bucket, colas y roles (16 recursos) destruidos y recreados entre 05:33 y 05:36 UTC, con verificación en la cuenta tras cada paso | `terraform_destroy_y_apply.txt` |
| Servicios | Tablero, ingesta y modelos en ECS Fargate detrás de CloudFront (28 recursos de la fase 2). Worker Lambda conectado a SQS con `ReportBatchItemFailures` | `terraform_apply_fase2.txt` |
| HTTPS y red | `http://` redirige con 301 a `https://`. El ALB no responde si se llama directo; solo acepta tráfico de CloudFront con la cabecera secreta | sección de red en E4 |
| Demo de punta a punta | CSV de 11 filas por `POST /api/v1/upload-csv` (lote `upload_66e202a575`), Lambda, `clean/` y pronóstico: la primera fecha pasó de 2026-10-02 a 2026-10-03 en **22.8 segundos** (límite: 300) | [`reports/e5-demo-aws.json`](../reports/e5-demo-aws.json) |
| DLQ | El primer intento de la demo falló por permisos del worker. Tras 3 intentos el mensaje quedó en `rentmetrics-ingesta-dlq`, como se diseñó. Se corrigió el permiso y se repitió la demo | logs de `/aws/lambda/rentmetrics-worker` |
| Autenticación y cuota | Sin token: 401. Token de cliente en ruta de administración: 403. Ráfaga de 250 peticiones: 178 con 200 y 72 con 429, con `Retry-After: 1` | [`reports/e4-cuota-aws.json`](../reports/e4-cuota-aws.json) |

### Prueba de carga con 50 usuarios en AWS

Locust con 50 usuarios y rampa de 10 por segundo contra la URL de CloudFront. La cuota se subió durante la prueba y después se regresó a 60 por minuto.

| Corrida | Objetivo de CPU | Peticiones | RPS | p95 | Errores | Tareas de modelos |
|---|---:|---:|---:|---:|---:|---|
| 1 (5 min) | 70 % | 5,971 | 20.3 | 3.3 s | 10 (0.17 %, 502) | 1 todo el tiempo |
| 2 (7 min) | 40 % | 11,780 | 28.2 | 3.6 s | 17 (0.14 %, 502) | 1 → 3 a los 3.5 min de carga |

**Análisis.** En la primera corrida la CPU promedio se quedó cerca de 50 % y el escalado no se activó: el umbral de 70 % no correspondía al punto de saturación de una tarea de 0.5 vCPU con un solo proceso de uvicorn. Con el objetivo en 40 %, CloudWatch registró 98 % de CPU durante tres minutos y ECS levantó dos tareas más. Los 502 aparecen en picos de saturación de una sola tarea; para bajarlos se recomienda empezar con 2 tareas mínimas o correr dos procesos de uvicorn por tarea. CSV: [`e5-carga-aws_stats.csv`](../reports/e5-carga-aws_stats.csv), [`e5-carga-aws-tareas.csv`](../reports/e5-carga-aws-tareas.csv) y los de la corrida con 70 %.

### Defectos encontrados al desplegar y corregidos

1. **Permisos de escritura del contenedor.** `/app/clean` pertenecía a root y el usuario `appuser` no podía sincronizar el consolidado (HTTP 500). Se corrigió con `COPY --chown` en los Dockerfile.
2. **Permiso del worker.** El rol solo leía `raw/`; para integrar el lote necesitaba leer el consolidado. Se agregó `s3:GetObject` únicamente sobre `clean/bitacora_diaria_portafolio_clean.csv`.
3. **Colisión de nombres en la API de modelos.** Un import de ValoraColima redefinía `CLEAN_DATA_PATH` y la sincronización escribía la bitácora sobre el CSV de mercado. Se usa la ruta del módulo de pronóstico de forma explícita.
4. **Pendiente:** la Lambda asigna la categoría `Casas` a filas sin `categoria` (por ejemplo, Versa 1). No afecta el pronóstico total, pero conviene completar la categoría desde el catálogo de activos.

### Costo de mantenerlo encendido

Tres tareas Fargate (1.25 vCPU en total), el ALB y CloudFront consumen alrededor de 2 USD diarios de los créditos. El servicio manual anterior `rentmetrics-luis-svc` quedó en 0 tareas, pero su balanceador sigue existiendo. Para apagar la fase 2 sin perder la base: `desplegar_servicios = false` y `terraform apply`.

## Demo y operación

Para el pitch de siete minutos, dedicar un minuto al problema, dos al flujo en vivo, uno a la arquitectura, uno a los resultados del modelo, uno a seguridad y costos y uno al siguiente paso. Usar un CSV anonimizado, mostrar su identificador de lote y comprobar que el dato procesado aparece en el tablero y modifica el pronóstico. Medir el tiempo y guardar una grabación completa de respaldo, además del video de dos minutos para portafolio.

La principal lección operativa es que aceptar un lote y calcular un pronóstico son dos hitos independientes. La demo debe acreditar también la limpieza, la publicación de datos y la actualización del modelo. Al terminar la evaluación, documentar el apagado de los recursos de prueba o quién se hace cargo de continuar la operación.

## Demo local reproducible

1. Ejecutar `docker compose up --build` y abrir el tablero y ambas API.
2. Solicitar `GET /api/v1/pronostico?horizonte_dias=7` en el servicio de modelos y anotar su primera fecha.
3. Enviar un CSV sintético en `POST /api/v1/upload-csv`, con una fecha un día posterior a la última observada y un activo del portafolio. El mínimo de columnas es `fecha,producto,unidades,precio_unitario`. Si se proporciona `total`, debe coincidir con unidades por precio.
4. Esperar a que el worker procese la cola. Comprobar que la operación aparece en los registros de la API y recargar el tablero. Consultar de nuevo el pronóstico y comprobar que su primera fecha avanzó un día.
5. Reproducir la verificación automatizada con `python -m pytest -q tests/test_flujo_local.py`. La prueba usa archivos y datos temporales, prueba también el rechazo de un total inválido y conserva intacto el histórico del repositorio.

Compose activa `MODELOS_ACTUALIZAR_BITACORA=1`. La API de modelos recalcula el ajuste SARIMA al detectar una versión nueva del CSV consolidado. SQLite y el directorio de la cola se comparten entre ingesta y worker. El tablero vuelve a cargar el CSV consolidado al detectar el cambio en su siguiente ejecución.


## Despliegue completo en AWS con Terraform

Toda la infraestructura vive en `terraform/` (región `us-east-2`). El despliegue va en dos fases para que la prueba de `destroy` y `apply` sobre bucket, cola y roles no dependa de las imágenes.

| Archivo | Crea |
|---|---|
| `main.tf` | Bucket `raw/` y `clean/` con versionado, bloqueo público y TLS obligatorio; SQS con DLQ (3 intentos); roles de ingesta y worker de mínimo privilegio |
| `seguridad.tf` | Llave KMS con rotación, secreto de tokens, CloudTrail multirregión y alerta de AWS Budgets |
| `red.tf` | VPC, subredes públicas y privadas, endpoint gratuito de S3 y grupos de seguridad |
| `base_datos.tf` | PostgreSQL 16 `db.t4g.micro` privado, cifrado y con TLS obligatorio |
| `lambda.tf` | Worker Lambda (imagen de `docker/Dockerfile.lambda`) disparado por SQS con `ReportBatchItemFailures` |
| `servicios.tf` | ECS Fargate para tablero, ingesta y modelos, ALB, autoescalado de modelos (1 a 3 tareas, CPU 70 %) y CloudFront con HTTPS |

**Fase 1: base, seguridad y base de datos.**

```bash
aws login
cd terraform
cp terraform.tfvars.example terraform.tfvars   # correos de ambos integrantes para la alerta
terraform init
terraform apply
aws secretsmanager put-secret-value --secret-id rentmetrics/api-tokens \
  --secret-string '{"RENTMETRICS_API_TOKEN":"<token-cliente>","RENTMETRICS_ADMIN_TOKEN":"<token-admin>"}'
```

Cada integrante debe confirmar el correo de suscripción que envía AWS Budgets.

**Fase 2: imágenes y servicios.** Crear un repositorio de ECR por imagen, construir y subir:

```bash
REG=<cuenta>.dkr.ecr.us-east-2.amazonaws.com
aws ecr get-login-password --region us-east-2 | docker login --username AWS --password-stdin $REG
for s in tablero ingesta modelos lambda; do
  aws ecr create-repository --repository-name rentmetrics-$s --image-scanning-configuration scanOnPush=true || true
  docker build -f docker/Dockerfile.$s -t $REG/rentmetrics-$s:v1 . && docker push $REG/rentmetrics-$s:v1
done
```

Lambda exige la imagen en formato Docker v2. Si `docker push` sube un índice OCI, construir con `docker buildx build --provenance=false --platform linux/amd64`. Después, en `terraform.tfvars`, poner `desplegar_servicios = true` y las cuatro URIs (la de Lambda apunta a `rentmetrics-lambda`), y ejecutar `terraform apply`. La salida `url_publica_https` es la URL del Demo Day. El servicio manual `rentmetrics-luis-svc` queda reemplazado; al terminar, borrarlo para no pagar dos balanceadores.

**Prueba de punta a punta (meta: menos de 5 minutos).**

```bash
URL=$(terraform output -raw url_publica_https)
curl -s -H "Authorization: Bearer <token-cliente>" "$URL/api/v1/pronostico?horizonte_dias=7"   # anotar la primera fecha
curl -s -H "Authorization: Bearer <token-cliente>" -F "file=@lote.csv" "$URL/api/v1/upload-csv"  # anotar batch_id
aws logs tail /aws/lambda/rentmetrics-worker --since 5m
```

El CSV lleva una fecha posterior a la última observada y un inmueble del portafolio. La Lambda limpia el lote, lo escribe en `clean/` y lo integra al consolidado con escritura condicional. Las API de modelos y el tablero detectan el ETag nuevo en menos de 20 segundos y recalculan. Repetir la consulta del pronóstico y comprobar que la primera fecha avanzó.

**Prueba de carga con escalado observado.**

```bash
locust -f tests/load/locustfile.py --headless -u 50 -r 10 --run-time 5m --host "$URL" --csv reports/e5-carga-aws
aws ecs describe-services --cluster rentmetrics-cluster --services rentmetrics-modelos --query "services[0].[desiredCount,runningCount]"
```

Antes de la prueba, exportar `RENTMETRICS_API_TOKEN` y subir temporalmente `peticiones_por_minuto` en `terraform.tfvars` (por ejemplo a 100000): con un solo token, la cuota de 60 por minuto devolvería 429 a casi todas las peticiones. Registrar p95, errores y el máximo de tareas durante la prueba, y regresar la cuota a 60 al terminar.

**Infraestructura como código y apagado.** `terraform destroy` seguido de `terraform apply` demuestra la recreación. Al cierre de la evaluación, `terraform destroy` y una captura de la salida son la evidencia de apagado responsable.

**Costos que no son de capa gratuita.** La llave KMS cuesta cerca de 1 USD al mes y cada secreto 0.40 USD al mes. Los eventos de datos de CloudTrail cuestan 0.10 USD por cada 100,000. Fargate y el ALB se cobran por hora. Con la fase 1 sola, el gasto esperado queda por debajo del umbral de 1 USD de la alerta salvo por la llave y los secretos; para mantenerse en 0, aplicar la fase 2 solo para la demo y destruirla después.

## Evidencias pendientes de anexar

Ya están: infraestructura en AWS, destroy y apply, demo de punta a punta, prueba de carga con escalado, controles de API, CI de seguridad y documentos. Falta:

- Captura de la alerta de AWS Budgets y de MFA en la cuenta raíz (consola).
- PostgreSQL en RDS encendido para la demo final (`crear_base_datos = true`).
- Enlace exportado de AWS Pricing Calculator para 1, 10 y 100 negocios.
- Video de 2 minutos y grabación de respaldo de la demo.
- Commits del segundo integrante y lista de integrantes acorde con el máximo de dos.
- Etiquetas `e4` y `e5` después del merge, y `terraform destroy` al cierre.

## Declaración de uso de IA generativa

Asistentes de código (Antigravity/Gemini y Claude Code) para redactar la infraestructura Terraform completa, el flujo de CI de seguridad, la sincronización de `clean/` en S3 y este documento. Las cifras de costos y backtesting salen de los reportes en `reports/`. Lo que no se pueda explicar en la defensa no cuenta como trabajo del equipo.
