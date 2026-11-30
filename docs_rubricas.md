# Page 8

8 ===
5. Entregables: seis misiones, un producto
Cada entregable agrega una capa al mismo producto. Nada se tira: el dashboard de E1 es la
cara del producto hasta el Demo Day, y cada etapa le conecta algo nuevo por detrás. Para
cada misión explicamos qué van a construir, por qué importa, la teoría que necesitan
dominar y cómo saben que está terminada.
E0 · Propuesta: encuentra el problema que vale dinero
Entrega:  Oct 16, 2026  · Formato: documento de 3 a 5 páginas en el repositorio ( docs/E0-
propuesta.md ).
Por qué: un modelo sin una pregunta de negocio detrás es un ejercicio de clase. Aquí
definen para quién trabajan y qué decisión le van a ayudar a tomar. Todo lo técnico
que sigue se justifica con esta página.
Qué entregan:
Semana Fechas Qué pasa
6 17 al 20 de noviembre (lunes 16
inhábil)
Martes 17: entrega de E3. Arranca E4:
seguridad y validación de modelos
7 23 al 27 de noviembre E4: red, cifrado, auditoría, backtesting, LSTM
y Markov
8 30 de noviembre al 4 de
diciembre
Lunes 30: entrega de E4 y sorteo del orden.
Miércoles 2: Demo Day. Viernes 4:
documento final
ruta de entregables · E0 a E5
Proyecto Integrador
Page 8 of 25



# Page 9

9 ===
✓  Terminado cuando: cualquier persona lee la propuesta y entiende en un minuto quién
es el cliente, qué le duele y qué número le van a dar.
E1 · Dashboard empresarial: los datos cuentan su historia
Entrega:  Oct 19, 2026  · Cubre: Analítica unidad 2 (temas 2.1 a 2.8) y Nube tema 2.4
(almacenamiento en nube).
Por qué: el dashboard es lo primero que el dueño ve y lo que decide si confía en
ustedes. Cuando un negocio ve por primera vez sus propias ventas convertidas en
decisiones, el producto se vende solo. Por eso es la primera entrega técnica: a partir
de aquí, todo lo que construyan alimenta este tablero.
Qué construyen en analítica:
Lean Canvas con sus 9 bloques: problema, segmento de clientes, propuesta de valor,
solución, canales, fuentes de ingreso, estructura de costos, métricas clave y ventaja
injusta.
Una entrevista de al menos 15 minutos con un dueño o encargado del giro elegido: sus
5 preguntas, las respuestas y lo que aprendieron.
La cadena de preguntas: pregunta de negocio → pregunta analítica → variable a
predecir. Ejemplo: ¿cuánto refresco pido el lunes? → ¿cuántas unidades se venderán
por día la próxima semana? → unidades_vendidas  diarias por producto.
Inventario de datos: fuente, columnas, periodo y volumen. Mínimo 12 meses de datos
diarios o 5,000 registros.
Cuenta de nube con alerta de presupuesto activa (captura) y repositorio en GitHub
con ambos integrantes.
Datos limpios. Apliquen lo de la unidad 1 a su conjunto de datos: duplicados, valores
faltantes, tipos de dato, valores atípicos y errores lógicos. Reporten cuántos registros
corrigieron de cada tipo.
Encabezado de indicadores (KPI): ventas del periodo, ticket promedio, producto
estrella y variación contra la semana anterior.
Seis visualizaciones como mínimo. Son obligatorias: líneas (tendencia de ventas),
histograma (distribución del ticket), mapa de calor (ventas por día y hora, o
correlaciones), dispersión (relación entre dos variables) y análisis espectral. La sexta la
eligen entre barras, circular o burbujas.
Análisis espectral con FFT sobre las ventas diarias: identifiquen los ciclos dominantes
(semanal, quincenal, mensual) y expliquen qué significan para el negocio. En México el
pico de quincena suele aparecer; demuéstrenlo con sus datos.
Proyecto Integrador
Page 9 of 25



# Page 10

