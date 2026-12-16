---
layout: default
title: "Servidores de aplicaciones — Bloque 4.2: Aplicaciones con base de datos detrás del proxy (Test)"
permalink: /servidores-aplicaciones/semana-2/test/
---

# Bloque 4.2 — Test: aplicaciones con base de datos detrás del proxy

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## Instrucciones

- 80 preguntas con 4 opciones y **una sola respuesta correcta**.
- Puntuación: acierto **+1** · error **−1/3** · en blanco **0**.
- Nota sobre 10 = (aciertos − errores / 3) × 10 / 80. Si el resultado es negativo, la nota es 0.
- Con esta penalización, responder al azar da de media un 0: si no sabes la respuesta, déjala en blanco.
- Tiempo orientativo: 80 minutos.


## 1. Tres capas y la base de datos en Docker

**1.** En la pila de tres capas del bloque, ¿qué piezas publican puertos?

- A) Nginx y la aplicación, para poder probarla aparte.
- B) Solo Nginx (80 y 443).
- C) Nginx y la base de datos, para poder administrarla.
- D) Las tres, cada una en su red y con su puerto.

**2.** Con `MARIADB_DATABASE=comandas` y `MARIADB_USER=comandas`, ¿qué crea la imagen?

- A) Una base por cada usuario que aparezca en las variables.
- B) Solo la base: el usuario hay que crearlo con un script SQL.
- C) Un usuario `comandas` con todos los privilegios de `root`.
- D) La base y un usuario con permisos solo sobre ella.

**3.** Cambias `initdb/01-esquema.sql` y haces `docker compose restart db`. ¿Qué pasa?

- A) Se ejecuta el script cambiado y se añaden las filas que falten.
- B) MariaDB no arranca porque el script ya no coincide con los datos.
- C) Se ejecutan todos los scripts otra vez, en orden alfabético.
- D) Nada: los scripts solo se ejecutan con la carpeta de datos vacía.

**4.** ¿En qué orden se ejecutan los ficheros de `/docker-entrypoint-initdb.d/`?

- A) Por tamaño, de menor a mayor.
- B) Por fecha de modificación.
- C) Alfabético.
- D) Primero `.sh`, luego `.sql`.

**5.** En `mariadb:11.4`, `docker compose exec db mysqldump ...` da `executable file not found`. ¿Por qué?

- A) `mysqldump` necesita la opción `-T` en `docker compose exec`.
- B) `mysqldump` solo existe si se publica el puerto 3306 al host.
- C) En MariaDB 11 los clientes son `mariadb` y `mariadb-dump`.
- D) La imagen trae `mysqldump` solo si se define `MYSQL_DUMP=1`.

**6.** Sin volumen en `/var/lib/mysql`, ¿qué acción **pierde** los datos?

- A) `docker compose stop` y `start`.
- B) Reiniciar solo el contenedor de Nginx.
- C) `docker compose restart db`.
- D) `docker compose down` seguido de `up`.

**7.** Con volumen con nombre `datos:/var/lib/mysql`, ¿qué comando borra los datos?

- A) `docker compose down -v`
- B) `docker compose up --build`
- C) `docker compose restart`
- D) `docker compose down`

**8.** Te equivocas y publicas el 3306 en la VM. ¿Qué barrera adicional hay en Azure?

- A) MariaDB rechaza por defecto las conexiones que no vienen de Docker.
- B) Ninguna: Azure publica todos los puertos de las VM a Internet.
- C) El NSG solo deja pasar 22, 80 y 443.
- D) Azure cifra automáticamente cualquier puerto publicado con TLS.

**9.** ¿Cuál es la variable equivalente a `MARIADB_ROOT_PASSWORD` en la imagen `postgres:17`?

- A) `PGSQL_ROOT_PASSWORD`
- B) `POSTGRES_PASSWORD`
- C) `PG_ADMIN_PASSWORD`
- D) `POSTGRES_ROOT_PASSWORD`

**10.** ¿En qué carpeta guarda MariaDB sus datos dentro del contenedor?

