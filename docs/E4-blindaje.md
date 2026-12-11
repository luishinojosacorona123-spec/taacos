# E4 · Blindaje de RentMetrics

## Responsabilidad compartida

| Componente | AWS | Equipo |
|---|---|---|
| S3 y KMS | Infraestructura del servicio y operación de KMS | Política del bucket, control de llaves, cifrado y retención |
| SQS y Lambda | Disponibilidad de la cola y del entorno de ejecución | Permisos, asignación de eventos, reintentos, DLQ y código |
| Plataforma de contenedores | Infraestructura del servicio administrado | Imágenes, versión, puertos, endpoints, autenticación y monitoreo |
| PostgreSQL administrado | Infraestructura y mantenimiento del servicio según su configuración | Subredes, cuentas, secretos, permisos SQL y recuperación |
| IAM y CloudTrail | Servicios de identidad y registro | MFA, mínimo privilegio, configuración de registros y revisión |
| Modelos y datos | Infraestructura de ejecución | Consentimiento, anonimización, validación temporal y calidad |

## Matriz de riesgos

Probabilidad e impacto son estimaciones cualitativas para el piloto.

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Envenenamiento por cargas inválidas | Alta | Alto | Validar esquema, cantidad entera positiva, precio finito y consistencia del total antes de encolar |
| Fuga de datos durante el entrenamiento | Media | Alto | Usar identificadores anonimizados y limitar acceso a los datos de entrenamiento por rol |
| Deriva de ingresos | Alta | Alto | Monitorear MAE semanal y comparar contra el ingenuo; revisar al superar el error histórico cuatro semanas |
| Abuso del endpoint de inferencia | Media | Alto | Autenticar a cada cliente y aplicar cuota por identidad en la entrada del servicio |
| Acceso público a archivos | Media | Alto | Bloquear acceso público en S3, exigir TLS y acotar roles por prefijo |
| Entrega duplicada desde SQS | Alta | Medio | Usar clave estable por lote y probar reentregas antes de habilitar consumo en producción |
| Indisponibilidad del modelo | Media | Alto | Alarmar por errores y conservar una versión anterior para recuperación |
| Gasto inesperado | Media | Alto | Configurar AWS Budgets y revisar recursos, consumo y retención al cierre de cada despliegue |
| Fuga de credenciales en commits | Media | Alto | Guardar secretos en el gestor del proveedor, escanear historial y rotar cualquier credencial expuesta |

## Cambios de código verificables

- La API comparte las reglas de validación entre JSON y CSV; una fila inválida se rechaza antes de publicarse en la cola.
- La ingesta sube el archivo a S3 si se configura el bucket y envía el bucket y la clave al consumidor.
- Lambda descarga exactamente el objeto indicado por el evento y escribe una salida estable por lote en la zona limpia. Los fallos de SQS con identificador se devuelven como fallos parciales. El mapeo de eventos de AWS debe habilitar `ReportBatchItemFailures`.
- La selección de SQS usa la URL de la cola; el SDK puede resolver credenciales mediante el rol de ejecución.
- El tablero consulta la API cuando se configura `MODELOS_API_URL`.

## Evaluación del pronóstico

Ejecutar `python -m scripts.evaluar_pronostico_e4` desde la raíz. Usa ocho ventanas sucesivas de siete días, con 210 días anteriores por ajuste, y calcula MAE y RMSE sobre los mismos 56 días para SARIMA y el ingenuo semanal. El resultado requiere un entorno con Statsmodels funcional. Con PyTorch instalado, agregar `--gru` al mismo comando entrena una GRU por ventana con 28 días de entrada y predice los siete siguientes. La normalización se ajusta solo con datos de cada ventana de entrenamiento y las tres alternativas se comparan en los mismos 56 días.

## Cadena de Markov del ciclo de vida de cobranza

`python -m scripts.estimar_markov_e4` clasifica cada semana de cada inmueble con la bitácora diaria limpia y estima la matriz de transición por máxima verosimilitud. Guarda el resultado en [`reports/e4-markov.json`](../reports/e4-markov.json). Las pruebas están en `tests/test_markov.py`.

