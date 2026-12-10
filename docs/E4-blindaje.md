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

## Cadena de Markov de cobranza

`python -m scripts.estimar_markov_e4` estima transiciones mensuales consecutivas por inmueble entre los estados sin cobro y con cobro. El portafolio produce 121 transiciones: 22 permanencias sin cobro y 99 permanencias con cobro. La matriz estimada es la identidad. A tres meses, el estimador mantiene el estado inicial con probabilidad 1 en esta muestra. La ausencia de cambios observados limita su uso para pronosticar recuperación de cobros o deterioro de cartera. Los estados representan cobros del inmueble; para estimar el ciclo de vida de un inquilino se requieren eventos de contratos y mora por inquilino anonimizado.

Para cerrar E4 en producción queda acreditar los controles de red, KMS, secretos, autenticación, cuotas y auditoría en el entorno desplegado.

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
| Transporte S3 sin política explícita | El Terraform inicial no imponía un rechazo para acceso al bucket por HTTP. | La política `datalake_tls` deniega solicitudes no seguras de clientes. Falta aplicar y acreditar el control en AWS. |
