---
layout: default
title: "Servidores de aplicaciones — Bloque 4.3: SSH, FTP, DNS y LDAP (Teoría)"
permalink: /servidores-aplicaciones/semana-3/teoria/
---

# Bloque 4.3 — SSH, FTP, DNS y LDAP

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

> Una aplicación desplegada no vive sola: alrededor hay **servicios de red** sin los que nada funcionaría. Entras al servidor por **SSH** y subes ficheros por **SFTP**, alguien sigue usando **FTP**, los nombres se resuelven con **DNS** y, en una empresa, los usuarios no están en un fichero de cada servidor, sino en un **directorio LDAP** central. En el restaurante: la **llave de la puerta trasera** (SSH), el **proveedor que trae la mercancía** (FTP/SFTP), la **guía de restaurantes** (DNS) y el **registro de empleados de la cadena** (LDAP): una sola ficha sirve en todos los locales.

Este bloque es independiente de 4.1 y 4.2. SSH y DNS se trabajan **en la VM y con tu dominio**; FTP y LDAP, **en local con Docker** (el FTP pasivo necesitaría abrir un rango de puertos en el NSG de Azure).

## Planificación orientativa

| Sesión | # | Sección |
|--------|---|---------|
| 1 | 1 | SSH: acceso remoto seguro |
| 1 | 2 | Transferir ficheros por SSH: `scp`, `sftp` y `rsync` |
| 1 | 3 | DNS en la práctica, sobre tu dominio |
| 2 | 4 | FTP: cómo funciona y por qué es inseguro |
| 2 | 5 | El servidor vsftpd |
| 2 | 6 | FTPS frente a SFTP |
| 2 | 7 | Transferencia integrada en el servidor web: WebDAV |
| 3 | 8 | Servicios de directorio y LDAP |
| 3 | 9 | Trabajar con LDAP: LDIF y herramientas |
| 3 | 10 | LDAP como autenticación centralizada |
| — | 11 | Puertos de todo el bloque |

## 1. SSH: acceso remoto seguro

### 1.1 Cómo funciona

**SSH** (*Secure Shell*, puerto **22/TCP**) abre una terminal en una máquina remota por un canal **cifrado**. Sustituyó a Telnet, que lo enviaba todo, contraseñas incluidas, en claro. En Linux, el servidor y el cliente son **OpenSSH** (`sshd` y `ssh`).

Al conectar, pasan tres cosas:

1. **El servidor se identifica** con su clave de *host*. La primera vez el cliente pregunta si te fías de la huella (*fingerprint*) y la guarda en `~/.ssh/known_hosts`. Si otro día la huella no coincide, `ssh` **se niega a conectar** (`WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!`): o han reinstalado el servidor, o alguien se está haciendo pasar por él.
2. **Se negocia el cifrado** de la sesión.
3. **El usuario se autentica**: con contraseña o, mejor, con **clave**.

### 1.2 Autenticación con clave pública

Ya creaste tu clave en el dosier de la VM (3.0):

```bash
ssh-keygen -t ed25519 -C "ana@portatil"
# Your identification has been saved in /home/ana/.ssh/id_ed25519
# Your public key has been saved in /home/ana/.ssh/id_ed25519.pub
ls -l ~/.ssh/id_ed25519*
# -rw-------  id_ed25519        ← privada: solo tú la lees
# -rw-r--r--  id_ed25519.pub    ← pública: se reparte
```

| Clave | Dónde está | Se comparte |
|-------|------------|-------------|
| **Privada** (`id_ed25519`) | Solo en tu ordenador | **Nunca** |
| **Pública** (`id_ed25519.pub`) | En `~/.ssh/authorized_keys` de cada servidor | Sí, es pública |

El servidor manda un reto que **solo la clave privada puede firmar**, y lo comprueba con la pública. La contraseña no viaja nunca, y la clave privada tampoco.

Para instalar tu clave pública en un servidor: `ssh-copy-id usuario@servidor` (añade la clave a `authorized_keys`). A mano:

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
cat id_ed25519.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

> **Trampa de permisos:** si `~/.ssh` o `authorized_keys` tienen permisos de escritura para otros, `sshd` **ignora la clave** sin decir por qué al cliente (lo dice en el log del servidor: `bad ownership or modes`). Siempre `700` para la carpeta y `600` para el fichero, y que sean del usuario.

### 1.3 Un segundo usuario

En la VM entras como `azureuser`. Para dar acceso a otra persona (o a un proceso de despliegue, en 5.3) **se le crea su usuario y su clave**; nunca se comparte la tuya:

```bash
sudo adduser --disabled-password --gecos "" deploy
sudo mkdir -p /home/deploy/.ssh
sudo cp deploy.pub /home/deploy/.ssh/authorized_keys
sudo chown -R deploy:deploy /home/deploy/.ssh
sudo chmod 700 /home/deploy/.ssh && sudo chmod 600 /home/deploy/.ssh/authorized_keys
```

### 1.4 Endurecer `sshd_config`

```
# /etc/ssh/sshd_config.d/10-endurecido.conf
PasswordAuthentication no        # solo claves
KbdInteractiveAuthentication no
PermitRootLogin no               # root nunca entra directamente
AllowUsers azureuser deploy      # lista blanca de usuarios
```

