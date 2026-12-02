---
layout: default
title: "Servidores Web — Bloque 3.2.2: Proxy inverso, monitorización y rendimiento (Prácticas)"
permalink: /servidores-web/semana-4/practicas/
---

# Práctica 3.2.2 — La barra pasa comandas a la cocina

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

## Objetivos

- Poner **Nginx como proxy inverso** delante de una aplicación y reenviar las **cabeceras** correctas.
- **Terminar el TLS** en Nginx: HTTPS hacia fuera, HTTP hacia dentro.
- **Repartir la carga** entre dos copias de la aplicación, ver qué pasa cuando una **cae** y provocar y diagnosticar un **502** y un **504**.
- **Vigilar** el servidor: formato de log con tiempos, análisis con `awk` y `stub_status`.
- **Mejorar y medir el rendimiento**: `gzip`, caché del navegador (304), caché del proxy y pruebas de carga con `ab`.

## Cómo funciona esta práctica

- **Se hace en clase**, en tu ordenador con Docker (o en la VM con `ssh daw`: es idéntico). **Todo se prueba en `localhost`**: no hace falta dominio ni navegador.
- Hay **puntos de control 🧑‍🏫**: cuando llegues a uno, **avisa al profesor**, que revisará contigo en tu pantalla lo que has hecho **hasta ese momento** antes de que sigas.
- **Además, se entrega** un documento con la **respuesta a cada pregunta ❓** (P1, P2…) y **cada evidencia 📸** (E1, E2…). En cada una, incluye el comando que has usado y **solo el fragmento relevante** de la salida.
- Los ficheros de configuración se editan **en tu ordenador** (`conf.d/default.conf`). Los comandos `curl` y `openssl` se ejecutan **dentro del contenedor**, donde `localhost` es el propio Nginx. Después de **cada cambio**, dentro: `nginx -t && nginx -s reload`.

| Parte | Tiempo aprox. |
|-------|---------------|
| 0. Preparación | 10 min |
| 1. Proxy inverso y cabeceras | 15 min |
| 2. HTTPS: terminación TLS | 10 min |
| 3. Balanceo y backend caído | 15 min |
| 4. Errores 502 y 504 | 10 min |
| 5. Monitorización | 10 min |
| 6. Rendimiento y pruebas de carga | 20 min |

---

## 0. Preparación (10 min)

Libera los puertos 80 y 443 (`docker compose down` en la carpeta de la práctica anterior) y crea la carpeta de hoy:

```bash
mkdir -p ~/daw/3.2.2 && cd ~/daw/3.2.2
mkdir -p conf.d certs html/img
echo "<h1>Web estática</h1>" > html/index.html
python3 -c "open('html/grande.txt','w').write(''.join(f'Linea {i}: el servidor web comprime muy bien el texto repetido\n' for i in range(3000)))"
head -c 40000 /dev/urandom > html/img/foto.jpg
```

*(Si no tienes Python: `for i in $(seq 3000); do echo "Linea $i: el servidor web comprime muy bien el texto repetido"; done > html/grande.txt`.)*

`compose.yaml`: Nginx delante y **dos copias idénticas** de una aplicación de pruebas (`traefik/whoami`: responde con su nombre y con **las cabeceras que recibe**). La herramienta `ab` va en un servicio aparte que solo se arranca cuando se pide:

```yaml
services:
  web:
    image: nginx:1.30
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./conf.d:/etc/nginx/conf.d
      - ./certs:/etc/nginx/certs
      - ./html:/usr/share/nginx/html:ro
    depends_on:
      - app1
      - app2
  app1:
    image: traefik/whoami
    environment:
      - WHOAMI_NAME=app1
  app2:
    image: traefik/whoami
    environment:
      - WHOAMI_NAME=app2
  ab:
    image: httpd:2.4
    entrypoint: ["ab"]
    profiles: ["herramientas"]
```

`conf.d/default.conf` inicial (un proxy mínimo hacia `app1`):

```nginx
server {
    listen 80;
    server_name localhost;

    location / {
        proxy_pass http://app1:80;
    }
}
```

