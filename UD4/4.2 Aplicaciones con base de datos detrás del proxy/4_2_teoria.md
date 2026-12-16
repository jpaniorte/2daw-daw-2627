---
layout: default
title: "Servidores de aplicaciones — Bloque 4.2: Aplicaciones con base de datos detrás del proxy (Teoría)"
permalink: /servidores-aplicaciones/semana-2/teoria/
---

# Bloque 4.2 — Aplicaciones con base de datos detrás del proxy

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

> En el bloque 4.1 hiciste funcionar «Comandas» v1 en su servidor de aplicaciones, detrás de Nginx. Llega la **v2** y su hoja de requisitos trae una línea nueva: **«necesita una base de datos MariaDB»**. En el restaurante, los cocineros ya cocinan; ahora necesitan una **despensa** (la base de datos) y un **pasillo** seguro entre la cocina y la despensa. Hoy montas la pila completa —Nginx, aplicación y base de datos— con un solo `docker-compose.yml`, que es exactamente lo que desplegarás en la VM.

Se practica **en local con Docker Compose** y, al final, en la VM con HTTPS en `https://app.<alumno>.me`.

## Planificación orientativa

| Sesión | # | Sección |
|--------|---|---------|
| 1 | 1 | Comandas v2: lo que pide ahora el artefacto |
| 1 | 2 | Las tres capas, montadas de verdad |
| 1 | 3 | La base de datos en Docker |
| 1 | 4 | Secretos fuera del artefacto y del repositorio |
| 2 | 5 | Conectar cada artefacto con la base de datos |
| 2 | 6 | Migraciones: el esquema también se despliega |
| 3 | 7 | Sesiones que sobreviven a un reinicio |
| 3 | 8 | Docker Compose para la pila completa |
| 4 | 9 | En la VM: HTTPS y el proxy |
| 4 | 10 | Pruebas de funcionamiento y rendimiento |
| 4 | 11 | Copias de seguridad |
| 4 | 12 | Diagnóstico de la pila |

## 1. Comandas v2: lo que pide ahora el artefacto

```markdown
# Comandas v2 (Java) — Requisitos de despliegue
(todo lo de v1, más:)
- Base de datos: MariaDB 11, base «comandas», usuario propio (no root)
- Conexión: recurso JNDI «jdbc/comandas» (javax.sql.DataSource)
- Esquema inicial: scripts en initdb/ (tabla platos con datos de ejemplo)
- Sesiones: deben sobrevivir a un reinicio del servidor
- Salud: GET /comandas/health → 200 si la aplicación y la BD responden
```

La página `/estado` añade dos comprobaciones: **BD** (conecta y cuenta los platos) y **Sesión** (un contador de visitas que no debe volver a 1 tras reiniciar). Las versiones PHP, Django y .NET piden lo mismo con los nombres de su tecnología (§5).

## 2. Las tres capas, montadas de verdad

En el bloque 2.1 viste la arquitectura en tres capas sobre el papel. Hoy la montas:

```
              red "frontal"                       red "interna" (sin salida al exterior)
Cliente ──HTTPS──▶ Nginx ──HTTP/FastCGI──▶ Aplicación ──TCP 3306──▶ MariaDB
         :443      (presentación)          (lógica)                  (datos)
                   · TLS                   · Tomcat / FPM /           · volumen con los datos
                   · estáticos               Gunicorn / Kestrel       · NUNCA publicada
```

| Capa | Pieza | ¿Publica puertos? |
|------|-------|-------------------|
| Presentación | Nginx | **Sí**: 80 y 443 |
| Lógica | Servidor de aplicaciones | **No**: solo la ve Nginx |
| Datos | MariaDB | **No**: solo la ve la aplicación |

En la VM hay además una segunda barrera: el **NSG** de Azure solo deja pasar 22, 80 y 443. Aunque te equivocaras y publicaras el 3306, no sería accesible desde Internet… pero no cuentes con ello: **no lo publiques**.

## 3. La base de datos en Docker

### 3.1 La imagen y sus variables