```bash
sudo sshd -t                     # comprueba la sintaxis (sin salida = correcto)
sudo systemctl reload ssh
```

> **Trampas:** (1) **No cierres la sesión** con la que has hecho el cambio hasta comprobar, **desde otra terminal**, que puedes entrar: si te equivocas, te quedas fuera de la VM. (2) En `sshd_config`, para cada opción **gana el primer valor que se lee**, y los ficheros de `sshd_config.d/` se leen antes y en orden alfabético. Si una imagen de Azure trae un `50-cloud-init.conf` con `PasswordAuthentication yes`, tu fichero debe ir **antes** (por eso `10-...`). Compruébalo con `sudo sshd -T | grep -i passwordauth`.

### 1.5 Ataques reales: logs y `fail2ban`

Una VM con el puerto 22 abierto recibe intentos de acceso **a los pocos minutos** de crearse: robots que prueban `root`, `admin`, `ubuntu`… con contraseñas típicas.

```bash
sudo journalctl -u ssh --since "1 hour ago" | grep -E "Invalid user|Failed"
sudo grep "Invalid user" /var/log/auth.log | awk '{print $8}' | sort | uniq -c | sort -rn | head
```

Con `PasswordAuthentication no` esos ataques no pueden tener éxito, pero llenan los logs y gastan recursos. **`fail2ban`** lee los logs y, tras varios fallos desde la misma IP, la **bloquea** en el cortafuegos durante un tiempo:

```bash
sudo apt install fail2ban
sudo fail2ban-client status sshd        # IPs bloqueadas ahora y en total
```

### 1.6 `~/.ssh/config` y túneles

```
# ~/.ssh/config (en tu ordenador)
Host daw
    HostName <alumno>.me
    User azureuser
    IdentityFile ~/.ssh/id_ed25519
```

Con eso, `ssh daw` basta. Y ya usaste un **túnel** en 4.1 para el Manager de Tomcat:

```bash
ssh -L 8080:localhost:8080 daw
# http://localhost:8080 en tu ordenador  →  (cifrado por SSH)  →  localhost:8080 en la VM
```

Un túnel permite usar un servicio que **no está publicado** a Internet (el Manager, una base de datos) sin abrir ningún puerto.

## 2. Transferir ficheros por SSH: `scp`, `sftp` y `rsync`

| Herramienta | Cómo funciona | Ejemplo |
|-------------|---------------|---------|
| `scp` | Copia como `cp`, pero entre máquinas | `scp -r web/ daw:/srv/web/` |
| `sftp` | Sesión interactiva (`put`, `get`, `ls`, `cd`) | `sftp daw` |
| `rsync` | **Sincroniza**: solo envía lo que ha cambiado | `rsync -avz --delete web/ daw:/srv/web/` |

Las tres usan **SSH**: el mismo puerto 22, el mismo cifrado y las mismas claves. No hay que instalar ni abrir nada más.

```bash
rsync -avz --delete web/ daw:/srv/web/
#  -a  modo archivo: recursivo, conserva permisos y fechas
#  -v  muestra lo que hace
#  -z  comprime al enviar
#  --delete  borra en el destino lo que ya no existe en el origen
```

> **La barra final importa en `rsync`:** `web/` copia **el contenido** de `web`; `web` copia **la carpeta** (quedaría `/srv/web/web/`). Prueba siempre antes con `-n` (*dry run*): enseña lo que haría sin hacerlo.

Así se sube una web estática en un despliegue, y es exactamente lo que automatizará el *pipeline* de la UD5.

## 3. DNS en la práctica, sobre tu dominio

En el bloque 2.1 viste el DNS como la **guía de restaurantes**. Desde 3.0 tienes un dominio propio y has ido creando registros sin entrar en detalle. Ahora entramos.

### 3.1 Un sistema de nombres jerárquico

```
                       . (raíz)
          ┌─────────────┼─────────────┐
         me            com            es           ← TLD (dominios de primer nivel)
          │             │
       alumno        github                         ← dominio
       ┌──┴──┐
     www    app   tienda                            ← subdominios
```

Nadie tiene la lista completa: cada nivel **delega** en el siguiente. Los servidores raíz saben quién gestiona `.me`; los de `.me` saben quién gestiona `alumno.me` (sus **NS**); y esos servidores **autoritativos** son los que tienen los registros de verdad.

### 3.2 La resolución

```
Navegador → resolutor recursivo (el de tu proveedor, 1.1.1.1, 8.8.8.8…)
              1. ¿Lo tengo en caché?  → si sí, responde
              2. Pregunta a la raíz       → «.me lo llevan estos servidores»
              3. Pregunta a los de .me     → «alumno.me lo llevan dns1.registrar-servers.com…»
              4. Pregunta al autoritativo → «alumno.me es 20.123.45.67»
              5. Lo guarda en caché el tiempo que diga el TTL y responde
```

Lo puedes ver paso a paso con `dig +trace <alumno>.me`: verás las respuestas de la raíz, de `.me` y de los servidores de Namecheap.

### 3.3 Tipos de registro

