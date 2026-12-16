---
layout: default
title: "Servidores de aplicaciones — Bloque 4.2: Aplicaciones con base de datos detrás del proxy (Prácticas)"
permalink: /servidores-aplicaciones/semana-2/practicas/
---

# Práctica 4.2 — La despensa

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## El encargo

Desarrollo entrega **Comandas v2**: los mismos cuatro artefactos, que ahora **leen la carta de una base de datos MariaDB** y guardan un contador de visitas en la **sesión**.

| Tecnología | Artefacto | Debe responder en |
|------------|-----------|-------------------|
| Java | `java/comandas.war` | `http://java.localhost/` |
| PHP | `php/comandas-php/` | `http://php.localhost/` |
| Python | `django/comandas-django/` | `http://django.localhost/` |
| .NET | `dotnet/comandas-dotnet/` | `http://dotnet.localhost/` |

**Haz lo necesario para que los cuatro artefactos sean alcanzables a través de Nginx y funcionen con una base de datos.**

Reglas (las de la 4.1, más tres):

1. Un único `compose.yaml`: Nginx, los cuatro servidores de aplicaciones y **una MariaDB compartida**.
2. Solo Nginx publica puertos. **La base de datos no es accesible ni desde fuera ni desde Nginx.**
3. Los artefactos no se tocan.
4. **Ninguna contraseña** en el `compose.yaml` ni en ningún fichero que se suba a Git.
5. **Los datos y las sesiones sobreviven** a `docker compose down` + `docker compose up -d`.
6. Las cuatro páginas `/estado` salen enteras en `[OK]` y las cuatro `/health` responden **200**.

## Cómo funciona esta práctica

- Como en la 4.1: en local con Docker (o en la VM), puntos de control 🧑‍🏫, preguntas ❓ y evidencias 📸.
- **Partes de tu práctica 4.1**: la v2 trae las mismas exigencias que la v1, más las de la base de datos. Lee los **cuatro `REQUISITOS.md` nuevos**: la sección «Novedades» es lo que cambia.
- Teoría del **bloque 4.2** (§).

| Parte | Tiempo aprox. |
|-------|---------------|
| 0. Preparación | 5 min |
| 1. La base de datos | 10 min |
| 2. Conectar los cuatro artefactos | 25 min |
| 3. Sesiones que sobreviven | 10 min |
| 4. Pruebas, copia de seguridad y diagnóstico | 10 min |

---

## 0. Preparación (5 min)

```bash
cp -r ~/daw/4.1 ~/daw/4.2 && cd ~/daw/4.2
(cd ~/daw/4.1 && docker compose down)      # libera el puerto 80
rm -rf handson && unzip ~/Descargas/4_2_handson.zip
```

```
~/daw/4.2/
├── compose.yaml, nginx/, java/, php/, django/ …   ← tu trabajo de la 4.1
└── handson/
    ├── java/  php/  django/  dotnet/   ← artefactos v2 y sus REQUISITOS.md
    └── initdb/01-esquema.sql           ← tabla «platos» con la carta
```

Si arrancas ya, las cuatro aplicaciones responden, pero sin carta:

```
[FALTA] Base de datos: …
```

> **Trampa:** si sustituyes un artefacto que está montado como volumen (como acabas de hacer con `handson/`), el contenedor en marcha **sigue viendo el antiguo**. Recrea los servicios: `docker compose up -d --force-recreate`.

---

## 1. La base de datos (10 min)

**Teoría:** §2, §3, §4 y §8.

### Lo que tienes que conseguir

- Un servicio **`db`** con **MariaDB 11.4**, una base de datos `comandas` y un **usuario propio** para las aplicaciones (no `root`).
- El esquema inicial de `handson/initdb/` cargado **al crear** la base de datos.
- Los datos en un **volumen con nombre**.
- Un **`healthcheck`**, y que las aplicaciones **no arranquen** hasta que la base de datos esté *healthy*.
- **Dos redes**: una para Nginx y las aplicaciones, y otra **interna** (`internal: true`) para las aplicaciones y la base de datos.
- Las contraseñas en **`.env`**, y un `.env.example` sin valores.

### Pistas

- Las variables de inicialización de la imagen y la carpeta de scripts: §3.1 y §3.2.
- La imagen trae su propio script de comprobación de salud: §8.2.
- Para consultar la base de datos no hace falta publicarla: `docker compose exec db mariadb -u comandas -p comandas`.

### Compruébalo

```bash
docker compose up -d db
docker compose ps db
# db   ...   Up 20 seconds (healthy)
docker compose exec db mariadb -u comandas -p comandas -e "SELECT * FROM platos"
# id  nombre             precio
# 1   Paella valenciana  13.50
# ...
docker compose exec nginx getent hosts db || echo "Nginx no ve la base de datos"
# Nginx no ve la base de datos
```

❓ **P1.** Cambias una línea de `initdb/01-esquema.sql`, haces `docker compose restart db` y no cambia nada. ¿Por qué? ¿Qué tendrías que hacer y qué perderías?