- A) `/var/lib/mariadb`
- B) `/etc/mysql/data`
- C) `/docker-entrypoint-initdb.d`
- D) `/var/lib/mysql`


## 2. Secretos fuera del artefacto y del repositorio

**11.** ¿Qué fichero **sí** se sube al repositorio?

- A) Ninguno: las variables van escritas en el `compose.yaml`.
- B) Los dos, pero `.env` comprimido y con contraseña.
- C) `.env`, porque Compose lo necesita para poder arrancar.
- D) `.env.example`, con las variables pero sin valores reales.

**12.** Subiste por error una contraseña a GitHub y la borras en el siguiente *commit*. ¿Es suficiente?

- A) No: sigue en el historial; hay que cambiarla.
- B) Sí, si el repositorio es privado y nadie lo ha clonado.
- C) No, hay que borrar el repositorio y crearlo de nuevo.
- D) Sí, porque GitHub borra los secretos que detecta solo.

**13.** ¿Qué comando muestra el `compose.yaml` con las variables de `.env` ya sustituidas?

- A) `docker compose show`
- B) `docker compose ps -a`
- C) `docker compose env`
- D) `docker compose config`

**14.** ¿Cuál de estos sitios es **adecuado** para un secreto según el bloque?

- A) El propio artefacto, cifrado con una clave fija.
- B) Un comentario en el `Dockerfile` de la imagen.
- C) Un gestor de secretos como Azure Key Vault.
- D) El `compose.yaml` del repositorio, si es privado.

**15.** Cambias `DB_PASSWORD` en `.env`, haces `up -d` y la aplicación da `Access denied for user 'comandas'`. ¿Por qué?

- A) Compose no vuelve a leer el `.env` hasta que se borran las imágenes de la pila.
- B) MariaDB exige reiniciar el contenedor dos veces para aplicar las variables.
- C) Las `MARIADB_*` solo se aplican al crear la base: el usuario conserva la contraseña vieja.
- D) La contraseña nueva tiene caracteres que `.env` no admite sin comillas dobles.

**16.** En la copia de seguridad se usa `sh -c 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" ...'` con comillas simples. ¿Para qué?

- A) Para que la contraseña viaje cifrada entre el host y el contenedor.
- B) Porque `mariadb-dump` no acepta contraseñas entre comillas dobles.
- C) Para que la variable se expanda dentro del contenedor, no en tu terminal.
- D) Para que el volcado salga comprimido con `gzip` automáticamente.

**17.** ¿Por qué no basta con un repositorio **privado** para guardar el `.env` con las contraseñas?

- A) Porque GitHub no permite ficheros que empiecen por punto en repositorios privados.
- B) El secreto queda en el historial y en cada copia o clonado del repositorio.
- C) Porque Compose solo lee `.env` si el fichero no está bajo control de versiones.
- D) Porque los repositorios privados se vuelven públicos al cabo de un año sin uso.


## 3. Conectar cada artefacto con la base de datos

**18.** ¿Qué es un ***pool* de conexiones**?

- A) Conexiones abiertas que se prestan a cada petición.
- B) Un conjunto de usuarios de BD, uno por cada petición.
- C) Una réplica de la base de datos para repartir lecturas.
- D) Un fichero con las cadenas de conexión de cada entorno.

**19.** En Tomcat, ¿dónde va el *driver* JDBC de MariaDB?

- A) En `lib/` de Tomcat, porque lo usa el *pool* del servidor.
- B) En `webapps/`, para que Tomcat lo despliegue como una app más.
- C) En `conf/Catalina/localhost/`, junto al fichero de contexto.
- D) En `WEB-INF/lib/` del WAR, como cualquier dependencia de la app.

**20.** En `<Resource ... url="jdbc:mariadb://db:3306/comandas">`, ¿qué es `db`?

- A) El nombre de la base de datos que crea `MARIADB_DATABASE`.
- B) El nombre del servicio en Compose, resuelto por el DNS de Docker.
- C) El usuario con el que Tomcat se conecta a la base de datos.
- D) Un alias que hay que añadir a mano en el `/etc/hosts` del host.

