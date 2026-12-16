---
layout: default
title: "Servidores de aplicaciones — Bloque 4.3: SSH, FTP, DNS y LDAP (Test)"
permalink: /servidores-aplicaciones/semana-3/test/
---

# Bloque 4.3 — Test: SSH, FTP, DNS y LDAP

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## Instrucciones

- 80 preguntas con 4 opciones y **una sola respuesta correcta**.
- Puntuación: acierto **+1** · error **−1/3** · en blanco **0**.
- Nota sobre 10 = (aciertos − errores / 3) × 10 / 80. Si el resultado es negativo, la nota es 0.
- Con esta penalización, responder al azar da de media un 0: si no sabes la respuesta, déjala en blanco.
- Tiempo orientativo: 80 minutos.


## 1. SSH y transferencia por SSH

**1.** Al conectar por SSH aparece `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!` y `ssh` no conecta. ¿Qué significa?

- A) El servidor ha desactivado la autenticación por contraseña.
- B) Tu clave privada ha caducado y hay que generar otra nueva.
- C) La huella del servidor no coincide con la de `known_hosts`.
- D) Tu IP ha cambiado y el servidor ya no la tiene autorizada.

**2.** En la autenticación con clave pública, ¿qué viaja al servidor?

- A) El fichero `known_hosts` del cliente.
- B) Una firma del reto hecha con la clave privada.
- C) La clave privada, cifrada con la contraseña.
- D) La contraseña del usuario, cifrada por SSH.

**3.** ¿Dónde se instala la clave **pública** de un usuario en el servidor?

- A) `~/.ssh/authorized_keys`
- B) `/etc/ssh/sshd_config`
- C) `~/.ssh/known_hosts` del servidor
- D) `~/.ssh/id_ed25519`

**4.** `deploy` no puede entrar con su clave y el log dice `Authentication refused: bad ownership or modes for directory /home/deploy/.ssh`. ¿Qué arreglas?

- A) Permisos: 700 en `.ssh`, 600 en `authorized_keys`, y que sean de `deploy`.
- B) El `AllowUsers`, que no incluye a `deploy` en la lista blanca.
- C) La clave: hay que generarla con RSA, porque ed25519 no se admite ahí.
- D) El `PasswordAuthentication`, que debe estar a `yes` la primera vez.

**5.** ¿Qué ve el **cliente** cuando `sshd` rechaza su clave por permisos incorrectos?

- A) `bad ownership or modes` en su propia terminal.
- B) Una petición de contraseña como alternativa.
- C) Solo `Permission denied (publickey).`, sin el motivo.
- D) `REMOTE HOST IDENTIFICATION HAS CHANGED`.

**6.** Hay dos ficheros: `50-cloud-init.conf` con `PasswordAuthentication yes` y `60-endurecido.conf` con `no`. ¿Qué devuelve `sshd -T`?

- A) El valor de `sshd_config`
- B) Un error por opción duplicada
- C) `passwordauthentication yes`
- D) `passwordauthentication no`

**7.** ¿Qué hace `sudo sshd -t`?

- A) Prueba a conectar como `root` para verificar el bloqueo.
- B) Recarga el servicio SSH sin cortar las sesiones que ya estaban abiertas.
- C) Comprueba la sintaxis (sin salida si es correcta).
- D) Muestra la configuración efectiva con todos los valores.

**8.** Vas a poner `PasswordAuthentication no`. ¿Qué precaución recomienda el bloque?

- A) Abrir el puerto 23 de Telnet como acceso de emergencia temporal.
- B) Borrar `known_hosts` para que el cliente vuelva a aceptar la huella.
- C) Reiniciar la VM entera en lugar de recargar solo el servicio SSH.
- D) No cerrar la sesión actual hasta comprobar el acceso desde otra terminal.

**9.** Con `ssh -L 8080:localhost:8080 daw`, ¿qué pasa al abrir `http://localhost:8080` en tu ordenador?

