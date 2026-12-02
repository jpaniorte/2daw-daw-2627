---
layout: default
title: "Servidores Web — Bloque 3.2.2: Proxy inverso, monitorización y rendimiento (Teoría)"
permalink: /servidores-web/semana-4/teoria/
---

# Bloque 3.2.2 — Proxy inverso, monitorización y rendimiento

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

> Hasta ahora Nginx **servía ficheros**. En un despliegue real casi nunca lo hace: se coloca **delante** de las aplicaciones (Node, Java, Python…) y actúa de puerta de entrada: cifra con HTTPS, reparte el trabajo entre varias copias, comprime y guarda en caché. Hoy aprendemos a configurarlo, a **vigilar** que funciona y a **medir** si va rápido.

Todo se practica en local con Docker Compose: Nginx y dos contenedores de aplicación (`traefik/whoami`, que responde con su nombre y con las cabeceras que recibe). Lo que aprendas aquí es lo que montarás en la VM y, en el bloque 4.1.2, con una base de datos detrás.

## Planificación orientativa

| # | Sección |
|---|---------|
| 1 | Proxy directo y proxy inverso |
| 2 | Proxy inverso en Nginx |
| 3 | Cabeceras que hay que reenviar |
| 4 | Terminación TLS |
| 5 | Errores 502 y 504 |
| 6 | Balanceo de carga |
| 7 | Monitorización |
| 8 | Rendimiento |
| 9 | Pruebas de carga con `ab` |
| 10 | Y en Apache… |

## 1. Proxy directo y proxy inverso

Un **proxy** es un intermediario: recibe la petición y la reenvía por ti.

| | Proxy directo (*forward*) | Proxy inverso (*reverse*) |
|---|---|---|
| Está del lado de | los **clientes** | los **servidores** |
| Quién sabe que existe | El cliente lo configura | El cliente **no lo sabe**: cree hablar con el servidor |
| Esconde a | El cliente (ante el servidor) | Los servidores (ante el cliente) |
| Ejemplos | Proxy de empresa o colegio, VPN | Nginx delante de una aplicación, un CDN |

Lo que nos interesa es el **inverso**. En el restaurante: el cliente habla con la **barra** (Nginx) y la barra pasa la comanda a la **cocina** (la aplicación). El cliente nunca ve la cocina.

```
Cliente ──HTTPS──▶ Nginx (proxy inverso) ──HTTP──▶ app1:80
                                         └──HTTP──▶ app2:80
```

Ventajas: un solo punto con HTTPS, las aplicaciones no se exponen a Internet, se pueden reiniciar o duplicar sin que el cliente se entere, y Nginx aporta compresión, caché y control de acceso a cualquier aplicación sin tocarla.

## 2. Proxy inverso en Nginx

```nginx
server {
    listen 80;
    location / {
        proxy_pass http://app1:80;
    }
}
```

`proxy_pass` envía la petición al backend y devuelve su respuesta. En Docker Compose, `app1` es el nombre del servicio (el DNS interno lo resuelve).

### La trampa de la barra final

Lo que ocurre con la ruta depende de si `proxy_pass` lleva **algo después del puerto**, aunque sea una barra:

```nginx
location /lento/ { proxy_pass http://app1:80/; }   # con barra: se QUITA /lento/
location /otra/  { proxy_pass http://app1:80;  }   # sin barra: se envía la ruta entera
```

Una petición `GET /lento/?wait=5s` llega al backend como `GET /?wait=5s` en el primer caso, y como `GET /otra/…` (completa) en el segundo. Es el mismo problema de «la barra» que `root` frente a `alias` en 3.1.2.

## 3. Cabeceras que hay que reenviar

Para el backend, todas las peticiones **vienen de Nginx**. Sin ayuda, la aplicación cree que todos los clientes tienen la IP del proxy y que se llama `app1`. Se arregla reenviando información en cabeceras:

```nginx
location / {
    proxy_pass http://app1:80;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

| Cabecera | Contiene | Para qué la usa la aplicación |
|---|---|---|
| `Host` | El nombre que pidió el cliente | Generar enlaces y elegir host virtual. Sin esto, Nginx le envía el nombre del `upstream` |
| `X-Real-IP` | La IP del cliente | Logs, límites por IP |
| `X-Forwarded-For` | La IP del cliente **más la de cada proxy** por el que pasó (`cliente, proxy1, proxy2`) | Lo mismo, cuando hay varios saltos |
| `X-Forwarded-Proto` | `http` o `https` | Saber si el cliente usó HTTPS (para no generar enlaces `http://`) |