```bash
docker compose up -d
docker compose exec web bash       # a partir de aquí, "dentro" = este terminal
```

Certificado para el HTTPS de la parte 2. Si conservas los de 3.2.1: `cp ~/daw/3.2.1/certs/{ca.crt,web.crt,web.key} certs/`. Si no, **dentro**:

```bash
cd /etc/nginx/certs
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Mi CA de clase"
openssl req -new -newkey rsa:2048 -nodes -keyout web.key -out web.csr -subj "/CN=localhost"
printf "subjectAltName=DNS:localhost\n" > ext.cnf
openssl x509 -req -in web.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out web.crt -days 90 -extfile ext.cnf
```

---

## 1. Proxy inverso y cabeceras (15 min)

### 1.1 Sin cabeceras

```bash
curl -s http://localhost/
```

La respuesta es lo que **la aplicación ha recibido**. Fíjate en `Host`.

📸 **E1.** La salida completa de `curl -s http://localhost/`.

❓ **P1.** ¿Qué valor tiene `Host` en la aplicación? ¿Es lo que escribió el cliente? ¿Qué cabeceras `X-Forwarded-*` hay? ¿Qué problemas le daría esto a una aplicación que genera enlaces o registra la IP del cliente?

### 1.2 Con cabeceras

Añade dentro del `location /` (y recarga):

```nginx
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
```

```bash
curl -s http://localhost/ | grep -iE "^(Host|X-Real|X-Forwarded)"
curl -s -H "X-Forwarded-For: 1.2.3.4" http://localhost/ | grep -i "^X-Forwarded-For"
```

📸 **E2.** Las dos salidas.

❓ **P2.** ¿Qué valor tienen ahora `Host` y `X-Forwarded-Proto`? En el segundo comando, ¿cuántas IPs tiene `X-Forwarded-For` y de quién es cada una? ¿Por qué una aplicación **no** debe fiarse de la primera?

### 1.3 La trampa de la barra

Añade estas dos `location` **dentro del `server`** (y recarga):

```nginx
    location /sin-barra/ { proxy_pass http://app1:80; }
    location /con-barra/ { proxy_pass http://app1:80/; }
```

```bash
curl -s http://localhost/sin-barra/x | grep ^GET
curl -s http://localhost/con-barra/x | grep ^GET
```

📸 **E3.** Las dos líneas `GET` que recibe la aplicación.

❓ **P3.** ¿Qué ruta recibe la aplicación en cada caso? ¿Qué regla de `proxy_pass` lo explica? ¿Con qué otro par de directivas de 3.1.2 se parece este problema?

🧑‍🏫 **Punto de control 1:** enseña al profesor la respuesta de la aplicación sin cabeceras (`Host: app1`) y con ellas (`Host: localhost`, `X-Forwarded-*`), y las dos rutas distintas con y sin barra final.

---

## 2. HTTPS: terminación TLS (10 min)

Sustituye `default.conf` por esto (el `server` de 80 redirige; el de 443 termina el TLS y habla HTTP con la aplicación). Fíjate en que la aplicación vive ahora bajo `/app/`:

```nginx
server {
    listen 80;
    server_name localhost;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name localhost;

    ssl_certificate     /etc/nginx/certs/web.crt;
    ssl_certificate_key /etc/nginx/certs/web.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    root /usr/share/nginx/html;

    location /app/ {
        proxy_pass http://app1:80/;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
cd /etc/nginx/certs
curl -sI http://localhost/app/ | grep -iE "^HTTP|^Location"
curl -s --cacert ca.crt https://localhost/app/ | grep -iE "^(Host|X-Forwarded-Proto)"
```

📸 **E4.** El 301 y la salida del segundo comando.

❓ **P4.** ¿Con qué protocolo ha llegado la petición **a la aplicación** y con cuál **a Nginx**? ¿Qué cabecera le cuenta a la aplicación que el cliente usó HTTPS? ¿Por qué es aceptable que el tramo Nginx→aplicación vaya sin cifrar?

---

## 3. Balanceo y backend caído (15 min)

### 3.1 Dos copias

