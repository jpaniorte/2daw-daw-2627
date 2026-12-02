---
layout: default
title: "Servidores Web — Bloque 3.2.1: HTTPS y control de acceso (Prácticas)"
permalink: /servidores-web/semana-3/practicas/
---

# Práctica 3.2.1 — La licencia en la pared y el portero

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

## Objetivos

- Crear una **mini-CA** con `openssl` y emitir con ella un certificado para `localhost`.
- Servir la web por **HTTPS** y redirigir todo `http://` con un **301**.
- Entender **HSTS** y comprobar qué pasa cuando HTTPS se rompe con un plazo largo.
- Proteger zonas con **contraseña** (401/200), por **IP** (403) y con **`satisfy any`**.
- **Provocar y diagnosticar** una cadena de certificados incompleta y la pérdida de cabeceras de `add_header`.
- En la **VM**: obtener un certificado real con **Let's Encrypt**, activar un **PositiveSSL** y dejar la web solo por HTTPS con `/admin` protegido.

## Cómo funciona esta práctica

La práctica tiene **dos partes**:

| Parte | Dónde | Qué |
|-------|-------|-----|
| **A** | Tu ordenador (Docker, `localhost`) | Mini-CA, HTTPS, HSTS, control de acceso y fallos provocados. Sin dominio ni VM |
| **B** | La **VM** (`ssh daw`) con tu dominio `.me` | Certificados reales: Let's Encrypt y PositiveSSL |

- **Se hace en clase.** Hay **puntos de control 🧑‍🏫**: cuando llegues a uno, **avisa al profesor**, que revisará contigo en tu pantalla lo que has hecho **hasta ese momento** antes de que sigas.
- **Además, se entrega** un documento con la **respuesta a cada pregunta ❓** (P1, P2…) y **cada evidencia 📸** (E1, E2…). En cada una, incluye el comando que has usado y **solo el fragmento relevante** de la salida.
- **Arranca el paso 7 (PositiveSSL) al principio de la parte B**: la validación del dominio puede tardar, y mientras esperas haces lo demás.

| Parte | Tiempo aprox. |
|-------|---------------|
| **A.** 0. Preparación | 5 min |
| 1. Mini-CA y certificado | 10 min |
| 2. HTTPS y redirección | 15 min |
| 3. HSTS | 10 min |
| 4. Control de acceso | 20 min |
| 5. Fallos: cadena y cabeceras | 15 min |
| **B.** 6. Let's Encrypt | 25 min |
| 7. PositiveSSL | 20 min |
| 8. HTTPS obligatorio y `/admin` reales | 15 min |

---

# PARTE A — En tu ordenador (`localhost`)

## 0. Preparación (5 min)

Necesitas Docker y los puertos **80 y 443** libres (para el Nginx de la práctica anterior: `docker compose down` en su carpeta).

```bash
mkdir -p ~/daw/3.2.1 && cd ~/daw/3.2.1
mkdir -p conf.d certs auth html/admin html/interno html/mixto html/otra
for d in admin interno mixto otra; do echo "<h1>Zona $d</h1>" > html/$d/index.html; done
echo "<h1>Web principal</h1>" > html/index.html
```

`compose.yaml`:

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
      - ./auth:/etc/nginx/auth
      - ./html:/usr/share/nginx/html:ro
```

`conf.d/default.conf` (de momento, solo HTTP, porque aún no hay certificados):

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
}
```

```bash
docker compose up -d
```

> **Todo el trabajo con `openssl` y `curl` se hace dentro del contenedor**, así todos tenemos las mismas versiones (macOS y Windows traen otro `openssl`). Abre un **segundo terminal**:
>
> ```bash
> docker compose exec web bash
> cd /etc/nginx/certs
> ```
>
> Los ficheros se editan **en tu ordenador** (`conf.d/…`) y se ven dentro. Después de cada cambio de configuración, **dentro**: `nginx -t && nginx -s reload`.
> Los logs **no** se leen dentro (van a la salida del contenedor): en el terminal de fuera, `docker compose logs web`.