10 ===
Qué construyen en la nube:
Herramienta recomendada: Streamlit, porque es Python puro y en E3 se convierte en un
contenedor dentro de su nube. Looker Studio o Power BI son válidos si leen de su
almacenamiento en la nube.
Teoría que necesitan dominar:
✓  Terminado cuando: el dueño del negocio abre el tablero y en 30 segundos sabe cuál es
su mejor día, su producto estrella y si la quincena le cambia las ventas.
E2 · Cimientos en la nube: los datos viajan solos
Entrega:  Nov 3, 2026  (el lunes 2 es inhábil) · Cubre: Nube unidad 2 (temas 2.1 a 2.5) y
Analítica unidad 3 (temas 3.1 y 3.2).
Cada gráfica responde una pregunta escrita en su título. No Ventas por día, sino Los
sábados venden 40% más que los martes.
Tres recomendaciones de negocio que salen del tablero, escritas para el dueño y no
para un ingeniero.
Almacenamiento de objetos con dos zonas: raw/  (datos tal como llegaron) y clean/
(datos depurados).
El dashboard lee sus datos de clean/  en la nube, no de un archivo en su
computadora.
Acceso seguro desde el día uno: un usuario por integrante, nada se opera con la
cuenta raíz y la alerta de presupuesto está activa.
Analítica (unidad 2) Nube (tema 2.4)
Elegir la gráfica por la pregunta: tendencia,
distribución, relación, composición o
comparación
Almacenamiento de objetos, bloques y
archivos: cuándo usar cada uno
Histograma: forma de la distribución, sesgo,
número de bins (regla de Sturges)
Buckets, prefijos y convenciones de
nombres para un data lake
Mapa de calor: matrices de correlación
(Pearson) y tablas cruzadas
Data lake vs. data warehouse
Transformada de Fourier: pasar de tiempo a
frecuencia, periodograma, periodo =
1/frecuencia
Credenciales de acceso programático: por
qué nunca se suben al repositorio
Proyecto Integrador
Page 10 of 25



# Page 11

11 ===
Por qué: en E1 ustedes cargaron los datos a mano. Un negocio real genera ventas
todos los días y nadie va a limpiar un CSV cada mañana. Aquí construyen la tubería
que lleva los datos del negocio al tablero sin que nadie toque nada. El 80% del trabajo
real con datos es moverlos, guardarlos y limpiarlos bien; si estos cimientos fallan,
ningún modelo sirve.
Qué construyen en la nube:
Qué construyen en analítica:
Teoría que necesitan dominar:
Diagrama de arquitectura de su sistema, adaptado de la arquitectura de referencia
(sección 3).
Base de datos administrada (PostgreSQL recomendado; NoSQL si lo justifican) junto
al data lake que ya tienen desde E1.
Microservicio de ingesta (FastAPI recomendado) corriendo en una máquina virtual.
Recibe registros por POST  o un CSV, lo guarda en raw/  y publica un mensaje en la cola.
Middleware de mensajes: una cola administrada (SQS, Service Bus o Pub/Sub) o
RabbitMQ. Un worker consume cada mensaje, ejecuta la limpieza y escribe en clean/
y en la base de datos.
Identidad y acceso: el worker usa un rol de servicio con permiso mínimo (lee raw/ ,
escribe clean/  y nada más). MFA activo en la cuenta raíz.
Limpieza automatizada: el código de limpieza de E1 se convierte en un módulo con
pruebas que corre dentro del worker.
Serie de tiempo: descomposición en tendencia, estacionalidad y residuo; prueba de
estacionariedad (Dickey-Fuller aumentada); gráficas ACF y PACF interpretadas.
Regresión lineal por mínimos cuadrados implementada a mano con NumPy (ecuación
normal) y comparada contra scikit-learn. Reporten MSE, RMSE, MAE y R² y analicen los
residuos.
Tablero v2: agrega la línea de tendencia de la regresión y la descomposición de la serie.
Nube (unidad 2) Analítica (unidad 3)
Monolito vs. microservicios: despliegue y
escalado independiente, a cambio de más
complejidad operativa
Componentes de una serie: tendencia,
estacionalidad, ciclo y ruido
Comunicación síncrona (REST) vs. asíncrona
(colas, pub/sub): desacoplamiento,
reintentos, cola de mensajes fallidos
Estacionariedad y por qué la necesitan los
modelos autorregresivos
Proyecto Integrador
Page 11 of 25