| Imagen | Variables de inicialización |
|--------|-----------------------------|
| `mariadb:11.4` | `MARIADB_ROOT_PASSWORD`, `MARIADB_DATABASE`, `MARIADB_USER`, `MARIADB_PASSWORD` |
| `mysql:8.4` | `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` |
| `postgres:17` | `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_USER` |

Con `MARIADB_DATABASE` y `MARIADB_USER`, la imagen crea la base de datos y un usuario con permisos **solo sobre ella**. La aplicación usa ese usuario, **nunca `root`**.

### 3.2 Scripts de arranque: `/docker-entrypoint-initdb.d/`

Los ficheros `.sql`, `.sql.gz` y `.sh` de esa carpeta se ejecutan **en orden alfabético** la **primera vez** que arranca el contenedor, es decir, cuando la carpeta de datos está vacía:

```sql
-- initdb/01-esquema.sql
CREATE TABLE platos (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(80) NOT NULL, precio DECIMAL(5,2));
INSERT INTO platos (nombre, precio) VALUES ('Paella', 12.50), ('Gazpacho', 6.00);
```

```bash
docker run -d --name db \
  -e MARIADB_ROOT_PASSWORD=raiz -e MARIADB_DATABASE=comandas \
  -e MARIADB_USER=comandas -e MARIADB_PASSWORD=secreto \
  -v ./initdb:/docker-entrypoint-initdb.d:ro mariadb:11.4
docker logs db 2>&1 | grep initdb
# [Entrypoint]: /usr/local/bin/docker-entrypoint.sh: running /docker-entrypoint-initdb.d/01-esquema.sql
docker exec db mariadb -ucomandas -psecreto comandas -e "SELECT * FROM platos"
# id	nombre	precio
# 1	Paella	12.50
# 2	Gazpacho	6.00
```

> **Trampa:** si cambias un script de `initdb/` y reinicias, **no pasa nada**: solo se ejecutan con la carpeta de datos vacía. Para que se vuelvan a ejecutar hay que borrar el volumen (y con él, los datos).

> **Trampa:** en MariaDB 11 los clientes se llaman **`mariadb`** y **`mariadb-dump`**. Los nombres antiguos `mysql` y `mysqldump` **ya no existen** en la imagen.

### 3.3 Persistencia: volúmenes

Los datos viven en `/var/lib/mysql`. Si esa carpeta no es un volumen, **están dentro del contenedor y mueren con él**:

| Acción | Sin volumen | Con volumen con nombre (`datos:/var/lib/mysql`) |
|--------|-------------|---------------------------------------------------|
| `docker compose restart` | Se conservan | Se conservan |
| `docker compose down` + `up` | **Se pierden** (contenedor nuevo) | Se conservan |
| `docker compose down -v` | Se pierden | **Se pierden** (`-v` borra los volúmenes) |

`docker compose down -v` es el «borrón y cuenta nueva»: útil en desarrollo, catastrófico en producción.

## 4. Secretos fuera del artefacto y del repositorio

Lo dijimos en el bloque 2.2: **la configuración y los secretos no van en el artefacto**. Ahora añadimos: **ni en el repositorio**.

```bash
# .env  (NO se sube: está en .gitignore)
DB_ROOT_PASSWORD=8f3k-Lr2q-Zp9w
DB_PASSWORD=Vx7n-Qe4t-Hm2c
DB_USER=comandas
DB_NAME=comandas
```

```bash
# .env.example  (SÍ se sube: documenta qué variables hacen falta, sin valores reales)
DB_ROOT_PASSWORD=
DB_PASSWORD=
DB_USER=comandas
DB_NAME=comandas
```

Docker Compose lee el `.env` de la carpeta del proyecto y sustituye `${VARIABLE}` en el `docker-compose.yml`:

```yaml
services:
  db:
    image: mariadb:11.4
    environment:
      MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
      MARIADB_DATABASE: ${DB_NAME}
      MARIADB_USER: ${DB_USER}
      MARIADB_PASSWORD: ${DB_PASSWORD}
```

Para comprobar qué valores quedan sin publicarlos, `docker compose config` muestra el fichero con las variables ya sustituidas.