---

## 1. Mini-CA y certificado (10 min)

Vas a ser tu propia autoridad de certificación. **Dentro del contenedor**, en `/etc/nginx/certs`:

```bash
# 1. La CA: su clave privada y su certificado
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Mi CA de clase"

# 2. El servidor: su clave privada y su solicitud de firma (CSR)
openssl req -new -newkey rsa:2048 -nodes -keyout web.key -out web.csr -subj "/CN=localhost"

# 3. La CA firma la CSR (el nombre va en el SAN)
printf "subjectAltName=DNS:localhost\n" > ext.cnf
openssl x509 -req -in web.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out web.crt -days 90 -extfile ext.cnf
```

Mira lo que has emitido:

```bash
ls
openssl x509 -in web.crt -noout -subject -issuer -dates -ext subjectAltName
```

📸 **E1.** El `ls` y la salida de `openssl x509` (sujeto, emisor, fechas y SAN).

❓ **P1.** ¿Qué dos cosas contiene la CSR? ¿Cuál de los ficheros que has creado **no debe salir nunca** del servidor y por qué? ¿Quién ha firmado `web.crt`?

---

## 2. HTTPS y redirección (15 min)

Sustituye `conf.d/default.conf` (en tu ordenador) por:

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
}
```

Dentro: `nginx -t && nginx -s reload`. Ahora prueba, **en este orden**:

```bash
curl https://localhost/                          # ¿qué ocurre?
curl --cacert ca.crt https://localhost/          # ¿y ahora?
```

📸 **E2.** Los dos comandos con su resultado: el error `(60)` y la web funcionando.

❓ **P2.** ¿Por qué falla el primero si el certificado es correcto? ¿Qué le has dicho a `curl` con `--cacert`? ¿Qué hace `-k` y por qué **no** es una solución?

Ahora la redirección. Fíjate en que la ruta y los parámetros se conservan:

```bash
curl -sI "http://localhost/a?x=1" | grep -iE "^HTTP|^Location"
```

📸 **E3.** El 301 con su `Location`.

❓ **P3.** ¿Qué pasaría con la petición `/a?x=1` si la redirección fuera `return 301 https://$host/;`? ¿Para qué sirve `$request_uri`?

Inspecciona la conexión como lo haría un administrador:

```bash
echo | openssl s_client -connect localhost:443 -servername localhost -CAfile ca.crt 2>/dev/null \
  | grep -E "subject=|issuer=|Verification|Protocol"
curl -sI --cacert ca.crt https://localhost/ | head -1               # protocolo HTTP negociado
curl -sI --cacert ca.crt --http1.1 https://localhost/ | head -1     # forzando HTTP/1.1
```

📸 **E4.** La salida de `s_client` y las dos primeras líneas de `curl`.

❓ **P4.** ¿Qué versión de TLS se ha negociado? ¿Qué versión de HTTP usa el primer `curl` y cuál el segundo? ¿Qué directiva lo activa y por qué solo funciona con TLS?

🧑‍🏫 **Punto de control 1:** enseña al profesor los certificados de la mini-CA (`openssl x509`), el error `(60)` y su solución con `--cacert`, el 301 conservando ruta y parámetros, y el `s_client` con `Verification: OK`.

---

## 3. HSTS: el plazo que no se olvida (10 min)

Añade dentro del `server` de 443:

```nginx
    add_header Strict-Transport-Security "max-age=300" always;
```

Recarga y comprueba la cabecera. Después, haz que `curl` **recuerde** el HSTS con un fichero de caché:

```bash
rm -f hsts.txt
curl -sI --cacert ca.crt --hsts hsts.txt https://localhost/ | grep -iE "^HTTP|strict"
cat hsts.txt | tail -1
curl -sI --cacert ca.crt --hsts hsts.txt http://localhost/ | head -1
```

Fíjate en el último: pedimos `http://` y **no hay 301**: `curl` ya sabe que `localhost` es solo HTTPS y cambia a `https://` él solo, sin preguntar al servidor.