# Page 12

12 ===
✓  Terminado cuando: suben un CSV por la API y, en menos de 5 minutos, los datos
aparecen limpios en el tablero sin que nadie toque nada a mano. Ese flujo lo demuestran
en vivo en la revisión.
E3 · Inteligencia en producción: el modelo vive en la nube
Entrega:  Nov 17, 2026  (el lunes 16 es inhábil) · Cubre: Nube unidad 3 (temas 3.1 a 3.6) y
Analítica unidad 3 (temas 3.1 y 3.5).
Por qué: un modelo en un notebook no le sirve a nadie. El valor aparece cuando
cualquier persona lo consulta desde su celular, a cualquier hora, y el sistema aguanta
aunque lleguen cien usuarios a la vez. La distancia entre el notebook y la producción
es la que separa a un estudiante de un ingeniero.
Qué construyen en la nube:
Nube (unidad 2) Analítica (unidad 3)
SQL vs. NoSQL; transacciones; índices Mínimos cuadrados: β  = (X ᵀ X)⁻¹X ᵀ y y los
supuestos de la regresión
IAM: identidad, autenticación, autorización,
roles, políticas y mínimo privilegio
Autocorrelación: cómo leer ACF y PACF
Contenedores: un Dockerfile  por servicio (ingesta, modelos y tablero) y un docker-
compose.yml  que levanta todo en local con un solo comando.
De máquina virtual a contenedor: la ingesta, el servicio de modelos y el tablero migran
a un servicio administrado de contenedores (Cloud Run, Azure Container Apps o App
Runner/ECS).
Orquestación: manifiestos de Kubernetes (Deployment, Service,
HorizontalPodAutoscaler) funcionando en un clúster. Uno local con minikube o kind es
válido para no gastar.
Serverless: el worker de limpieza se convierte en una función (Lambda, Azure
Functions o Cloud Functions) que se dispara con cada mensaje o con cada archivo
nuevo en raw/ .
Autoescalado con prueba de carga: definan instancias mínimas y máximas y lancen
una prueba con Locust o k6 de 50 usuarios simultáneos. Reporten latencia p95, errores
e instancias levantadas.
Infraestructura como código: Terraform crea al menos el bucket, la cola y los roles de
IAM. La prueba de fuego es destruirla y recrearla con terraform destroy  y
terraform apply .
Proyecto Integrador
Page 12 of 25



# Page 13

13 ===
Qué construyen en analítica:
Teoría que necesitan dominar:
✓  Terminado cuando: el tablero, desde una URL pública, muestra un pronóstico que
calcula el API en la nube; la prueba de carga está documentada y Terraform recrea la
infraestructura base.
E4 · Blindaje: confianza a prueba de ataques
Entrega:  Nov 30, 2026  · Cubre: Nube unidad 4 (temas 4.1 a 4.4) y Analítica unidad 3 (temas
3.3 y 3.4, más validación de modelos).
Por qué: ningún dueño les va a dar sus ventas si no puede confiar en ustedes. Una
fuga de datos destruye una startup en un día. Además, un modelo que no se valida
contra la realidad es una promesa sin respaldo. Esta etapa convierte el prototipo en
algo que se puede vender.
Cómputo para entrenar: justifiquen en media página CPU vs. GPU para su caso. Cada
modelo entrenado se guarda versionado en models/ .
ARIMA o SARIMA para pronosticar de 7 a 30 días, con intervalo de confianza.
Justifiquen p, d y q con ACF, PACF y AIC.
Clasificador para su vertical: por ejemplo, si un cliente se va, si un producto se agota o
si un día será de venta alta. Comparen al menos dos modelos entre Naive Bayes, SVM,
KNN y árbol de decisión, con matriz de confusión, precisión, recall y F1.
API de modelos: endpoints /pronostico  y /clasificar . El tablero v3 los consume y
muestra el pronóstico con su banda de confianza.
Nube (unidad 3) Analítica (unidad 3)
Imagen vs. contenedor; capas de Docker; por
qué un contenedor arranca en segundos y
una VM en minutos
ARIMA(p,d,q): AR = memoria de valores
pasados, I = diferenciación, MA = memoria
de errores pasados
Kubernetes: pod, deployment, service,
réplicas y escalado horizontal
SARIMA: cómo se agrega la estacionalidad
Serverless: pago por ejecución, arranque en
frío, límites de tiempo y memoria
Clasificación: sesgo-varianza, sobreajuste y
validación cruzada
Infraestructura como código: declarativo vs.
imperativo, estado de Terraform,
idempotencia
Métricas por clase: cuándo importa más el
recall que la precisión
Proyecto Integrador
Page 13 of 25