Comprobado con `traefik/whoami`, que devuelve lo que recibe:

```bash
curl -s http://localhost:8080/ | grep -iE "^(Host|X-Real|X-Forwarded)"
# Host: localhost
# X-Forwarded-For: 192.168.65.1
# X-Forwarded-Proto: http
# X-Real-Ip: 192.168.65.1
```

Sin los `proxy_set_header`, el `Host` sería `tienda` (el nombre del `upstream`) y no habría ninguna de las otras tres.

> **Ojo con la confianza:** `X-Forwarded-For` lo puede escribir cualquiera. La aplicación solo debe fiarse de la **última** entrada, la que añadió **su** proxy. Y recuerda 3.2.1: detrás de un proxy, `allow`/`deny` ve la IP del proxy, no la del cliente.

## 4. Terminación TLS

El patrón habitual: **HTTPS hasta Nginx y HTTP por la red interna** hasta la aplicación. Nginx **termina** el TLS: lleva el certificado, descifra, y habla en claro con los backends. Las aplicaciones no necesitan certificado.

```nginx
server {
    listen 443 ssl;
    http2 on;
    server_name tienda.alumno.me;
    ssl_certificate     /etc/letsencrypt/live/alumno.me/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/alumno.me/privkey.pem;

    location / {
        proxy_pass http://tienda;
        proxy_set_header Host              $host;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;    # aquí valdrá «https»
    }
}
```

Por eso `X-Forwarded-Proto` importa: la aplicación recibe HTTP, y solo esa cabecera le dice que el cliente entró por HTTPS. Es seguro porque el tramo en claro es una red interna (la red de Docker), no Internet.

## 5. Errores 502 y 504

Cuando Nginx hace de proxy, un fallo del backend lo ve el cliente como un error de **Nginx**. Ya los conoces del bloque 2.1:

| Código | Significado | Causa típica |
|---|---|---|
| **502 Bad Gateway** | El backend dio una respuesta inválida o **no se pudo conectar** | Aplicación caída, puerto equivocado, nombre que no resuelve |
| **504 Gateway Timeout** | El backend **no respondió a tiempo** | Aplicación lenta o bloqueada; `proxy_read_timeout` demasiado corto |

Se distinguen en el **log de errores**, que dice la causa exacta:

```
# 502: puerto equivocado (nada escucha en 9999)
connect() failed (111: Connection refused) while connecting to upstream ... upstream: "http://172.18.0.2:9999/"

# 504: el backend tarda 5 s y el proxy espera 2 s
upstream timed out (110: Connection timed out) while reading response header from upstream
```

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8080/roto/             # 502
curl -s -o /dev/null -w "%{http_code} %{time_total}\n" "http://localhost:8080/lento/?wait=5s"   # 504 2.01
```

Los tiempos límite se configuran: `proxy_connect_timeout` (conectar), `proxy_read_timeout` (esperar la respuesta; 60 s por defecto) y `proxy_send_timeout`. Receta de diagnóstico: **¿502 o 504? → mira el log de errores → ¿está vivo el backend? → ¿se llega a su puerto?**

> En Docker Desktop (Mac/Windows), si **paras** el contenedor del backend, un intento de conexión puede tardar unos 3 segundos en fallar con *No route to host* en lugar de rechazarse al instante. En Linux (la VM) falla enseguida con *Connection refused*. Para provocar un 502 «limpio» es más fiable apuntar a un puerto cerrado.

## 6. Balanceo de carga

Con varias copias de la aplicación, Nginx reparte las peticiones entre ellas con un bloque `upstream`:

```nginx
upstream tienda {
    server app1:80;
    server app2:80;
}
server {
    listen 80;
    location / { proxy_pass http://tienda; }
}
```

Veinte peticiones se reparten a partes iguales:

```bash
for i in $(seq 20); do curl -s http://localhost:8080/ | grep ^Name; done | sort | uniq -c
#  10 Name: app1
#  10 Name: app2
```

> Con pocas peticiones el reparto puede parecer desigual: Nginx tiene varios procesos *worker* y cada uno lleva su propia cuenta (a menos que el `upstream` tenga `zone`). Cuenta siempre con 20 o más peticiones.

### Estrategias

| Estrategia | Directiva | Reparte… |
|---|---|---|
| **Round robin** (por defecto) | — | Por turnos |
| **Pesos** | `server app1:80 weight=3;` | Más peticiones al servidor más potente (3 de cada 4 a `app1` si `app2` pesa 1) |
| **Menos conexiones** | `least_conn;` | Al que tenga menos peticiones en curso (bueno si las peticiones duran distinto) |
| **Por IP** | `ip_hash;` | El mismo cliente va **siempre al mismo** backend |

### Comprobaciones de salud pasivas

Nginx de código abierto **no hace ping** a los backends: se entera de que uno está caído **cuando una petición real falla**.

```nginx
upstream tienda {
    server app1:80 max_fails=2 fail_timeout=10s;
    server app2:80 max_fails=2 fail_timeout=10s;
}
```

Si un servidor falla `max_fails` veces dentro de `fail_timeout`, Nginx lo **aparta** durante `fail_timeout` y reparte entre los demás. Las comprobaciones **activas** (sondear periódicamente un `/health`) son de pago, en NGINX Plus. Consecuencia: la petición que descubre el fallo la sufre un cliente, y Nginx **la reintenta con otro servidor** (`proxy_next_upstream`) si es posible, de modo que normalmente ni se nota.

### El problema de la sesión

Si la aplicación guarda la sesión **en la memoria** de cada copia, con balanceo un usuario inicia sesión en `app1` y su siguiente petición cae en `app2`, que no lo conoce: parece que «se desconecta». Soluciones (bloque 2.1):

- **`ip_hash`**: el cliente va siempre al mismo backend (pegajoso). Simple, pero reparte peor y falla si ese backend cae o si muchos clientes salen por la misma IP.
- **Sesión compartida**: la aplicación guarda la sesión fuera (base de datos, Redis). Es la solución buena: las copias son intercambiables. La veremos en 4.1.2.

## 7. Monitorización

### 7.1 Logs

Nginx escribe dos: `access.log` (una línea por petición, el «libro de comandas») y `error.log` (el «parte de incidencias»). Con `log_format` se añaden los datos útiles para rendimiento:

```nginx
log_format tiempos '$remote_addr "$request" $status $body_bytes_sent '
                   'rt=$request_time urt=$upstream_response_time up=$upstream_addr';

server {
    access_log /var/log/nginx/access.log tiempos;
    ...
}
```

| Variable | Es |
|---|---|
| `$request_time` | Tiempo total de la petición, en segundos |
| `$upstream_response_time` | Lo que tardó **el backend** (la diferencia es lo que tarda Nginx y la red) |
| `$upstream_addr` | **Qué** backend respondió (verás el reparto y los reintentos) |
| `$upstream_cache_status` | `MISS`, `HIT`… (sección 8.3) |

```
192.168.65.1 "GET /lento/?wait=1s HTTP/1.1" 200 175 rt=1.005 urt=1.006 up=172.18.0.2:80
192.168.65.1 "GET /lento/?wait=5s HTTP/1.1" 504 167 rt=2.008 urt=2.008 up=172.18.0.2:80
```

Cuando hay un error en el proxy, `up=` puede mostrar **dos** direcciones (`172.18.0.3:80, 172.18.0.2:80`): el primer intento falló y se reintentó con el otro.

### 7.2 Análisis rápido desde la terminal

```bash
tail -f /var/log/nginx/access.log                      # seguir el log en vivo
grep " 502 " access.log | wc -l                        # cuántos 502
awk '{print $9}' access.log | sort | uniq -c           # conteo por código (formato combined: el 9.º campo)
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head   # IPs más activas
```

En el formato por defecto (`combined`) el código de estado es el **campo 9**. Si cambias el `log_format`, la posición cambia: comprueba siempre con una línea real.

**GoAccess** convierte el log en un panel con códigos, rutas más pedidas y visitantes:

```bash
goaccess /var/log/nginx/access.log --log-format=COMBINED
```

### 7.3 Páginas de estado

`stub_status` da un resumen mínimo del servidor y **debe restringirse** (3.2.1), porque revela información interna:

```nginx
location = /estado {
    stub_status;
    allow 127.0.0.1;
    deny  all;
}
```

```bash
curl -s http://localhost/estado
# Active connections: 1
# server accepts handled requests
#  4039 4039 4039
# Reading: 0 Writing: 1 Waiting: 0
```

Los tres números son conexiones aceptadas, gestionadas y **peticiones** totales. En Apache el equivalente es `mod_status` (`SetHandler server-status` con `Require ip`).

### 7.4 Qué vigilar

| Indicador | Por qué |
|---|---|
| **Errores 5xx** | Fallos del servidor o de los backends |
| **Tiempo de respuesta** (`$request_time`) | Lentitud antes de que los usuarios protesten |
| **Peticiones por segundo** | Si sube mucho, hay que escalar |
| **CPU y red de la VM** | En el portal de Azure (*Métricas*). La VM gratuita (serie B) tiene **créditos de CPU**: al agotarse, se ralentiza |

## 8. Rendimiento

La regla de oro: **mide antes, cambia una cosa, mide después.** Sin medidas, optimizar es adivinar.

### 8.1 Compresión

El texto (HTML, CSS, JS, JSON) se comprime muy bien. El navegador lo anuncia con `Accept-Encoding: gzip` y el servidor responde comprimido con `Content-Encoding: gzip`.

```nginx
gzip on;
gzip_types text/css application/javascript application/json;   # text/html ya va incluido
gzip_min_length 256;                                            # no comprimir lo diminuto
```

```bash
curl -s -H "Accept-Encoding: gzip" -D- -o /dev/null http://localhost/ | grep -i content-encoding
# Content-Encoding: gzip
curl -s http://localhost/grande.txt | wc -c                                 # tamaño sin comprimir
curl -s -H "Accept-Encoding: gzip" http://localhost/grande.txt | wc -c       # comprimido: mucho menor
```

Las imágenes (JPG, PNG) ya están comprimidas: gzip no ayuda y gasta CPU. La compresión **no es gratis**: compensa en texto, no en binarios.

### 8.2 Caché del navegador

Si el navegador ya tiene un fichero, no hace falta volver a pedirlo. El servidor controla cuánto tiempo:

| Cabecera | Función |
|---|---|
| `Cache-Control: max-age=3600` | «Reutilízalo durante 1 hora sin preguntar» |
| `Expires` | Lo mismo con una fecha (forma antigua) |
| `ETag` | Una «huella» del fichero para **preguntar** si ha cambiado |

Cuando caduca, el navegador pregunta con `If-None-Match: "<etag>"`. Si no ha cambiado, el servidor responde **304 Not Modified** sin cuerpo: se ahorra la descarga.

```nginx
location /img/ {
    expires 1h;                    # envía Cache-Control: max-age=3600
}
```

```bash
curl -sI http://localhost/img/foto.jpg | grep -iE "cache-control|etag"
# Cache-Control: max-age=3600
# ETag: "6650f0c2-1a3b"
curl -sI -H 'If-None-Match: "6650f0c2-1a3b"' http://localhost/img/foto.jpg | head -1
# HTTP/1.1 304 Not Modified
```

### 8.3 Caché en el proxy

Nginx puede **guardar las respuestas del backend** y servirlas él sin molestar a la aplicación: «los platos preparados de antemano».

```nginx
# en http {} (fuera del server)
proxy_cache_path /var/cache/nginx keys_zone=micache:10m max_size=50m inactive=10m;

location /cache/ {
    proxy_cache micache;
    proxy_cache_valid 200 30s;                                # guarda 30 s las respuestas 200
    add_header X-Cache $upstream_cache_status always;         # para ver si acierta
    proxy_pass http://app1:80/;
}
```

```bash
curl -sI http://localhost/cache/ | grep -i x-cache     # X-Cache: MISS   (primera vez: va al backend)
curl -sI http://localhost/cache/ | grep -i x-cache     # X-Cache: HIT    (la sirve Nginx)
```

Úsala con cuidado: **no cachees contenido personalizado** (la cesta de un usuario serviría a otro) ni respuestas de zonas con `auth_basic`.

### 8.4 Ajustes básicos

| Directiva | Qué controla | Valor habitual |
|---|---|---|
| `worker_processes` | Procesos que atienden peticiones | `auto` (uno por núcleo de CPU) |
| `worker_connections` | Conexiones simultáneas **por worker** | 1024 |
| `keepalive_timeout` | Cuánto mantiene abierta una conexión para reutilizarla | 65 s |

Capacidad aproximada = `worker_processes × worker_connections`. Mantener la conexión abierta (*keepalive*) evita repetir el saludo TCP (y el TLS) en cada petición. Con 1 CPU y la VM gratuita, `auto` ya es lo razonable: más workers no dan más velocidad.

## 9. Pruebas de carga con `ab`

**ApacheBench** lanza muchas peticiones y mide:

```bash
ab -n 2000 -c 20 http://localhost:8080/
#  -n 2000   total de peticiones
#  -c 20     peticiones simultáneas (concurrencia)
```

Salida (recortada) y cómo leerla:

```
Failed requests:        0
Requests per second:    3691.52 [#/sec] (mean)
Time per request:       5.418 [ms] (mean)
Time per request:       0.271 [ms] (mean, across all concurrent requests)
```

| Línea | Significado |
|---|---|
| `Failed requests` | Debe ser **0**. Si no, la prueba no vale |
| `Requests per second` | **Rendimiento**: cuanto más, mejor |
| `Time per request (mean)` | Lo que espera **un cliente** (≈ `c` ÷ peticiones/s) |
| `Time per request (across all)` | Tiempo medio **entre peticiones** de todo el servidor (la inversa de las peticiones/s) |

Un ejemplo real en local: `/` (sin caché) ≈ 3 700 peticiones/s; `/cache/` (con `proxy_cache`) ≈ 6 500. El número exacto varía según el ordenador, **lo que importa es la comparación** antes y después, en las mismas condiciones.

> **Reglas de uso:** (1) lanza `ab` **solo contra tu propia VM o en local, nunca contra servidores ajenos**: es un ataque de denegación de servicio. (2) La VM gratuita es pequeña y se queda sin créditos de CPU: pruebas cortas (`-n 1000`). (3) Cambia **una** cosa cada vez y repite la medida.

## 10. Y en Apache…

| Tarea | Nginx | Apache |
|---|---|---|
| Proxy inverso | `proxy_pass` | `mod_proxy` + `ProxyPass` |
| Reescribir redirecciones del backend | `proxy_redirect` | `ProxyPassReverse` |
| Conservar el `Host` | `proxy_set_header Host $host` | `ProxyPreserveHost On` |
| Balanceo | `upstream` | `mod_proxy_balancer` (`<Proxy balancer://…>`) |
| Compresión | `gzip on` | `mod_deflate` (`AddOutputFilterByType DEFLATE …`) |
| Caché del navegador | `expires` | `mod_expires` (`ExpiresByType`) |
| Estado | `stub_status` | `mod_status` |
| Formato del log | `log_format` | `LogFormat` |

```apache
ProxyPreserveHost On
ProxyPass        /app/ http://app1:80/
ProxyPassReverse /app/ http://app1:80/
```

```bash
sudo a2enmod proxy proxy_http deflate expires status
sudo systemctl reload apache2
```

## Resumen

- **Proxy inverso**: Nginx delante de las aplicaciones. El cliente no ve los backends. `proxy_pass`; cuidado con la **barra final**.
- Reenviar **`Host`, `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`**; si no, la aplicación cree que todo viene del proxy.
- **Terminación TLS**: HTTPS hasta Nginx, HTTP interno hasta la aplicación; `X-Forwarded-Proto` avisa del esquema original.
- **502** = no se pudo conectar o respuesta inválida; **504** = el backend no respondió a tiempo. El **log de errores** da la causa.
- **`upstream`**: round robin, `weight`, `least_conn`, `ip_hash`. Salud **pasiva** (`max_fails`, `fail_timeout`); la activa es NGINX Plus. La sesión en memoria se rompe con balanceo.
- **Monitorización**: `log_format` con `$request_time` y `$upstream_response_time`, `awk`/`grep`/GoAccess, `stub_status` restringido por IP. Vigila 5xx, tiempos y peticiones por segundo.
- **Rendimiento**: `gzip` (solo texto), `Cache-Control`/`ETag`/304 en el navegador, `proxy_cache` en el proxy, y `worker_processes`/`worker_connections`/`keepalive`.
- **`ab`**: mide antes y después, cambia una cosa cada vez, solo contra tu propia máquina.