| Tipo | Para qué | Ejemplo |
|------|----------|---------|
| **A** | Nombre → IPv4 | `alumno.me → 20.123.45.67` |
| **AAAA** | Nombre → IPv6 | |
| **CNAME** | Alias de otro nombre | `www → alumno.me.` |
| **MX** | Servidores de correo del dominio, con prioridad | `gmail.com MX 5 gmail-smtp-in.l.google.com.` |
| **TXT** | Texto libre: verificaciones, SPF, DKIM | `v=spf1 include:_spf.google.com ~all` |
| **NS** | Servidores autoritativos del dominio | `dns1.registrar-servers.com.` |
| **SOA** | Datos de la zona: servidor principal, contacto, número de serie, tiempos | Uno por zona |
| **PTR** | IP → nombre (resolución inversa) | Lo gestiona el dueño de la IP (Azure) |
| **CAA** | Qué autoridades de certificación pueden emitir certificados para el dominio | `0 issue "letsencrypt.org"` |

> Un **CNAME** no puede convivir con otros registros del mismo nombre. Por eso la raíz del dominio (`@`) lleva un **A**, y `www` un CNAME.

### 3.4 Consultas con `dig`

```bash
dig +short example.com A
# 172.66.147.243
# 104.20.23.154
dig +noall +answer example.com NS
# example.com.   72343  IN  NS  hera.ns.cloudflare.com.
# example.com.   72343  IN  NS  elliott.ns.cloudflare.com.
dig +noall +answer www.github.com
# www.github.com.  3456  IN  CNAME  github.com.
# github.com.        39  IN  A      74.161.57.176
dig +noall +answer letsencrypt.org CAA
# letsencrypt.org.  300  IN  CAA  0 issue "letsencrypt.org"
# ...
```

| Columna | Significado |
|---------|-------------|
| `example.com.` | El nombre (con el punto final: la raíz) |
| `72343` | **TTL** restante en la caché del resolutor, en segundos |
| `IN` | Clase Internet |
| `NS`, `A`, `CNAME`… | Tipo de registro |
| Último campo | El valor |

Con `dig @1.1.1.1 ...` preguntas a un resolutor concreto; con `dig @dns1.registrar-servers.com ...`, directamente al autoritativo (sin caché). `nslookup <nombre>` hace lo mismo con una salida más simple y existe también en Windows.

### 3.5 TTL y propagación

El **TTL** dice cuánto tiempo pueden guardar los resolutores una respuesta. La «**propagación**» no es que el cambio viaje por Internet: es **esperar a que caduquen las cachés**.

- TTL alto (horas): menos consultas, pero los cambios tardan en verse.
- TTL bajo (minutos): los cambios se ven antes.
- Truco profesional: **bajar el TTL un día antes** de cambiar de servidor, hacer el cambio y volver a subirlo.

### 3.6 Tu dominio, registro a registro

| Registro | Para qué lo creaste | Bloque |
|----------|---------------------|--------|
| `A @ → IP de la VM` | Que `<alumno>.me` llegue a la VM | 3.0 |
| `CNAME www → <alumno>.me.` | Que `www` funcione | 3.0 |
| `CNAME tienda → <alumno>.me.` | El segundo host virtual | 3.1.2 |
| `CNAME _xxxx → ...sectigo.com.` | Validar el dominio para el certificado PositiveSSL (DCV) | 3.2.1 |
| `CNAME app → <alumno>.me.` | La aplicación con base de datos | 4.2 |

Los **NS** de tu dominio son los de Namecheap (*BasicDNS*): por eso los registros se gestionan en su panel. Si cambiaras los NS (a Cloudflare, por ejemplo), los registros de Namecheap dejarían de tener efecto.

**CAA y Let's Encrypt:** si el dominio tiene registros CAA y ninguno autoriza a `letsencrypt.org`, Let's Encrypt **se niega a emitir** el certificado. Si no hay ningún CAA, cualquier autoridad puede emitirlo.

Opcional: un servidor DNS propio en local con `dnsmasq` o `bind9`, para resolver nombres como `app.local` en una red interna.

## 4. FTP: cómo funciona y por qué es inseguro

**FTP** (*File Transfer Protocol*, 1971) es el protocolo clásico de transferencia de ficheros. Sigue en uso: *hostings* compartidos, cámaras, impresoras, intercambio con sistemas antiguos.

### 4.1 Dos canales

| Canal | Puerto | Qué viaja |
|-------|--------|-----------|
| **Control** | **21** | Órdenes y respuestas: `USER`, `PASS`, `LIST`, `RETR`, `STOR`… |
| **Datos** | Variable | Cada fichero o listado, por una conexión **nueva** |

### 4.2 Modo activo frente a pasivo

| | **Activo** | **Pasivo** |
|---|---|---|
| Quién abre el canal de datos | **El servidor** se conecta al cliente (desde su puerto 20) | **El cliente** se conecta al servidor |
| A qué puerto | Uno que el cliente anuncia con `PORT` | Uno del rango pasivo que el servidor anuncia con `PASV` |
| Problema | El cortafuegos o el NAT del cliente bloquean conexiones **entrantes** | El servidor debe abrir un **rango de puertos** en su cortafuegos |
| Uso hoy | Raro | **El habitual** |

Con el modo pasivo, el servidor debe anunciar **su IP pública** (detrás de NAT, la que conoce es la privada) y tener abierto el rango pasivo. En Azure habría que abrir ese rango en el NSG: por eso FTP se practica en local.

### 4.3 El problema: todo en claro