**21.** `type="javax.sql.DataSource"` en Tomcat 10.1, ¿es un error?

- A) Sí, salvo que la app se copie en `webapps-javaee/`.
- B) No, pero solo funciona con el *driver* de MySQL.
- C) No: `javax.sql` es Java SE y no cambió de nombre.
- D) Sí: en Tomcat 10 debe ser `jakarta.sql.DataSource`.

**22.** En `<Resource>`, ¿qué controla `maxWaitMillis`?

- A) Cada cuánto se renuevan las conexiones abiertas.
- B) Cuánto espera una petición si el *pool* está agotado.
- C) Cuánto dura como máximo una consulta SQL en la BD.
- D) Cuánto tarda Tomcat en reintentar si la BD cae.

**23.** La app Java dice `[FALTA] Base de datos: SQLException: No suitable driver`. ¿Qué falta?

- A) La extensión `pdo_mysql` en la imagen de Tomcat que se usa.
- B) El paquete `mysqlclient` en el `requirements.txt` del proyecto.
- C) El `<Resource name="jdbc/comandas">` en el fichero de contexto.
- D) La variable `ConnectionStrings__Comandas` en el entorno.

**24.** PHP dice `could not find driver`. ¿Qué haces?

- A) Copiar el `.jar` de MariaDB a `/usr/local/lib/php`.
- B) Añadir `extension=mysql` al `fastcgi_params` de Nginx.
- C) Poner `DB_DRIVER=mysql` en el `environment` del servicio.
- D) Imagen propia con `docker-php-ext-install pdo_mysql`.

**25.** ¿Tiene PHP-FPM un *pool* de conexiones a la BD como Tomcat?

- A) Sí: el *pool* de FPM comparte una conexión entre todos sus procesos.
- B) No, porque PHP solo puede conectar con SQLite, no con MariaDB.
- C) Sí, configurado con `pm.max_children` en `www.conf` de la imagen.
- D) No: cada petición abre su conexión (salvo `PDO::ATTR_PERSISTENT`).

**26.** Construyes la imagen de Django v2 y `pip install` falla con `pkg-config: not found`. ¿Por qué?

- A) `mysqlclient` se compila y faltan `pkg-config`, `default-libmysqlclient-dev` y `build-essential`.
- B) `python:3.12-slim` no permite instalar paquetes con `pip` sin un entorno virtual creado.
- C) Falta la variable `DB_HOST` en la construcción y `mysqlclient` no puede conectarse a la BD.
- D) El `requirements.txt` pide una versión de Django que no existe para Python 3.12.

**27.** En Django, ¿qué hace `CONN_MAX_AGE: 60`?

- A) Cierra la sesión del usuario a los 60 s.
- B) Espera 60 s a la BD antes de dar error.
- C) Borra las migraciones con más de 60 días.
- D) Reutiliza la conexión a la BD durante 60 s.

**28.** En .NET, ¿cómo das la cadena de conexión sin tocar el artefacto?

- A) Con un `<Resource>` en `web.config`, igual que en Tomcat.
- B) Editando `appsettings.json` dentro de la carpeta publicada.
- C) Con `DB_HOST`, `DB_USER` y `DB_PASSWORD`, como en PHP.
- D) Con la variable `ConnectionStrings__Comandas`.

**29.** ¿Dónde va el *driver* de MariaDB en la pila .NET?

- A) En un volumen montado en `/app/drivers`.
- B) Dentro del artefacto, como una dependencia más.
- C) En `/usr/lib` de la imagen `aspnet:8.0`.
- D) En el contenedor de la base de datos.

**30.** ¿En qué pila el *driver* de la BD lo pones **tú en el servidor**, fuera del artefacto?

- A) .NET (en la imagen `aspnet`).
- B) Java (en `lib/` de Tomcat).
- C) Django (en `settings.py`).
- D) Ninguna: siempre va dentro.


## 4. Migraciones y sesiones

**31.** ¿Qué es una **migración**?