📸 **E5.** La cabecera, el contenido de `hsts.txt` y el último comando.

❓ **P5.** ¿Qué ha guardado `curl` en `hsts.txt` y hasta cuándo? ¿Qué diferencia hay entre este «salto» y el 301 de la parte 2 (quién decide, cliente o servidor)?

**Ahora rómpelo.** Simula que HTTPS falla (por ejemplo, un certificado caducado que nadie arregla). En `default.conf` cambia `listen 443 ssl;` por `listen 8443 ssl;`, recarga y repite:

```bash
curl -sSI --cacert ca.crt --hsts hsts.txt http://localhost/
```

📸 **E6.** El error de `curl`.

❓ **P6.** ¿Por qué ahora no se puede entrar ni por HTTP, aunque el servidor siga escuchando en el 80? Con `max-age=31536000` (un año) en lugar de 300 segundos, ¿cuánto tiempo estaría un navegador sin poder entrar? ¿Por qué se empieza con plazos cortos?

**Déjalo como estaba** (`listen 443 ssl;`), recarga y borra la caché: `rm hsts.txt`.

---

## 4. Control de acceso (20 min)

### 4.1 Contraseña: `auth_basic`

Crea el fichero de usuarios **dentro** (con hash, nunca en claro) y la zona privada:

```bash
echo "ana:$(openssl passwd -apr1 secreto)" > /etc/nginx/auth/.htpasswd
cat /etc/nginx/auth/.htpasswd
```

En el `server` de 443, añade:

```nginx
    location /admin/ {
        auth_basic           "Zona privada";
        auth_basic_user_file /etc/nginx/auth/.htpasswd;
    }
```

```bash
curl -sI --cacert ca.crt https://localhost/admin/ | grep -iE "^HTTP|www-auth"
curl -s  --cacert ca.crt -u ana:secreto https://localhost/admin/
curl -sI --cacert ca.crt -u ana:mala https://localhost/admin/ | head -1
curl -sv --cacert ca.crt -u ana:secreto https://localhost/admin/ 2>&1 | grep "^> Authorization"
echo 'YW5hOnNlY3JldG8=' | base64 -d
```

📸 **E7.** Los cuatro primeros comandos: 401 con `www-authenticate`, la página con la contraseña buena, el 401 con la mala y la cabecera `Authorization` que viaja.

❓ **P7.** ¿Qué cabecera del servidor provoca que el navegador pida usuario y contraseña? Decodifica el valor que viaja: ¿qué ves? ¿Es cifrado? ¿Por qué esta autenticación **solo** es aceptable sobre HTTPS?

### 4.2 Restricción por IP: `allow` y `deny`

Dentro del contenedor, **tú eres `127.0.0.1`**. Crea una zona a la que solo entra la red `10.0.0.0/8`:

```nginx
    location /interno/ {
        allow 10.0.0.0/8;
        deny  all;
    }
```

```bash
curl -sI --cacert ca.crt https://localhost/interno/ | head -1
```

Y en **tu terminal de fuera**: `docker compose logs web | grep forbidden | tail -1`.

📸 **E8.** El 403 y la línea del log de errores.

❓ **P8.** ¿Qué IP aparece como `client:` en el log y por qué te bloquea? Arréglalo añadiendo `allow 127.0.0.1;`: ¿**antes** o **después** de `deny all;`? Pruébalo en los dos sitios y explica la diferencia.

### 4.3 Combinar ambos: `satisfy any`

```nginx
    location /mixto/ {
        satisfy any;
        allow 192.168.1.0/24;
        deny  all;
        auth_basic           "Solo personal";
        auth_basic_user_file /etc/nginx/auth/.htpasswd;
    }
```

```bash
curl -sI --cacert ca.crt https://localhost/mixto/ | head -1                  # sin credenciales
curl -sI --cacert ca.crt -u ana:secreto https://localhost/mixto/ | head -1   # con credenciales
```

Ahora añade `allow 127.0.0.1;` (antes de `deny all;`), recarga y repite el primero.

