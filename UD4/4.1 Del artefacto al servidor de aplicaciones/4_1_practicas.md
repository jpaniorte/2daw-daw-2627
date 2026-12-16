---
layout: default
title: "Servidores de aplicaciones — Bloque 4.1: Del artefacto al servidor de aplicaciones (Prácticas)"
permalink: /servidores-aplicaciones/semana-1/practicas/
---

# Práctica 4.1 — Cuatro cocinas, una barra

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## El encargo

El equipo de desarrollo ha terminado **Comandas v1** en **cuatro tecnologías** y te entrega un **artefacto de cada una**, con su hoja de requisitos (`REQUISITOS.md`):

| Tecnología | Artefacto | Debe responder en |
|------------|-----------|-------------------|
| Java | `java/comandas.war` | `http://java.localhost/` |
| PHP | `php/comandas-php/` | `http://php.localhost/` |
| Python | `django/comandas-django/` | `http://django.localhost/` |
| .NET | `dotnet/comandas-dotnet/` | `http://dotnet.localhost/` |

**Haz lo necesario para que los cuatro artefactos sean alcanzables lanzando peticiones a Nginx.**

Reglas:

1. **Un único `compose.yaml`** con un Nginx delante y un servidor de aplicaciones por artefacto.
2. **Solo Nginx publica puertos** (el 80). Los servidores de aplicaciones no son accesibles desde fuera.
3. **Los artefactos no se tocan.** Toda la configuración va fuera: variables de entorno, ficheros montados, Dockerfiles propios.
4. El trabajo está terminado cuando **las cuatro páginas `/estado` salen enteras en `[OK]`**.

```bash
for t in java php django dotnet; do curl -s http://$t.localhost/estado | tail -1; done
# Resultado ...... 3/3  ✔ todo en verde
# Resultado ...... 4/4  ✔ todo en verde
# Resultado ...... 5/5  ✔ todo en verde
# Resultado ...... 4/4  ✔ todo en verde
```

## Cómo funciona esta práctica

- Se hace **en local con Docker** (o en la VM: es idéntico). Los nombres `*.localhost` apuntan siempre a tu propia máquina: funcionan con `curl` y con el navegador **sin tocar el DNS ni `/etc/hosts`**.
- La **teoría del bloque 4.1** tiene todo lo que necesitas. Cada parte indica qué secciones (§) mirar.
- Hay **puntos de control 🧑‍🏫**: cuando llegues a uno, **avisa al profesor**.
- **Se entrega** un documento con la **respuesta a cada pregunta ❓** (P1, P2…) y **cada evidencia 📸** (E1, E2…), con el comando y **solo el fragmento relevante** de la salida, más el repositorio (ver *Entrega*).
- Orden recomendado: Java → PHP → Django → .NET. Puedes levantar los servicios de uno en uno (`docker compose up -d nginx java`).

| Parte | Tiempo aprox. |
|-------|---------------|
| 0. Preparación | 10 min |
| 1. Java: Tomcat | 15 min |
| 2. PHP: PHP-FPM | 10 min |
| 3. Django: Gunicorn | 15 min |
| 4. .NET: Kestrel | 10 min |
| 5. Comprobación final | — |

---

## 0. Preparación (10 min)

Descarga **`4_1_handson.zip`** y descomprímelo en tu carpeta de trabajo:

```bash
mkdir -p ~/daw/4.1 && cd ~/daw/4.1
unzip ~/Descargas/4_1_handson.zip
```

```
~/daw/4.1/
└── handson/
    ├── java/     comandas.war              REQUISITOS.md
    ├── php/      comandas-php/             REQUISITOS.md
    ├── django/   comandas-django/          REQUISITOS.md
    └── dotnet/   comandas-dotnet/          REQUISITOS.md
```

**Lee los cuatro `REQUISITOS.md` antes de empezar.** Son tu especificación: lo que no esté ahí, no lo pide el artefacto.

Punto de partida: un Nginx con un servidor por defecto que **cierra la conexión** a cualquier nombre que no sea uno de los cuatro. Irás añadiendo un `server` y un servicio por cada tecnología.

```bash
mkdir -p nginx/conf.d
```

```yaml
# compose.yaml
services:
  nginx:
    image: nginx:1.30
    ports: ["80:80"]
    volumes:
      - ./nginx/conf.d:/etc/nginx/conf.d:ro
```

```nginx
# nginx/conf.d/default.conf
server {
    listen 80 default_server;
    return 444;          # cierra la conexión sin responder
}
```

```bash
docker compose up -d
curl -s http://localhost/ ; echo "código de salida de curl: $?"
# código de salida de curl: 52          ← «Empty reply from server»: el 444 funciona
```