- A) Un script versionado que lleva el esquema de una versión a la siguiente.
- B) Mover la base de datos de un servidor a otro sin parar la aplicación.
- C) Pasar una aplicación de `javax` a `jakarta` con el conversor de Tomcat.
- D) Copiar los datos de producción a pruebas para poder depurar errores.

**32.** ¿Cómo sabe la herramienta de migraciones qué migraciones ya aplicó?

- A) Compara el esquema con el del repositorio.
- B) Por una variable de entorno del servicio.
- C) Por la fecha de los ficheros de `initdb/`.
- D) Lo apunta en una tabla de la propia BD.

**33.** ¿Qué diferencia hay entre `initdb/` y las migraciones?

- A) No hay diferencia: Django lee `initdb/` al hacer `migrate`.
- B) `initdb/` sirve la primera vez; las migraciones, siempre.
- C) `initdb/` se ejecuta en cada arranque; las migraciones, una vez.
- D) `initdb/` es para MySQL y las migraciones solo para MariaDB.

**34.** ¿Por qué hacer copia de seguridad **antes** de migrar?

- A) Porque Django exige un volcado reciente para poder ejecutar `migrate`.
- B) Porque la herramienta de migraciones borra la base antes de aplicar cambios.
- C) Porque deshacer una migración no siempre es posible.
- D) Porque MariaDB bloquea las copias mientras haya migraciones pendientes.

**35.** ¿Qué comando aplica las migraciones en Django?

- A) `python manage.py migrate`
- B) `python manage.py collectstatic`
- C) `python manage.py makemigrations --apply`
- D) `gunicorn comandas.wsgi --migrate`

**36.** Por defecto, ¿dónde guarda Tomcat las sesiones?

- A) En memoria (y al parar ordenadamente, en `work/`).
- B) En cookies cifradas que lleva el propio navegador.
- C) En la base de datos, en una tabla `tomcat_sessions`.
- D) En `/tmp` del host, fuera del contenedor de Docker.

**37.** ¿Qué combinación hace que las sesiones de Tomcat sobrevivan a `down` + `up`?

- A) `RemoteIpValve` con `internalProxies` apuntando a la base de datos.
- B) `<session-timeout>` a `-1` en el `web.xml` de la aplicación.
- C) `PersistentManager` con `FileStore` y un volumen en su carpeta.
- D) `restart: unless-stopped` en el servicio de Tomcat en Compose.

**38.** ¿En qué pila las sesiones sobreviven a un reinicio **sin hacer nada**?

- A) Django: las guarda en la tabla `django_session`.
- B) PHP: las guarda en `/tmp`, que es un volumen.
- C) .NET: las cookies no dependen de nada del servidor.
- D) Java: Tomcat las vuelca siempre a la base de datos.

**39.** Tras recrear el contenedor de .NET, todas las cookies de sesión dejan de valer. ¿Por qué?

- A) Las claves de *Data Protection* estaban dentro del contenedor.
- B) Las cookies se firman con la IP del contenedor, que cambia al recrearlo.
- C) Kestrel cambia de puerto en cada arranque y las cookies lo incluyen.
- D) `ASPNETCORE_ENVIRONMENT` vuelve a `Development` tras cada recreación.

**40.** En la práctica, el volumen para las claves de .NET falla por permisos. ¿Qué hace falta?

- A) Guardar las claves en la base de datos con `initdb/`.
- B) Crear la carpeta en la imagen con dueño `app` antes de montarla.
- C) Montar el volumen en modo solo lectura (`:ro`).
- D) Ejecutar el contenedor como `root` para que pueda escribir.

**41.** Con dos instancias de la app detrás de Nginx, ¿cuál es la «solución de verdad» para las sesiones?

- A) Aumentar `session-timeout` para que no caduquen.
- B) Una sola instancia con más *workers* o hilos.
- C) Sesiones compartidas en un mismo almacén (BD, Redis).
- D) Sesiones pegajosas con `ip_hash` en el `upstream`.

**42.** ¿Qué inconveniente tienen las sesiones pegajosas (`ip_hash`)?