| Dónde poner un secreto | ¿Bien? |
|------------------------|--------|
| En el código o en el artefacto | **No**: se distribuye con cada copia |
| En el `docker-compose.yml` del repositorio | **No**: queda en el historial de Git para siempre |
| En un `.env` fuera de Git | Sí, para este curso |
| *Docker secrets*, un gestor de secretos (Azure Key Vault…), secretos de GitHub Actions | Sí: lo profesional (los de GitHub, en la UD5) |

> Si un secreto llega a subirse a GitHub, **borrarlo del fichero no basta**: sigue en el historial. Hay que **cambiar la contraseña**.

## 5. Conectar cada artefacto con la base de datos

En las cuatro pilas el patrón es el mismo: **el artefacto dice «necesito una conexión llamada X»** y **tú le das los datos** (servidor, usuario, contraseña) desde fuera. Lo que cambia es el nombre de cada pieza.

### 5.1 Java: JDBC, *pool* y `DataSource`

- **JDBC** es la API estándar de Java para hablar con bases de datos. Cada motor tiene su ***driver*** (un `.jar`).
- La **cadena de conexión** (URL JDBC) dice motor, servidor, puerto y base: `jdbc:mariadb://db:3306/comandas`.
- Abrir una conexión es caro (TCP, autenticación…). Un ***pool* de conexiones** mantiene varias abiertas y las presta a cada petición. Tomcat trae uno (`tomcat-dbcp.jar` en `lib/`).
- Un **`DataSource`** es el objeto que entrega conexiones del *pool*. Tomcat lo crea y lo publica por **JNDI**; la aplicación solo lo pide por su nombre.

```xml
<!-- conf/Catalina/localhost/comandas.xml -->
<Context>
  <Resource name="jdbc/comandas" auth="Container" type="javax.sql.DataSource"
            driverClassName="org.mariadb.jdbc.Driver"
            url="jdbc:mariadb://db:3306/comandas"
            username="${DB_USER}" password="${DB_PASSWORD}"
            maxTotal="20" maxIdle="5" maxWaitMillis="5000"/>
  <Valve className="org.apache.catalina.valves.RemoteIpValve"/>
</Context>
```

| Atributo | Significado |
|----------|-------------|
| `name` | El nombre que pide la aplicación (`java:comp/env/jdbc/comandas`) |
| `url` | `db` es el **nombre del servicio** en Compose: Docker lo resuelve por DNS |
| `username` / `password` | Desde variables de entorno (`EnvironmentPropertySource`, bloque 4.1 §6.2) |
| `maxTotal` | Máximo de conexiones abiertas a la vez |
| `maxWaitMillis` | Cuánto espera una petición si el *pool* está agotado antes de dar error |

> `type="javax.sql.DataSource"` **no** es un error con Tomcat 10: `javax.sql` es parte de Java SE y no cambió de nombre. Solo cambiaron los paquetes de Java EE (`javax.servlet` y compañía).

**El *driver* va en `lib/` de Tomcat**, no en el WAR, porque quien abre las conexiones es el *pool* del servidor. Si falta:

```
[FALTA] Base de datos: ClassNotFoundException: org.mariadb.jdbc.Driver
```

(Y si lo que falta es el `<Resource>`, la aplicación no encuentra la conexión y el error es otro: `SQLException: No suitable driver`.)

```yaml
volumes:
  - ./drivers/mariadb-java-client-3.5.6.jar:/usr/local/tomcat/lib/mariadb-java-client.jar:ro
```

…o, mejor, en la imagen propia: `COPY mariadb-java-client-3.5.6.jar /usr/local/tomcat/lib/`.

### 5.2 PHP: PDO

PHP se conecta con **PDO** usando un DSN que el código construye a partir de variables de entorno:

```php
$pdo = new PDO(
    sprintf('mysql:host=%s;dbname=%s;charset=utf8mb4', getenv('DB_HOST'), getenv('DB_NAME')),
    getenv('DB_USER'), getenv('DB_PASSWORD')
);
```

**Trampa:** la imagen `php:8.3-fpm` trae PDO, pero **no el *driver* de MySQL/MariaDB**:

```bash
docker run --rm php:8.3-fpm php -m | grep -iE "pdo|mysql"
# mysqlnd
# PDO
# pdo_sqlite          ← no hay pdo_mysql
```

El error será `could not find driver`. Hace falta una imagen propia:

```dockerfile
FROM php:8.3-fpm
RUN docker-php-ext-install pdo_mysql \
 && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
```

En PHP no hay *pool* en el servidor: cada petición abre su conexión (PDO puede reutilizarlas con `PDO::ATTR_PERSISTENT`).

### 5.3 Django: `DATABASES`

```python
# settings.py (lo escribe desarrollo)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",       # sirve para MySQL y MariaDB
        "HOST": os.environ["DB_HOST"],
        "NAME": os.environ["DB_NAME"],
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
        "CONN_MAX_AGE": 60,                         # reutiliza la conexión 60 s
    }
}
```

El *driver* es el paquete `mysqlclient` (en `requirements.txt`), que **se compila al instalarlo** y necesita paquetes del sistema en la imagen: `pkg-config`, `default-libmysqlclient-dev` y `build-essential`. Si faltan, el `pip install` falla al construir la imagen, no al desplegar.

### 5.4 .NET: la cadena de conexión

```json
// appsettings.json (dentro del artefacto, sin contraseña)
{ "ConnectionStrings": { "Comandas": "Server=localhost;Database=comandas;User=comandas;" } }
```

```yaml
environment:
  ConnectionStrings__Comandas: "Server=db;Port=3306;Database=comandas;User=comandas;Password=${DB_PASSWORD}"
```

La variable de entorno sobrescribe la clave de `appsettings.json` (bloque 4.1 §11.3). El *driver* (MySqlConnector o Pomelo para Entity Framework Core) va **dentro** del artefacto, como una dependencia más: no hay que instalar nada en el servidor.

### 5.5 Resumen

| | Java | PHP | Django | .NET |
|---|---|---|---|---|
| Lo que pide el artefacto | Recurso JNDI `jdbc/comandas` | `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Las mismas variables | `ConnectionStrings:Comandas` |
| Dónde lo configuras | `<Resource>` en el fichero de contexto | Variables de entorno | Variables de entorno | `ConnectionStrings__Comandas` |
| Dónde va el *driver* | **`lib/` de Tomcat** (servidor) | **Extensión `pdo_mysql`** (imagen) | `mysqlclient` en `requirements.txt` (imagen) | Dentro del artefacto |
| *Pool* de conexiones | En el servidor (DBCP) | No (una conexión por petición) | `CONN_MAX_AGE` | En el *driver* |

## 6. Migraciones: el esquema también se despliega

Cuando la v3 de la aplicación necesite una columna nueva (`platos.alergenos`), alguien tiene que hacer el `ALTER TABLE` **antes** de que arranque la nueva versión. Eso es una **migración**: un script versionado que lleva el esquema de una versión a la siguiente.

| Tecnología | Herramienta | Comando |
|------------|-------------|---------|
| Java | Flyway, Liquibase | `flyway migrate` (o al arrancar la aplicación) |
| PHP | Doctrine Migrations, Laravel | `php artisan migrate` |
| Django | Integrada | `python manage.py migrate` |
| .NET | Entity Framework Core | `dotnet ef database update` (o un *bundle* de migraciones) |

`initdb/` solo sirve para la **primera vez**; las migraciones sirven **siempre**. La herramienta apunta en una tabla de la propia base de datos qué migraciones ya aplicó (`django_migrations`, `flyway_schema_history`…).

Enlace con el bloque 2.2 (*rollback*): volver a la versión anterior del artefacto es fácil; **deshacer una migración no siempre lo es** (si borraste una columna, esos datos ya no existen). Por eso: **copia de seguridad antes de migrar** (§11) y migraciones que solo **añaden** (columnas nuevas, opcionales) siempre que se pueda.

## 7. Sesiones que sobreviven a un reinicio

### 7.1 Cómo guarda Tomcat las sesiones

Recuerda el bloque 2.1: la sesión es el **número de mesa**. El servidor guarda los datos y el cliente solo lleva la cookie (`JSESSIONID` en Java). La duración se fija en el `web.xml`:

```xml
<session-config>
  <session-timeout>30</session-timeout>   <!-- minutos sin actividad -->