📸 **E9.** Los dos resultados de antes (401 y 200) y el de después de añadir tu IP.

❓ **P9.** Con `satisfy any` y sin credenciales desde una IP no permitida, ¿por qué el resultado es **401** y no 403? ¿Qué cambia si quitas `satisfy any` (el valor por defecto es `all`) y entras desde `127.0.0.1` sin credenciales?

🧑‍🏫 **Punto de control 2:** enseña al profesor el 401 con `www-authenticate` y el 200 con contraseña, la cabecera `Authorization` decodificada, el 403 con su línea de log y la zona `/mixto/` respondiendo 401 sin credenciales y 200 con ellas (o desde tu IP permitida).

---

## 5. Fallos provocados: la cadena y las cabeceras (15 min)

### 5.1 La cadena incompleta

En producción, la CA que firma tu certificado casi nunca es la raíz: es una **intermedia**. Créala (dentro, en `/etc/nginx/certs`):

```bash
# Raíz
openssl req -x509 -newkey rsa:2048 -nodes -keyout root.key -out root.crt -days 365 -subj "/CN=Raiz de clase"
# Intermedia, firmada por la raíz (basicConstraints: puede firmar a otros)
openssl req -new -newkey rsa:2048 -nodes -keyout int.key -out int.csr -subj "/CN=Intermedia de clase"
printf "basicConstraints=critical,CA:TRUE\nkeyUsage=keyCertSign\n" > int.cnf
openssl x509 -req -in int.csr -CA root.crt -CAkey root.key -CAcreateserial -out int.crt -days 300 -extfile int.cnf
# Servidor, firmado por la intermedia
openssl req -new -newkey rsa:2048 -nodes -keyout web2.key -out web2.csr -subj "/CN=localhost"
openssl x509 -req -in web2.csr -CA int.crt -CAkey int.key -CAcreateserial -out web2.crt -days 90 -extfile ext.cnf
```

En `default.conf` cambia las dos rutas del certificado a **`web2.crt`** y **`web2.key`**, recarga y comprueba **solo con la raíz como confianza**:

```bash
echo | openssl s_client -connect localhost:443 -servername localhost -CAfile root.crt 2>/dev/null | grep -E "Verif"
curl -sS --cacert root.crt https://localhost/ 2>&1 | head -1
```

📸 **E10.** Los dos errores: `unable to verify the first certificate` (código 21) y el `(60)` de `curl`.

❓ **P10.** ¿Qué le falta al cliente para poder enlazar `web2.crt` con la raíz en la que confía? Arréglalo: `cat web2.crt int.crt > fullchain.crt`, usa `fullchain.crt` como `ssl_certificate` y recarga. Enseña la comprobación `Verification: OK` y la cadena que envía el servidor (`openssl s_client … -showcerts | grep -E "^ *[0-9] s:"`). ¿Qué fichero entrega por eso Let's Encrypt en vez de `cert.pem`?

### 5.2 La trampa de `add_header`

Vuelve a `web.crt` y `web.key` si quieres (da igual cuál dejes). En el `server` de 443 añade una cabecera de seguridad y una zona con **su propia** cabecera:

```nginx
    add_header X-Frame-Options DENY always;

    location /otra/ {
        add_header X-Otra si always;
    }
```

```bash
curl -sI --cacert root.crt https://localhost/      | grep -iE "^x-|^strict"
curl -sI --cacert root.crt https://localhost/otra/ | grep -iE "^x-|^strict"
```

*(Si dejaste `web.crt`, usa `--cacert ca.crt`.)*

📸 **E11.** Las dos salidas.

❓ **P11.** ¿Qué cabeceras de seguridad tiene `/` y cuáles `/otra/`? ¿Por qué desaparecieron (incluido HSTS, si lo dejaste)? Arréglalo repitiendo las demás cabeceras dentro de `/otra/` y vuelve a comprobar.