- A) Tu ordenador publica su 8080 para que la VM pueda conectarse.
- B) SSH redirige el navegador a `https://daw:8080` con un certificado.
- C) La VM abre su 8080 a Internet mientras dure la sesión SSH.
- D) Llegas al 8080 de la VM por un túnel cifrado, sin abrir puertos.

**10.** ¿Qué hace `rsync -avz --delete web/ daw:/srv/web/`?

- A) Sincroniza: envía solo lo cambiado y borra en el destino lo que ya no está.
- B) Comprime `web/` en un `.tar.gz` y lo deja en `/srv/web/` sin descomprimir.
- C) Hace una copia de `/srv/web/` en `web/` antes de sobrescribir nada.
- D) Copia todo de nuevo y luego borra la carpeta `web/` del ordenador local.

**11.** Ejecutas `rsync -az web daw:/srv/web/` (sin barra final). ¿Dónde queda `index.html`?

- A) `/srv/web/web/index.html`
- B) `/srv/web.html`
- C) `/srv/web/index.html`
- D) `/srv/index.html`


## 2. DNS

**12.** ¿Quién tiene los registros «de verdad» de `alumno.me`?

- A) Los servidores raíz, que guardan todos los dominios.
- B) Sus servidores autoritativos (sus NS).
- C) El resolutor de tu proveedor de Internet.
- D) Los servidores del TLD `.me`, con todos los registros.

**13.** ¿Qué hace un **resolutor recursivo** (1.1.1.1, 8.8.8.8)?

- A) Guarda los registros de los dominios que tienen sus NS en Cloudflare, sin caché.
- B) Reparte el tráfico entre los servidores web de cada dominio.
- C) Pregunta por ti a raíz, TLD y autoritativo, y guarda la respuesta en caché.
- D) Traduce los nombres a IP sin consultar a nadie, con su propia base.

**14.** ¿Qué enseña `dig +trace alumno.me`?

- A) La resolución paso a paso: raíz, `.me` y autoritativo.
- B) La ruta de red (saltos IP) hasta el servidor web.
- C) Todos los subdominios que existen en la zona.
- D) El historial de cambios de los registros del dominio.

**15.** ¿Por qué `www` puede ser un CNAME pero la raíz del dominio (`@`) lleva un A?

- A) Porque los navegadores no siguen CNAME cuando el nombre no lleva subdominio.
- B) Porque el registro A es más rápido de resolver que un CNAME y la raíz recibe más consultas que `www`.
- C) Un CNAME no puede convivir con otros registros del mismo nombre, y `@` tiene NS y SOA.
- D) Porque los CNAME solo funcionan con nombres de tres letras como `www` o `ftp`.

**16.** ¿Qué registro dice qué autoridades pueden emitir certificados para el dominio?

- A) SOA
- B) CAA
- C) PTR
- D) TXT

**17.** Tu dominio no tiene ningún registro CAA. ¿Quién puede emitir certificados para él?

- A) Solo Let's Encrypt, por ser la gratuita.
- B) Ninguna hasta que se cree un CAA.
- C) Cualquier autoridad de certificación.
- D) Solo la del registrador del dominio.

**18.** En `example.com.   72343  IN  NS  hera.ns.cloudflare.com.`, ¿qué es `72343`?

- A) El tiempo de respuesta de la consulta, en microsegundos.
- B) La prioridad del servidor NS frente a los demás servidores.
- C) El número de serie de la zona, que crece con cada cambio.
- D) El TTL restante en la caché del resolutor, en segundos.

**19.** ¿Qué es realmente la «propagación» DNS?

- A) El tiempo que tarda el cambio en copiarse a todos los servidores raíz.
- B) El retraso que añade el NSG de Azure a las consultas.
- C) La sincronización diaria entre todos los registradores.
- D) Esperar a que caduquen las cachés según el TTL.

**20.** Vas a cambiar la IP de tu servidor mañana. ¿Qué truco recomienda el bloque?