Añade **fuera del `server`** (arriba del fichero) y cambia el `proxy_pass` de `/app/` para que apunte al grupo:

```nginx
upstream tienda {
    server app1:80;
    server app2:80;
}
```

```nginx
        proxy_pass http://tienda/;
```

```bash
for i in $(seq 20); do curl -s --cacert ca.crt https://localhost/app/ | grep ^Name; done | sort | uniq -c
```

Es posible que **no salga 10 y 10**: Nginx tiene varios *workers* y cada uno lleva su propia cuenta. Añade `zone tienda 64k;` dentro del `upstream` (memoria compartida), recarga y repite.

📸 **E5.** El reparto **antes** y **después** de añadir `zone`.

❓ **P5.** ¿Qué reparto sale en cada caso? ¿Qué hace `zone`?

### 3.2 Pesos

Cambia a `server app1:80 weight=3;`, recarga y haz 40 peticiones.

📸 **E6.** El reparto con pesos.

❓ **P6.** ¿Qué reparto sale y por qué? ¿Cuándo usarías `weight`, `least_conn` o `ip_hash`? Explica con un ejemplo de cada uno.

### 3.3 Un backend se cae

Deja el `upstream` con las comprobaciones pasivas, y añade un tiempo de conexión corto en `location /app/` (así un backend caído no deja a la gente esperando):

```nginx
upstream tienda {
    zone tienda 64k;
    server app1:80 weight=3 max_fails=2 fail_timeout=10s;
    server app2:80 max_fails=2 fail_timeout=10s;
}
```

```nginx
        proxy_connect_timeout 2s;
```

Recarga. **En el terminal de fuera** apaga `app1` y prueba desde dentro:

```bash
docker compose stop app1                      # fuera
for i in 1 2 3 4 5 6; do curl -s --cacert ca.crt -o /dev/null -w "%{http_code}/%{time_total} " https://localhost/app/; done; echo
for i in $(seq 10); do curl -s --cacert ca.crt https://localhost/app/ | grep ^Name; done | sort | uniq -c
```

Mira también el log de errores **fuera**: `docker compose logs web | grep error | tail -3`.

📸 **E7.** Los códigos y tiempos de las 6 primeras peticiones, el reparto de las 10 siguientes y una línea del log de errores.

❓ **P7.** ¿Se ha caído la web para el cliente? ¿Qué ha hecho Nginx con la petición que falló y con `app1` después de `max_fails` fallos? ¿Qué diferencia hay entre una comprobación de salud **pasiva** y una **activa** y cuál tiene Nginx de código abierto?

Vuelve a encender: `docker compose start app1` (fuera). Tras unos segundos (`fail_timeout`), `app1` vuelve a recibir tráfico.

> En Docker Desktop (Mac/Windows) conectar a un contenedor parado puede tardar unos segundos en fallar; por eso se pone `proxy_connect_timeout 2s`. En Linux (la VM) falla al instante.

🧑‍🏫 **Punto de control 2:** enseña al profesor el reparto 10/10 con `zone`, el 30/10 con pesos y la web respondiendo 200 con `app1` apagado (y la línea del log de error).

---

## 4. Errores 502 y 504 (10 min)

Añade dos `location` en el `server` de 443:

```nginx
    location /roto/ {
        proxy_pass http://app1:9999/;
    }

    location /lento/ {
        proxy_read_timeout 2s;
        proxy_pass http://app1:80/;
    }
```

Con `app1` encendido otra vez:

```bash
curl -s --cacert ca.crt -o /dev/null -w "%{http_code}\n" https://localhost/roto/
curl -s --cacert ca.crt -o /dev/null -w "%{http_code} %{time_total}\n" "https://localhost/lento/?wait=5s"
curl -s --cacert ca.crt -o /dev/null -w "%{http_code} %{time_total}\n" "https://localhost/lento/?wait=1s"
```

Y **fuera**: `docker compose logs web | grep error | tail -2`.

📸 **E8.** Los tres códigos (con tiempo) y las dos líneas de error del log.