🧑‍🏫 **Punto de control 3:** enseña al profesor el error de cadena incompleta (código 21) y su arreglo con `fullchain.crt` (`Verification: OK` y los dos certificados con `-showcerts`), y las cabeceras de `/` y `/otra/` antes y después de arreglarlo.

---

# PARTE B — En la VM (con tu dominio)

Esta parte solo se puede hacer con **dominio real y el puerto 80 abierto**. Entra a la VM:

```bash
ssh daw
```

Requisitos que ya tienes desde 3.0: tu dominio `alumno.me` apunta a la IP de la VM (registro A, y `www` y `tienda` si los has creado) y el NSG de Azure deja pasar los puertos **80 y 443**. Comprueba:

```bash
dig +short alumno.me        # debe salir la IP de tu VM
```

```bash
(cd ~/daw/3.1.2 && docker compose down)       # libera el puerto 80
mkdir -p ~/daw/3.2.1 && cd ~/daw/3.2.1
mkdir -p conf.d html certbot/www certbot/conf
echo "<h1>Mi web con HTTPS</h1>" > html/index.html
```

## 6. Let's Encrypt (25 min)

En la VM Nginx corre en Docker, así que usamos certbot en **modo webroot** (teoría, sección 3.2).

`compose.yaml` en `~/daw/3.2.1` (cambia `alumno.me` por tu dominio donde corresponda):

```yaml
services:
  web:
    image: nginx:1.30
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./conf.d:/etc/nginx/conf.d
      - ./html:/usr/share/nginx/html:ro
      - ./certbot/www:/var/www/certbot:ro
      - ./certbot/conf:/etc/letsencrypt:ro
```

`conf.d/default.conf` (primero solo el puerto 80, con el sitio **y** la ruta del reto):

```nginx
server {
    listen 80;
    server_name alumno.me www.alumno.me;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        root /usr/share/nginx/html;
    }
}
```

```bash
docker compose up -d
curl -sI http://alumno.me/ | head -1        # 200 desde fuera de la VM (prueba también desde tu ordenador)
```

**Primero en el entorno de pruebas** (`--staging`): no gasta los límites de Let's Encrypt, que son estrictos. El certificado que da no es de confianza, pero demuestra que todo el proceso funciona.

```bash
docker run --rm \
  -v ~/daw/3.2.1/certbot/www:/var/www/certbot \
  -v ~/daw/3.2.1/certbot/conf:/etc/letsencrypt \
  certbot/certbot certonly --webroot -w /var/www/certbot \
  --staging -d alumno.me -d www.alumno.me
```

📸 **E12.** El mensaje de éxito de certbot (con la fecha de caducidad) y `ls certbot/conf/live/alumno.me/`.

❓ **P12.** ¿Qué dos requisitos ha comprobado Let's Encrypt para dártelo? ¿Qué fichero ha pedido por HTTP durante el reto y quién lo ha dejado en `certbot/www`? ¿De cuántos días es el certificado?

Si ha funcionado, repite **sin** `--staging` y añadiendo `--force-renewal`. Después, activa HTTPS en `default.conf` (mantén la ruta del reto en el 80):

```nginx
server {
    listen 80;
    server_name alumno.me www.alumno.me;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl;
    http2 on;
    server_name alumno.me www.alumno.me;

    ssl_certificate     /etc/letsencrypt/live/alumno.me/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/alumno.me/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;

    root /usr/share/nginx/html;
}
```

```bash
docker compose exec web nginx -t && docker compose exec web nginx -s reload
curl -sI http://alumno.me/ | grep -iE "^HTTP|^Location"
curl -vI https://alumno.me/ 2>&1 | grep -E "subject:|issuer:|expire date|SSL connection|^< HTTP"
echo | openssl s_client -connect alumno.me:443 -servername alumno.me 2>/dev/null | grep -E "subject=|issuer=|Verification"
```

Ahora **sí** usa el certificado real y el candado de tu navegador: abre `https://alumno.me/`.

Comprueba también que la renovación funcionará:

```bash
docker run --rm -v ~/daw/3.2.1/certbot/conf:/etc/letsencrypt -v ~/daw/3.2.1/certbot/www:/var/www/certbot \
  certbot/certbot renew --dry-run
```