- A) Borrar el registro A hoy y crearlo de nuevo mañana.
- B) Bajar el TTL un día antes, cambiar y volver a subirlo.
- C) Subir el TTL al máximo para que se propague antes.
- D) Cambiar los NS a Cloudflare para que sea instantáneo.

**21.** Cambias los NS de tu dominio de Namecheap a Cloudflare. ¿Qué pasa con los registros creados en el panel de Namecheap?

- A) Dejan de tener efecto: mandan los de Cloudflare.
- B) Se combinan con los de Cloudflare por orden de TTL.
- C) Se copian solos a Cloudflare en la primera consulta.
- D) Siguen funcionando, porque el registrador manda siempre.


## 3. FTP y vsftpd

**22.** ¿Por qué FTP usa **dos** canales?

- A) Uno cifrado para la contraseña y otro en claro para los ficheros.
- B) Uno de control (21) para órdenes y otro de datos para cada fichero o listado.
- C) Uno para IPv4 y otro para IPv6, por compatibilidad con clientes antiguos.
- D) Uno para subir y otro para bajar, para poder hacer las dos cosas a la vez.

**23.** En FTP **activo**, ¿quién abre la conexión de datos?

- A) El servidor, hacia un puerto que anuncia el cliente con `PORT`.
- B) El cliente, siempre hacia el puerto 20 del servidor FTP, que lo anuncia.
- C) Ninguno: los datos viajan por la misma conexión del 21.
- D) El cliente, hacia un puerto que anuncia el servidor con `PASV`.

**24.** En FTP pasivo, ¿qué debe tener abierto el servidor?

- A) El 20 y el 21, como en el modo activo.
- B) El 21 y un rango de puertos para datos.
- C) Solo el 21, porque los datos van por él.
- D) El 22, porque el pasivo usa SSH.

**25.** Capturas el tráfico de un `curl -u ana:... ftp://...` con `tcpdump`. ¿Qué ves?

- A) Nada: `tcpdump` no ve tráfico entre contenedores.
- B) Solo `AUTH SSL` y datos cifrados ilegibles.
- C) `USER ana` y `PASS` con la contraseña en claro.
- D) El *hash* de la contraseña, nunca la contraseña.

**26.** ¿Qué hace `chroot_local_user=YES` en vsftpd?

- A) Impide a los usuarios locales subir ficheros mayores que su cuota.
- B) Permite que los usuarios locales entren sin contraseña desde la red local.
- C) Hace que los usuarios suban ficheros con el usuario `root` del sistema.
- D) Enjaula a cada usuario en su carpeta personal: para él es `/`.

**27.** Escribes `local_enable=YES   # los usuarios entran` en `vsftpd.conf`. ¿Qué pasa al arrancar?

- A) vsftpd termina sin ningún mensaje y el contenedor queda `Exited (2)`.
- B) Muestra `unrecognised variable` y arranca con los valores por defecto.
- C) Arranca, pero con `local_enable=NO`, porque el valor no es válido.
- D) Arranca y simplemente ignora todo lo que va detrás de la almohadilla.

**28.** El usuario `anonymous` intenta subir con `anon_upload_enable=NO`. ¿Qué responde `curl`?

- A) `curl: (8) Failed to connect to localhost port 21`
- B) `curl: (25) Failed FTP upload: 550`
- C) `curl: (67) Access denied: 530`
- D) `curl: (9) Server denied you to change to the given directory`

**29.** Si un servidor FTP anónimo permite subir, ¿cómo se evita que lo usen para repartir ficheros?

- A) Desactivando el modo pasivo para el usuario anónimo y sus subidas.
- B) Obligando a que el anónimo use FTPS con certificado.
- C) Una carpeta de subida en la que no se puede listar ni descargar.
- D) Limitando el tamaño de los ficheros subidos con `local_umask=077`.