- A) Si cae ese servidor, sus usuarios pierden la sesión.
- B) Obligan a que todas las instancias compartan base de datos.
- C) Nginx no puede usarlas junto con TLS en el mismo `server`.
- D) Duplican cada sesión en todas las instancias a la vez.


## 5. Docker Compose: redes, healthcheck y orden de arranque

**43.** Nginx está solo en `frontal`, la BD solo en `interna` y la app en las dos. Desde Nginx, `getent hosts db`. ¿Qué pasa?

- A) Resuelve solo si la BD publica el 3306.
- B) No resuelve: Nginx no ve la base de datos.
- C) Resuelve, porque Docker comparte el DNS entre redes.
- D) Resuelve, pero el puerto 3306 está cerrado.

**44.** ¿Qué hace `internal: true` en una red de Compose?

- A) Oculta los contenedores de la red a `docker ps`.
- B) Impide que sus contenedores salgan a Internet.
- C) Cifra el tráfico entre los contenedores de la red.
- D) Impide que otros proyectos de Compose usen la red.

**45.** ¿Qué espera `depends_on: [db]` sin condición?

- A) A que el contenedor de `db` arranque, no a que esté listo.
- B) A que terminen los scripts de `initdb/`.
- C) A que `db` acepte conexiones en el 3306.
- D) A que el `healthcheck` de `db` pase una vez.

**46.** ¿Qué `healthcheck` trae preparado la imagen `mariadb`?

- A) `curl -fs http://localhost:3306/`
- B) `healthcheck.sh --connect --innodb_initialized`
- C) `mysqladmin status --silent`
- D) `mariadb-admin ping --wait=30`

**47.** El `healthcheck` de .NET con `curl` deja el servicio en `unhealthy` aunque la app funciona. ¿Por qué?

- A) `/health` solo responde por HTTPS en .NET 8.
- B) Kestrel no responde a peticiones desde `localhost`.
- C) La imagen `aspnet:8.0` no trae `curl`.
- D) `curl` necesita ejecutarse como `root` en esa imagen.

**48.** El `healthcheck` de Django usa `python -c "...urlopen('http://localhost:8000/health/')"` y da 400. ¿Qué falta?

- A) Publicar el puerto 8000 del servicio Django.
- B) Ejecutar `collectstatic` antes del `healthcheck`.
- C) Que `localhost` esté en `DJANGO_ALLOWED_HOSTS`.
- D) Instalar `curl` en la imagen `python:slim`.

**49.** ¿Cómo se comprueba la salud de PHP-FPM según el bloque?

- A) Con `healthcheck.sh --connect`, que también entiende FastCGI.
- B) Con `php -m`, que falla si FPM no está atendiendo peticiones.
- C) A través de Nginx, o con `ping.path` y un cliente FastCGI.
- D) Con `curl http://localhost:9000/health` en el propio contenedor.

**50.** Para consultar la BD desde tu máquina sin publicar el 3306, ¿qué usas?

- A) `docker compose exec db mariadb -u comandas -p comandas`
- B) `curl http://db:3306/` desde el navegador del host
- C) `docker compose port db 3306` y conectar a ese puerto
- D) `mariadb -h localhost -P 3306 -u comandas -p`

**51.** El proyecto está en la carpeta `4.2`. ¿Cómo se llama la red `frontal` que crea Compose?

- A) `42_frontal`
- B) `frontal`
- C) `4.2_frontal`
- D) `4-2_frontal`

**52.** En el Compose del bloque, ¿por qué el servicio `app` está en `frontal` **y** en `interna`?

- A) Porque Docker exige que cada servicio esté al menos en dos redes.
- B) Para repartir la carga entre dos interfaces de red del contenedor.
- C) Porque `internal: true` necesita un servicio con salida a Internet.
- D) Es el único puente: Nginx le habla por una y él a la BD por la otra.

**53.** En el Compose del bloque, `healthcheck` de la app tiene `start_period: 30s`. ¿Para qué?

- A) Para retrasar 30 segundos el arranque de la base de datos.
- B) Para que Nginx espere 30 segundos antes de reenviar peticiones.
- C) Para que los fallos mientras Tomcat arranca no cuenten como reintentos.
- D) Para que Compose reinicie la app si no responde en 30 segundos.

