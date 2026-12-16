---
layout: default
title: "Servidores de aplicaciones — Bloque 4.3: SSH, FTP, DNS y LDAP (Prácticas)"
permalink: /servidores-aplicaciones/semana-3/practicas/
---

# Práctica 4.3 — Llaves, proveedores y fichas de personal

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## El encargo

Comandas ya está desplegada. Ahora el restaurante necesita los **servicios de alrededor**:

| Servicio | Dónde | Qué tiene que quedar funcionando |
|----------|-------|----------------------------------|
| **SSH** | VM | Se entra **solo con clave**, hay un usuario `deploy` y la web se sube con `rsync` |
| **DNS** | Tu dominio | Un registro nuevo creado por ti, y sabes explicar cómo se resuelve |
| **FTP / FTPS** | Local | Los proveedores (`ana`, `luis`) suben ficheros **cifrados**; cualquiera descarga la carta |
| **WebDAV** | Local | Una carpeta web en la que se sube, se crean carpetas y se lista por HTTP |
| **LDAP** | Local | **Una sola ficha por empleado** que vale para Apache **y** para el Tomcat de Comandas |

**Haz lo necesario para que cada servicio cumpla lo que pide la tabla.**

Reglas:

1. Lo local va en **un único `compose.yaml`**. Lo de la VM, en la VM.
2. **Las contraseñas no van en el `compose.yaml`**: van en `.env`, que no se sube a Git.
3. **El artefacto de Comandas no se toca** (el mismo `comandas.war` de la práctica 4.1).
4. Cada parte termina con una **comprobación** concreta: hasta que no sale lo esperado, no está hecha.

## Cómo funciona esta práctica

- La **sesión 1** es **en la VM y con tu dominio** (SSH y DNS). Las sesiones 2 y 3, **en local con Docker** (FTP, WebDAV y LDAP).
- La **teoría del bloque 4.3** tiene todo lo que necesitas. Cada parte indica qué secciones (§) mirar.
- Hay **puntos de control 🧑‍🏫**: cuando llegues a uno, **avisa al profesor**.
- **Se entrega** un documento con la **respuesta a cada pregunta ❓** (P1, P2…) y **cada evidencia 📸** (E1, E2…), con el comando y **solo el fragmento relevante** de la salida, más el repositorio (ver *Entrega*).

| Sesión | Parte | Tiempo aprox. |
|--------|-------|---------------|
| 1 | 1. SSH en la VM | 35 min |
| 1 | 2. DNS sobre tu dominio | 20 min · 🧑‍🏫 1 |
| 2 | 0. Preparación local | 5 min |
| 2 | 3. FTP y FTPS | 35 min |
| 2 | 4. WebDAV | 15 min · 🧑‍🏫 2 |
| 3 | 5. El directorio LDAP | 25 min |
| 3 | 6. Una ficha para todos: Apache y Tomcat | 30 min · 🧑‍🏫 3 |

---

## 1. SSH en la VM (35 min)

### Lo que tienes que conseguir

1. Un usuario **`deploy`** en la VM que entra **con su propia clave** (una clave nueva, no la tuya).
2. `sshd` **endurecido**: sin contraseñas, sin `root` y solo con `azureuser` y `deploy` en la lista blanca.
3. Una carpeta web local **sincronizada** con `/srv/web` de la VM mediante `rsync`, como usuario `deploy`.
4. Un vistazo a los **ataques reales** que recibe tu VM.

### Pistas

- Usuario, clave y permisos: §1.2 y §1.3. La clave de `deploy` se genera **en tu ordenador** (`ssh-keygen -t ed25519 -f ~/.ssh/deploy -C deploy@ci`) y a la VM solo va el `.pub`.
- Endurecer: §1.4. **Antes de recargar `ssh`, abre una segunda terminal con una sesión ya iniciada**: es tu red de seguridad.
- `~/.ssh/config` con dos entradas (`daw` y `daw-deploy`): §1.6.
- `rsync`: §2. Prueba siempre primero con `-n`.

### Lo que te vas a encontrar

Comprobado en Ubuntu 24.04 (la imagen de la VM):