**30.** En Docker solo publicas el 21. `curl` muestra `229 Entering Extended Passive Mode (|||40001|)` y falla. ¿Qué falta?

- A) Publicar también el puerto 20 del servidor.
- B) Poner `pasv_enable=NO` para forzar activo.
- C) Activar `listen_ipv6=YES` en `vsftpd.conf`.
- D) Publicar el rango pasivo `40000-40010`.

**31.** En ese mismo caso, `curl` termina con `curl: (8) Failed to connect to localhost port 21`. ¿Qué puerto ha fallado de verdad?

- A) El 20, el de datos del modo activo.
- B) El 990, el del FTPS implícito.
- C) El 21, porque el servidor se ha caído tras el login.
- D) El 40001, el de datos que anunció el servidor.

**32.** Desde tu ordenador, `curl --ftp-port - ftp://localhost/` contra el contenedor se queda colgado. ¿Por qué?

- A) Docker solo publica puertos TCP, y el modo activo de FTP usa UDP para los datos.
- B) El modo activo exige que el cliente se identifique como `anonymous`.
- C) En activo el servidor se conecta al cliente, y el NAT de Docker no lo deja.
- D) `--ftp-port -` necesita que el servidor tenga activado FTPS explícito.


## 4. FTPS, SFTP y WebDAV

**33.** ¿Qué es SFTP?

- A) FTP con TLS, por el puerto 990.
- B) FTP seguro con contraseñas en *hash*.
- C) Una versión de FTP solo para Linux.
- D) Un subsistema de SSH, por el puerto 22.

**34.** Con `force_local_logins_ssl=YES`, `ana` entra en claro con `curl -v`. ¿Qué responde el servidor?

- A) `421 Service not available, closing.`
- B) `530 Non-anonymous sessions must use encryption.`
- C) `550 Permission denied: user ana is not allowed to log in.`
- D) `234 Proceed with negotiation.`

**35.** Desde macOS, `curl --ssl-reqd -k -u ana:... ftp://localhost/` da `server did not report OK, got 522`. ¿Qué lo resuelve en las pruebas?

- A) `pasv_enable=NO`
- B) `require_ssl_reuse=NO`
- C) `ssl_tlsv1=NO` y `ssl_sslv3=NO`
- D) `allow_anon_ssl=YES`

**36.** ¿Por qué FTPS complica aún más los cortafuegos que FTP?

- A) Cifra el canal de control y el cortafuegos ya no puede leer los puertos `PASV`.
- B) Porque obliga a usar el modo activo, que el NAT del cliente bloquea.
- C) Porque usa UDP en lugar de TCP para el canal de datos cifrado.
- D) Porque necesita un puerto distinto para cada certificado que tenga instalado el servidor.

**37.** Para un servidor propio, ¿qué recomienda el bloque y por qué?

- A) SFTP: ya está instalado, cifra, usa claves y solo necesita el 22.
- B) FTP: es el más rápido, y en una red privada no hace falta cifrar.
- C) WebDAV sobre HTTP: no necesita certificado ni autenticación.
- D) FTPS: es el estándar moderno y lo soportan todos los navegadores.

**38.** Con FTPS obligatorio, ¿por qué el anónimo sigue entrando en claro?

- A) Porque `force_local_data_ssl` solo afecta al anónimo.
- B) `allow_anon_ssl=NO` por defecto: el anónimo es público.
- C) Porque el anónimo usa el puerto 20, que no se cifra.
- D) Porque vsftpd no puede cifrar sesiones sin contraseña.

**39.** En Docker, con TLS activo, vsftpd se cae tras la primera sesión (`Exited (139)`). ¿Qué lo soluciona?

- A) `listen_ipv6=YES` en lugar de `listen=YES`.
- B) `init: true` en el servicio de Compose.
- C) `seccomp_sandbox=YES` en `vsftpd.conf`.
- D) `restart: always` en el servicio de Compose.

**40.** ¿Qué método WebDAV **lista** el contenido de una carpeta?