❓ **P8.** ¿Qué código da cada caso y qué mensaje del log distingue la causa de cada uno (`Connection refused` frente a `timed out`)? ¿Por qué `?wait=1s` funciona y `?wait=5s` no? ¿Qué directiva cambiarías para que el segundo funcionara y qué inconveniente tiene?

---

## 5. Monitorización (10 min)

### 5.1 Un log con tiempos

Define un formato **fuera del `server`** y úsalo en el de 443 (a un fichero normal para poder analizarlo):

```nginx
log_format tiempos '$remote_addr "$request" $status $body_bytes_sent rt=$request_time urt=$upstream_response_time up=$upstream_addr';
```

```nginx
    access_log /var/log/nginx/tiempos.log tiempos;
```

Recarga, genera tráfico y analiza **dentro**:

```bash
for i in $(seq 20); do curl -s --cacert ca.crt -o /dev/null https://localhost/app/; done
curl -s --cacert ca.crt -o /dev/null https://localhost/roto/
curl -s --cacert ca.crt -o /dev/null "https://localhost/lento/?wait=5s"
tail -3 /var/log/nginx/tiempos.log
awk '{print $5}' /var/log/nginx/tiempos.log | sort | uniq -c        # peticiones por código de estado
grep " 502 \| 504 " /var/log/nginx/tiempos.log
```

📸 **E9.** Las últimas líneas del log y el conteo por código.

❓ **P9.** ¿Qué campo del log es el código de estado (y por qué es el 5 y no el 9)? ¿Qué diferencia hay entre `rt` y `urt` y qué te dice que sean distintos? ¿Qué muestra `up=`? Escribe un `awk` que cuente las peticiones por backend (`up=`).

### 5.2 Página de estado

Añade en el `server` de 443:

```nginx
    location = /estado {
        stub_status;
        allow 127.0.0.1;
        deny  all;
    }
```

```bash
curl -s --cacert ca.crt https://localhost/estado
```

Y desde **tu ordenador** (fuera del contenedor): `curl -sk -o /dev/null -w "%{http_code}\n" https://localhost/estado`

📸 **E10.** La página de estado y el código desde fuera.

❓ **P10.** ¿Qué significan los tres números de la tercera línea? ¿Por qué desde fuera da 403 si en el contenedor funciona? ¿Qué pasaría si dejaras `/estado` abierto a todo el mundo?

🧑‍🏫 **Punto de control 3:** enseña al profesor el log con `rt`/`urt`/`up`, el conteo por código con el 502 y el 504 de la parte 4, y `/estado` funcionando por dentro y bloqueado por fuera.

---

## 6. Rendimiento y pruebas de carga (20 min)

Regla: **mide antes, cambia una cosa, mide después**.

### 6.1 Compresión

```bash
curl -s --cacert ca.crt https://localhost/grande.txt | wc -c
```

Añade en el `server` de 443 y recarga:

```nginx
    gzip on;
    gzip_types text/plain application/json;
    gzip_min_length 256;
```

```bash
curl -s --cacert ca.crt -H "Accept-Encoding: gzip" https://localhost/grande.txt | wc -c
curl -sI --cacert ca.crt -H "Accept-Encoding: gzip" https://localhost/grande.txt | grep -i content-encoding
```

📸 **E11.** Los tamaños antes y después y la cabecera.

❓ **P11.** ¿Cuántos bytes se ahorran y qué porcentaje? ¿Qué cabecera del cliente pide la compresión y cuál del servidor la confirma? ¿Por qué no tiene sentido comprimir `foto.jpg`?

### 6.2 Caché del navegador y 304

Añade:

```nginx
    location /img/ {
        expires 1h;
    }
```

```bash
curl -sI --cacert ca.crt https://localhost/img/foto.jpg | grep -iE "cache-control|etag|expires"
E=$(curl -sI --cacert ca.crt https://localhost/img/foto.jpg | grep -i '^etag' | cut -d' ' -f2 | tr -d '\r')
curl -sI --cacert ca.crt -H "If-None-Match: $E" https://localhost/img/foto.jpg | head -1
```

📸 **E12.** Las cabeceras de caché y la respuesta a la petición condicional.