| Qué haces | Qué ves |
|-----------|---------|
| `chmod 777 /home/deploy/.ssh` y entras como `deploy` | `deploy@...: Permission denied (publickey).` y en `journalctl -u ssh`: `Authentication refused: bad ownership or modes for directory /home/deploy/.ssh` |
| Tu fichero se llama `60-endurecido.conf` y existe `50-cloud-init.conf` con `PasswordAuthentication yes` | `sudo sshd -T \| grep -i passwordauth` → `passwordauthentication yes` (gana el **primer** valor leído) |
| Lo renombras a `10-endurecido.conf` | `passwordauthentication no` |
| Una opción mal escrita (`PermitRootLogin nope`) | `sudo sshd -t` → `line 1: unsupported option "nope".` |
| Intentas entrar con contraseña (`ssh -o PubkeyAuthentication=no deploy@...`) | `Permission denied (publickey).` (el servidor ya **solo ofrece** `publickey`) |
| `rsync -avzn --delete web/ daw-deploy:/srv/web/` | La lista de lo que **haría** y `(DRY RUN)` al final |
| Borras un fichero en local y repites con `--delete` | `deleting estilo.css` |
| `rsync -az web daw-deploy:/srv/web/` (sin barra) | Aparece `/srv/web/web/index.html` |

Antes, `deploy` necesita poder escribir en `/srv/web`: `sudo mkdir -p /srv/web && sudo chown deploy:deploy /srv/web`. Si tu Nginx de la VM sirve esa carpeta en algún `server`, verás el cambio en el navegador nada más terminar el `rsync`.

❓ **P1.** ¿Por qué `deploy` tiene **su propia** clave en vez de copiarle tu `id_ed25519.pub`? ¿Qué harías si mañana esa clave se filtra?

❓ **P2.** ¿Cuántos intentos con usuario inválido ha recibido tu VM? ¿Cuáles son los tres usuarios más probados? (§1.5). Con tu configuración, ¿alguno de esos ataques puede tener éxito? ¿Por qué?

📸 **E1.** `sudo sshd -T | grep -Ei "passwordauth|permitrootlogin|allowusers"`, un `ssh daw-deploy whoami` correcto y la salida de un `rsync -avz --delete` que **borre** algo.

---

## 2. DNS sobre tu dominio (20 min)

### Lo que tienes que conseguir

1. Un **registro nuevo** en el panel de Namecheap: un `TXT` llamado `_daw` con el texto `alumno=<tu nombre>` y **TTL de 1 minuto**.
2. Comprobar que lo ves **preguntando al servidor autoritativo** y **a un resolutor público**.
3. Ver la **resolución paso a paso** de tu dominio.

### Pistas

- Jerarquía y resolución: §3.1 y §3.2. Tipos de registro: §3.3. `dig`: §3.4. TTL: §3.5.
- Saca primero tus servidores autoritativos: `dig +short <alumno>.me NS`.
- Pregunta a cada uno con `@`: `dig @<un NS> _daw.<alumno>.me TXT` y `dig @1.1.1.1 _daw.<alumno>.me TXT`.

### Lo que te vas a encontrar

- El autoritativo responde **en cuanto guardas** el registro; el resolutor público, quizá no: si le preguntaste antes de crearlo, guarda en caché el «no existe» (respuesta `NXDOMAIN` o vacía) durante el tiempo que marque el SOA. **Eso es la «propagación».**
- En `dig +noall +answer`, la **segunda columna** es el TTL que le queda a esa respuesta en la caché. Pregunta dos veces seguidas a `1.1.1.1` y verás que **baja**.
- `dig +trace <alumno>.me` enseña tres saltos: los servidores raíz (`.`), los de `me.` y los de Namecheap. El último es el único que tiene **tus** registros.

❓ **P3.** Rellena la tabla con **todos** los registros de tu dominio (míralos en el panel y compruébalos con `dig`): nombre, tipo, valor, TTL y **para qué lo creaste** (§3.6). ¿Tienes algún `CAA`? ¿Qué pasaría con Let's Encrypt si añadieras `0 issue "sectigo.com"` y nada más?