> Recuerda: tras cambiar la configuración de Nginx, `docker compose exec nginx nginx -t && docker compose exec nginx nginx -s reload`. Tras cambiar el `compose.yaml`, `docker compose up -d`.

---

## 1. Java: Tomcat (15 min)

**Teoría:** §3 a §8.

### Lo que tienes que conseguir

- Un servicio `java` con **Tomcat 10.1 y Java 17** que despliegue `comandas.war` **en la raíz** (`http://java.localhost/`, no `/comandas/`).
- El parámetro JNDI **`comandas/local`** con el nombre de tu local.
- El usuario **`jefe`** con el rol **`jefe-cocina`** para entrar en `/admin/`.
- Un `server` en Nginx para `java.localhost` que pase las peticiones a Tomcat **con las cabeceras** que pide `REQUISITOS.md`, y Tomcat configurado para **creérselas**.

### Pistas

- ¿Qué nombre debe tener un WAR para quedar en la raíz? (§5.1). Puedes montarlo con ese nombre sin renombrar el original.
- El fichero de contexto se llama **igual que la aplicación desplegada** (§6.1). Si el nombre no coincide, Tomcat no lo aplica… y no da ningún error.
- Los usuarios y roles van en `tomcat-users.xml` (§7.2), que también montas desde fuera.
- La IP real: §8.1.

### Lo que te vas a encontrar

Un primer intento típico (WAR montado tal cual, `proxy_pass` sin cabeceras) da esto:

```
$ curl -s -o /dev/null -w "%{http_code}\n" http://java.localhost/
404
$ curl -s http://java.localhost/comandas/estado
Contexto ....... /comandas
[FALTA] Configuración «comandas/local»: no está definida en el contexto de Tomcat (ver REQUISITOS.md)
[FALTA] Llega a través de Nginx: no hay cabecera X-Real-IP (¿acceso directo o Nginx no la envía?)
[FALTA] IP real del cliente: la aplicación ve 172.18.0.5 y no puede compararla (falta X-Real-IP)
```

Cuando esté bien:

```
$ curl -s http://java.localhost/estado
Comandas v1 · Java
Servidor ....... Apache Tomcat/10.1.63 (Java 17.0.21.1)
Contexto ....... /

[OK]    Configuración «comandas/local» = Bar Paco (Java)
[OK]    Llega a través de Nginx (X-Real-IP: 192.168.65.1)
[OK]    IP real del cliente = 192.168.65.1

Esquema ........ http
Resultado ...... 3/3  ✔ todo en verde
```

Y `/admin/`:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://java.localhost/admin/                       # 401
curl -s -o /dev/null -w "%{http_code}\n" -u jefe:<tu-contraseña> http://java.localhost/admin/  # 200
```

> La IP que ves depende de tu sistema: con Docker Desktop (Windows, macOS) suele ser `192.168.65.1`; con Docker en Linux, la puerta de enlace de la red de Docker (`172.x.0.1`). Lo que importa es que coincida con `X-Real-IP`.

❓ **P1.** ¿Por qué el primer intento da 404 en `/` y, sin embargo, en el log de Tomcat pone que el despliegue ha terminado bien? ¿Qué determina la ruta en la que queda una aplicación?

❓ **P2.** Sin `RemoteIpValve`, ¿qué IP ve Tomcat y de quién es? ¿Qué problemas causaría en producción? ¿Por qué un cliente no puede engañar a la válvula enviando su propio `X-Forwarded-For` desde Internet?

📸 **E1.** `/estado` de Java en verde, y los códigos 401 y 200 de `/admin/`.

🧑‍🏫 **Punto de control 1:** enseña al profesor Java en verde, `/admin/` pidiendo contraseña y tu fichero de contexto.

---

## 2. PHP: PHP-FPM (10 min)

**Teoría:** §9.

### Lo que tienes que conseguir

- Un servicio `php` con **PHP 8.3-FPM** y la **configuración de producción** de PHP.
- La variable **`COMANDAS_LOCAL`**.
- Un `server` en Nginx para `php.localhost` con la raíz web en `public/`, que **sirva él mismo los estáticos** y pase lo demás a PHP-FPM.

### Pistas

- PHP-FPM **no habla HTTP**: ¿qué directiva de Nginx usas? (§9.4).
- Nginx necesita los ficheros (para los estáticos) y PHP-FPM también (para ejecutarlos): **los dos contenedores montan el código, y en la misma ruta**.
- La imagen no trae `php.ini`, pero trae dos plantillas (§9.3). Un Dockerfile de dos líneas basta.
- `src/` no debe ser accesible por URL: ¿qué carpeta pones como `root`?

### Lo que te vas a encontrar

```
[FALTA] Configuración COMANDAS_LOCAL: la variable de entorno no está definida (ver REQUISITOS.md)
[OK]    Llega a través de Nginx por FastCGI
[OK]    IP real del cliente = 192.168.65.1 (FastCGI la entrega sin cabeceras extra)
[FALTA] display_errors está activado: los errores se mostrarían al visitante (falta un php.ini de producción)