FTP envía el usuario, la contraseña y los ficheros **sin cifrar**. Cualquiera que vea el tráfico (una wifi pública, un equipo intermedio) los lee directamente. Es el mismo problema que HTTP sin TLS (3.2.1). Soluciones: **FTPS** o, mejor, **SFTP** (§6).

## 5. El servidor vsftpd

**vsftpd** (*very secure FTP daemon*) es el servidor FTP de referencia en Linux. Se configura en `/etc/vsftpd.conf`.

### 5.1 Usuarios locales, enjaulados

```
# los usuarios del sistema pueden entrar
local_enable=YES
# pueden subir, borrar, renombrar
write_enable=YES
# permisos de lo que suben: 644 ficheros, 755 carpetas
local_umask=022
# «enjaulados» en su carpeta personal
chroot_local_user=YES
# necesario si la jaula es escribible
allow_writeable_chroot=YES
```

> **Trampa:** vsftpd **no admite comentarios al final de una línea** (`local_enable=YES  # ...`). Con uno solo, vsftpd termina **sin escribir nada** y el contenedor queda `Exited (2)`. Los comentarios, siempre en su propia línea.

**Enjaular** (*chroot*) significa que, para el usuario, su carpeta personal es `/`: no puede subir de nivel y ver el resto del sistema.

Los usuarios FTP son **usuarios del sistema** (`adduser ana`), y se organizan en **grupos** para compartir carpetas: un grupo `web` con permisos sobre `/srv/web`. Con `userlist_enable=YES` y `userlist_deny=NO`, solo pueden entrar los usuarios de `/etc/vsftpd.user_list`.

### 5.2 Acceso anónimo

```
# usuario «anonymous» (o «ftp»), sin contraseña real
anonymous_enable=YES
no_anon_password=YES
# su raíz, de solo lectura
anon_root=/srv/ftp
anon_upload_enable=NO
anon_mkdir_write_enable=NO
```

```bash
curl ftp://localhost/pub/                    # anónimo: lista
curl -T menu.txt ftp://localhost/pub/        # anónimo: subir
# curl: (25) Failed FTP upload: 550
```

Uso típico: descargas públicas (*mirrors* de distribuciones). Si se permite subir, se hace en una carpeta separada en la que **no se puede listar ni descargar** lo subido: así nadie usa tu servidor para repartir ficheros.

### 5.3 Modo pasivo

```
pasv_enable=YES
pasv_min_port=40000
pasv_max_port=40010
# IP pública que se anuncia al cliente (si hay NAT)
pasv_address=203.0.113.10
```

En Docker, ese rango hay que **publicarlo** (`ports: ["21:21", "40000-40010:40000-40010"]`). Si solo publicas el 21, el inicio de sesión funciona, pero el primer listado falla:

```
< 230 Login successful.
< 229 Entering Extended Passive Mode (|||40001|)
* connect to ::1 port 40001 from ::1 port 58650 failed: Connection refused
curl: (8) Failed to connect to localhost port 21 after 8 ms: Couldn't connect to server
```

(El mensaje final dice «port 21», pero lo que falla es el puerto de datos que el servidor acaba de anunciar.) Y el **modo activo** (`--ftp-port -`) desde tu ordenador hacia el contenedor se queda colgado hasta el *timeout*: el servidor intenta conectarse al cliente y el NAT de Docker no se lo permite. Es el problema del modo activo, en pequeño.

> **En Docker, `init: true`.** Con TLS activado (§6), vsftpd como proceso 1 del contenedor se cae tras la primera sesión (`Exited (139)`). Con `init: true` en el servicio, un pequeño proceso *init* hace de proceso 1 y vsftpd funciona con normalidad.

### 5.4 Cuotas y límites

| Límite | Cómo |
|--------|------|
| **Espacio en disco** por usuario | Cuotas del sistema de ficheros: `quota`, `setquota -u ana 500000 550000 0 0 /home` (límite blando y duro en KB) |
| **Ancho de banda** | `local_max_rate=1048576` (bytes/s por usuario local), `anon_max_rate` |
| **Conexiones** | `max_clients`, `max_per_ip` |

Las cuotas de disco son del **sistema de ficheros** (no de vsftpd), así que funcionan igual para FTP, SFTP o cualquier otro acceso.

### 5.5 Clientes

| Tipo | Clientes | Ejemplo |
|------|----------|---------|
| Línea de comandos | `ftp`, **`lftp`**, `curl` | `lftp -u ana localhost` · `curl -u ana:clave ftp://localhost/` |
| Gráficos | **FileZilla**, WinSCP | Servidor, usuario, contraseña, puerto y modo de transferencia |

```bash
curl -u ana:clave ftp://localhost/                        # listar (pasivo por defecto)
curl -u ana:clave --ftp-port - ftp://localhost/           # forzar modo activo
curl -u ana:clave -T menu.pdf ftp://localhost/            # subir
```

### 5.6 El navegador como cliente

Los navegadores leían `ftp://` hasta 2021: **Chrome y Firefox retiraron el soporte de FTP** en sus versiones de 2021 (por inseguro y poco usado). Hoy, para transferir ficheros desde el navegador hay dos opciones:

- **Clientes web**: una aplicación web que ofrece subir y bajar ficheros por HTTPS (el gestor de archivos de un panel de *hosting*, por ejemplo).
- **Transferencia integrada en el servidor web**: **WebDAV** (§7).

## 6. FTPS frente a SFTP

Los nombres se parecen, pero son **protocolos distintos**:

| | **FTPS** | **SFTP** |
|---|---|---|
| Qué es | **FTP + TLS** (como HTTPS es HTTP + TLS) | Un subsistema de **SSH** |
| Puertos | 21 (explícito, `AUTH TLS`) o 990 (implícito) + rango pasivo | **22**, una sola conexión |
| Certificado | Sí, como en HTTPS | No: claves SSH |
| Cortafuegos | Igual de complicado que FTP (o peor: el cortafuegos ya no puede leer los puertos `PASV`) | Trivial |
| Servidor | vsftpd con `ssl_enable=YES` | El `sshd` que ya tienes |

**FTPS explícito** en vsftpd:

```
ssl_enable=YES
rsa_cert_file=/etc/ssl/certs/vsftpd.pem
rsa_private_key_file=/etc/ssl/private/vsftpd.key
# no se admite el login en claro, ni los datos en claro
force_local_logins_ssl=YES
force_local_data_ssl=YES
```

```bash
curl -v -u ana:clave ftp://localhost/ 2>&1 | grep 530
# < 530 Non-anonymous sessions must use encryption.
curl --ssl-reqd -k -u ana:clave ftp://localhost/   # -k: certificado autofirmado en las pruebas
```

> **Trampa del canal de datos:** por defecto vsftpd exige que la conexión de datos **reutilice la sesión TLS** de la de control (`require_ssl_reuse=YES`). El `curl` de macOS no lo hace y falla con `curl: (18) server did not report OK, got 522`. En las pruebas se pone `require_ssl_reuse=NO`; FileZilla y el `curl` de Linux sí la reutilizan.

El anónimo sigue entrando en claro (`allow_anon_ssl=NO` por defecto): es público por definición.

**Recomendación:** para un servidor propio, **SFTP**: ya está instalado, cifra, usa claves y solo necesita el puerto 22. FTPS tiene sentido cuando un cliente o sistema antiguo **exige** FTP.

## 7. Transferencia integrada en el servidor web: WebDAV

**WebDAV** amplía HTTP con métodos para gestionar ficheros: `PUT` (subir), `DELETE`, `MKCOL` (crear carpeta), `COPY`, `MOVE`, `PROPFIND` (listar). Como va sobre HTTP:

- Usa el **mismo puerto y el mismo certificado** que la web (443).
- Se protege con la **misma autenticación** (Basic sobre HTTPS, 3.2.1).
- Se abre desde el **explorador de archivos** de Windows, macOS («Conectarse al servidor») o Linux, y desde el navegador para leer.

**Apache** lo implementa completo con `mod_dav` y `mod_dav_fs`:

```apache
Alias /dav /srv/dav
<Location /dav>
    Dav On
    AuthType Basic
    AuthName "Ficheros del restaurante"
    AuthUserFile /etc/apache2/.htpasswd
    Require valid-user
</Location>
# en la configuración global: DavLockDB /var/lib/apache2/dav/lockdb
```

**Nginx** trae el módulo `dav`, pero **solo** con `PUT`, `DELETE`, `MKCOL`, `COPY` y `MOVE`. Sin `PROPFIND` no se puede listar, así que los exploradores de archivos no lo pueden montar (haría falta el módulo externo `dav-ext`). Para subir ficheros desde un script basta:

```nginx
location /subidas/ {
    root /srv;
    dav_methods PUT DELETE MKCOL;
    create_full_put_path on;
    auth_basic "Subidas";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

```bash
curl -u ana:clave -T menu.pdf https://<alumno>.me/subidas/menu.pdf
```

| Petición | Apache (`mod_dav`) | Nginx (`dav`) |
|----------|--------------------|---------------|
| `PUT` de un fichero nuevo / que ya existe | `201` / `204` | `201` / `204` |
| `PUT` en una carpeta que no existe | `409 Conflict` | `201` con `create_full_put_path on` |
| `MKCOL` (crear carpeta) | `201` | `201` |
| `PROPFIND` con `Depth: 1` (listar) | **`207 Multi-Status`** (XML con un `<D:href>` por elemento) | **`405 Not Allowed`** |

## 8. Servicios de directorio y LDAP

### 8.1 El problema

Hasta ahora, cada servicio tiene **sus** usuarios: `.htpasswd` en Nginx (3.2.1), `tomcat-users.xml` en Tomcat (4.1), los usuarios de Linux en la VM. Con 3 servidores y 50 empleados, dar de alta a alguien (o, peor, **de baja**) significa tocar muchos sitios… y olvidarse de alguno.

Un **servicio de directorio** es una base de datos **central** de usuarios, grupos, equipos… optimizada para **leer y buscar**. Todos los servicios preguntan al directorio: **autenticación centralizada**. Una sola ficha sirve en todos los locales de la cadena.

| Directorio | Dónde |
|------------|-------|
| **OpenLDAP** | El servidor libre de referencia en Linux |
| **Active Directory** | Las redes Windows de empresa (habla LDAP, además de Kerberos) |
| **Microsoft Entra ID** | El directorio en la nube de Microsoft: el de **tu cuenta de Azure** |

**LDAP** (*Lightweight Directory Access Protocol*) es el **protocolo** para consultar y modificar un directorio: puerto **389** (en claro, o cifrado con **StartTLS**) y **636** (**LDAPS**, TLS desde el principio).

### 8.2 Estructura: el árbol (DIT)

```
dc=comandas,dc=local                          ← raíz (el dominio comandas.local)
├── ou=usuarios
│   ├── uid=ana          (inetOrgPerson)
│   └── uid=luis         (inetOrgPerson)
├── ou=grupos
│   ├── cn=admins        (groupOfNames: member=uid=ana,...)
│   └── cn=camareros
└── ou=servicios
    └── cn=web         ← cuenta de servicio del servidor web