❓ **P2.** ¿Qué diferencia hay entre `depends_on: [db]` y `depends_on: { db: { condition: service_healthy } }`? ¿Qué pasaría con el primero?

---

## 2. Conectar los cuatro artefactos (25 min)

**Teoría:** §5 (cada pila tiene su apartado) y §6.

El patrón es el mismo en los cuatro: **el artefacto pide una conexión con un nombre, y tú le das los datos desde fuera**. Lo que cambia es dónde y cómo.

| | Qué pide el artefacto | Lo que te vas a encontrar |
|---|---|---|
| **Java** | El recurso JNDI `jdbc/comandas` y el *driver* de MariaDB | `[FALTA] Base de datos: SQLException: No suitable driver` mientras no exista el `<Resource>`; después, `ClassNotFoundException: org.mariadb.jdbc.Driver` si el *driver* no está en el sitio correcto |
| **PHP** | Las variables `DB_*` y la extensión `pdo_mysql` | `[FALTA] Base de datos: falta la extensión pdo_mysql en PHP` |
| **Django** | Las variables `DB_*`, el *driver* `mysqlclient` compilado y las migraciones | El `pip install` falla al construir la imagen (`pkg-config: not found`) si faltan los paquetes del sistema; después, `[FALTA] Tablas de Django: no existen (falta ejecutar «python manage.py migrate»)` |
| **.NET** | La cadena de conexión `ConnectionStrings:Comandas` | `[FALTA] Base de datos: InvalidOperationException: la cadena de conexión ConnectionStrings:Comandas está vacía` |

### Pistas

- **Java:** el *driver* no va en el WAR, sino en `lib/` de Tomcat (§5.1); la URL de descarga está en `REQUISITOS.md`. Usuario y contraseña en el `<Resource>` desde **variables de entorno** (teoría 4.1 §6.2): no escribas la contraseña en el XML.
- **PHP:** necesitas ampliar tu Dockerfile (§5.2).
- **Django:** `migrate` se ejecuta en cada arranque, **antes** de Gunicorn y con la base de datos ya lista (§8.3).
- **.NET:** en Compose puedes construir el valor de una variable con otras: `"…;Password=${DB_PASSWORD}"`.
- Todas usan el **nombre del servicio** (`db`) como servidor: Docker lo resuelve en la red interna.

### Compruébalo

```bash
for t in java php django dotnet; do curl -s http://$t.localhost/estado | grep "Base de datos"; done
# [OK]    Base de datos: conectada (4 platos)
# [OK]    Base de datos: conectada (4 platos)
# [OK]    Base de datos: conectada (4 platos)
# [OK]    Base de datos: conectada (4 platos)
```

La portada de cada una (`http://java.localhost/`…) muestra ahora la carta de la base de datos.

❓ **P3.** En Java, el *driver* va en `lib/` de Tomcat; en .NET, dentro del artefacto; en PHP, en la imagen. ¿Por qué en Java no va dentro del WAR?

❓ **P4.** Explica qué hace un *pool* de conexiones y qué significan `maxTotal` y `maxWaitMillis` en tu `<Resource>`.

📸 **E1.** Las cuatro líneas `Base de datos: conectada` y tu `compose.yaml` (las partes de `db`, redes y volúmenes).

🧑‍🏫 **Punto de control 1:** enseña al profesor las cuatro aplicaciones con la carta de la base de datos, el `.env` fuera de Git y que Nginx no resuelve `db`.

---

## 3. Sesiones que sobreviven (10 min)

**Teoría:** §7.

Cada `/estado` muestra un **contador de visitas** de la sesión. Usa un fichero de cookies para que `curl` se comporte como un navegador:

```bash
for t in java php django dotnet; do
  printf "%-7s " $t; curl -s -c cj-$t -b cj-$t http://$t.localhost/estado | grep -o "visitas = [0-9]*"
done
# java    visitas = 1
# ...
```

Repítelo un par de veces (el contador sube), y después:

```bash
docker compose down          # SIN -v
docker compose up -d
# repite el bucle de curl
```

### Lo que tienes que conseguir

El contador **sigue subiendo** en las cuatro tras el `down` + `up`. Una de las cuatro lo consigue sin hacer nada; las otras tres, no.

### Pistas

- **Java:** `PersistentManager` con un almacén en un volumen (§7.2).
- **PHP:** `session.save_path` apuntando a un volumen. La carpeta debe existir **en la imagen** y ser de `www-data` (los procesos de PHP-FPM la escriben con ese usuario).
- **.NET:** las claves de Data Protection (la ruta sale en `/estado`) en un volumen. Mismo problema de permisos, pero con el usuario `app`.
- **Django:** ¿dónde guarda las sesiones? (`REQUISITOS.md`).

❓ **P5.** ¿Cuál de las cuatro conservaba la sesión sin hacer nada y por qué? ¿Qué le pasaba a .NET exactamente: se perdían los datos de la sesión o la cookie dejaba de valer?

❓ **P6.** Si mañana hubiera **dos** contenedores de la aplicación Java detrás de Nginx, ¿bastaría con tu `PersistentManager` con `FileStore`? ¿Qué alternativas hay?

