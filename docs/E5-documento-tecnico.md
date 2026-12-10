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

## Estado observado en AWS

Consultas de solo lectura del 10 de diciembre de 2026 en la cuenta terminada en 0179. La revisión se concentra en Ohio (`us-east-2`), región del servicio encontrado, y Virginia (`us-east-1`), región que aparece en la configuración del repositorio.

| Evidencia | Resultado observado |
|---|---|
| Despliegue (ECS) | `rentmetrics-luis-svc` estaba `ACTIVE` en el clúster `rentmetrics-luis-cluster`, con 2 tareas deseadas y 2 en ejecución. El despliegue primario `rentmetrics-luis:17` estaba `COMPLETED`. La revisión configura un contenedor en el puerto 8080, con 0.5 vCPU y 1 GiB. |
| Entrada y salud (ALB) | `rentmetrics-luis-alb` estaba activo y expuesto a internet. La consulta devolvió un listener **HTTP/80** y dos destinos `healthy` en el grupo consultado. El despliegue observado tiene pendiente la entrada HTTPS/443 requerida por la rúbrica. |
| Ingesta, datos y worker | En Ohio la consulta filtrada no devolvió colas, funciones Lambda ni instancias RDS con el prefijo o nombre buscado. El listado de S3 no devolvió nombres con `taacos` o `rentmetrics`. En Virginia una política de la organización denegó las consultas a ECS, SQS, Lambda y RDS. Queda pendiente acreditar un recorrido desde la API hasta PostgreSQL y el pronóstico público. |
| Presupuesto y auditoría | AWS Budgets no devolvió presupuestos en la consulta de la cuenta. La lectura de CloudTrail en Ohio devolvió una lista vacía de trails. Faltan las evidencias de la alerta presupuestal, del cifrado en operación, de los registros de auditoría y de los escaneos. |

Fuentes de la comprobación: `sts get-caller-identity`, `ecs describe-services`, `ecs describe-task-definition`, `elbv2 describe-listeners`, `elbv2 describe-target-health`, inventarios filtrados de S3/SQS/Lambda/RDS, `budgets describe-budgets` y `cloudtrail describe-trails`. La salud del balanceador acredita que sus destinos responden. La prueba funcional de producción requiere cargar una transacción sintética y comprobar su efecto en el tablero.

### Prueba pública de aceptación

El 10 de diciembre se consultaron el tablero y las rutas previstas de API en el balanceador del servicio activo.

| Comprobación | Resultado | Lectura |
|---|---|---|
| `GET /` | HTTP 200 y `text/html` | El balanceador sirve la página pública. |
| `GET /_stcore/health` | HTTP 200 y cuerpo `ok` | Streamlit responde. |
| `GET /openapi.json`, `GET /api/v1/upload-csv` y `GET /api/v1/pronostico?horizonte_dias=7` | HTTP 200, `text/html` y el mismo SHA-256 de cuerpo que `GET /` | Esas consultas reciben la página de Streamlit. La respuesta JSON requerida para validar la API quedó sin acreditar. |
| Salud por HTTPS/443 | Tiempo de espera agotado. El inventario solo devolvió HTTP/80. | La entrada TLS está pendiente. No se encontró un certificado ACM emitido en Ohio. |

[Registro de las respuestas públicas y sus huellas](../reports/e5-aws-verificacion.json).

**Resultado:** disponibilidad HTTP del tablero confirmada. La prueba de punta a punta en AWS quedó bloqueada antes de cargar el CSV. El servicio inspeccionado ejecuta un solo tipo de contenedor de tablero, con IP pública asignada a las tareas. AWS no devolvió colas SQS, funciones Lambda ni instancias RDS en el inventario de Ohio. Se requiere habilitar la ruta de ingesta y modelos y acreditar S3, SQS, worker y PostgreSQL antes de enviar datos de prueba.

El presupuesto de la entrega es 0 MXN. Con el inventario observado, el cierre requiere un entorno autorizado con créditos o capacidad existente para PostgreSQL y los servicios de apoyo, y un nombre DNS validado o certificado emitido para HTTPS en el balanceador. La consulta de presupuesto no devolvió una alerta activa. Esta revisión conserva la configuración de AWS inspeccionada.

Una vez habilitado el despliegue, la validación debe registrar un CSV sintético nuevo, su identificador de lote, el objeto `raw/`, el mensaje procesado, el objeto `clean/`, la fila en PostgreSQL y el pronóstico antes y después. Medir desde la respuesta de ingesta hasta la actualización visible y compararlo con el límite de cinco minutos.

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


## Evidencias pendientes de anexar

- Captura de AWS Budgets, listado de integrantes y evidencias de contribución, con la aclaración del máximo de dos integrantes de la rúbrica.
- Recorrido en producción con CSV sintético y medición menor a cinco minutos. Prueba de 50 usuarios con réplicas observadas y evidencia de recreación con Terraform.
- Evidencia en producción de HTTPS/443, base privada, KMS, gestión de secretos, autenticación, cuota, CloudTrail y escaneos.
- Enlace exportado de AWS Pricing Calculator para los tres escenarios, demostración en vivo, grabación de respaldo y video de portafolio de dos minutos. Registrar el apagado o la decisión del equipo de continuar operando.
- Etiquetas `e4` y `e5` una vez cerradas las entregas.