```

| Término | Significado | Ejemplo |
|---------|-------------|---------|
| **Entrada** | Un nodo del árbol (un usuario, un grupo…) | La ficha de Ana |
| **`dn`** (*distinguished name*) | El nombre completo y único de la entrada: su ruta hasta la raíz, de abajo arriba | `uid=ana,ou=usuarios,dc=comandas,dc=local` |
| **`dc`** (*domain component*) | Una parte del dominio | `dc=comandas`, `dc=local` |
| **`ou`** (*organizational unit*) | Una «carpeta» | `ou=usuarios` |
| **`cn`** (*common name*) | Nombre común | `cn=admins` |
| **`uid`** | Identificador de usuario (el *login*) | `uid=ana` |
| **`objectClass`** | Qué tipo de entrada es y qué atributos puede o debe tener | `inetOrgPerson`, `posixAccount` |
| **Atributo** | Un dato de la entrada | `mail`, `sn`, `userPassword` |
| **Esquema** | Define los `objectClass` y atributos que existen | `inetOrgPerson` (personas), `posixAccount` (usuarios Linux: `uidNumber`, `homeDirectory`) |

## 9. Trabajar con LDAP: LDIF y herramientas

### 9.1 El formato LDIF

**LDIF** es el formato de texto para importar, exportar y modificar entradas:

```ldif
# usuarios.ldif
dn: ou=usuarios,dc=comandas,dc=local
objectClass: organizationalUnit
ou: usuarios

dn: uid=ana,ou=usuarios,dc=comandas,dc=local
objectClass: inetOrgPerson
uid: ana
cn: Ana García
sn: García
mail: ana@comandas.local
userPassword: {SSHA}...           # generado con slappasswd

dn: ou=grupos,dc=comandas,dc=local
objectClass: organizationalUnit
ou: grupos

dn: cn=admins,ou=grupos,dc=comandas,dc=local
objectClass: groupOfNames
cn: admins
member: uid=ana,ou=usuarios,dc=comandas,dc=local
```

Cada entrada empieza por su `dn` y termina con una **línea en blanco**.

La configuración del propio OpenLDAP también es un árbol LDAP (**`cn=config`**) y se modifica con LDIF, no editando ficheros. En Docker, las imágenes de OpenLDAP la generan a partir de variables de entorno (dominio, contraseña del administrador).

### 9.2 Herramientas

| Comando | Para qué |
|---------|----------|
| `ldapsearch` | Buscar |
| `ldapadd` | Añadir entradas desde un LDIF |
| `ldapmodify` | Modificar entradas (LDIF con `changetype: modify`) |
| `ldapdelete` | Borrar |
| `slappasswd` | Generar el *hash* de una contraseña |

```bash
ldapadd -x -H ldap://localhost -D "cn=admin,dc=comandas,dc=local" -W -f usuarios.ldif

ldapsearch -x -H ldap://localhost -D "cn=admin,dc=comandas,dc=local" -W \
  -b "ou=usuarios,dc=comandas,dc=local" "(uid=ana)" cn mail
```

| Opción | Significado |
|--------|-------------|
| `-x` | Autenticación simple (usuario y contraseña) |
| `-H` | URL del servidor (`ldap://` o `ldaps://`) |
| `-D` | **Bind DN**: con qué entrada te identificas |
| `-W` | Pide la contraseña |
| `-b` | **Base**: desde qué punto del árbol buscar |
| `"(uid=ana)"` | **Filtro**: `(&(objectClass=inetOrgPerson)(mail=*@comandas.local))`… |
| `cn mail` | Qué atributos devolver |

Una modificación con `ldapmodify`:

```ldif
dn: cn=admins,ou=grupos,dc=comandas,dc=local
changetype: modify
add: member
member: uid=luis,ou=usuarios,dc=comandas,dc=local
```

Clientes gráficos: **phpLDAPadmin** (web) y **Apache Directory Studio** (escritorio).

### 9.3 Errores típicos

| Mensaje | Causa |
|---------|-------|
| `ldap_bind: Invalid credentials (49)` | El *bind DN* o su contraseña están mal |
| `No such object (32)` | La base (`-b`) o el padre de la entrada no existen… **o no tienes permiso para verlos** |
| `Already exists (68)` | Has vuelto a cargar el mismo LDIF |
| `Object class violation (65)` · `requires attribute 'sn'` | Falta un atributo obligatorio del `objectClass` |
| `Insufficient access (50)` | Tu *bind DN* no tiene permiso de escritura |
| `possible missing newline after line 5` | Falta la **línea en blanco** entre dos entradas |