</session-config>
```

Por defecto, Tomcat guarda las sesiones **en memoria** (y al pararse de forma ordenada las vuelca a `work/`). Con Docker, `work/` está dentro del contenedor: al recrearlo, **todos los usuarios pierden la sesión**.

### 7.2 Sesiones persistentes: `PersistentManager`

```xml
<!-- dentro del <Context> de conf/Catalina/localhost/comandas.xml -->
<Manager className="org.apache.catalina.session.PersistentManager" maxIdleBackup="1">
  <Store className="org.apache.catalina.session.FileStore"
         directory="/usr/local/tomcat/sesiones"/>
</Manager>
```

```yaml
volumes:
  - sesiones:/usr/local/tomcat/sesiones
```

Tomcat copia cada sesión al almacén (`FileStore`, un fichero por sesión) tras 1 s sin actividad. Comprobado:

```bash
curl -s -c cj localhost:8080/comandas/estado | head -1
# Sesion 945440A4 visitas=1
curl -s -b cj localhost:8080/comandas/estado | head -1
# Sesion 945440A4 visitas=2
docker compose down && docker compose up -d        # contenedores nuevos, volúmenes intactos
curl -s -b cj localhost:8080/comandas/estado | head -1
# Sesion 945440A4 visitas=3                         ← la misma sesión
docker compose down -v && docker compose up -d     # sin volúmenes
curl -s -b cj localhost:8080/comandas/estado | head -1
# Sesion 63EB7144 visitas=1                         ← sesión nueva
```

Con `JDBCStore` en lugar de `FileStore`, las sesiones se guardan en una tabla de la base de datos.

### 7.3 Y en las otras pilas

| Pila | Dónde guarda las sesiones por defecto | Qué hacer para que sobrevivan |
|------|----------------------------------------|-------------------------------|
| PHP | Ficheros en `/tmp` del contenedor | Volumen en `session.save_path`, o Redis |
| Django | **En la base de datos** (tabla `django_session`) | Nada: ya sobreviven |
| .NET | Las cookies se cifran con unas claves (*Data Protection*) guardadas **en el contenedor** | Persistir esas claves en un volumen; si no, tras recrear el contenedor todas las cookies dejan de valer |

### 7.4 Varias instancias detrás del balanceador

Enlace con el bloque 3.2.2: si hay **dos** contenedores de la aplicación, cada uno tiene sus sesiones.

| Estrategia | Cómo | Pega |
|------------|------|------|
| **Sesiones pegajosas** | `ip_hash` en el `upstream` de Nginx: el mismo cliente va siempre al mismo servidor | Si ese servidor cae, sus usuarios pierden la sesión; reparto desigual |
| **Sesiones compartidas** | Todas las instancias guardan las sesiones en el mismo sitio (BD, Redis) | Una pieza más, pero cualquier instancia atiende a cualquier cliente |

Las sesiones compartidas son la solución de verdad; las pegajosas, el parche.

## 8. Docker Compose para la pila completa

```yaml
# docker-compose.yml — Comandas v2 (Java)
services:
  nginx:
    image: nginx:1.30
    ports: ["80:80", "443:443"]
    volumes:
      - ./nginx/app.conf:/etc/nginx/conf.d/default.conf:ro
    networks: [frontal]
    depends_on:
      app: { condition: service_healthy }
    restart: unless-stopped

  app:
    build: ./app                       # FROM tomcat:10.1-jdk17 + driver + WAR
    environment:
      DB_USER: ${DB_USER}
      DB_PASSWORD: ${DB_PASSWORD}
      JAVA_OPTS: "-Dorg.apache.tomcat.util.digester.PROPERTY_SOURCE=org.apache.tomcat.util.digester.EnvironmentPropertySource"
    volumes:
      - ./app/comandas.xml:/usr/local/tomcat/conf/Catalina/localhost/comandas.xml:ro
      - sesiones:/usr/local/tomcat/sesiones
    networks: [frontal, interna]
    depends_on:
      db: { condition: service_healthy }
    healthcheck:
      test: ["CMD", "curl", "-fs", "http://localhost:8080/comandas/health"]
      interval: 10s
      start_period: 30s
      retries: 3
    restart: unless-stopped

  db:
    image: mariadb:11.4
    environment:
      MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
      MARIADB_DATABASE: ${DB_NAME}
      MARIADB_USER: ${DB_USER}
      MARIADB_PASSWORD: ${DB_PASSWORD}
    volumes:
      - datos:/var/lib/mysql
      - ./initdb:/docker-entrypoint-initdb.d:ro
    networks: [interna]
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 5s
      retries: 10
    restart: unless-stopped