📸 **E2.** `dig +trace <alumno>.me` (recortado: un par de líneas de cada salto) y las dos consultas del TXT, al autoritativo y a `1.1.1.1`, con su TTL.

🧑‍🏫 **Punto de control 1:** enseña al profesor, **desde una terminal nueva**, que entras como `deploy` con su clave, que con `-o PubkeyAuthentication=no` te rechaza, y la consulta del TXT `_daw` a tu servidor autoritativo.

---

## 0. Preparación local (5 min)

Desde aquí, todo es **en tu ordenador**:

```
~/daw/4.3/
├── compose.yaml
├── .env                   ← contraseñas (fuera de Git)
├── ftp/                   ← Dockerfile y vsftpd.conf
├── dav/                   ← Dockerfile y configuración de Apache
├── ldap/                  ← tus LDIF
├── apache/                ← Apache que valida contra LDAP
└── tomcat/                ← comandas.war (copiado de la 4.1) y ROOT.xml
```

Copia el `comandas.war` de tu carpeta de la 4.1 (`handson/java/comandas.war`) a `tomcat/`.

Puertos que usaremos en `localhost`: **21** y **40000–40010** (FTP), **8081** (WebDAV), **8082** (Apache con LDAP), **8083** (Tomcat con LDAP). El LDAP (389) **no se publica**: solo lo usan los otros contenedores.

---

## 3. FTP y FTPS (35 min)

### Lo que tienes que conseguir

Un servicio `ftp` construido con tu propio Dockerfile (base `debian:bookworm-slim` con `vsftpd` y `openssl`) que cumpla:

| Requisito | Comprobación |
|-----------|--------------|
| Usuarios del sistema `ana` y `luis`, del grupo `web` | `docker compose exec ftp id ana` |
| Pueden subir, y están **enjaulados** en su carpeta | `curl -u ...` lista solo su carpeta; `ftp://localhost/%2Fetc/` falla |
| **Anónimo de solo lectura** en `/srv/ftp`, con `pub/carta.txt` | Se descarga sin usuario; subir da `550` |
| **Modo pasivo** en `40000–40010` | El listado funciona desde tu ordenador |
| Primero **en claro**; después, **FTPS obligatorio** para usuarios locales | Ver abajo |

### Pistas

- Configuración: §5.1 a §5.3. Clientes y comandos `curl`: §5.5. FTPS: §6.
- En el Dockerfile: `useradd -m -g web ana && echo 'ana:...' | chpasswd`, `mkdir -p /var/run/vsftpd/empty` y un certificado autofirmado con `openssl req -x509 ... -subj "/CN=localhost"`.
- vsftpd en primer plano: `listen=YES` y `background=NO`. Para ver su log con `docker compose logs`: `vsftpd_log_file=/proc/1/fd/1`.
- **Pon `init: true` en el servicio** (§5.3).

### Paso a paso

**a) En claro, y espiándolo.** Con el servidor funcionando sin TLS, abre una segunda terminal y escucha el puerto 21 **desde dentro de la red del contenedor**:

```bash
docker run --rm --net container:$(docker compose ps -q ftp) nicolaka/netshoot:v0.13 \
  tcpdump -i any -A -l 'tcp port 21' | grep -E "USER|PASS"
```

En la primera terminal, `curl -u ana:<su contraseña> ftp://localhost/`. En la segunda aparece:

```
... FTP: USER ana
... FTP: PASS Paella-2026
```

**b) Cifrado.** Añade FTPS explícito con `force_local_logins_ssl` y `force_local_data_ssl`, reconstruye y repite el espionaje: ahora solo verás `AUTH SSL` y `234 Proceed with negotiation.`, y nada de `PASS`.

### Lo que te vas a encontrar