- A) `GET`
- B) `PROPFIND`
- C) `OPTIONS`
- D) `MKCOL`

**41.** En Apache con `mod_dav`, haces `PUT` de un fichero en una carpeta que no existe. ¿Qué código recibes?

- A) 403
- B) 404
- C) 409
- D) 201

**42.** Lanzas `PROPFIND` contra el `dav` de Nginx (`dav_methods PUT DELETE MKCOL`). ¿Qué recibes?

- A) 501
- B) 200
- C) 207
- D) 405

**43.** ¿Por qué la carpeta WebDAV de Nginx no se puede montar en el explorador de archivos?

- A) Porque Nginx exige certificado de cliente para WebDAV.
- B) Sin `PROPFIND` no se puede listar (haría falta `dav-ext`).
- C) Porque Nginx solo admite WebDAV por el puerto 8080.
- D) Porque los exploradores de archivos solo montan carpetas FTP.

**44.** ¿Qué ventaja tiene WebDAV frente a FTP en un servidor web?

- A) No necesita usuarios: cualquiera puede subir ficheros a la web.
- B) No necesita servidor web, solo el sistema operativo.
- C) Es más rápido porque no usa TCP para transferir.
- D) Usa el puerto, el certificado y la autenticación de la web.


## 5. LDAP: árbol, LDIF y herramientas

**45.** ¿Qué problema resuelve un servicio de directorio?

- A) Cifrar las contraseñas de los ficheros `.htpasswd`.
- B) Repartir la carga entre varios servidores de aplicaciones.
- C) Resolver nombres de dominio a direcciones IP en la red.
- D) Tener los usuarios en un solo sitio para todos los servicios.

**46.** ¿Qué puertos usa LDAP?

- A) 53 (UDP) y 853 (DNS sobre TLS).
- B) 22 (con SSH) y 443 (con HTTPS).
- C) 88 (Kerberos) y 464 (contraseñas).
- D) 389 (en claro o StartTLS) y 636 (LDAPS).

**47.** ¿Cuál es el `dn` de Ana en el árbol del bloque?

- A) `uid=ana,ou=usuarios,dc=comandas,dc=local`
- B) `cn=ana,dc=comandas.local,ou=usuarios`
- C) `dc=local,dc=comandas,ou=usuarios,uid=ana`
- D) `ou=usuarios,uid=ana,dc=comandas,dc=local`

**48.** ¿Qué define un `objectClass`?

- A) Qué usuarios pueden leer o modificar la entrada y sus atributos.
- B) Con qué algoritmo se guarda el `userPassword`.
- C) Qué tipo de entrada es y qué atributos puede o debe tener.
- D) En qué rama del árbol debe colocarse la entrada.

**49.** En LDIF, ¿qué separa dos entradas?

- A) Un punto y coma.
- B) Una línea en blanco.
- C) Una línea `end:`.
- D) Una línea con `---`.

**50.** Al cargar un LDIF sale `possible missing newline after line 5`. ¿Qué pasa?

- A) Falta la línea en blanco entre dos entradas.
- B) El LDIF tiene caracteres con acento sin codificar.
- C) El `dn` de la línea 5 ya existe en el directorio.
- D) La contraseña de la línea 5 no es un `{SSHA}`.

**51.** Cargas un `inetOrgPerson` sin `sn` y obtienes `Object class violation (65)`. ¿Por qué?

- A) `sn` no existe en el esquema por defecto.
- B) Falta la línea en blanco al final.
- C) `sn` es obligatorio en `inetOrgPerson`.
- D) El `uid` ya existe en el directorio.

**52.** Vuelves a cargar el mismo LDIF con `ldapadd`. ¿Qué error obtienes?

- A) `Already exists (68)`
- B) `Invalid credentials (49)`
- C) `No such object (32)`
- D) `Insufficient access (50)`

**53.** En `ldapsearch -x -H ldap://localhost -D cn=admin,... -W -b ou=usuarios,... "(uid=ana)" cn mail`, ¿qué es `-D`?