networks:
  frontal:
  interna:
    internal: true                     # sin salida a Internet

volumes:
  datos:
  sesiones:
```

### 8.1 Redes

- `nginx` solo está en `frontal`; `db` solo en `interna`. **Nginx no puede hablar con la base de datos**, ni falta que le hace.
- `app` está en las dos: es el único puente.
- `internal: true` impide que los contenedores de esa red salgan a Internet. Una base de datos no necesita descargar nada.
- **`db` no tiene `ports`.** Para consultarla desde tu máquina: `docker compose exec db mariadb -u comandas -p comandas`.

### 8.2 Orden de arranque: `depends_on` con `healthcheck`

Del bloque 1.2.3: `depends_on` a secas solo espera a que el contenedor **arranque**, no a que esté **listo**. MariaDB tarda unos segundos en aceptar conexiones, y Tomcat en desplegar. Con `condition: service_healthy`, Compose espera a que el `healthcheck` del otro servicio pase:

```
 Container t45-db-1 Started
 Container t45-db-1 Healthy        ← hasta aquí no arranca la aplicación
 Container t45-app-1 Started
```

| Imagen | Herramienta para el `healthcheck` |
|--------|-----------------------------------|
| `mariadb` | `healthcheck.sh --connect --innodb_initialized` (viene en la imagen) |
| `tomcat` | `curl` (viene en la imagen) |
| `php:fpm` | FPM no habla HTTP: la salud se comprueba **a través de Nginx**, o con su `ping.path` y un cliente FastCGI |
| `python:slim` | **No trae `curl`**: `python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/')"` |
| `dotnet/aspnet` | **No trae `curl`**: instalarlo en la imagen propia o que la aplicación incluya su propia comprobación |

### 8.3 Las otras pilas

El esqueleto es el mismo; solo cambia el servicio `app` (y, en PHP, Nginx monta también el código):

| | Servicio `app` | Conexión a la BD |
|---|---|---|
| PHP | `build:` con `FROM php:8.3-fpm` + `pdo_mysql` | `DB_HOST: db`, `DB_USER`, `DB_PASSWORD`… |
| Django | `command: sh -c "python manage.py migrate && python manage.py collectstatic --noinput && gunicorn ..."` | Las mismas variables |
| .NET | `image: dotnet/aspnet:8.0`, `user: app` | `ConnectionStrings__Comandas` |

## 9. En la VM: HTTPS y el proxy

En la VM, Nginx ya tiene los certificados de Let's Encrypt (bloque 3.2.1). La aplicación se publica en un subdominio nuevo:

1. **DNS:** un registro para `app.<alumno>.me` que apunte a la VM (CNAME a `<alumno>.me` o A a la IP).
2. **Certificado:** ampliar el de Let's Encrypt con `app.<alumno>.me` (o uno nuevo).
3. **Nginx:** un `server` con TLS que pase a la aplicación, con todo lo del bloque 3.2.2:

```nginx
server {
    listen 443 ssl;
    server_name app.alumno.me;
    ssl_certificate     /etc/letsencrypt/live/alumno.me/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/alumno.me/privkey.pem;

    location / {
        proxy_pass http://app:8080;          # Tomcat, Gunicorn o Kestrel
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
server {
    listen 80;
    server_name app.alumno.me;
    return 301 https://$host$request_uri;
}
```