**54.** ¿Qué devuelve `docker compose ps` cuando el `healthcheck` de un servicio pasa?

- A) `Running (ready)`
- B) `Up ... (healthy)`
- C) `Up ... (started)`
- D) `Healthy (200)`


## 6. HTTPS, pruebas y copias de seguridad

**55.** En la VM, sin `RemoteIpValve` / `SECURE_PROXY_SSL_HEADER` / `ForwardedHeaders`, ¿qué puede pasar al activar HTTPS?

- A) Que Nginx rechace el certificado por no coincidir con la app.
- B) Que el navegador muestre un aviso de contenido mixto y nada más.
- C) Que la base de datos deje de aceptar conexiones cifradas.
- D) Un bucle de redirecciones: la app cree que llega por HTTP.

**56.** Para publicar `app.<alumno>.me`, ¿qué tres cosas hacen falta en la VM?

- A) Abrir el 8080 en el NSG, un `server` de Nginx y el `healthcheck`.
- B) Publicar el 3306, un CNAME y reiniciar el contenedor de la app.
- C) Un registro MX, un certificado de Tomcat y un volumen para la BD.
- D) Registro DNS, certificado que incluya el nombre y un `server` de Nginx.

**57.** ¿Qué tipo de comprobación es el `/health` de Comandas v2?

- A) *Startup*: solo responde mientras la aplicación arranca.
- B) De rendimiento: devuelve el tiempo medio de respuesta.
- C) *Readiness*: 200 si conecta con la BD, 503 si no.
- D) *Liveness*: 200 si el proceso responde, aunque no haya BD.

**58.** Paras la BD y pides `/health` a las cuatro pilas. ¿Qué esperas?

- A) 200 en las cuatro.
- B) 504 en Java y 503 en el resto.
- C) 503 en las cuatro.
- D) 502 en las cuatro.

**59.** Paras el servicio Java y pides `http://java.localhost/`. ¿Qué devuelve Nginx?

- A) 502
- B) 404
- C) 503
- D) 500

**60.** Nginx devuelve 504. ¿Qué es más probable?

- A) La aplicación no tiene el *driver* de la base de datos.
- B) La app tarda demasiado (consulta lenta o *pool* agotado).
- C) La aplicación está parada o escuchando en otro puerto.
- D) El `server_name` no coincide con el nombre pedido.

**61.** Con `ab`, el CSS da ~2500 peticiones/s y la página con BD ~620. ¿Qué conclusión saca el bloque?

- A) Que `ab` no es fiable con páginas dinámicas y hay que usar otra herramienta.
- B) Que Nginx sirva o cachee los estáticos, y usar *pool* de conexiones.
- C) Que la base de datos está mal configurada y hay que cambiar de motor.
- D) Que hay que publicar el puerto de la app para evitar el salto por Nginx.

**62.** ¿Qué variable de Nginx apunta en el log cuánto tardó el backend?

- A) `$upstream_response_time`
- B) `$body_bytes_sent`
- C) `$connection_time`
- D) `$request_length`

**63.** ¿Para qué sirve `--single-transaction` en `mariadb-dump`?

- A) Comprime el volcado en un único fichero.
- B) Copia coherente sin bloquear las tablas (InnoDB).
- C) Restaura la copia en una sola transacción.
- D) Copia solo la última transacción hecha.

**64.** ¿Por qué se usa `-T` en `docker compose exec -T db ... > copia.sql`?

- A) Quita la terminal interactiva; con ella la redirección falla.
- B) Para que el comando espere a que termine la transacción.
- C) Para ejecutar el volcado con el usuario `root` del contenedor.
- D) Para que el volcado incluya los *triggers* de las tablas.

**65.** ¿Cuál es una ventaja del volcado (`mariadb-dump`) frente a copiar el volumen?

- A) No hay que parar la base de datos.
- B) Conserva los índices ya construidos.
- C) Ocupa menos que la carpeta de datos.
- D) Es más rápido con bases muy grandes.