- A) La base: desde qué punto del árbol se busca.
- B) El *bind DN*: con qué entrada te identificas.
- C) El filtro: qué entradas deben coincidir.
- D) El dominio: el sufijo `dc=` del directorio.

**54.** ¿Qué herramienta genera el *hash* de una contraseña para el LDIF?

- A) `openssl passwd -ldap`
- B) `ldappasswd -h`
- C) `htpasswd`
- D) `slappasswd`

**55.** `ldapsearch` muestra `cn:: QW5hIEdhcmPDrWE=`. ¿Qué significa?

- A) Es el *hash* del nombre, como en `userPassword`.
- B) El atributo está repetido y se muestran los dos.
- C) El valor está cifrado y solo el administrador puede leerlo.
- D) El valor va en Base64 porque tiene caracteres no ASCII.

**56.** ¿Dónde vive la configuración de OpenLDAP y cómo se cambia?

- A) En variables de entorno que se leen en cada arranque.
- B) En el árbol `cn=config`, con LDIF.
- C) En `/etc/ldap/slapd.conf`, editándolo y reiniciando.
- D) En una tabla de MariaDB que se modifica con SQL.

**57.** ¿Qué comando aplica un LDIF de ACL a `cn=config` dentro del contenedor de `osixia/openldap`?

- A) `ldapmodify -Y EXTERNAL -H ldapi:/// -f acl.ldif`
- B) `ldapsearch -x -b cn=config -f acl.ldif`
- C) `ldapadd -x -D cn=admin,dc=comandas,dc=local -W -f acl.ldif`
- D) `slappasswd -f acl.ldif -H ldap://localhost`


## 6. Autenticación centralizada

**58.** La cuenta de servicio `cn=web` busca `(uid=ana)` y recibe `No such object (32)`, aunque Ana existe. ¿Por qué?

- A) La base de búsqueda debe ser `cn=config` para las cuentas de servicio.
- B) Ana no tiene `objectClass: posixAccount` y no aparece en las búsquedas.
- C) Las ACL de la imagen no le dejan leer nada: falta una regla de lectura.
- D) La contraseña de `cn=web` no es correcta y LDAP oculta el error real.

**59.** En la ACL de `cn=web`, ¿por qué la regla nueva va **después** de la de `userPassword`?

- A) Porque las reglas se aplican de la última a la primera, como en `iptables`.
- B) Porque `by * break` solo funciona en la última regla.
- C) Porque gana la primera que encaja: así `cn=web` no ve los *hash*.
- D) Porque `cn=config` no admite reglas en la posición 0.

**60.** ¿Cómo comprueba Apache la contraseña de Ana contra LDAP?

- A) Lee su `userPassword` con la cuenta de servicio y compara los *hash* en el servidor web.
- B) Busca su `dn` con la cuenta de servicio e intenta un *bind* con su contraseña.
- C) Descarga todos los usuarios al arrancar y los guarda en un `.htpasswd`.
- D) Envía la contraseña a `cn=admin`, que contesta si es correcta o no.

**61.** ¿Por qué la conexión entre el servidor web y LDAP debe ir cifrada?

- A) Porque la contraseña del usuario viaja en el *bind*.
- B) Porque LDAP no admite conexiones en claro desde 2021.
- C) Porque el `dn` contiene datos personales del usuario.
- D) Porque Apache rechaza `ldap://` sin certificado.

**62.** En `AuthLDAPURL "ldap://ldap:389/ou=usuarios,dc=comandas,dc=local?uid?sub"`, ¿qué indica `uid`?

- A) El atributo que hace de *login*.
- B) El grupo que se exige para entrar.
- C) El usuario de la cuenta de servicio.
- D) El tipo de cifrado de la contraseña.

**63.** Luis, con contraseña correcta, no está en `admins`. Pide `/admin/` en Apache con `Require ldap-group cn=admins,...`. ¿Qué código recibe?