Los valores con caracteres no ASCII salen en **Base64** y con **dos puntos dobles**: `cn:: QW5hIEdhcmPDrWE=` es `Ana García` (`echo QW5hIEdhcmPDrWE= | base64 -d`).

### 9.4 Permisos (ACL): la cuenta de servicio no ve nada

Quién puede leer o escribir qué lo deciden las **ACL** (`olcAccess`), que viven en `cn=config`. La imagen de Docker `osixia/openldap` trae estas:

```
{1}to attrs=userPassword by self write by dn="cn=admin,..." write by anonymous auth by * none
{2}to * by self read by dn="cn=admin,..." write by * none
```

Es decir: cada entrada se lee **a sí misma**, y solo el administrador ve el resto. Una cuenta de servicio recién creada busca `(uid=ana)` y recibe `No such object (32)`, aunque Ana exista. Hay que darle **lectura** con una regla nueva, colocada **después** de la de `userPassword` (así sigue sin ver los *hash*):

```ldif
dn: olcDatabase={1}mdb,cn=config
changetype: modify
add: olcAccess
olcAccess: {2}to dn.subtree="dc=comandas,dc=local" by dn.exact="cn=web,ou=servicios,dc=comandas,dc=local" read by * break
```

```bash
# cn=config se modifica como root dentro del contenedor, por el socket local (ldapi)
docker compose exec ldap ldapmodify -Y EXTERNAL -H ldapi:/// -f /ldif/02-acl-web.ldif
```

Las reglas se evalúan **en orden** y gana la primera que encaja; `by * break` hace que, para cualquier otro, se siga mirando la regla siguiente.

## 10. LDAP como autenticación centralizada

### 10.1 Cómo valida un servidor web contra LDAP

1. El usuario escribe `ana` y su contraseña (Basic, sobre HTTPS).
2. El servidor web se conecta al directorio con una **cuenta de servicio** (`cn=web,ou=servicios,...`) que solo tiene permiso de lectura, y **busca** `(uid=ana)` en `ou=usuarios` → obtiene su `dn`.
3. Intenta un ***bind*** (iniciar sesión en LDAP) **con ese `dn` y la contraseña escrita**. Si el directorio lo acepta, la contraseña es correcta. El servidor web **nunca ve el *hash***.
4. Si se exige un grupo, comprueba que el `dn` de Ana está en `member` de `cn=admins`.

Como la contraseña viaja del servidor web al directorio, esa conexión debe ir cifrada: **LDAPS** o **StartTLS**.

### 10.2 Apache: `mod_authnz_ldap`

Retomamos la zona `/admin` del bloque 3.2.1, ahora contra el directorio:

```apache
<Location /admin>
    AuthType Basic
    AuthName "Zona de administración"
    AuthBasicProvider ldap
    AuthLDAPURL "ldap://ldap:389/ou=usuarios,dc=comandas,dc=local?uid?sub"
    AuthLDAPBindDN "cn=web,ou=servicios,dc=comandas,dc=local"
    AuthLDAPBindPassword "${LDAP_BIND_PASSWORD}"
    Require ldap-group cn=admins,ou=grupos,dc=comandas,dc=local
</Location>
```

| Directiva | Significado |
|-----------|-------------|
| `AuthBasicProvider ldap` | Las credenciales se comprueban en LDAP (no en `.htpasswd`) |
| `AuthLDAPURL` | Servidor, base de búsqueda, **atributo que es el *login*** (`uid`) y alcance (`sub`: todo el subárbol) |
| `AuthLDAPBindDN` / `Password` | La cuenta de servicio para buscar |
| `Require ldap-group` | Solo los miembros de ese grupo |
| `Require ldap-user ana luis` | (Alternativa) solo esos usuarios |
| `Require valid-user` | (Alternativa) cualquier usuario del directorio |

Necesita los módulos `ldap` y `authnz_ldap` (`a2enmod ldap authnz_ldap`; en la imagen `httpd:2.4`, dos `LoadModule`).

Lo que se ve en la práctica (comprobado):

| Caso | Código | Log de Apache |
|------|--------|---------------|
| Ana (en `admins`) | `200` | — |
| Luis, contraseña buena, **fuera del grupo** | **`401`** (no 403: Basic vuelve a pedir credenciales) | `AH01631: user luis: authorization failure` |
| Contraseña mala | `401` | `AH01617: ... Password Mismatch` |
| Usuario que no existe, o la cuenta de servicio **sin permiso de lectura** (§9.4) | `401` | `AH01618: user ana not found` |
| La **cuenta de servicio** tiene mal su contraseña | `401` | `Password Mismatch` (¡aunque la de Ana sea buena!): compruébala con `ldapwhoami` |

> **Trampa de la caché:** `mod_ldap` guarda en caché las búsquedas y validaciones **10 minutos** (`LDAPCacheTTL 600`). Si das de baja a alguien en el directorio, Apache **le sigue dejando entrar** hasta que caduca la caché o se reinicia. Para las pruebas, `LDAPCacheTTL 0` o `docker compose restart`. **¿Y Nginx?** No trae autenticación LDAP: se hace con un módulo externo o con `auth_request` hacia un pequeño servicio que consulta el directorio. Por eso aquí se usa Apache.

### 10.3 Tomcat: `JNDIRealm`