php.ini ........ (ninguno)
```

Y si las rutas del código no coinciden en los dos contenedores, o falta `SCRIPT_FILENAME`: `File not found.` con un 404.

Cuando esté bien:

```bash
curl -s http://php.localhost/estado | tail -3
# php.ini ........ /usr/local/etc/php/php.ini
# Resultado ...... 4/4  ✔ todo en verde
curl -sI http://php.localhost/static/estilo.css | grep -iE "^HTTP|^Server"
# HTTP/1.1 200 OK
# Server: nginx/1.30.9               ← lo ha servido Nginx, no PHP
curl -s -o /dev/null -w "%{http_code}\n" http://php.localhost/src/estado.php
# 404                                ← src/ no es accesible
```

❓ **P3.** En PHP, la IP real sale en verde **sin** configurar nada de cabeceras. ¿Por qué? ¿En qué se diferencia de Java?

❓ **P4.** Prueba `docker compose exec nginx curl -s http://php:9000/`. ¿Qué pasa y por qué?

📸 **E2.** `/estado` de PHP en verde y el `curl -sI` del CSS mostrando `Server: nginx`.

---

## 3. Django: Gunicorn (15 min)

**Teoría:** §10.

### Lo que tienes que conseguir

- Una **imagen propia** (Dockerfile) con Python 3.12 y las dependencias de `requirements.txt`, con el artefacto dentro.
- Que arranque con **Gunicorn**, no con `runserver`, y que antes ejecute **`collectstatic`**.
- Todas las variables `DJANGO_*` y `COMANDAS_LOCAL` de `REQUISITOS.md` con valores de **producción**. La `DJANGO_SECRET_KEY` va en un fichero **`.env`** (que **no** se sube a Git).
- Un `server` en Nginx para `django.localhost` que sirva **`/static/`** desde los estáticos recogidos y pase lo demás a Gunicorn.

### Pistas

- ¿En qué dirección escucha Gunicorn por defecto? ¿Llega Nginx a ella? (§10.2).
- Con Gunicorn, Django **no sirve estáticos**. `collectstatic` los deja en una carpeta, y Nginx tiene que poder leerla: un **volumen con nombre** compartido entre los dos servicios (§10.4).
- Una clave aleatoria: `python3 -c "import secrets; print(secrets.token_urlsafe(50))"`.

### Lo que te vas a encontrar

Con `proxy_pass` sin cabeceras, Django rechaza la petición con un **400** y una página de error que dice:

```
Invalid HTTP_HOST header: 'django:8000'. You may need to add 'django' to ALLOWED_HOSTS.
```

Con las cabeceras, pero con las variables por defecto:

```
[FALTA] Configuración COMANDAS_LOCAL: la variable de entorno no está definida (ver REQUISITOS.md)
[OK]    Llega a través de Nginx (X-Real-IP: 192.168.65.1)
[FALTA] IP real del cliente: la aplicación ve 172.18.0.5 (el proxy), pero el cliente es 192.168.65.1
[FALTA] DEBUG está activado: en un error se enseñaría el código y la configuración al visitante
[FALTA] SECRET_KEY: es la de ejemplo del repositorio (falta DJANGO_SECRET_KEY)
```

Al poner `DJANGO_DEBUG=0` sin tocar `DJANGO_ALLOWED_HOSTS`, la aplicación responde **400** a todo.

Cuando esté bien:

```bash
curl -s http://django.localhost/estado | tail -1
# Resultado ...... 5/5  ✔ todo en verde
curl -s http://django.localhost/ | grep stylesheet
# <link rel="stylesheet" href="/static/cocina/estilo.css"></head>
curl -s -o /dev/null -w "%{http_code}\n" http://django.localhost/static/cocina/estilo.css
# 200
```

❓ **P5.** Explica el 400 con `Host: 'django:8000'`: ¿de dónde sale ese nombre, qué cabecera lo arregla y por qué Django lo comprueba?

❓ **P6.** ¿Quién sirve `/static/cocina/estilo.css` y quién `/estado`? ¿Por qué hace falta un volumen compartido?

📸 **E3.** `/estado` de Django en verde, el CSS con 200 y tu `compose.yaml` del servicio `django` (sin la clave).

🧑‍🏫 **Punto de control 2:** enseña al profesor PHP y Django en verde, y el `.env` fuera de Git (`git status` no debe mostrarlo).

---

## 4. .NET: Kestrel (10 min)

**Teoría:** §11.

### Lo que tienes que conseguir