| Estado | Regla semanal |
|---|---|
| `nuevo` | El inmueble aún no tiene 8 semanas de historial para compararse |
| `al_corriente` | Cobro de la semana ≥ 90 % de su mediana de las 8 semanas previas |
| `en_riesgo` | Cobro entre 75 % y 90 % de esa referencia |
| `moroso` | Cobro < 75 % de la referencia |

La referencia es propia de cada inmueble: un terreno caro y un vehículo barato se miden contra su propio comportamiento. Con 11 inmuebles y 90 semanas completas se observaron 979 transiciones.

**Matriz de transición estimada** (fila = estado actual, columna = estado la semana siguiente):

| Desde / hacia | nuevo | al_corriente | en_riesgo | moroso | Transiciones |
|---|---:|---:|---:|---:|---:|
| nuevo | 0.875 | 0.114 | 0.011 | 0.000 | 88 |
| al_corriente | 0.000 | 0.835 | 0.164 | 0.001 | 737 |
| en_riesgo | 0.000 | 0.804 | 0.162 | 0.034 | 148 |
| moroso | 0.000 | 0.333 | 0.667 | 0.000 | 6 |

**Predicción a n pasos.** En la última semana, 9 inmuebles (81.8 %) están al corriente y 2 (18.2 %) en riesgo. Al multiplicar esa distribución por la matriz a 4 y 12 semanas se obtiene 82.6 % al corriente, 16.7 % en riesgo y 0.7 % moroso. Esa distribución ya es la estacionaria: la cadena converge en menos de un mes.

**Lectura para el negocio.**
- Una semana en riesgo se recupera el 80 % de las veces a la siguiente. Una sola semana baja no amerita llamada de cobranza.
- Desde *en riesgo* hay 3.4 % de probabilidad de caer en *moroso*, 24 veces más que desde *al corriente* (0.14 %). Dos semanas seguidas en riesgo son la señal para activar el recordatorio preventivo.
- La fila *moroso* tiene solo 6 observaciones; su estimación es inestable y se debe recalcular con más datos.

**Limitación.** La bitácora es sintética (generador del kit) y mide cobros por inmueble, no eventos de contrato por inquilino. Con el historial real de pagos anonimizado del cliente, la misma función estima el ciclo de vida por inquilino sin cambios de código.

## Resultados locales del backtesting

Ocho ventanas semanales del 6 de agosto al 30 de septiembre de 2026, con 56 días evaluados. Los ocho ajustes SARIMA convergieron.

| Modelo | MAE (MXN) | RMSE (MXN) |
|---|---:|---:|
| Ingenuo semanal | 10,120.71 | 12,886.33 |
| SARIMA | 10,239.21 | 12,316.84 |
| GRU | 9,230.96 | 11,359.37 |

La GRU redujo un 8.8 % el MAE y un 11.8 % el RMSE frente al ingenuo. SARIMA redujo el RMSE y aumentó ligeramente el MAE. Estos resultados corresponden a la bitácora sintética, con un horizonte de siete días. Para decidir un cambio de modelo en producción se necesitan pruebas con datos operativos y horizontes representativos.

[Resultados completos de la ejecución](../reports/e4-backtesting.json).

## Protección de las API y cifrado S3

Activar `RENTMETRICS_REQUIRE_API_AUTH=1` en ambas API e inyectar desde el gestor de secretos valores distintos en `RENTMETRICS_API_TOKEN` y `RENTMETRICS_ADMIN_TOKEN`. El tablero requiere únicamente el token de cliente. El token administrativo protege el entrenamiento, la importación de datos y el disparo manual del worker. `RENTMETRICS_REQUESTS_PER_MINUTE` aplica una cuota por credencial y proceso. Para una cuota común entre réplicas se requiere una puerta de enlace con un contador compartido.

En producción, suministrar `datalake_kms_key_arn` en Terraform. La llave debe existir en la misma región y autorizar a los roles que escriben o leen objetos. El cambio del cifrado por defecto cubre cargas nuevas. La política del bucket rechaza solicitudes sin transporte seguro cuando el principal no es un servicio de AWS. Verificar los objetos existentes y registrar la evidencia del plan, de la aplicación y del cifrado efectivo.