**66.** Según el bloque, ¿cuándo una copia de seguridad **no es una copia**?

- A) Cuando ocupa más que la base de datos original.
- B) Cuando nunca se ha probado a restaurarla.
- C) Cuando se hace con la aplicación en marcha.
- D) Cuando se guarda en la misma VM que la BD.

**67.** ¿Cuál es el equivalente de `mariadb-dump` en PostgreSQL?

- A) `pgsql-dump`
- B) `psql --export`
- C) `postgres --dump`
- D) `pg_dump`


## 7. Casos completos

**68.** La app arranca antes que la BD y se queda con un error de conexión hasta que la reinicias. ¿Qué falta en el Compose?

- A) `internal: true` en la red frontal para que Nginx no arranque antes.
- B) `links: [db]`, que obliga a Docker a esperar al puerto 3306 abierto.
- C) `restart: no` en el servicio de la base de datos para que no se reinicie.
- D) `depends_on` con `condition: service_healthy` y un `healthcheck` en `db`.

**69.** Django v2: `/estado` dice `[FALTA] Tablas de Django: no existen`. ¿Qué haces?

- A) Copiar el esquema de Django a `initdb/` y reiniciar la base de datos.
- B) Poner `DJANGO_DEBUG=1`, que crea las tablas que falten al vuelo.
- C) Ejecutar `python manage.py migrate` antes de arrancar Gunicorn.
- D) Añadir `CONN_MAX_AGE` para que Django cree las tablas al conectar.

**70.** .NET: `[FALTA] Base de datos: ... la cadena de conexión ConnectionStrings:Comandas está vacía`. ¿Qué pones?

- A) `ConnectionStrings__Comandas: "Server=db;...;Password=${DB_PASSWORD}"`
- B) Un `<Resource name="jdbc/comandas">` en el `appsettings.json`
- C) `DB_HOST: db` y `DB_PASSWORD: ${DB_PASSWORD}` en el `environment`
- D) `ConnectionStrings:Comandas: "Server=db;..."` en el `environment`

**71.** Haces `docker compose down` y `up`. Los platos siguen, pero las sesiones de Java vuelven a `visitas = 1`. ¿Qué falta?

- A) `ip_hash` en el `upstream` de Nginx hacia Tomcat.
- B) Un volumen en `/var/lib/mysql` para la base de datos.
- C) `PersistentManager` con volumen para las sesiones de Tomcat.
- D) `maxIdleBackup` en el `<Resource>` del *pool* de conexiones.

**72.** La app dice `Unknown host 'mariadb'`. El servicio de la BD se llama `db`. ¿Qué cambias?

- A) Publicar el 3306 para que la app pueda encontrar el servidor.
- B) Poner `internal: false` en la red interna de la base de datos.
- C) Añadir `mariadb` al `/etc/hosts` del host con la IP de Docker.
- D) La URL o `DB_HOST` para que use `db`, el nombre del servicio.

**73.** Un compañero mete el `.jar` del *driver* dentro del WAR (`WEB-INF/lib/`) y el `<Resource>` sigue fallando. ¿Por qué?

- A) Porque los WAR no pueden contener `.jar` de terceros desde Tomcat 10.
- B) El *pool* de Tomcat carga el *driver* desde `lib/` del servidor, no desde la app.
- C) Porque el *driver* de MariaDB solo funciona en `webapps-javaee/`.
- D) Porque `WEB-INF/lib/` solo admite bibliotecas firmadas por Apache.

**74.** Tras `docker compose down -v` y `up`, ¿qué ocurre con los scripts de `initdb/`?

- A) No se ejecutan: ya se ejecutaron la primera vez.
- B) Se ejecutan de nuevo: la carpeta de datos está vacía.
- C) Fallan, porque las tablas ya existen en el volumen.
- D) Se ejecutan solo los que hayan cambiado desde entonces.

**75.** PHP: tras `down` + `up`, el contador de visitas vuelve a 1. Las sesiones estaban en `/tmp`. ¿Solución?