- Un servicio `dotnet` con el **runtime de ASP.NET Core 8.0** que ejecute el artefacto publicado.
- La clave **`Comandas:Local`** sin tocar `appsettings.json`.
- Que **no** se ejecute como `root`.
- Que la aplicación vea la **IP real**.

### Pistas

- ¿Qué imagen lleva el runtime y no el SDK? ¿En qué puerto escucha? (§11.2).
- Clave jerárquica → variable de entorno: ¿con qué separador? (§11.3).
- La imagen ya trae un usuario sin privilegios (§11.2).
- El *middleware* de cabeceras reenviadas se activa con una variable de entorno (§11.4).

### Lo que te vas a encontrar

```
[FALTA] Configuración Comandas:Local: está vacía en appsettings.json y no llega por variable de entorno (ver REQUISITOS.md)
[FALTA] Llega a través de Nginx: no hay cabecera X-Real-IP (¿acceso directo o Nginx no la envía?)
[FALTA] IP real del cliente: la aplicación ve 172.18.0.5 y no puede compararla (falta X-Real-IP)
[FALTA] Se ejecuta como root: la imagen trae un usuario sin privilegios que no se está usando
```

Cuando esté bien:

```bash
curl -s http://dotnet.localhost/estado | grep -E "OK|Resultado"
# [OK]    Configuración Comandas:Local = Bar Paco (.NET)
# [OK]    Llega a través de Nginx (X-Real-IP: 192.168.65.1)
# [OK]    IP real del cliente = 192.168.65.1
# [OK]    Se ejecuta sin privilegios (usuario app)
# Resultado ...... 4/4  ✔ todo en verde
```

❓ **P7.** `ASPNETCORE_FORWARDEDHEADERS_ENABLED=true` hace que la aplicación acepte las cabeceras **de cualquiera**. ¿Por qué es aceptable en tu `compose.yaml` y en qué caso no lo sería?

📸 **E4.** `/estado` de .NET en verde.

---

## 5. Comprobación final

{% raw %}
```bash
for t in java php django dotnet; do curl -s http://$t.localhost/estado | tail -1; done
docker compose ps --format '{{.Service}}\t{{.Ports}}'
```
{% endraw %}

En la segunda orden, **solo `nginx`** debe tener un puerto publicado en `0.0.0.0` (las demás pueden mostrar el puerto que exponen, como `8080/tcp`, sin flecha `->`).

❓ **P8.** Completa la tabla con lo que has hecho en cada tecnología:

| | Java | PHP | Django | .NET |
|---|---|---|---|---|
| Imagen (o imagen base) | | | | |
| Dónde va el artefacto | | | | |
| Cómo le das la configuración | | | | |
| Puerto y protocolo | | | | |
| Directiva de Nginx | | | | |
| Quién sirve los estáticos | | | | |
| Qué ajuste hizo falta para la IP real | | | | |

📸 **E5.** Las cuatro líneas `Resultado` en verde y la salida de `docker compose ps`.

🧑‍🏫 **Punto de control 3:** enseña al profesor las cuatro pilas en verde desde el navegador (`http://java.localhost/` y las demás, con su estilo cargado).

---

## Ampliación (si terminas antes)

1. **El Manager, sin exponerlo.** Copia el Manager de `webapps.dist/` dentro del contenedor, crea un usuario con el rol `manager-script` y despliega una segunda copia del WAR en `/copia` con la interfaz de texto **desde dentro del contenedor** (teoría §5.3). ¿Qué responde `/manager/html` a través de Nginx y por qué?
2. **Tomcat sin `root`.** Una imagen propia `FROM tomcat:10.1-jdk17` con un usuario sin privilegios y el WAR copiado como `ROOT.war` (teoría §7.5). Comprueba con `docker compose exec java id`.
3. **Ocultar la versión.** Haz que las páginas de error de Tomcat no muestren `Apache Tomcat/10.1.x` (teoría §7.3).

---

## Entrega

Un link a un **repositorio nuevo** con:

```
compose.yaml
nginx/conf.d/default.conf
java/ROOT.xml (o como lo hayas llamado) y tomcat-users.xml
php/Dockerfile
django/Dockerfile
.env.example          ← las variables necesarias, SIN valores reales
.gitignore            ← con .env y handson/
README.md
```

El **`README.md`** explica, para cada tecnología: qué servidor de aplicaciones has usado, cómo le llega la configuración, cómo se conecta con Nginx y qué recomendaciones de seguridad aplicas (qué no se publica, con qué usuario se ejecuta, dónde están los secretos). Es la documentación del despliegue: la reutilizarás en el proyecto integrador.

Y el **documento** con P1–P8 y E1–E5.

> **No borres nada:** en la práctica 4.2 llegará la versión 2 de los cuatro artefactos, con base de datos, y partirás de este `compose.yaml`.