Aquí es donde se nota la configuración del bloque 4.1: **sin** `RemoteIpValve` / `SECURE_PROXY_SSL_HEADER` / `ForwardedHeaders`, la aplicación cree que la visitan por HTTP, genera enlaces `http://` y Nginx los redirige a `https://`. En el peor caso, el resultado es un **bucle de redirecciones**.

## 10. Pruebas de funcionamiento y rendimiento

### 10.1 Una ruta de salud

`/health` es una URL pensada **para máquinas**: Docker, el balanceador o la monitorización la consultan periódicamente.

| Tipo | Pregunta | Si falla |
|------|----------|----------|
| ***Liveness*** («¿estás vivo?») | ¿El proceso responde? | Reiniciar el contenedor |
| ***Readiness*** («¿estás listo?») | ¿Puede atender peticiones (BD conectada, aplicación desplegada)? | No mandarle tráfico todavía |

El `/health` de Comandas v2 es de *readiness*: devuelve **200** si conecta con la base de datos y **503** si no. Es el que usa el `healthcheck` del servicio `app`.

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://app.alumno.me/comandas/health
# 200
docker compose ps
# NAME   ...  STATUS
# app    ...  Up 2 minutes (healthy)
```

### 10.2 Estático frente a dinámico con `ab`

Como en el bloque 3.2.2 (y con las mismas reglas: **solo contra tu VM o en local**, pruebas cortas):

```bash
ab -n 1000 -c 10 https://app.alumno.me/comandas/static/estilo.css   # estático
ab -n 1000 -c 10 https://app.alumno.me/comandas/platos              # dinámico + BD
```

Lo que se espera ver: el **dinámico** da **muchas menos peticiones por segundo**, porque cada petición ejecuta código y consulta la base de datos. Ese es el argumento para que **Nginx sirva los estáticos** (o los guarde en caché) y para el *pool* de conexiones.

Para localizar las peticiones lentas, el log de acceso puede apuntar cuánto tardó cada una: en Nginx, `$request_time` y `$upstream_response_time` (bloque 3.2.2); en Tomcat, el patrón `%D` (milisegundos) de `AccessLogValve`.

## 11. Copias de seguridad

### 11.1 Volcado lógico: `mariadb-dump`

Un **volcado** es un fichero `.sql` con las sentencias que recrean la base de datos:

```bash
# copia
docker compose exec -T db sh -c 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" --single-transaction comandas' \
  > copias/comandas-$(date +%F).sql

# restauración
docker compose exec -T db sh -c 'mariadb -u root -p"$MARIADB_ROOT_PASSWORD" comandas' < copias/comandas-2027-01-12.sql
```

- `sh -c '…'` con comillas simples hace que `$MARIADB_ROOT_PASSWORD` se lea **dentro** del contenedor (es una variable del servicio `db`): la contraseña no aparece en tu terminal ni en el historial.
- `-T` quita la terminal interactiva de `exec`; sin él, la redirección `>` o `<` no funciona bien.
- `--single-transaction` hace una copia coherente **sin bloquear** las tablas (InnoDB).
- En **PostgreSQL** el equivalente es `pg_dump` / `psql` (o `pg_restore`).
- En MariaDB 11 es `mariadb-dump`; en MySQL, `mysqldump`.

### 11.2 Copiar el volumen

También se puede copiar la carpeta de datos entera (con la base de datos **parada**, o la copia puede quedar corrupta):

```bash
docker compose stop db
docker run --rm -v <proyecto>_datos:/datos:ro -v "$PWD/copias":/copias alpine \
  tar czf /copias/datos-$(date +%F).tgz -C /datos .
