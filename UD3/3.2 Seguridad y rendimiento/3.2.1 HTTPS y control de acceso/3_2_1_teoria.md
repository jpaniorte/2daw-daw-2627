---
layout: default
title: "Servidores Web — Bloque 3.2.1: HTTPS y control de acceso (Teoría)"
permalink: /servidores-web/semana-3/teoria/
---

# Bloque 3.2.1 — HTTPS y control de acceso

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

> En 3.1.2 el servidor ya reparte el tráfico entre varias webs. Ahora toca protegerlo: que nadie pueda **leer ni modificar** lo que viaja (HTTPS), que el cliente pueda **comprobar con quién habla** (certificados) y que las zonas privadas solo las abra quien debe (**control de acceso**).

Las pruebas de configuración se hacen en `localhost` con una mini-CA propia. El certificado **real** (Let's Encrypt) solo se puede obtener en la VM, con tu dominio `.me` y el puerto 80 abierto.

## Planificación orientativa

| # | Sección |
|---|---------|
| 1 | Por qué HTTPS |
| 2 | Cómo funciona TLS |
| 3 | Certificados: tipos y cómo se obtienen |
| 4 | Configurar HTTPS en Nginx |
| 5 | Inspeccionar un certificado |
| 6 | Control de acceso |
| 7 | Cabeceras de seguridad |
| 8 | Y en Apache… |

## 1. Por qué HTTPS

HTTP viaja en texto plano. Cualquiera en el camino (wifi abierta, un router, el proveedor) puede leerlo y cambiarlo. HTTPS es HTTP dentro de un túnel **TLS** y da tres garantías:

| Garantía | Significa |
|---|---|
| **Confidencialidad** | Nadie en el camino puede leer el contenido |
| **Integridad** | Nadie puede modificarlo sin que se note |
| **Autenticidad** | El servidor es quien dice ser (lo demuestra su certificado) |

Recuerda la práctica 2.1: la autenticación básica enviaba `usuario:contraseña` en **Base64**, que no es cifrado, y una cookie no podía llevar el atributo `Secure`. Con HTTPS ambos problemas desaparecen.

## 2. Cómo funciona TLS

Se combinan dos tipos de cifrado:

- **Asimétrico** (clave pública y privada): lento, pero permite acordar un secreto con un desconocido y comprobar identidades.
- **Simétrico** (una clave compartida): muy rápido; es el que cifra el tráfico real.

El *handshake* simplificado:

1. El cliente saluda e indica qué versiones de TLS y qué algoritmos admite, y el nombre del sitio (**SNI**, que permite varios hosts virtuales con certificado propio en una misma IP).
2. El servidor envía su **certificado** (con su clave pública).
3. El cliente **verifica el certificado** (sección 3).
4. Ambos acuerdan una clave de sesión simétrica.
5. Desde ahí, todo va cifrado con esa clave.

### El certificado y la cadena de confianza

Un certificado **X.509** liga un nombre (`tienda.alumno.me`) a una clave pública y lo **firma una autoridad de certificación (CA)**. El navegador no confía en el servidor, confía en unas pocas **CA raíz** que ya trae instaladas. La confianza se transmite en cadena:

```
CA raíz (instalada en el navegador)
  └── CA intermedia (firmada por la raíz)
        └── certificado del servidor (firmado por la intermedia)
```

El navegador comprueba que cada eslabón está firmado por el siguiente, que no ha caducado y que el **nombre** coincide con el del sitio (campo *Subject Alternative Name*, SAN).

> **Importante:** el servidor debe enviar su certificado **y los intermedios**. Si falta la intermedia, algunos clientes fallan con «unable to verify the first certificate» (lo veremos en 5.2).

## 3. Certificados: tipos y cómo se obtienen

### 3.1 Autofirmado y CA propia (pruebas)

Un certificado **autofirmado** lo firma él mismo: cifra igual, pero nadie lo ha avalado y el navegador avisa.

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout auto.key -out auto.crt \
  -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost"
```

Para que un certificado propio se considere de confianza se crea una **mini-CA** y se le dice al cliente que confíe en ella. Es lo que hace **mkcert** (instala su CA en tu sistema y emite certificados locales de confianza). Con `openssl` a mano:

```bash
# 1. CA propia
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Mi CA de clase"
# 2. clave y CSR (solicitud de firma) del servidor
openssl req -new -newkey rsa:2048 -nodes -keyout web.key -out web.csr -subj "/CN=localhost"
# 3. la CA firma la CSR
printf "subjectAltName=DNS:localhost\n" > ext.cnf
openssl x509 -req -in web.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out web.crt -days 90 -extfile ext.cnf
```

La **CSR** (*Certificate Signing Request*) contiene el nombre y la clave **pública**. La clave **privada** (`web.key`) no sale nunca del servidor y no se comparte ni se sube a git.

### 3.2 Let's Encrypt y certbot

Autoridad **gratuita y automática**, basada en el protocolo **ACME**. Certificados de **90 días** con renovación automática (`certbot renew`, lanzado por un *timer* de systemd).

Requisitos: un **dominio público** que apunte a la VM y el **puerto 80 accesible** (Let's Encrypt comprueba que controlas el dominio pidiendo un fichero por HTTP: reto *HTTP-01*). Eso ya lo tenemos desde el bloque 3.0.

En nuestra VM Nginx corre **en Docker** (3.1.1), así que no usamos el plugin `--nginx` de certbot (que edita el Nginx instalado en el sistema). Usamos el modo **webroot**: certbot deja el fichero del reto en una carpeta que Nginx ya sirve en `/.well-known/acme-challenge/`, y Nginx se lo enseña a Let's Encrypt por el puerto 80.

```nginx
server {
    listen 80;
    server_name alumno.me www.alumno.me;
    location /.well-known/acme-challenge/ { root /var/www/certbot; }   # el reto HTTP-01
    location / { return 301 https://$host$request_uri; }
}
```

```bash
# carpetas compartidas entre Nginx y certbot (se montan como volúmenes en compose.yaml)
mkdir -p ~/daw/3.2.1/certbot/www ~/daw/3.2.1/certbot/conf

docker run --rm \
  -v ~/daw/3.2.1/certbot/www:/var/www/certbot \
  -v ~/daw/3.2.1/certbot/conf:/etc/letsencrypt \
  certbot/certbot certonly --webroot -w /var/www/certbot \
  -d alumno.me -d www.alumno.me

docker run --rm -v ~/daw/3.2.1/certbot/conf:/etc/letsencrypt -v ~/daw/3.2.1/certbot/www:/var/www/certbot \
  certbot/certbot renew --dry-run          # comprobar que la renovación funcionará
```

> Si Nginx estuviera instalado con `apt` (sin Docker), bastaría `sudo apt install certbot python3-certbot-nginx` y `sudo certbot --nginx -d alumno.me -d www.alumno.me`, y certbot editaría la configuración él solo. Con Docker, la configuración la escribes tú. Tras renovar, Nginx necesita `nginx -s reload` para leer el certificado nuevo.

Certbot deja los ficheros en `certbot/conf/live/alumno.me/` (dentro de Nginx, montado en `/etc/letsencrypt/live/alumno.me/`):

| Fichero | Contenido |
|---|---|
| `fullchain.pem` | Certificado del servidor **más** la intermedia (el que se usa en Nginx) |
| `privkey.pem` | Clave privada |

> Nginx 1.30 incluye también un módulo `acme` propio para obtener certificados sin certbot. Lo veremos solo como curiosidad.

### 3.3 Certificado comercial (PositiveSSL de Namecheap)

El proceso «clásico» con una CA comercial, incluido en el Student Pack:

1. Generar la **clave privada** y la **CSR** con `openssl req` (RSA de 2048 bits o más).
2. Pegar la CSR al activar el certificado en Namecheap.
3. **Validar el dominio (DCV)**: por fichero HTTP, por registro **CNAME** en el DNS o por correo.
4. Descargar el certificado y la **cadena intermedia** (*CA bundle*) y concatenarlos.

Según lo que se verifica: **DV** (solo el dominio), **OV** (también la organización) y **EV** (validación extendida). Los tres cifran igual.

| | Let's Encrypt | Comercial |
|---|---|---|
| Quién emite | ISRG (sin ánimo de lucro) | Sectigo, DigiCert… |
| Duración | 90 días | Hasta 1 año |
| Obtención | Automática | Manual (CSR + DCV) |
| Renovación | Automática | Manual |
| Coste | Gratis | De pago (gratis con el Pack) |

## 4. Configurar HTTPS en Nginx

### 4.1 El bloque `server` con TLS

```nginx
server {
    listen 443 ssl;
    http2 on;
    server_name localhost;

    ssl_certificate     /etc/nginx/certs/fullchain.crt;   # certificado + intermedia
    ssl_certificate_key /etc/nginx/certs/web.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    root /usr/share/nginx/html;
}
```

- `listen 443 ssl`: el puerto estándar de HTTPS.
- `ssl_certificate` apunta a la **cadena completa** (primero el del servidor, después los intermedios).
- `ssl_protocols`: solo TLS 1.2 y 1.3. Las versiones anteriores están rotas; con esta línea un cliente antiguo es rechazado en el handshake.
- `http2 on;` activa HTTP/2 (multiplexa peticiones en una conexión; solo se negocia sobre TLS). En versiones antiguas se escribía `listen 443 ssl http2;`, que Nginx 1.30 marca como **obsoleto**.

### 4.2 Redirigir HTTP a HTTPS

```nginx
server {
    listen 80;
    server_name localhost;
    return 301 https://$host$request_uri;
}
```

Es la redirección 301 de 3.1.2. Se usa `$request_uri` para conservar ruta y parámetros:

```bash
curl -sI http://localhost/
# HTTP/1.1 301 Moved Permanently
# Location: https://localhost/
```

### 4.3 HSTS

La cabecera `Strict-Transport-Security` le dice al navegador: «durante X segundos, a este dominio **solo entres por HTTPS**, aunque el usuario escriba `http://`».

```nginx
add_header Strict-Transport-Security "max-age=300" always;
```

**Riesgo:** el navegador lo recuerda. Si lo activas con un plazo largo (`max-age=31536000`, un año) y luego el certificado caduca o se rompe HTTPS, **nadie podrá entrar** y no hay botón para saltarse el aviso. Se empieza con valores cortos (300 s) y se sube cuando todo funciona.

> `always` hace que la cabecera se envíe también en respuestas de error (4xx y 5xx).

### 4.4 Probar sin que el navegador proteste

Con la CA de clase, `curl` rechaza el certificado hasta que le dices en quién confiar:

```bash
curl https://localhost/
# curl: (60) SSL certificate problem: unable to get local issuer certificate

curl --cacert ca.crt https://localhost/      # confía en nuestra CA: funciona
curl -k https://localhost/                   # ignora la verificación: SOLO para depurar
```

`-k` desactiva justo la garantía de autenticidad. Nunca en scripts reales.

## 5. Inspeccionar un certificado

### 5.1 Con `curl` y `openssl`

```bash
curl -v --cacert ca.crt https://localhost/ 2>&1 | grep -E "SSL connection|subject|issuer"
echo | openssl s_client -connect localhost:443 -servername localhost -CAfile ca.crt 2>/dev/null \
  | grep -E "subject=|issuer=|Verification|Protocol"
# subject=CN=localhost
# issuer=CN=Mi CA de clase
# Verification: OK
# Protocol: TLSv1.3
```

`-servername` envía el SNI: sin él, un servidor con varios certificados puede devolver el equivocado. Para ver las fechas del certificado de un fichero:

```bash
openssl x509 -in web.crt -noout -subject -issuer -dates -ext subjectAltName
```

En el navegador, el candado → «La conexión es segura» → certificado. Para un análisis externo completo de un servidor público: **SSL Labs** (`ssllabs.com/ssltest`).

### 5.2 El error de la cadena incompleta

Para probarlo en local se crea una cadena de dos niveles: una **raíz** (`root.crt`), una **intermedia** firmada por la raíz (`int.crt`, con `basicConstraints=critical,CA:TRUE`) y un certificado de servidor firmado por la intermedia. El cliente solo confía en la **raíz** (`--cacert root.crt`).

Si `ssl_certificate` apunta solo al certificado del servidor y la CA que lo firmó es una **intermedia**, el cliente no puede enlazar con la raíz:

```bash
echo | openssl s_client -connect localhost:443 -servername localhost -CAfile root.crt 2>/dev/null | grep Verif
# Verification error: unable to verify the first certificate
# Verify return code: 21 (unable to verify the first certificate)

curl --cacert root.crt https://localhost/
# curl: (60) SSL certificate problem: unable to get local issuer certificate
```

La solución es servir la **cadena completa** (`cat servidor.crt intermedia.crt > fullchain.crt`). Con `-showcerts` se ve la cadena que envía el servidor, numerada `0, 1…`. Por eso Let's Encrypt entrega `fullchain.pem` y no solo `cert.pem`.

## 6. Control de acceso

### 6.1 Autenticación básica

El servidor responde **401** con `WWW-Authenticate: Basic realm="…"` y el navegador pide usuario y contraseña. Las contraseñas se guardan con `htpasswd` (cifradas, nunca en claro):

```bash
sudo apt install apache2-utils               # trae htpasswd
htpasswd -cB /etc/nginx/.htpasswd ana         # -c crea el fichero, -B usa bcrypt
htpasswd -B  /etc/nginx/.htpasswd luis        # añadir otro usuario (sin -c)
```

```nginx
location /admin/ {
    auth_basic           "Zona privada";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

```bash
curl -sI https://localhost/admin/
# HTTP/2 401
# www-authenticate: Basic realm="Zona privada"

curl -s -u ana:secreto https://localhost/admin/      # 200 con la contraseña correcta
curl -sI -u ana:mala https://localhost/admin/        # 401 con una incorrecta
```

> **Solo es aceptable sobre HTTPS.** Las credenciales viajan en Base64 en cada petición; sin TLS, cualquiera las lee. No pongas `.htpasswd` dentro del `root` de la web.

### 6.2 Restricción por IP

```nginx
location /interno/ {
    allow 127.0.0.1;
    allow 10.0.0.0/8;
    deny  all;
}
```

Se evalúan **en orden** y gana la primera que coincide; por eso `deny all` va al final. El cliente bloqueado recibe **403**, y el motivo queda en el log:

```
[error] access forbidden by rule, client: 192.168.65.1 ... request: "GET /interno/ HTTP/1.1"
```

### 6.3 Combinar ambos: `satisfy`

Por defecto, con IP y contraseña a la vez se exigen **las dos** (`satisfy all`). Con `satisfy any` basta **una**: por ejemplo, entra sin contraseña quien venga de la red del centro, y el resto con ella.

```nginx
location /mixto/ {
    satisfy any;
    allow 192.168.1.0/24;
    deny  all;
    auth_basic           "Solo personal";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

Resultado probado: desde una IP no permitida, sin credenciales → **401**; con credenciales válidas → **200**.

> Detrás de un proxy, la IP que ve Nginx es la del proxy, no la del cliente. Lo veremos en 3.2.2 (`X-Forwarded-For`).

Avance: en el bloque 4.2.1 esta misma zona se validará contra un directorio **LDAP** en lugar de un fichero.

## 7. Cabeceras de seguridad

Cabeceras de respuesta que piden al navegador comportarse con más cautela:

| Cabecera | Para qué |
|---|---|
| `X-Content-Type-Options: nosniff` | El navegador no «adivina» el tipo de un fichero: respeta el `Content-Type` |
| `X-Frame-Options: DENY` | Impide que otra web meta la tuya en un `<iframe>` (clickjacking) |
| `Strict-Transport-Security` | HSTS (sección 4.3) |
| `Content-Security-Policy` | Lista de orígenes permitidos para scripts, estilos e imágenes. Potente pero delicada; solo la introducimos |

```nginx
add_header X-Content-Type-Options nosniff always;
add_header X-Frame-Options DENY always;
```

### La trampa de `add_header`

Los `add_header` se **heredan** del nivel superior **solo si el bloque inferior no define ninguno propio**. En cuanto una `location` pone un `add_header`, pierde los del `server`:

```nginx
server {
    add_header X-Frame-Options DENY always;
    location /otra/ { add_header X-Otra si always; }
}
```

```bash
curl -sI https://localhost/       | grep -i x-
# x-frame-options: DENY
curl -sI https://localhost/otra/  | grep -i x-
# x-otra: si                      <- ¡ya no está X-Frame-Options!
```

Si una `location` necesita su propia cabecera, hay que **repetir** las demás en ella (o poner todas en un fichero que se incluya con `include`).

## 8. Y en Apache…

| Tarea | Nginx | Apache |
|---|---|---|
| Activar TLS | `listen 443 ssl` | `mod_ssl` + `SSLEngine on` |
| Certificado | `ssl_certificate` (con la cadena) | `SSLCertificateFile` (con la cadena en el mismo fichero; `SSLCertificateChainFile` está obsoleta desde Apache 2.4.8) |
| Clave privada | `ssl_certificate_key` | `SSLCertificateKeyFile` |
| Protocolos | `ssl_protocols TLSv1.2 TLSv1.3` | `SSLProtocol -all +TLSv1.2 +TLSv1.3` |
| Contraseña | `auth_basic`, `auth_basic_user_file` | `AuthType Basic`, `AuthUserFile`, `Require valid-user` |
| Por IP | `allow` / `deny` | `Require ip 10.0.0.0/8` |
| Redirigir a HTTPS | `return 301 https://$host$request_uri` | `Redirect 301 / https://alumno.me/` |
| Cabeceras | `add_header` | `Header always set` (`mod_headers`) |

```bash
sudo a2enmod ssl headers
sudo a2ensite default-ssl
sudo systemctl reload apache2
```

## Resumen

- HTTPS = TLS: confidencialidad, integridad y autenticidad.
- El certificado liga un **nombre** a una clave pública; lo firma una CA y se valida por **cadena de confianza**. El servidor debe enviar la **cadena completa**.
- **Let's Encrypt**: gratis, automático, 90 días, necesita dominio público y puerto 80. **Comercial**: CSR + DCV, manual.
- La **clave privada** nunca se comparte.
- En Nginx: `listen 443 ssl`, `ssl_certificate` (fullchain), `ssl_certificate_key`, `ssl_protocols TLSv1.2 TLSv1.3`, `http2 on`.
- HTTP → HTTPS con `return 301 https://$host$request_uri`. **HSTS** con plazos cortos al principio.
- Control de acceso: `auth_basic` (401, solo sobre HTTPS), `allow`/`deny` (403) y `satisfy any|all` para combinarlos.
- Cabeceras de seguridad y la trampa de herencia de `add_header`.