❓ **P12.** ¿Qué `max-age` se envía? ¿Qué devuelve el servidor cuando el fichero no ha cambiado y qué se ahorra? ¿Qué cabecera del cliente lo provoca?

### 6.3 Caché en el proxy y `ab`

Añade el almacén (**fuera del `server`**) y dos zonas hacia la misma aplicación: una **sin** caché y otra **con** ella:

```nginx
proxy_cache_path /var/cache/nginx keys_zone=micache:10m max_size=50m inactive=10m;
```

```nginx
    location /sin-cache/ {
        proxy_pass http://app1:80/;
    }

    location /cache/ {
        proxy_cache micache;
        proxy_cache_valid 200 30s;
        add_header X-Cache $upstream_cache_status always;
        proxy_pass http://app1:80/;
    }
```

```bash
curl -sI --cacert ca.crt https://localhost/cache/ | grep -i x-cache
curl -sI --cacert ca.crt https://localhost/cache/ | grep -i x-cache
```

Ahora **fuera del contenedor** (carpeta `~/daw/3.2.2`), la prueba de carga. `ab` solo contra tu propia máquina:

```bash
docker compose --profile herramientas run --rm ab -n 2000 -c 20 https://web/sin-cache/ | grep -E "Failed|Requests per second|Time per request"
docker compose --profile herramientas run --rm ab -n 2000 -c 20 https://web/cache/     | grep -E "Failed|Requests per second|Time per request"
```

Repite cada medida **dos veces** y quédate con la segunda (la primera calienta).

📸 **E13.** Los dos `X-Cache` (MISS y HIT) y los resultados de `ab` de las dos zonas.

❓ **P13.** ¿Qué indica `MISS` y qué `HIT`? ¿Cuántas peticiones por segundo hace cada zona y cuánto mejora la caché? ¿Qué significa `Failed requests` y por qué debe ser 0 para que la medida valga? ¿Qué tipo de contenido **no** deberías cachear en el proxy?

🧑‍🏫 **Punto de control 4:** enseña al profesor el tamaño con y sin gzip, el 304 con `ETag`, el `MISS`→`HIT` y la comparación de `ab` con y sin caché.

---

## Ampliación (si terminas antes)

1. **`least_conn` e `ip_hash`.** Prueba las dos estrategias en el `upstream` (cada una en su turno) y cuenta el reparto de 20 peticiones. ¿Qué ocurre con `ip_hash` desde un único cliente?
2. **Cabecera de diagnóstico.** Añade `add_header X-Backend $upstream_addr always;` en `/app/` y observa cómo cambia al repartir.
3. **Límite de peticiones.** Investiga `limit_req_zone` / `limit_req` y limita `/app/` a 5 peticiones por segundo; comprueba con `ab` que aparecen **503** y que quedan en el log.
4. **Más workers.** Fija `worker_processes 1;` en `nginx.conf`, mide con `ab` y compara con `auto`. ¿Cambia algo en tu máquina?
5. **Apache.** Escribe la configuración equivalente en Apache de un proxy inverso con `ProxyPass`, `ProxyPassReverse` y `ProxyPreserveHost` para `/app/`.

---

## Al terminar

**No borres nada:** en el bloque 4.1.2 la aplicación llevará una base de datos y este Nginx seguirá delante. Puedes dejar los contenedores en marcha.

Revisa que tu documento tiene:

| Evidencias | Preguntas |
|------------|-----------|
| E1 Sin cabeceras · E2 Con cabeceras · E3 La barra final | P1 – P3 (parte 1) |
| E4 Terminación TLS | P4 (parte 2) |
| E5 Reparto y `zone` · E6 Pesos · E7 Backend caído | P5 – P7 (parte 3) |
| E8 502, 504 y el log | P8 (parte 4) |
| E9 Log con tiempos · E10 `/estado` | P9 – P10 (parte 5) |
| E11 `gzip` · E12 304 · E13 Caché y `ab` | P11 – P13 (parte 6) |

Y que los cuatro **puntos de control 🧑‍🏫** están revisados por el profesor.