📸 **E13.** El 301, el `curl -vI` (emisor y fecha de caducidad) y el `s_client` con `Verification: OK`. Captura del candado del navegador con el certificado desplegado.

📸 **E14.** El final de `renew --dry-run` (`Congratulations, all simulated renewals succeeded`).

❓ **P13.** ¿Quién es el emisor del certificado? ¿Por qué `renew` no se ejecuta solo en nuestra VM y qué haría falta (un `cron` o un *timer*) y qué comando debe ir después para que Nginx lo use?

🧑‍🏫 **Punto de control 4:** enseña al profesor tu web abierta por `https://alumno.me/` con el candado, el 301 desde `http://`, el certificado de Let's Encrypt (emisor y fechas) y el `renew --dry-run` correcto.

---

## 7. PositiveSSL de Namecheap (20 min)

> **Empieza este paso lo primero de la parte B:** la validación puede tardar. Si no ha terminado cuando acabes lo demás, es una tarea para casa (el punto de control se hace con lo que tengas hecho).

El certificado se activa para **`tienda.alumno.me`** (añade antes un registro A de `tienda` a la IP de la VM). En la VM:

```bash
mkdir -p ~/daw/3.2.1/comercial && cd ~/daw/3.2.1/comercial
openssl req -new -newkey rsa:2048 -nodes -keyout tienda.key -out tienda.csr -subj "/CN=tienda.alumno.me"
cat tienda.csr          # esto es lo que se pega en Namecheap (la clave .key NO)
```

1. En Namecheap → **SSL Certificates** → activa el PositiveSSL del Student Pack y **pega la CSR**.
2. Elige el método de **validación del dominio (DCV)**: por **fichero HTTP**, por registro **CNAME** o por **correo**. Namecheap te indica el nombre y el contenido exactos; sigue sus instrucciones.
   - Si es por **fichero HTTP**, el fichero se sirve desde una ruta que Nginx ya debe enseñar por el puerto 80 (en `html/`, en la ruta que te indique el panel).
3. Cuando esté validado, descarga el certificado y la **cadena intermedia** (*CA bundle*) y **concaténalos**: primero el tuyo, después los intermedios.

```bash
cat tienda_alumno_me.crt tienda_alumno_me.ca-bundle > tienda.fullchain.crt
openssl x509 -in tienda.fullchain.crt -noout -subject -issuer -dates
```

Instálalo en un segundo `server` para `tienda.alumno.me` (monta `./comercial` en el contenedor en `/etc/nginx/comercial`):

```nginx
server {
    listen 443 ssl;
    http2 on;
    server_name tienda.alumno.me;

    ssl_certificate     /etc/nginx/comercial/tienda.fullchain.crt;
    ssl_certificate_key /etc/nginx/comercial/tienda.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    root /usr/share/nginx/html;
}
```

```bash
echo | openssl s_client -connect tienda.alumno.me:443 -servername tienda.alumno.me -showcerts 2>/dev/null \
  | grep -E "^ *[0-9] s:|Verification"
```

📸 **E15.** El `s_client` de `tienda.alumno.me`: la cadena (certificado e intermedias) y `Verification: OK`. Y, si no te ha dado tiempo, el panel de Namecheap con el estado de la validación.

❓ **P14.** ¿Qué método de DCV has elegido y por qué? ¿Qué fichero **no** has subido a Namecheap y por qué? Compara en cuatro líneas este certificado con el de Let's Encrypt (emisor, duración, obtención, renovación y coste).

❓ **P15.** Si olvidaras concatenar la cadena intermedia, ¿qué fallo habría (parte 5.1) y para qué clientes?

---

## 8. HTTPS obligatorio y `/admin` real (15 min)

En el `server` de 443 de `alumno.me`, protege `/admin/` y añade las cabeceras de seguridad (recuerda la trampa de `add_header`: si una `location` define las suyas, repite las demás):