📸 **E2.** El bucle con los cuatro contadores **antes y después** de `down` + `up`.

🧑‍🏫 **Punto de control 2:** enseña al profesor los contadores sobreviviendo al reinicio y dónde se guarda cada tipo de sesión.

---

## 4. Pruebas, copia de seguridad y diagnóstico (10 min)

**Teoría:** §10, §11 y §12.

### 4.1 Salud

Añade un `healthcheck` a los servicios `java`, `django` y `dotnet` que use su `/health`, y haz que Nginx espere a que estén *healthy*.

{% raw %}
```bash
for t in java php django dotnet; do printf "%-7s " $t; curl -s -o /dev/null -w "%{http_code}\n" http://$t.localhost/health; done
docker compose ps --format '{{.Service}}\t{{.Status}}'
# java    Up 2 minutes (healthy)
# ...
```
{% endraw %}

> **Trampas:** la imagen de .NET y la de `python:slim` **no traen `curl`** (§8.2). Y el `healthcheck` de Django llama desde **dentro** del contenedor, con `Host: localhost`: ¿está ese nombre en `DJANGO_ALLOWED_HOSTS`?

Ahora **para la base de datos** (`docker compose stop db`) y repite el bucle de `/health`:

```
java    503
php     503
django  503
dotnet  503
```

Vuelve a arrancarla (`docker compose start db`).

### 4.2 502

Para la aplicación Java (`docker compose stop java`) y pide `http://java.localhost/`. Busca la línea correspondiente en los logs de Nginx. Vuelve a arrancarla.

### 4.3 Estático frente a dinámico

Lanza `ab` desde un contenedor en la red de Nginx. El nombre de la red es `<proyecto>_<red>`, y el proyecto es el nombre de la carpeta sin puntos (`4.2` → `42`); compruébalo con `docker network ls`:

```bash
docker run --rm --network 42_frontal httpd:2.4-alpine \
  ab -q -n 500 -c 10 -H "Host: java.localhost" http://nginx/static/estilo.css | grep -E "Failed|Requests per"
docker run --rm --network 42_frontal httpd:2.4-alpine \
  ab -q -n 500 -c 10 -H "Host: java.localhost" http://nginx/ | grep -E "Failed|Requests per"
```

Como referencia, en un portátil: unas 2 500 peticiones/s el CSS frente a unas 600 la portada, que consulta la base de datos.

### 4.4 Copia y restauración

```bash
mkdir -p copias
docker compose exec -T db sh -c 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" --single-transaction comandas' > copias/comandas.sql
```

Borra la carta (`DELETE FROM platos`), comprueba en `/estado` que hay **0 platos**, **restaura** la copia y comprueba que vuelven.

> La contraseña se lee **dentro** del contenedor (`$MARIADB_ROOT_PASSWORD` es una variable del servicio `db`): no aparece en tu terminal ni en el historial. Y `copias/` también va al `.gitignore`.

❓ **P7.** ¿Por qué el dinámico da muchas menos peticiones por segundo? ¿Qué dos cosas de esta unidad ayudan a que eso importe menos?

❓ **P8.** ¿Qué tablas hay en tu copia? ¿Por qué hay tablas que no estaban en `01-esquema.sql`?

📸 **E3.** `/health` en 200 y en 503, la línea del log de Nginx con el 502, las dos salidas de `ab` y la restauración (0 platos → 4 platos).

🧑‍🏫 **Punto de control 3:** enseña al profesor el `docker compose ps` con todo *healthy* y la restauración de la copia.

---

## Ampliación (si terminas antes)

1. **A la VM con HTTPS.** Lleva la pila a la VM y publica **una** de las cuatro aplicaciones en `https://app.<alumno>.me` con el certificado de Let's Encrypt (teoría §9). Comprueba que `/estado` muestra `Esquema ........ https`. ¿Qué ajuste de la práctica 4.1 lo hace posible?
2. **Un usuario por aplicación.** Crea en `initdb/` un script que dé a cada aplicación su propio usuario de base de datos con permisos solo de lectura sobre `platos`. ¿Qué aplicación necesita además permisos para crear tablas, y por qué?
3. **Copia del volumen.** Haz una copia del volumen `datos` con la base de datos parada (teoría §11.2) y compárala en tamaño con el volcado.

---

## Entrega

El **repositorio** de la 4.1, actualizado:

```
compose.yaml
nginx/conf.d/default.conf
java/ROOT.xml, tomcat-users.xml        (el .jar del driver: ¿se sube o se descarga? Justifícalo en el README)
php/Dockerfile
django/Dockerfile
dotnet/Dockerfile                      (si lo has necesitado)
.env.example
.gitignore                             (.env, handson/, copias/)
README.md
```

En el **`README.md`**, añade una sección de **base de datos**: cómo se conecta cada aplicación, dónde están los secretos, qué volúmenes hay y qué guarda cada uno, cómo se hace y se restaura una copia, y qué comprueba cada `healthcheck`.

Y el **documento** con P1–P8 y E1–E3.