[AWS S3 y el cifrado SSE-KMS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

## Auditoría de código

Comparación entre el commit base `0e73341` y el código de este cambio. Las comprobaciones locales se indican en la última columna. La auditoría de la cuenta aún requiere verificar la configuración activa, los registros de CloudTrail y el escaneo de imágenes e historial.

| Hallazgo | Antes | Corrección y evidencia |
|---|---|---|
| API sin autenticación | Las rutas de aplicación aceptaban solicitudes sin credencial. | El middleware devuelve 401 con autenticación habilitada. Comprobación local con solicitud sin token. |
| Operación administrativa abierta | Las rutas de entrenamiento, importación y disparo manual no distinguían roles. | El middleware exige el rol administrativo. Comprobación local de 403 para cliente y 200 para administrador. |
| Solicitudes sin cuota | Las API carecían de contador. | Se agregó un límite por credencial y proceso. Comprobación local de 429 y cabecera `Retry-After`. |
| Evento S3 desvinculado del archivo | Lambda intentaba usar una ruta local y podía terminar limpiando el archivo de ejemplo. | El evento identifica el bucket y el objeto exactos. Dos pruebas ejercitan la descarga, la publicación en `clean/` y el reporte de fallos parciales a SQS con S3 simulado. |
| Lote CSV sin reglas por fila | La carga comprobaba que el CSV se pudiera leer. | La carga ahora aplica el mismo modelo de datos que JSON, con verificación del total. El flujo automatizado local verifica HTTP 422 para un total inconsistente y HTTP 202, persistencia en SQLite y actualización del pronóstico para un CSV válido. |
| Transporte S3 sin política explícita | El Terraform inicial no imponía un rechazo para acceso al bucket por HTTP. | La política `datalake_tls` deniega solicitudes no seguras de clientes. |
| Credenciales en manifiestos de Kubernetes | `k8s/secret.yaml` y `k8s/configmap.yaml` traían llaves de AWS de ejemplo y una clave JWT en texto plano. | Se borraron del repositorio. `k8s/secret.example.env` solo tiene marcadores y `k8s/secret.env` está en `.gitignore`. En AWS no se usan llaves: cada tarea asume su rol. Las llaves eran los valores públicos de ejemplo de la documentación de AWS, así que no hubo que rotar nada. La clave JWT de ejemplo no se usa en el código. |
| El tablero exigía llaves de acceso para leer S3 | `taacos.py` solo leía S3 con `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` en variables. | Usa la cadena estándar de boto3 y en ECS lee `clean/` con el rol `lectura-clean` (solo `s3:GetObject` en `clean/*`). |
| Sin red privada ni cortafuegos | No había VPC ni grupos de seguridad en el código. Según la revisión de E5, el ALB escuchaba HTTP/80 abierto a internet. | `terraform/red.tf` crea la VPC, subredes públicas y privadas, y tres grupos de seguridad: ALB solo desde CloudFront, tareas solo desde el ALB y PostgreSQL solo desde las tareas. Ningún grupo abre el puerto 22. El grupo por defecto queda sin reglas. |
| Sin cifrado con KMS ni gestor de secretos | El bucket usaba AES256 y la contraseña de la base viajaba en `DATABASE_URL`. | Una llave KMS propia con rotación cifra S3, RDS, los secretos y CloudTrail. RDS genera la contraseña y la guarda en Secrets Manager; ECS la inyecta como `DB_PASSWORD`. La conexión exige TLS (`sslmode=require` y `rds.force_ssl=1`). |
| Sin bitácora de auditoría ni alerta de presupuesto en código | La revisión de E5 no encontró trails ni presupuestos. | `terraform/seguridad.tf` crea un trail multirregión con validación de integridad y eventos de datos del data lake, y un presupuesto con avisos al 50, 80 y 100 %. |

Las primeras filas se comprobaron con pruebas locales. Las de red, KMS, CloudTrail y presupuesto se comprobaron en AWS el 11 de diciembre de 2026:

| Control en AWS | Resultado |
|---|---|
| Cifrado del data lake | `aws:kms` con la llave `alias/rentmetrics-datos`, rotación activa |
| Acceso público a S3 | Bloqueado en las cuatro opciones |
| CloudTrail | `rentmetrics-auditoria` registrando, sin errores de entrega |
| Presupuesto | `rentmetrics-presupuesto-mensual` de 1 USD |
| HTTPS | https://d1hshx9a7djkbn.cloudfront.net: `http://` responde 301 hacia `https://` |
| ALB | Sin respuesta al llamarlo directo; solo acepta CloudFront |
| API | 401 sin token, 403 con token de cliente en ruta de administración, 429 con `Retry-After` al superar la cuota ([evidencia](../reports/e4-cuota-aws.json)) |
| Trivy y gitleaks | gitleaks: 0 secretos en el historial. Trivy: sin CRITICAL; vulnerabilidades HIGH con corrección disponible en las imágenes base, pendientes de actualizar |

## Red y cortafuegos

| Recurso | Expuesto a internet | Regla |
|---|---|---|
| CloudFront | Sí, 443 (TLS) | Redirige HTTP a HTTPS. Agrega una cabecera secreta hacia el origen. |
| ALB | Solo prefijos de CloudFront, puerto 80 | Sin la cabecera `X-Origen-Verificado` responde 403. |
| Tareas ECS | No | Puertos 8000–8501 solo desde el grupo del ALB. |
| PostgreSQL (RDS) | No: subred privada, `publicly_accessible = false` | 5432 solo desde el grupo de las tareas. |
| SSH | Cerrado | Ningún grupo abre el 22; no hay máquinas virtuales. |

**Decisión de costo.** No hay NAT Gateway (unos 32 USD al mes). Las tareas viven en subredes públicas con IP pública para descargar imágenes de ECR, pero su grupo de seguridad rechaza toda entrada que no venga del ALB. El tramo de CloudFront al ALB usa HTTP dentro de la red de AWS porque el proyecto no tiene dominio propio para emitir un certificado de ACM. Con un dominio, se agrega un listener 443 en el ALB y el origen pasa a `https-only`.

## Cifrado y secretos

- **En reposo:** S3 (data lake y bitácoras), RDS y Secrets Manager con la llave `alias/rentmetrics-datos`, con rotación anual. SQS usa el cifrado administrado por SQS.
- **En tránsito:** CloudFront exige HTTPS. El bucket rechaza solicitudes sin TLS y PostgreSQL exige SSL.
- **Secretos:** `rentmetrics/api-tokens` guarda `RENTMETRICS_API_TOKEN` y `RENTMETRICS_ADMIN_TOKEN`; su valor se carga con la CLI y nunca pasa por el repositorio. RDS genera y guarda la contraseña de la base.

## Auditoría continua

`.github/workflows/seguridad.yml` corre en cada push:

1. **gitleaks** sobre todo el historial de Git, con reporte JSON.
2. **Trivy** sobre las cinco imágenes: vulnerabilidades HIGH y CRITICAL, y secretos.
3. **Checkov** sobre `terraform/` y `k8s/`.
4. `terraform fmt` y `terraform validate`.
5. Toda la suite de `pytest`.

Los reportes quedan como artefactos de cada ejecución en GitHub Actions. Para la evidencia de antes y después: descargar los artefactos de la primera ejecución, corregir y anexar los de la ejecución posterior. `.gitleaks.toml` solo excluye los valores públicos de ejemplo de la documentación de AWS.

**Comprobación en la cuenta tras `terraform apply`:**

```bash
aws cloudtrail get-trail-status --name rentmetrics-auditoria
aws budgets describe-budgets --account-id <cuenta>
aws rds describe-db-instances --db-instance-identifier rentmetrics-db --query "DBInstances[0].[PubliclyAccessible,StorageEncrypted,KmsKeyId]"
aws s3api get-bucket-encryption --bucket rentmetrics-datalake-prod-2026
aws ec2 describe-security-groups --filters Name=group-name,Values=rentmetrics-* --query "SecurityGroups[].[GroupName,IpPermissions]"
```

## Declaración de uso de IA generativa

Asistentes de código (Antigravity/Gemini y Claude Code) para redactar la infraestructura de red, KMS, RDS, CloudTrail, Budgets, ECS y CloudFront, el flujo de CI de seguridad y la cadena de Markov semanal, y para revisar este documento. El equipo revisó cada recurso y debe poder explicar en la defensa las reglas de los grupos de seguridad, la elección de estados de Markov y las limitaciones descritas.