- A) `clear_env = no` en el *pool* de PHP-FPM.
- B) Volumen en la carpeta de `session.save_path`.
- C) `session.save_handler = memory` en `php.ini`.
- D) `pm.max_children` mayor en el `www.conf`.

**76.** Restauras un volcado y `SELECT COUNT(*) FROM platos` pasa de 0 a 4. ¿Qué comando lo hizo?

- A) `docker compose exec -T db sh -c 'mariadb -u root -p"$MARIADB_ROOT_PASSWORD" comandas' < copia.sql`
- B) `docker compose exec db mariadb-restore --all-databases --file=copia.sql`
- C) `docker compose exec -T db sh -c 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" comandas' < copia.sql`
- D) `docker compose cp copia.sql db:/docker-entrypoint-initdb.d/ && docker compose restart db`

**77.** `docker compose ps` muestra `app ... Up 3 minutes (unhealthy)`, y Nginx tiene `depends_on: app: {condition: service_healthy}`. ¿Qué le pasa a Nginx al hacer `up`?

- A) Arranca y devuelve 503 a todo hasta que la app sane.
- B) Arranca igualmente y reparte las peticiones a la app.
- C) Compose reinicia la app hasta que pase a *healthy*.
- D) No arranca: Compose espera a que `app` esté *healthy*.

**78.** Java v2, todo en verde. Paras la BD durante 10 s y la vuelves a arrancar. ¿Qué esperas de `/health`?

- A) 503 para siempre, hasta reiniciar Tomcat.
- B) 200 siempre, porque mide solo si Tomcat responde.
- C) 502 mientras está parada y 503 después.
- D) 503 mientras está parada y 200 después.

**79.** En la práctica, ¿por qué la BD de 4.2 **no** necesita salir a Internet y se pone en una red `internal`?

- A) Porque MariaDB no funciona si tiene acceso a Internet desde el contenedor.
- B) Porque así Docker le asigna una IP fija en lugar de una dinámica.
- C) Porque las redes internas son más rápidas que las redes normales.
- D) Porque no descarga nada: limitarla reduce lo que puede hacer un atacante.

**80.** Has cambiado la configuración de Nginx y el contenedor sigue mostrando la versión anterior del fichero montado aunque haces `up -d`. ¿Qué pruebas primero?

- A) Borrar la imagen `nginx:1.30` y descargarla de nuevo desde Docker Hub.
- B) Publicar el puerto 443, porque Nginx no recarga sin HTTPS activado.
- C) `docker compose up -d --force-recreate nginx` (o recargar Nginx).
- D) `docker compose down -v`, para que se borren las cachés de configuración.


## Hoja de respuestas

Nombre: ______________________________________

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| 1: ___ | 2: ___ | 3: ___ | 4: ___ | 5: ___ | 6: ___ | 7: ___ | 8: ___ | 9: ___ | 10: ___ |
| 11: ___ | 12: ___ | 13: ___ | 14: ___ | 15: ___ | 16: ___ | 17: ___ | 18: ___ | 19: ___ | 20: ___ |
| 21: ___ | 22: ___ | 23: ___ | 24: ___ | 25: ___ | 26: ___ | 27: ___ | 28: ___ | 29: ___ | 30: ___ |
| 31: ___ | 32: ___ | 33: ___ | 34: ___ | 35: ___ | 36: ___ | 37: ___ | 38: ___ | 39: ___ | 40: ___ |
| 41: ___ | 42: ___ | 43: ___ | 44: ___ | 45: ___ | 46: ___ | 47: ___ | 48: ___ | 49: ___ | 50: ___ |
| 51: ___ | 52: ___ | 53: ___ | 54: ___ | 55: ___ | 56: ___ | 57: ___ | 58: ___ | 59: ___ | 60: ___ |
| 61: ___ | 62: ___ | 63: ___ | 64: ___ | 65: ___ | 66: ___ | 67: ___ | 68: ___ | 69: ___ | 70: ___ |
| 71: ___ | 72: ___ | 73: ___ | 74: ___ | 75: ___ | 76: ___ | 77: ___ | 78: ___ | 79: ___ | 80: ___ |