docker compose start db
```

| | Volcado (`mariadb-dump`) | Copia del volumen |
|---|---|---|
| Parar la BD | No | Sí |
| Restaurar en otra versión del motor | Sí | Arriesgado |
| Legible y editable | Sí (SQL) | No |
| Tamaño y velocidad con bases grandes | Peor | Mejor |

### 11.3 Copias y despliegues

Una copia que nunca se ha restaurado **no es una copia**: prueba la restauración. Y haz una **antes de cada migración** (§6): si la nueva versión falla, el *rollback* es volver al artefacto anterior **y** a los datos anteriores.

## 12. Diagnóstico de la pila

El primer comando, siempre: **`docker compose ps`** (qué está levantado y qué está *healthy*) y **`docker compose logs <servicio>`**.

| Síntoma | Causa probable | Dónde mirar |
|---------|----------------|-------------|
| **502** de Nginx | La aplicación está parada, arrancando o escuchando en otro puerto o interfaz | `docker compose ps`, log de errores de Nginx (`connect() failed`) |
| **504** de Nginx | La aplicación tarda demasiado (consulta lenta, *pool* agotado) | Log de la aplicación, `maxWaitMillis` |
| La aplicación arranca antes que la BD y falla | `depends_on` sin `condition: service_healthy` | `docker compose logs app` |
| `ClassNotFoundException: org.mariadb.jdbc.Driver` | Falta el *driver* en `lib/` de Tomcat | Volumen o `COPY` del `.jar` |
| `could not find driver` (PHP) | Falta la extensión `pdo_mysql` | `php -m` en el contenedor |
| `Access denied for user` | Contraseña distinta en la aplicación y en la BD | `.env`; recuerda que la BD solo lee las variables **la primera vez** |
| `Unknown host` / `Name or service not known` | La aplicación busca la BD con un nombre que no es el del servicio, o no están en la misma red | `url`/`DB_HOST` = nombre del servicio; `networks` |
| Los datos desaparecen tras `down` | No hay volumen en `/var/lib/mysql` (o se usó `down -v`) | `docker volume ls` |
| Los usuarios pierden la sesión al reiniciar | Sesiones en memoria o dentro del contenedor | `PersistentManager` + volumen (§7) |
| Bucle de redirecciones al activar HTTPS | La aplicación no sabe que llegó por HTTPS | `X-Forwarded-Proto` + ajuste de cada pila (§9) |

> **Trampa de `Access denied`:** cambiar `DB_PASSWORD` en el `.env` no cambia la contraseña del usuario de MariaDB: las variables `MARIADB_*` solo se aplican al **crear** la base de datos. O cambias la contraseña con `ALTER USER`, o (en desarrollo) borras el volumen.

## Resumen

- **Tres capas**: Nginx (único con puertos publicados) → aplicación → base de datos (solo en una red interna). La aplicación es el único puente.
- La BD en Docker se inicializa con variables (`MARIADB_DATABASE`, `MARIADB_USER`…) y con los scripts de **`/docker-entrypoint-initdb.d/`**, que **solo se ejecutan la primera vez**.
- **Sin volumen, los datos mueren con el contenedor.** `down -v` borra los volúmenes.
- **Secretos en `.env`** (en `.gitignore`), con un `.env.example` versionado. Un secreto subido a Git se cambia, no se borra.
- Cada pila conecta igual, con otros nombres: **`<Resource>` JNDI con el *driver* en `lib/`** (Tomcat), **PDO + `pdo_mysql`** (PHP), **`DATABASES`** (Django) y **`ConnectionStrings__X`** (.NET). El *pool* de conexiones evita abrir una conexión por petición.
- Las **migraciones** despliegan los cambios de esquema; `initdb` solo sirve para el principio. Copia de seguridad antes de migrar.
- **Sesiones persistentes** en Tomcat con `PersistentManager` + volumen; con varias instancias, sesiones compartidas mejor que pegajosas (`ip_hash`).
- **`depends_on` + `healthcheck` + `condition: service_healthy`** resuelve el «arrancado pero no listo». Ojo: no todas las imágenes traen `curl`.
- Detrás de HTTPS, sin el ajuste de cabeceras de cada pila, la aplicación genera enlaces `http://` y puede entrar en bucle.
- **`/health`** para las máquinas (*readiness*: 200 o 503); **`ab`** para comparar estático y dinámico.
- Copias con **`mariadb-dump`** (en MariaDB 11 ya no hay `mysqldump`) o copiando el volumen con la BD parada; **una copia que no se ha restaurado no es una copia**.