- A) 401
- B) 403
- C) 200
- D) 404

**64.** La cuenta de servicio tiene mal su contraseña en Apache. ¿Qué dice el log al entrar Ana con su contraseña buena?

- A) `AH01631: user ana: authorization failure`
- B) `AH01617: user ana: authentication failure ... Password Mismatch`
- C) `AH01618: user ana not found: /equipo/ (bind DN rejected)`
- D) `ldap_bind: Invalid credentials (49)` en Apache

**65.** Borras a Luis del directorio y Apache **le sigue dejando entrar** en `/equipo/`. ¿Por qué?

- A) Porque `ldapdelete` no borra la entrada hasta reiniciar `slapd`.
- B) Porque el navegador reenvía una cookie de sesión de Apache.
- C) Porque Apache guarda una copia del directorio en un `.htpasswd` interno.
- D) `mod_ldap` cachea las validaciones 10 minutos (`LDAPCacheTTL 600`).

**66.** En Tomcat con `JNDIRealm` y `roleName="cn"`, ¿de dónde sale el rol `jefe-cocina`?

- A) Del `tomcat-users.xml`, que se combina con LDAP.
- B) Del atributo `title` que tenga el usuario en `ou=usuarios`.
- C) Del `cn` de un grupo LDAP del que el usuario es `member`.
- D) Del `web.xml` de la aplicación, que lo asigna.

**67.** ¿Dónde puede ir el `<Realm>` `JNDIRealm` para que afecte **solo** a Comandas?

- A) En el `web.xml` del WAR, junto a `security-constraint`.
- B) En `conf/tomcat-users.xml`, sustituyendo a los usuarios.
- C) En su fichero de contexto, `conf/Catalina/localhost/ROOT.xml`.
- D) En `conf/server.xml`, dentro del `<Connector>` del puerto 8080.

**68.** Añades a Luis al grupo `jefe-cocina`. ¿Cuándo lo nota Tomcat?

- A) Al reiniciar Tomcat, que lee los grupos al arrancar.
- B) En la siguiente petición: `JNDIRealm` no cachea.
- C) A los 10 minutos, cuando caduca la caché.
- D) Nunca: hay que añadirlo también en `tomcat-users.xml`.

**69.** ¿Por qué una cuenta de servicio por cada servicio, y de solo lectura?

- A) Porque las cuentas de servicio no pueden tener contraseña.
- B) Porque LDAP no permite dos conexiones con el mismo `dn`.
- C) Porque así no hace falta cifrar la conexión con LDAP.
- D) Si se filtra su contraseña, el daño es limitado.

**70.** ¿Por qué el bloque usa Apache y no Nginx para autenticar contra LDAP?

- A) Porque LDAP solo funciona con servidores que usan procesos, no eventos.
- B) Porque Apache es el único que puede hablar por el puerto 389.
- C) Porque Nginx no admite autenticación Basic en ninguna de sus versiones, ni con módulos.
- D) Nginx no trae autenticación LDAP: necesita un módulo externo o `auth_request`.


## 7. Casos completos

**71.** Un proveedor exige «FTP seguro» y no admite SFTP. ¿Qué configuras en vsftpd?

- A) `listen_port=22` y `ssl_enable=NO`, para que el cliente crea que está hablando con SSH.
- B) `ssl_enable=YES` con certificado y `force_local_logins_ssl`/`force_local_data_ssl`.
- C) `anonymous_enable=YES` con `anon_root` en una carpeta de solo lectura.
- D) `pasv_enable=NO` para que todo vaya por el canal de control.

**72.** En Azure quieres FTP pasivo en la VM. ¿Qué debes abrir en el NSG?

- A) El 20 y el 21, los puertos clásicos.
- B) Solo el 21, como en el modo activo.
- C) El 21 y el rango pasivo configurado.
- D) El 22, porque Azure tuneliza FTP.