# Page 14

14 ===
Qué construyen en la nube:
Qué construyen en analítica:
Teoría que necesitan dominar:
Responsabilidad compartida: una tabla que diga qué protege el proveedor y qué
protegen ustedes en cada componente de su arquitectura.
Red y cortafuegos: red privada con subredes; solo el puerto 443 abierto a internet; la
base de datos sin IP pública; SSH cerrado o restringido a una IP.
Cifrado: en reposo (bucket y base de datos con llaves administradas por KMS) y en
tránsito (todo por HTTPS). Los secretos viven en el gestor de secretos del proveedor;
ninguna contraseña en el código ni en el repositorio.
Protección del API: autenticación por llave o token y límite de peticiones por cliente.
Auditoría de seguridad: escaneo de imágenes con Trivy, revisión de políticas de IAM,
bitácora de auditoría activa (CloudTrail, Activity Log o Cloud Audit Logs) y búsqueda
de secretos en el historial de Git. Mínimo 5 hallazgos documentados con su corrección
y evidencia de antes y después.
Matriz de riesgos de probabilidad por impacto, con al menos 8 riesgos y su mitigación.
Incluyan riesgos propios de la IA: envenenamiento de datos por la ingesta, fuga de
datos de entrenamiento, deriva del modelo y abuso del endpoint.
Validación honesta del pronóstico: backtesting con ventanas móviles (walk-forward).
Su modelo debe superar a un modelo ingenuo estacional ("el próximo lunes vendo lo
mismo que el lunes pasado"). Si no lo supera, lo reportan y explican por qué.
Modelo recurrente: una red LSTM o GRU sencilla comparada contra ARIMA con las
mismas métricas.
Máquina de estados finitos / cadena de Markov: modelen el ciclo de vida del cliente
(nuevo, frecuente, en riesgo, perdido) o del inventario (suficiente, bajo, agotado).
Estimen la matriz de transición con sus datos y predigan la distribución de estados a n
pasos.
Validación de datos en la ingesta: reglas que rechazan registros imposibles antes de
que lleguen al modelo. Aquí la analítica y la seguridad son la misma defensa contra el
envenenamiento de datos.
Nube (unidad 4) Analítica (unidad 3)
Tríada CIA: confidencialidad, integridad y
disponibilidad; defensa en profundidad
Validación temporal: por qué no se puede
revolver el orden de una serie de tiempo
Proyecto Integrador
Page 14 of 25



# Page 15

15 ===
✓  Terminado cuando: el reporte de auditoría muestra 5 hallazgos corregidos con
evidencia y el pronóstico supera al modelo ingenuo en el backtesting, o el equipo explica
con datos por qué no.
E5 · Demo Day: presenten su startup
Presentación:  Dec 2, 2026  · Documento final:  Dec 4, 2026  · Cubre: la integración
completa de ambas materias.
Por qué: saber construir no basta; hay que saber explicar por qué lo que
construyeron vale. Un ingeniero que convence a un cliente, a un jefe o a un
inversionista multiplica el valor de su trabajo. El Demo Day es su primera ronda frente
a un jurado.
Qué entregan:
Nube (unidad 4) Analítica (unidad 3)
Cifrado simétrico vs. asimétrico, TLS, gestión
y rotación de llaves
Redes recurrentes: memoria,
desvanecimiento del gradiente y qué
resuelve la LSTM
Estándares: ISO/IEC 27001, CIS Benchmarks
y la ley mexicana de datos personales
Cadenas de Markov: estados, matriz de
transición y propiedad de Markov
Gestión de riesgos: identificar, evaluar,
mitigar y monitorear
Deriva de datos y de modelo: cuándo hay
que reentrenar
Pitch de 7 minutos más 5 de preguntas cruzadas. Orden sugerido: problema y cliente,
demo en vivo, arquitectura, modelo y su precisión, seguridad, costos y precio, siguiente
paso.
Demo en vivo del flujo completo: se cargan datos nuevos y el dashboard empresarial
actualiza el pronóstico.
Análisis de costos con la calculadora oficial del proveedor (tema 1.1.4): costo mensual
para 1, 10 y 100 negocios clientes, costo por cliente, precio propuesto y margen.
Documento técnico final en el repositorio: arquitectura, decisiones con su
justificación, resultados de los modelos, seguridad, costos y lecciones aprendidas.
Video de 2 minutos para su portafolio y LinkedIn.
Apagado responsable: evidencia de terraform destroy  después de la evaluación,
salvo que el equipo decida seguir operando su startup con su propia cuenta.
Opcional, con puntos extra: carta o video del negocio aliado diciendo si usaría la
herramienta y cuánto pagaría por ella.
Proyecto Integrador
Page 15 of 25



# Page 16

16 ===
Reconocimientos del Demo Day: Mejor Startup, Mejor Arquitectura Cloud, Mejor Modelo
Predictivo, Mejor Dashboard y Premio del Cliente (si asisten dueños de negocios como
invitados).
✓  Terminado cuando: un desconocido entiende en 7 minutos qué problema resuelven, ve
el producto funcionar y sabe cuánto cuesta operarlo y cuánto cobrarían.
6. Evaluación: cómo se gana cada punto
El proyecto vale el 50% de cada unidad involucrada en ambas materias; el otro 50%
corresponde a las actividades y exámenes propios de cada materia. Cada materia califica
con sus propios criterios sobre el mismo entregable.
Cuánto pesa cada entregable
Escala de desempeño
Usamos la escala de niveles del TecNM: Excelente 95–100 · Notable 85–94 · Bueno 75–84 ·
Suficiente 70–74 · Insuficiente menos de 70 (no alcanza la competencia). Las rúbricas
describen los extremos; los niveles intermedios se asignan por grado de cumplimiento.
Defensa individual: en cada revisión cada integrante responde dos preguntas, una
sobre su parte y otra sobre la de su compañero. La calificación individual es la del
equipo multiplicada por un factor: 1.0 si explica con dominio, 0.8 si explica
parcialmente y 0.5 si no puede explicar lo que se entregó.
Unidad E0 E1 E2 E3 E4 E5 Total del proyecto
Nube · Unidad 2 10% 10% 30% 50%
Nube · Unidad 3 50% 50%
Nube · Unidad 4 25% 25% 50%
Analítica · Unidad 2 10% 40% 50%
Analítica · Unidad 3 15% 15% 10% 10% 50%
Proyecto Integrador
Page 16 of 25



# Page 17

17 ===
Rúbrica E0 · Propuesta (una calificación para ambas materias)
Rúbrica E1 · Dashboard empresarial
Criterio Puntos Excelente Insuficiente
Problema y
cliente validados
30 Problema concreto con
evidencia de la entrevista;
Lean Canvas coherente en
sus 9 bloques
Problema genérico ("las
tienditas necesitan datos"),
sin entrevista
Cadena de
preguntas
25 De la decisión del negocio a
una variable medible, con
unidad y horizonte
No hay variable a predecir o
no se relaciona con la
decisión
Inventario de
datos
25 Fuente identificada,
columnas descritas, 12
meses o 5,000 registros
como mínimo
Datos sin fuente,
insuficientes o inventados
sin método
Arranque técnico 20 Cuenta con alerta de
presupuesto, repositorio con
ambos integrantes y
estructura inicial
Falta la cuenta, la alerta o el
repositorio
Materia Criterio Puntos Excelente Insuficiente
Analítica Datos limpios 20 Detecta y corrige los 5
tipos de error con
reporte de cuántos
registros cambiaron
Datos sin limpiar o
limpieza manual sin
registro
Analítica Indicadores (KPI) 10 Cuatro indicadores
correctos y legibles de
un vistazo
Sin indicadores o
con cálculos
erróneos
Analítica Visualizaciones 30 Seis gráficas bien
elegidas para su
pregunta, cada una con
un hallazgo en el título
Menos de cinco
gráficas o gráficas
mal elegidas
Analítica Análisis espectral 20 Ciclos dominantes
identificados,
convertidos a días y
explicados para el
negocio
FFT sin
interpretación o mal
calculada
Proyecto Integrador
Page 17 of 25



# Page 18

18 ===
Rúbrica E2 · Cimientos en la nube
Materia Criterio Puntos Excelente Insuficiente
Analítica Recomendaciones
de negocio
20 Tres recomendaciones
accionables,
respaldadas por las
gráficas
Conclusiones
genéricas o sin
relación con los
datos
Nube Almacenamiento en
la nube
40 Zonas raw/  y clean/
con convención de
nombres documentada
Archivos sueltos sin
estructura, o datos
solo en local
Nube Dashboard
conectado
35 El tablero lee de
clean/  en la nube con
credenciales fuera del
código
El tablero lee un
archivo local
Nube Acceso seguro 25 Usuarios individuales,
sin uso de la cuenta
raíz y alerta de
presupuesto activa
Se opera con la
cuenta raíz o sin
alerta
Materia Criterio Puntos Excelente Insuficiente
Nube Diagrama de
arquitectura
15 Componentes, flujos y
límites de red claros;
cada pieza se justifica
Diagrama genérico
que no corresponde a
lo implementado
Nube Base de datos 15 Esquema documentado
y justificación de SQL o
NoSQL
Sin base de datos o
sin esquema
Nube Microservicio de
ingesta
20 API en VM con
validación de entrada,
manejo de errores y
documentación
OpenAPI
La carga solo funciona
a mano o desde la
consola
Nube Cola y worker 25 Procesamiento
asíncrono, reintentos y
cola de mensajes
fallidos
Procesamiento
síncrono o sin cola
Proyecto Integrador
Page 18 of 25



# Page 19

19 ===
Rúbrica E3 · Inteligencia en producción
Materia Criterio Puntos Excelente Insuficiente
Nube Identidad y
acceso
15 Rol de servicio de
mínimo privilegio
demostrado y MFA
activo
El worker usa
permisos de
administrador
Nube Flujo de punta a
punta
10 Demostración en vivo:
CSV a tablero en menos
de 5 minutos sin
intervención manual
El flujo no se puede
demostrar
Analítica Limpieza
automatizada
20 Módulo con pruebas
que corre en el worker
Limpieza que sigue
siendo manual
Analítica Serie de tiempo 30 Descomposición, ADF,
ACF y PACF
interpretados
Gráficas sin
interpretación
Analítica Regresión por
mínimos
cuadrados
40 Implementación propia
que coincide con scikit-
learn; métricas y
residuos analizados
Solo se llama a una
librería
Analítica Tablero v2 10 Tendencia y
descomposición
integradas al dashboard
El tablero no cambió
desde E1
Materia Criterio Puntos Excelente Insuficiente
Nube Contenedores 15 Imágenes ligeras, multi-
stage, sin secretos; todo
levanta con un comando
Sin Dockerfile o
imágenes que no
construyen
Nube Despliegue
administrado
20 Servicios en
contenedores con URL
pública y salud
monitoreada
Solo funciona en
local
Nube Orquestación 15 Deployment, Service y
HPA funcionando y
explicados
Sin manifiestos o
manifiestos que no
aplican
Proyecto Integrador
Page 19 of 25



# Page 20

20 ===
Rúbrica E4 · Blindaje
Materia Criterio Puntos Excelente Insuficiente
Nube Serverless 15 Función disparada por
eventos, con manejo de
errores
El worker sigue
corriendo en la VM
Nube Autoescalado y
carga
20 Prueba de 50 usuarios
con p95, errores e
instancias reportados y
analizados
Sin prueba de carga
Nube Infraestructura
como código
15 Terraform recrea
bucket, cola y roles;
demostrado con
destroy y apply
Todo creado a mano
en la consola
Analítica ARIMA 45 Parámetros justificados;
pronóstico con intervalo
y métricas
Parámetros al azar o
sin evaluación
Analítica Clasificador 35 Dos o más modelos
comparados con matriz
de confusión y F1
Un solo modelo y
solo exactitud
Analítica Modelos servidos 20 El tablero consume el
API y muestra la banda
de confianza
El pronóstico es una
imagen estática
Materia Criterio Puntos Excelente Insuficiente
Nube Red y
cortafuegos
20 Solo 443 expuesto; base
de datos privada; reglas
documentadas
Puertos abiertos a todo
internet
Nube Cifrado y
secretos
25 Cifrado en reposo con
KMS, TLS en todo y
secretos en el gestor
Contraseñas en el
código o en el
repositorio
Nube Protección
del API
10 Autenticación y límite de
peticiones probados
API abierto sin control
Nube Auditoría 30 5 o más hallazgos con
evidencia de antes y
después
Lista de buenas
prácticas sin revisar el
sistema propio
Proyecto Integrador
Page 20 of 25



# Page 21

21 ===
Rúbrica E5 · Demo Day (una calificación para ambas materias)
Materia Criterio Puntos Excelente Insuficiente
Nube Matriz de
riesgos
15 8 riesgos o más, incluidos
los de IA, con mitigación
concreta
Riesgos genéricos sin
mitigación
Analítica Backtesting 35 Walk-forward contra el
modelo ingenuo, con
conclusión honesta
Evaluación con datos
revueltos o sin
comparación
Analítica Modelo
recurrente
25 LSTM o GRU comparada
contra ARIMA con las
mismas métricas
Red sin comparación
Analítica Cadena de
Markov
25 Matriz estimada de datos
reales y predicción a n
pasos interpretada
Matriz inventada
Analítica Validación de
datos
15 Reglas en la ingesta que
rechazan registros
imposibles, con prueba
Sin validación
Criterio Puntos Excelente Insuficiente
Pitch 20 Historia clara, en tiempo,
con el problema del cliente
al centro
Lectura de diapositivas o
fuera de tiempo
Demo en vivo 25 Flujo completo funcionando
frente al jurado
Video pregrabado en lugar de
demo, o falla sin plan B
Costos y negocio 20 Costo por cliente calculado,
precio y margen defendibles
Sin números o números sin
fuente
Documento
técnico
20 Otro ingeniero podría
operar el sistema leyendo
solo el documento
Documento incompleto o
desactualizado
Preguntas
cruzadas
15 Ambos responden con
dominio sobre cualquier
parte
Uno solo responde todo
Bono: negocio
aliado
+5 Datos de un negocio real
con su autorización
Proyecto Integrador
Page 21 of 25



# Page 22

22 ===
La calificación de E5 no supera 100 aunque se sumen los bonos.
7. Kit de arranque: todo listo para despegar
Todo lo que necesitan para tener el dashboard empresarial listo el lunes 19 de octubre sin
perder tiempo configurando. Si aún no tienen datos de un negocio, el generador sintético
de esta sección les da un conjunto realista hoy mismo.
Stack recomendado
El equipo elige un solo proveedor en E0 y lo mantiene todo el proyecto. Antes de crear
cualquier recurso, revisen qué incluye la capa gratuita vigente de su proveedor: las
condiciones cambian y ese análisis también es parte del trabajo.
Criterio Puntos Excelente Insuficiente
Bono: validación
del cliente
+5 Carta o video del dueño
diciendo si pagaría y cuánto
Capa Recomendado Alternativas válidas
Lenguaje Python 3.11+ —
API FastAPI Flask
Datos y modelos pandas, NumPy, statsmodels,
scikit-learn
PyTorch o Keras para la
LSTM
Tablero Streamlit Dash, Looker Studio, Power
BI
Contenedores Docker + docker-compose Podman
Orquestación minikube o kind (local) Clúster administrado si hay
créditos
Infraestructura como
código
Terraform CloudFormation, Bicep,
Pulumi
Prueba de carga Locust k6
Seguridad Trivy, gitleaks Checkov
Nube AWS (Free Tier o AWS Academy),
Azure for Students, GCP
Oracle Cloud Free Tier
Proyecto Integrador
Page 22 of 25