| Qué haces | Qué ves |
|-----------|---------|
| Un comentario al final de una línea de `vsftpd.conf` | El contenedor sale con `Exited (2)` **sin ningún mensaje** |
| Publicas solo el `21` | `229 Entering Extended Passive Mode (\|\|\|40001\|)` y `curl: (8) Failed to connect to localhost port 21` |
| Modo activo desde tu ordenador (`--ftp-port -`) | Se queda colgado hasta el *timeout* |
| El anónimo intenta subir (`curl -T x.txt ftp://localhost/pub/`) | `curl: (25) Failed FTP upload: 550` |
| Contraseña mala | `curl: (67) Access denied: 530` |
| Con FTPS obligatorio, `ana` entra en claro | `530 Non-anonymous sessions must use encryption.` (míralo con `curl -v`) |
| `curl --ssl-reqd` sin `-k` | `curl: (60) SSL certificate problem: self signed certificate` |
| `curl --ssl-reqd -k` desde **macOS** | `curl: (18) server did not report OK, got 522` → `require_ssl_reuse=NO` (§6) |
| FTPS sin `init: true` | La primera sesión funciona y el contenedor muere: `Exited (139)` |

❓ **P4.** Explica con tus palabras por qué falla el **modo activo** desde tu ordenador hacia el contenedor, y por qué en Azure, para usar el **pasivo**, habría que tocar el NSG.

❓ **P5.** Un proveedor te pide «FTP seguro». ¿Le das FTPS o SFTP? Justifícalo con al menos tres diferencias (§6). ¿Qué tendrías que abrir en el NSG de Azure en cada caso?

📸 **E3.** Las dos capturas de `tcpdump` (en claro, con `PASS`, y con FTPS, sin él).

📸 **E4.** `curl --ssl-reqd -k -u ana:... -T menu.txt ftp://localhost/`, el listado posterior y el `530` del anónimo intentando subir.

---

## 4. WebDAV (15 min)

### Lo que tienes que conseguir

Un servicio `dav` con **Apache** (`httpd:2.4`) que publique `/dav` en `http://localhost:8081/dav/`, **con usuario y contraseña**, en el que se pueda subir, crear carpetas, mover, borrar y **listar** por HTTP.

### Pistas

- §7. En la imagen `httpd:2.4` hay que cargar `mod_dav` y `mod_dav_fs` con `LoadModule`, definir `DavLockDB` en una carpeta en la que escriba el usuario `www-data` y crear el `.htpasswd` con `htpasswd -cbB`.
- La carpeta `/srv/dav` también debe ser de `www-data`.

### Lo que te vas a encontrar

```bash
U=http://localhost:8081/dav
curl -s -o /dev/null -w "%{http_code}\n" $U/                                      # 401
curl -s -o /dev/null -w "%{http_code}\n" -u ana:... -T menu.txt $U/menu.txt        # 201 (y 204 si repites)
curl -s -o /dev/null -w "%{http_code}\n" -u ana:... -X MKCOL $U/cartas/            # 201
curl -s -o /dev/null -w "%{http_code}\n" -u ana:... -T menu.txt $U/noexiste/m.txt  # 409
curl -s -u ana:... -X PROPFIND -H "Depth: 1" $U/ | grep -o "<D:href>[^<]*"         # el listado
curl -s -o /dev/null -w "%{http_code}\n" -u ana:... -X MOVE \
     -H "Destination: $U/cartas/menu.txt" $U/menu.txt                              # 201
```

Y desde el sistema operativo: en macOS, Finder → *Ir* → *Conectarse al servidor* → `http://localhost:8081/dav/`; en Windows, *Conectar a unidad de red*; en Linux, `dav://localhost:8081/dav/` en el gestor de archivos.

❓ **P6.** Un compañero propone usar el módulo `dav` de Nginx, que ya conoce. Pruébalo (§7: `dav_methods PUT DELETE MKCOL;`) y lanza el mismo `PROPFIND`. ¿Qué código recibes? ¿Qué consecuencia tiene para montar la carpeta en el explorador de archivos?

🧑‍🏫 **Punto de control 2:** enseña al profesor el `tcpdump` con FTPS (sin `PASS`), un listado por FTPS de `ana` y la carpeta `/dav` **abierta desde el explorador de archivos** con un fichero subido.

---

## 5. El directorio LDAP (25 min)

### Lo que tienes que conseguir