Retomamos 4.1 §7: el *realm* se cambia **sin tocar la aplicación**. El `web.xml` de Comandas sigue pidiendo el rol `jefe-cocina`; ahora ese rol sale de un grupo LDAP:

```xml
<!-- server.xml, en lugar del UserDatabaseRealm -->
<Realm className="org.apache.catalina.realm.JNDIRealm"
       connectionURL="ldap://ldap:389"
       connectionName="cn=web,ou=servicios,dc=comandas,dc=local"
       connectionPassword="${LDAP_BIND_PASSWORD}"
       userBase="ou=usuarios,dc=comandas,dc=local"
       userSearch="(uid={0})"
       roleBase="ou=grupos,dc=comandas,dc=local"
       roleSearch="(member={0})"
       roleName="cn"/>
```

Con esto, el **nombre del grupo** (`cn`) es el **rol**: hay que crear en el directorio un grupo `cn=jefe-cocina` con los usuarios que deban entrar en `/admin`.

El `<Realm>` también puede ir **dentro del fichero de contexto** de la aplicación (`conf/Catalina/localhost/ROOT.xml`, como el `<Environment>` de 4.1): solo afecta a esa aplicación y no hay que tocar `server.xml`. Para que `${LDAP_BIND_PASSWORD}` se lea de una variable de entorno se usa el mismo `JAVA_OPTS` que en 4.1 §6.

A diferencia de Apache, Tomcat responde **`403`** cuando la contraseña es correcta pero el usuario no tiene el rol, y **no guarda caché**: un cambio en un grupo se nota en la siguiente petición.

### 10.4 Adaptar el directorio al despliegue

- Una `ou=usuarios` para las personas y una `ou=grupos` con un grupo por rol de la aplicación (`admins`, `jefe-cocina`).
- Una `ou=servicios` con una cuenta **por servicio** que consulte el directorio, con permiso **solo de lectura**. Si se filtra su contraseña, el daño es limitado.
- **LDAPS o StartTLS** entre los servicios y el directorio.
- Dar de baja a alguien = **borrar o desactivar una entrada**, y pierde el acceso a todo a la vez.

## 11. Puertos de todo el bloque

| Servicio | Puerto | Cifrado |
|----------|--------|---------|
| SSH, SFTP, `scp`, `rsync` | 22/TCP | Sí |
| FTP (control) | 21/TCP | No |
| FTP activo (datos, desde el servidor) | 20/TCP | No |
| FTP pasivo (datos) | Rango configurado (p. ej. 40000–40010) | No |
| FTPS implícito | 990/TCP | Sí |
| DNS | 53/UDP (y TCP para respuestas grandes y transferencias de zona) | No (existen DoH/DoT) |
| WebDAV | 443/TCP (el de HTTPS) | Sí |
| LDAP / LDAP + StartTLS | 389/TCP | No / Sí |
| LDAPS | 636/TCP | Sí |

## Resumen

- **SSH** (22): el servidor se identifica con su huella (`known_hosts`) y el usuario, con su **clave** (la privada nunca sale de tu equipo; la pública va en `authorized_keys`, con permisos 700/600).
- Endurecer: `PasswordAuthentication no`, `PermitRootLogin no`, `AllowUsers`; **gana el primer valor leído** (cuidado con `sshd_config.d/`); probar desde otra terminal antes de cerrar. `fail2ban` bloquea las IP que atacan.
- `scp`, `sftp` y `rsync` transfieren por SSH; `rsync` solo envía cambios (ojo a la barra final y a `--delete`).
- **DNS**: jerarquía raíz → TLD → dominio, resolutor recursivo frente a servidor autoritativo, caché y **TTL** (la propagación es esperar a que caduquen las cachés). Registros A, AAAA, CNAME, MX, TXT, NS, SOA, PTR y CAA. `dig`, `dig +trace`, `nslookup`.
- **FTP**: canal de control (21) y de datos; **activo** (el servidor se conecta al cliente) frente a **pasivo** (el cliente se conecta a un rango del servidor, lo habitual); credenciales y datos **en claro**.
- **vsftpd**: usuarios locales **enjaulados** (`chroot_local_user`), **anónimo** de solo lectura, permisos (`write_enable`, `local_umask`), rango pasivo y límites; cuotas de disco del sistema de ficheros.
- **FTPS** = FTP + TLS (21 explícito / 990 implícito); **SFTP** = subsistema de SSH (22). Para un servidor propio, SFTP.
- Los navegadores **retiraron FTP en 2021**; la transferencia desde el navegador se hace con clientes web o **WebDAV** (HTTP con `PUT`, `MKCOL`, `PROPFIND`…): completo en Apache (`mod_dav`), parcial en Nginx.
- **LDAP** (389 / 636): directorio central para la **autenticación centralizada**. Árbol de entradas con `dn` (`uid=ana,ou=usuarios,dc=comandas,dc=local`), `objectClass` y atributos; se carga con **LDIF** y se consulta con `ldapsearch`.
- El servidor web busca al usuario con una **cuenta de servicio** y valida la contraseña haciendo un *bind* con su `dn`. **Apache** con `mod_authnz_ldap` (`Require ldap-group`) y **Tomcat** con `JNDIRealm` (el grupo es el rol), sin tocar la aplicación.
