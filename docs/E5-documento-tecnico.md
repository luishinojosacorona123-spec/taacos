# E5 · Documento técnico de RentMetrics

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

Propuesta comercial para evaluar con el cliente: **499 MXN al mes por negocio**. Para cada escenario, registrar en AWS Pricing Calculator la región y el uso esperado de cómputo, almacenamiento, mensajes, base de datos, transferencia, registros y llaves. Convertir el costo mensual a MXN con un tipo de cambio fechado.

| Negocios | Ingreso mensual propuesto | Costo de nube por cliente | Margen mensual por cliente |
|---|---:|---:|---:|
| 1 | 499 MXN | Costo mensual del escenario ÷ 1 | 499 menos el costo por cliente |
| 10 | 4,990 MXN | Costo mensual del escenario ÷ 10 | 499 menos el costo por cliente |
| 100 | 49,900 MXN | Costo mensual del escenario ÷ 100 | 499 menos el costo por cliente |

Las cotizaciones de la calculadora y el margen numérico requieren la topología desplegada y los supuestos de uso confirmados.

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