Un servicio `ldap` con la imagen **`osixia/openldap:1.5.0`** para el dominio `comandas.local`, **con volúmenes** (los datos sobreviven a `down`/`up`), y este árbol cargado **con tus LDIF**:

```
dc=comandas,dc=local
├── ou=usuarios      uid=ana (Ana García), uid=luis (Luis Martínez)        inetOrgPerson, con mail y contraseña
├── ou=grupos        cn=admins (ana), cn=jefe-cocina (ana)                 groupOfNames
└── ou=servicios     cn=web  ← cuenta de servicio, SOLO LECTURA            organizationalRole + simpleSecurityObject
```

### Pistas

- Árbol y términos: §8.2. LDIF y herramientas: §9.1 y §9.2. Errores: §9.3. ACL: §9.4.
- La imagen se configura con `LDAP_ORGANISATION`, `LDAP_DOMAIN` y `LDAP_ADMIN_PASSWORD` (desde `.env`). El administrador es `cn=admin,dc=comandas,dc=local`. Sus datos están en `/var/lib/ldap` y su configuración en `/etc/ldap/slapd.d`: **dos volúmenes**.
- Monta tu carpeta `ldap/` en el contenedor (`./ldap:/ldif:ro`) y ejecuta las herramientas **dentro**: `docker compose exec ldap ldapadd -x -H ldap://localhost -D cn=admin,dc=comandas,dc=local -w ... -f /ldif/01-estructura.ldif`.
- Contraseñas: `docker compose exec ldap slappasswd -s <contraseña>` y pega el `{SSHA}...` en el LDIF.

### Lo que te vas a encontrar

| Qué haces | Qué ves |
|-----------|---------|
| Cargas el LDIF dos veces | `ldap_add: Already exists (68)` |
| Te olvidas de `sn` en un `inetOrgPerson` | `Object class violation (65)` · `object class 'inetOrgPerson' requires attribute 'sn'` |
| Te falta una línea en blanco entre entradas | `possible missing newline after line 5` |
| Buscas `(uid=ana)` **como `cn=web`** | `No such object (32)` → falta la ACL de lectura (§9.4) |
| Después de la ACL, `cn=web` pide `userPassword` | No aparece: la regla de contraseñas va antes |
| `cn=web` intenta modificar a Luis | `ldap_modify: Insufficient access (50)` |
| Miras el `cn` de Ana | `cn:: QW5hIEdhcmPDrWE=` (Base64, por la «í») |

Comprobación de esta parte:

```bash
docker compose exec ldap ldapsearch -x -LLL -H ldap://localhost \
  -D cn=web,ou=servicios,dc=comandas,dc=local -w <contraseña de web> \
  -b ou=grupos,dc=comandas,dc=local "(member=uid=ana,ou=usuarios,dc=comandas,dc=local)" cn
# dn: cn=admins,ou=grupos,dc=comandas,dc=local
# cn: admins
#
# dn: cn=jefe-cocina,ou=grupos,dc=comandas,dc=local
# cn: jefe-cocina
```

❓ **P7.** Escribe el `dn` de las 8 entradas de tu árbol. ¿Por qué la cuenta de servicio es `cn=web,ou=servicios` y no se usa directamente `cn=admin` en Apache y Tomcat?

📸 **E5.** La búsqueda anterior y el `Insufficient access (50)` de `cn=web` al intentar escribir.

---

## 6. Una ficha para todos: Apache y Tomcat (30 min)

### Lo que tienes que conseguir

Dos clientes del **mismo** directorio, validando **con la cuenta de servicio `cn=web`**:

| Servicio | URL | Quién entra |
|----------|-----|-------------|
| `apache` (`httpd:2.4`) | `http://localhost:8082/admin/` | Solo el grupo `admins` |
| | `http://localhost:8082/equipo/` | Cualquier usuario del directorio |
| `tomcat` (`tomcat:10.1-jdk17` con `comandas.war` como `ROOT.war`) | `http://localhost:8083/admin/` | El rol `jefe-cocina` de Comandas → el grupo LDAP `jefe-cocina` |

### Pistas