```bash
mkdir -p ~/daw/3.2.1/auth html/admin && echo "<h1>Zona admin</h1>" > html/admin/index.html
docker compose exec web sh -c 'echo "tuusuario:$(openssl passwd -apr1 tucontraseña)" > /etc/nginx/auth/.htpasswd'
```

*(Monta `./auth` como `/etc/nginx/auth` en el `compose.yaml`.)*

```nginx
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options DENY always;
    add_header Strict-Transport-Security "max-age=300" always;

    location /admin/ {
        auth_basic           "Zona privada";
        auth_basic_user_file /etc/nginx/auth/.htpasswd;
    }
```

Verifica con `curl`, desde **tu ordenador** (no desde la VM):

```bash
curl -sI  http://alumno.me/admin/  | grep -iE "^HTTP|^Location"        # 301 a https
curl -sI  https://alumno.me/admin/ | grep -iE "^HTTP|www-auth"         # 401
curl -s -u tuusuario:tucontraseña https://alumno.me/admin/             # 200: la página
curl -sI  https://alumno.me/       | grep -iE "^strict|^x-"            # cabeceras
```

Opcional: pasa tu dominio por **SSL Labs** (`ssllabs.com/ssltest`) y apunta la nota.

📸 **E16.** Los cuatro comandos con sus códigos (301, 401, 200) y las cabeceras.

❓ **P16.** ¿Por qué esta zona con contraseña solo es razonable porque el sitio está bajo HTTPS? ¿Qué ocurriría con la contraseña si alguien entrara por `http://`? ¿Qué garantiza ahora el 301 y qué le falta aún a HSTS (`max-age=300`) para proteger de verdad?

🧑‍🏫 **Punto de control 5:** enseña al profesor el 301, el 401 y el 200 de `/admin/` desde fuera de la VM, las cabeceras de seguridad y, si ha terminado la validación, el certificado de `tienda.alumno.me`.

---

## Ampliación (si terminas antes)

1. **SAN múltiple.** Emite en la parte A un certificado de la mini-CA válido para `localhost` **y** `tienda.localhost` (dos entradas en `subjectAltName`) y compruébalo con `openssl x509 -ext subjectAltName`.
2. **Dos usuarios.** Añade a `luis` al `.htpasswd` (sin `>` para no borrar a `ana`) y comprueba que entran los dos.
3. **Renovación automática.** Programa en la VM un `cron` semanal con `certbot renew` y `nginx -s reload`.
4. **HSTS con plazo mayor.** Súbelo a `max-age=86400` en la VM **solo cuando todo esté estable**, y explica qué pasaría si caducara el certificado.
5. **Apache.** Escribe el equivalente en Apache de `/admin/` con contraseña y del 301 a HTTPS (`mod_ssl`, `AuthType Basic`, `Redirect 301`).

---

## Al terminar

**No borres nada:** en el siguiente bloque (3.2.2) pondrás un proxy inverso delante de aplicaciones reutilizando este HTTPS. Puedes dejar los contenedores en marcha (en la VM, al menos el de HTTPS).

Revisa que tu documento tiene:

| Evidencias | Preguntas |
|------------|-----------|
| E1 Certificados de la mini-CA | P1 (parte 1) |
| E2 Error `(60)` y `--cacert` · E3 El 301 · E4 `s_client` | P2 – P4 (parte 2) |
| E5 HSTS y `hsts.txt` · E6 HTTPS roto con HSTS | P5 – P6 (parte 3) |
| E7 401/200 y `Authorization` · E8 El 403 y su log · E9 `satisfy any` | P7 – P9 (parte 4) |
| E10 La cadena incompleta · E11 Las cabeceras perdidas | P10 – P11 (parte 5) |
| E12 certbot (staging) · E13 HTTPS con Let's Encrypt · E14 `renew --dry-run` | P12 – P13 (parte 6) |
| E15 PositiveSSL | P14 – P15 (parte 7) |
| E16 `/admin/` real | P16 (parte 8) |

Y que los cinco **puntos de control 🧑‍🏫** están revisados por el profesor.