**73.** Damos de baja a un empleado en la empresa con LDAP. ¿Qué basta hacer?

- A) Borrar su `.htpasswd` en cada servidor web.
- B) Reiniciar todos los servidores que usa la empresa.
- C) Cambiar la contraseña de la cuenta de servicio.
- D) Borrar o desactivar su entrada en el directorio.

**74.** Tomcat: Ana entra en `/admin/` (200), Luis da 403. Apache: Ana 200 en `/admin/`, Luis 401. ¿Qué explica la diferencia?

- A) Luis tiene una contraseña distinta en Apache y en Tomcat, aunque el directorio sea el mismo.
- B) Tomcat cachea a Luis y Apache consulta siempre a LDAP.
- C) Tomcat responde 403 por falta de rol; Apache con Basic devuelve 401.
- D) Apache no lee los grupos del directorio, solo los usuarios.

**75.** `deploy` entra a la VM y quieres comprobar que ya no se admiten contraseñas. ¿Qué prueba usas?

- A) `ssh -o PubkeyAuthentication=no deploy@...` → `Permission denied (publickey).`
- B) `ssh-copy-id deploy@...` y comprobar que no pide contraseña al copiar.
- C) `sudo passwd -d deploy` y entrar de nuevo con la clave privada de siempre.
- D) `ssh -v deploy@...` y buscar `Authenticated using "password"` en la salida.

**76.** Creas el TXT `_daw` y el autoritativo responde, pero `dig @1.1.1.1` no lo ve. Le habías preguntado antes de crearlo. ¿Qué pasa?

- A) Namecheap tarda 48 horas en enviar el registro a Cloudflare.
- B) El TTL de 1 minuto es demasiado bajo y 1.1.1.1 lo descarta.
- C) Los registros TXT no se pueden consultar a resolutores públicos.
- D) 1.1.1.1 tiene en caché el «no existe» hasta que caduque.

**77.** En la práctica, ¿por qué SSH y DNS se trabajan en la VM y FTP y LDAP en local?

- A) Porque Docker no puede ejecutar servidores SSH ni DNS dentro de un contenedor, solo clientes.
- B) Porque FTP y LDAP no funcionan en Ubuntu Server, solo en Docker Desktop.
- C) Porque Azure prohíbe instalar vsftpd y OpenLDAP en sus máquinas virtuales.
- D) SSH y DNS necesitan la VM y el dominio reales; FTP pasivo obligaría a abrir puertos en el NSG.

**78.** Un `curl -u luis:Arroz-2026 http://localhost:8082/equipo/` da 401 y el log de Apache dice `AH01618: user luis not found`. Luis existe. ¿Qué compruebas primero?

- A) Que Luis esté en el grupo `admins` para acceder a `/equipo/`.
- B) Que Luis tenga `objectClass: groupOfNames` en su entrada.
- C) Que la cuenta de servicio pueda leer `ou=usuarios` (ACL).
- D) Que `LDAPCacheTTL` sea mayor que cero en la configuración.

**79.** Ordena de menos a más seguro para subir ficheros a tu servidor: FTP, FTPS, SFTP.

- A) FTP (en claro) < FTPS y SFTP (cifrados); SFTP, además, más sencillo.
- B) Los tres son igual de seguros si se usa una contraseña larga.
- C) FTPS < FTP < SFTP, porque FTPS deja los datos sin cifrar.
- D) SFTP < FTPS < FTP, porque FTP es el más antiguo, estándar y revisado de los tres.

**80.** Tabla de puertos: ¿cuál es la pareja correcta?

- A) SSH/SFTP 22 · FTP 21 · LDAPS 636 · DNS 53
- B) SSH/SFTP 21 · FTP 22 · LDAPS 389 · DNS 53
- C) SSH/SFTP 990 · FTP 21 · LDAPS 636 · DNS 22
- D) SSH/SFTP 22 · FTP 990 · LDAPS 389 · DNS 853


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