- Apache: §10.2 (dos `LoadModule`: `mod_ldap` y `mod_authnz_ldap`). La contraseña de la cuenta de servicio llega por variable de entorno y se usa como `${LDAP_BIND_PASSWORD}`.
- Tomcat: §10.3. El `<Realm>` va en **el fichero de contexto** `ROOT.xml`, igual que el `<Environment>` de la 4.1, y `${LDAP_BIND_PASSWORD}` necesita el mismo `JAVA_OPTS`.
- La aplicación **no se toca**: su `web.xml` ya pide el rol `jefe-cocina`.

### Lo que te vas a encontrar

| Usuario | Apache `/admin/` | Apache `/equipo/` | Tomcat `/admin/` |
|---------|------------------|-------------------|------------------|
| Sin credenciales | 401 | 401 | 401 |
| `ana` | **200** | **200** | **200** (`Hola, ana. Tienes el rol jefe-cocina.`) |
| `luis` | **401** | **200** | **403** |
| `ana` con contraseña mala | 401 | 401 | 401 |

Y en `docker compose logs apache`, cada caso tiene su línea: `AH01631: user luis: authorization failure`, `AH01617: ... Password Mismatch`, `AH01618: user pepe not found`.

**Alta y baja.** Con todo funcionando:

1. Añade a `luis` al grupo `jefe-cocina` con `ldapmodify` (§9.2). Sin reiniciar nada, Tomcat `/admin/` → **200** para Luis.
2. **Borra** a `luis` con `ldapdelete`. Tomcat → **401** al instante. Apache `/equipo/` → **¡sigue dando 200!** Lee la trampa de la caché en §10.2, reinicia Apache y comprueba que ya da **401**.

❓ **P8.** Explica los **cuatro pasos** que hace Apache cuando Luis escribe su contraseña (§10.1). ¿Por qué Apache responde 401 a Luis en `/admin/` y Tomcat 403? ¿Por qué Apache le sigue dejando entrar después de borrarlo?

📸 **E6.** La tabla anterior con tus códigos reales (un `curl -s -o /dev/null -w "%{http_code}"` por celda) y los tres pasos de alta y baja de Luis.

🧑‍🏫 **Punto de control 3:** enseña al profesor, en el navegador, `/admin/` de Comandas con Ana; da de baja a un usuario delante de él y enséñale que **pierde el acceso** a Tomcat y, tras reiniciar, también a Apache.

---

## Ampliación (si terminas antes)

- **`fail2ban`** en la VM (§1.5): instálalo y, al cabo de un rato, mira `sudo fail2ban-client status sshd`. ¿Cuántas IP ha bloqueado?
- **FileZilla** contra tu vsftpd: *Requerir FTP explícito sobre TLS*, acepta el certificado y sube un fichero. Compara con lo que hacías con `curl`.
- **Límites de vsftpd** (§5.4): `local_max_rate=102400` y sube un fichero de 5 MB. ¿Cuánto tarda?
- **phpLDAPadmin** (`osixia/phpldapadmin:0.9.0`) conectado a tu `ldap`, para ver el árbol en el navegador.
- **Nginx con LDAP**: protege una ruta de tu Nginx con `auth_request` hacia el Apache de la parte 6 (§10.2).

## Al terminar

| | |
|---|---|
| Evidencias | E1–E6 |
| Preguntas | P1–P8 |
| Puntos de control | Los **3 puntos de control 🧑‍🏫** revisados por el profesor |

## Entrega

Un link a un **repositorio nuevo** con:

```
compose.yaml
ftp/Dockerfile  ftp/vsftpd.conf
dav/Dockerfile  dav/dav.conf
ldap/*.ldif               ← con los {SSHA}, nunca las contraseñas en claro
apache/Dockerfile  apache/ldap.conf
tomcat/ROOT.xml
ssh/10-endurecido.conf    ← copia del fichero de la VM
.env.example              ← las variables necesarias, SIN valores reales
.gitignore                ← con .env y *.war
README.md
```

El **`README.md`** explica cada servicio en una línea (qué es, qué puerto usa, si cifra) y cómo darías de **alta** y de **baja** a un empleado nuevo en todo el sistema.

Y el **documento** con P1–P8 y E1–E6.
