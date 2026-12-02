---
layout: default
title: "Servidores Web — Bloque 3.2.1: HTTPS y control de acceso (Test)"
permalink: /servidores-web/semana-3/test/
---

# Bloque 3.2.1 — Test de HTTPS y control de acceso

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

## Instrucciones

- 80 preguntas con 4 opciones y **una sola respuesta correcta**.
- Puntuación: acierto **+1** · error **−1/3** · en blanco **0**.
- Nota sobre 10 = (aciertos − errores / 3) × 10 / 80. Si el resultado es negativo, la nota es 0.
- Con esta penalización, responder al azar da de media un 0: si no sabes la respuesta, déjala en blanco.
- Tiempo orientativo: 80 minutos.

## 1. Por qué HTTPS y cómo funciona TLS

**1.** Un alumno entra a una web por HTTP desde una wifi abierta de la biblioteca. Otro usuario de la misma wifi captura el tráfico y lee la página completa. ¿Qué garantía de HTTPS habría impedido **específicamente** esa lectura?

- A) La integridad: con ella el tráfico sigue siendo legible, pero se detecta que alguien lo ha leído.
- B) La confidencialidad: el contenido viaja cifrado y quien captura solo ve datos ilegibles.
- C) La autenticidad: el certificado impide que otros equipos de la red vean los paquetes del servidor.
- D) La disponibilidad: HTTPS reparte la carga y evita que otros equipos escuchen la conexión.

**2.** En la práctica 2.1 la autenticación básica enviaba `usuario:contraseña` en Base64. Un compañero dice: «Base64 ya es un cifrado, no hace falta HTTPS». ¿Cuál es la respuesta correcta?

- A) Base64 es cifrado simétrico débil: HTTPS lo sustituye por un cifrado más largo, pero es equivalente.
- B) Base64 cifra solo la contraseña y no el usuario, así que HTTPS hace falta para proteger el nombre.
- C) Base64 es seguro si la contraseña supera los 12 caracteres; HTTPS solo añade la identidad del servidor.
- D) Base64 es una codificación reversible sin clave: quien capture la cabecera la decodifica al instante.

**3.** TLS combina cifrado asimétrico y simétrico. ¿Qué papel tiene cada uno?

- A) El simétrico acuerda el secreto inicial por ser más seguro; el asimétrico cifra el tráfico por admitir más datos.
- B) El asimétrico cifra todo el tráfico y el simétrico solo se encarga de firmar el certificado del servidor.
- C) El asimétrico acuerda un secreto con un desconocido y comprueba identidades; el simétrico cifra el tráfico.
- D) Los dos cifran el tráfico a la vez: el asimétrico la cabecera HTTP y el simétrico el cuerpo de la respuesta.

**4.** Un único Nginx con una sola IP aloja `a.alumno.me` y `b.alumno.me`, cada uno con su propio certificado. ¿Qué mecanismo del *handshake* permite que el servidor elija el certificado correcto **antes** de enviar nada cifrado?

- A) El SNI: el cliente indica el nombre del sitio en su primer mensaje, antes de recibir el certificado.
- B) La cabecera `Host` de HTTP, que se lee dentro del túnel antes de que el servidor elija su certificado.
- C) El puerto de destino, que es distinto para cada certificado que el servidor tiene configurado.
- D) El campo SAN, que el cliente envía al servidor para que compare los nombres antes de responder.

**5.** ¿Qué comprueba el navegador al recibir el certificado del servidor?

- A) Que la cadena llega a una CA raíz de confianza, que no ha caducado y que el nombre coincide con el SAN.
- B) Que el certificado está firmado por el propio servidor y que su clave privada coincide con la pública.
- C) Que el puerto es el 443 y que el certificado tiene una duración inferior a 90 días de validez.
- D) Que el servidor responde además con una cabecera `Strict-Transport-Security` con un plazo válido.

**6.** Visitas `https://alumno.me/`, pero el certificado del servidor tiene como único SAN `www.alumno.me`. La cadena y las fechas son correctas. ¿Qué ocurre?

- A) Un aviso por nombre no coincidente: el SAN solo incluye `www.alumno.me`, no el nombre visitado.
- B) La conexión se acepta: un certificado de `www` vale siempre para el dominio sin `www` del mismo sitio.
- C) La conexión se acepta, pero sin cifrado, porque el nombre no coincide con el del certificado.
- D) El servidor reintenta la conexión con el certificado de la CA raíz que firmó el de `www`.

**7.** Un navegador confía en tu certificado sin haber visto nunca tu servidor. ¿En qué se basa esa confianza?

- A) En que el servidor lo envía por el puerto 443, un puerto reservado a servidores de confianza.
- B) En que una CA raíz que ya tiene instalada firmó, directa o indirectamente, ese certificado.
- C) En que el certificado se guarda en el disco del servidor con permisos de acceso restringidos.
- D) En que el certificado incluye la clave privada del servidor, que solo él puede conocer.

**8.** Una cookie de sesión marcada con el atributo `Secure` no se envía por una conexión HTTP normal. ¿Qué implica esto al desplegar la aplicación en producción?

- A) Que hay que quitar el atributo `Secure` en cuanto se activa HTTPS, porque ya no hace falta.
- B) Que la cookie solo es válida si el servidor usa HTTP/2 en lugar de HTTP/1.1.
- C) Que la aplicación debe servirse por HTTPS: sin él, el navegador no devolvería esa cookie.
- D) Que la cookie se cifra con Base64 antes de enviarse para poder viajar por cualquier canal.

**9.** Alguien intercepta una respuesta HTTPS y cambia un byte del cuerpo. ¿Qué garantía de TLS hace que el cliente lo detecte?

- A) La integridad: cada registro lleva un código de autenticación y, si se altera, la conexión falla.
- B) La confidencialidad: el atacante no puede ver el byte, así que tampoco podría modificarlo.
- C) La autenticidad: el certificado del servidor cambiaría si se altera un solo byte del cuerpo.
- D) La compresión: gzip rechaza automáticamente las respuestas que han sido modificadas.

**10.** ¿Por qué se configura `ssl_protocols TLSv1.2 TLSv1.3;` en lugar de dejar los valores por defecto de un servidor antiguo?

- A) Las anteriores están rotas: un cliente que solo habla TLS antiguo es rechazado en el *handshake*.
- B) TLS 1.2 y 1.3 son las únicas versiones compatibles con HTTP/2 y con los certificados RSA.
- C) Nginx no puede servir HTTP sobre TLS 1.0 por limitaciones del motor de la versión 1.30.
- D) Las versiones anteriores consumen más memoria y ralentizan el reparto de carga del servidor.


## 2. Certificados y autoridades de certificación

**11.** Un certificado **autofirmado**, ¿qué ofrece y qué no?

- A) Cifra con menos fuerza que uno de CA, porque no usa un par de claves pública y privada.
- B) No cifra la conexión: solo sirve para identificar al servidor durante las pruebas.
- C) Es de confianza si el navegador está en la misma red local que el propio servidor.
- D) Cifra igual que cualquier otro, pero nadie lo avala: el navegador avisa por falta de cadena de confianza.

**12.** ¿Qué hace `mkcert` y por qué evita los avisos del navegador en desarrollo?

- A) Pide certificados gratuitos a Let's Encrypt usando el dominio `localhost` y los instala solo.
- B) Crea una CA local, instala su raíz en el sistema y firma certificados locales ya de confianza.
- C) Desactiva la verificación de certificados del navegador mientras dura la sesión de desarrollo.
- D) Genera certificados autofirmados con una validez de 10 años para cada nombre del equipo.

**13.** ¿Qué contiene exactamente una CSR (*Certificate Signing Request*)?

- A) El nombre (por ejemplo, `CN=localhost`) y la clave **pública** del servidor, firmados con su privada.
- B) La clave privada y el certificado de la CA que debe firmarla, para que pueda emitirlo después.
- C) Solo el nombre del dominio; la clave se genera cuando la CA emite el certificado definitivo.
- D) El certificado ya firmado por el propio servidor, a falta de añadir la cadena intermedia.

**14.** En la práctica has creado `ca.key`, `ca.crt`, `web.key`, `web.csr` y `web.crt`. Quieres que un compañero confíe en tu servidor. ¿Qué fichero le das?

- A) `web.key`: con la clave privada del servidor podrá comprobar que `web.crt` es un certificado auténtico.
- B) `ca.key`: es la clave de la CA y le permite verificar todos los certificados que ella emita.
- C) `ca.crt`: el certificado de la CA, para que lo añada como confiable. Las claves `.key` no se comparten.
- D) `web.csr`: contiene la información necesaria para que pueda validar el servidor por su cuenta.

**15.** Se filtra por error el fichero `web.key` de un servidor, y solo ese. ¿Qué puede hacer quien lo consiga?

- A) Nada, porque sin la CSR original no se puede aprovechar la clave de ninguna manera.
- B) Emitir certificados válidos para otros dominios, porque esa clave sirve también para firmar.
- C) Hacerse pasar por ese servidor con su certificado legítimo y descifrar lo que capture asociado a esa clave.
- D) Modificar el certificado `web.crt` para cambiar el nombre del servidor sin que la CA lo note.

**16.** Emites un certificado con `-extfile ext.cnf` donde `ext.cnf` contiene `subjectAltName=DNS:localhost`. ¿Para qué sirve ese fichero?

- A) Para definir la clave privada del servidor sin tener que escribirla en la línea de comandos.
- B) Para indicar la fecha de caducidad del certificado y su número de serie antes de emitirlo.
- C) Para añadir la cadena intermedia al certificado final que el servidor enviará a los clientes.
- D) Para incluir el SAN: el campo con el que los clientes comprueban que el nombre visitado coincide.

**17.** El servidor tiene un certificado firmado por una CA **intermedia**. ¿Qué debe enviar al cliente para que la verificación funcione?

- A) Solo su certificado: el cliente descargará la intermedia por sí solo cuando la necesite.
- B) Su certificado, la intermedia y la raíz, y además la clave privada de la propia intermedia.
- C) Su certificado y el de la intermedia; la raíz no hace falta, el cliente ya la tiene instalada.
- D) Solo la intermedia: es la que firma, y el certificado del servidor se deduce de ella.

**18.** Lees la salida de `openssl x509 -in web.crt -noout -subject -issuer`: `subject=CN=localhost` e `issuer=CN=localhost`. ¿Qué indica?

- A) Que lo emitió una CA intermedia que tiene el mismo nombre que el servidor al que protege.
- B) Que es un certificado de validación extendida (EV), porque identifica a la organización.
- C) Que ha caducado, porque el emisor ya no existe y no puede confirmar la identidad.
- D) Que el certificado es autofirmado: el sujeto y el emisor son el mismo, se firma a sí mismo.

**19.** Un certificado DV, uno OV y uno EV, ¿qué diferencia hay en el cifrado de la conexión?

- A) El EV usa claves más largas, y el DV cifra solo la contraseña de los formularios.
- B) El OV cifra solo los formularios del sitio, y el EV cifra la web completa.
- C) Ninguna: los tres cifran igual; cambia lo que la CA verifica (dominio, organización o extendida).
- D) El DV no cifra nada: solo prueba que el dominio existe y que responde a peticiones.

**20.** Una mini-CA emite `web.crt`. `curl https://localhost/` falla con error 60, pero `curl --cacert ca.crt https://localhost/` funciona. ¿Qué has cambiado con `--cacert`?

- A) Has desactivado la verificación del certificado, que es lo que provocaba el error de la CA.
- B) Has cambiado el protocolo de TLS 1.3 a TLS 1.2, que la CA de clase sí admite.
- C) Has enviado al servidor el certificado de la CA para que lo vuelva a firmar con su clave.
- D) Le has dicho en qué CA confiar: el certificado lo firma una CA que no estaba en su lista.

**21.** ¿Por qué la clave privada del servidor **no** debe subirse a un repositorio git?

- A) Git no puede almacenar ficheros binarios de más de 1 KB y la clave privada superaría ese tamaño.
- B) El certificado quedaría inválido al cambiar su hash cuando git lo guarda en el repositorio.
- C) Quien acceda al repositorio podría suplantar al servidor, y git conserva el fichero aunque se borre.
- D) La clave privada caduca a los 90 días y el repositorio quedaría con un fichero obsoleto.

**22.** ¿Qué relación hay entre CSR, clave privada y certificado final?

- A) La CA genera la clave privada y la envía junto con el certificado una vez validada la CSR.
- B) La clave privada genera la CSR; la CA la firma y devuelve el certificado, útil solo con esa clave.
- C) El certificado se obtiene directamente de la clave privada, sin necesidad de pasar por una CSR.
- D) La CSR sustituye al certificado hasta que la CA lo revisa y entrega el definitivo.


## 3. Let's Encrypt y certificado comercial

**23.** Let's Encrypt comprueba que controlas el dominio con el reto HTTP-01. ¿Qué necesita para ello?

- A) Un certificado previo de otra CA y el puerto 443 abierto para que pueda comprobarlo por TLS.
- B) Un dominio público que apunte a la VM y el puerto 80 accesible, porque pide un fichero por HTTP.
- C) Una dirección `admin@dominio` que reciba un correo de confirmación y el puerto 25 abierto.
- D) Un registro TXT con la clave pública del servidor y el puerto 22 abierto para conectarse.

**24.** Un certificado de Let's Encrypt dura 90 días. ¿Qué implica en la práctica?

- A) La renovación debe ser automática (`certbot renew` programado) y probarse antes con `--dry-run`.
- B) Hay que pedir uno nuevo manualmente cada 90 días, igual que ocurre con el certificado comercial.
- C) A los 90 días el sitio pasa a HTTP sin avisar y el navegador deja de mostrar el candado.
- D) Solo sirve para pruebas y no puede usarse en producción por su corta duración.

**25.** En `/etc/letsencrypt/live/alumno.me/` hay `fullchain.pem` y `privkey.pem`. ¿Cuáles van en `ssl_certificate` y `ssl_certificate_key` de Nginx?

- A) `ssl_certificate` → `fullchain.pem`; `ssl_certificate_key` → `privkey.pem`.
- B) `ssl_certificate` → `privkey.pem`; `ssl_certificate_key` → `fullchain.pem`.
- C) Ambas directivas apuntan a `fullchain.pem`, que contiene también la clave.
- D) `ssl_certificate` → `cert.pem`; `ssl_certificate_key` → `fullchain.pem`.

**26.** Nginx corre dentro de Docker en tu VM. ¿Por qué se usa `certbot certonly --webroot` en lugar de `certbot --nginx`?

- A) `--webroot` genera certificados de más años de validez que `--nginx`, que solo emite certificados de pruebas.
- B) `--nginx` solo funciona con Apache y por eso no se puede usar con ningún servidor Nginx.
- C) `--nginx` edita un Nginx instalado en el sistema; con Docker, certbot deja el reto en una carpeta compartida.
- D) `--webroot` no necesita el puerto 80 abierto, mientras que `--nginx` lo exige para validar.

**27.** Antes de pedir el certificado real, la práctica usa `--staging`. ¿Para qué?

- A) Obtener un certificado válido durante un solo día para poder hacer pruebas con el navegador.
- B) Que certbot use el reto DNS en lugar del HTTP, y así no necesite el puerto 80 abierto.
- C) Probar todo el proceso sin gastar los límites de Let's Encrypt; el certificado no es de confianza.
- D) Generar la CSR sin contactar con la CA, de modo que se pueda probar sin conexión.

**28.** El reto HTTP-01 falla porque `alumno.me` aún apunta a la IP antigua. ¿Por qué falla?

- A) Que la clave privada no coincide con la CSR que se envió al iniciar la solicitud del certificado.
- B) Que certbot no puede escribir en `/etc/nginx` y no logra dejar el fichero del reto en el servidor.
- C) Que el certificado solo se emite para dominios con más de un año de antigüedad en el registro.
- D) Que Let's Encrypt pide el fichero del reto al servidor al que apunta el DNS, que no es tu VM.

**29.** Al activar un PositiveSSL en Namecheap hay que «validar el dominio» (DCV). ¿Qué métodos ofrece?

- A) Solo por correo electrónico, porque se trata de un certificado comercial y no automático.
- B) Mediante un certificado de cliente que se instala previamente en el navegador del solicitante.
- C) Subiendo la clave privada al panel de Namecheap para que la compruebe contra la CSR.
- D) Por fichero HTTP, por registro CNAME en el DNS o por correo a una dirección del dominio.

**30.** Al pedir un certificado comercial, ¿qué fichero **nunca** debe subirse al panel de la CA?

- A) La CSR, porque contiene datos privados del servidor que no deben salir de la máquina.
- B) El certificado intermedio, porque ya lo tiene la CA y no necesita volver a recibirlo.
- C) La clave privada (`.key`): solo se pega la CSR en el panel.
- D) El fichero de validación DCV, porque la CA lo genera sola al comprobar el dominio.

**31.** La CA te entrega `tienda.crt` y `tienda.ca-bundle`. Para Nginx haces `cat tienda.ca-bundle tienda.crt > fullchain.crt` y la web da error de cadena. ¿Qué has hecho mal?

- A) Sobra el bundle: Nginx solo necesita el certificado del servidor para completar la cadena.
- B) El orden: primero va el certificado del servidor y, a continuación, los intermedios.
- C) Falta añadir la clave privada al final del fichero para que Nginx pueda leerla del todo.
- D) Hay que codificar el resultado con Base64 antes de que Nginx lo acepte como cadena.

**32.** Comparando Let's Encrypt y el PositiveSSL comercial, ¿cuál es la afirmación **correcta**?

- A) El comercial cifra con claves más fuertes y por eso es obligatorio siempre en producción.
- B) Let's Encrypt se obtiene y renueva solo cada 90 días; el comercial usa CSR y DCV y se renueva a mano.
- C) Let's Encrypt solo emite certificados OV y EV, que son los que exige un servidor público.
- D) El comercial se renueva automáticamente con `certbot renew` igual que el de Let's Encrypt.

**33.** Has ejecutado `certbot renew --dry-run` con éxito. ¿Qué te garantiza y qué falta para que Nginx use el certificado renovado?

- A) Que el certificado ya se ha renovado y Nginx lo está sirviendo desde ese momento.
- B) Que la renovación funcionará; tras renovar de verdad hay que recargar Nginx para que lea el nuevo.
- C) Que el certificado dura ahora un año y no será necesario volver a renovarlo.
- D) Que certbot reinicia automáticamente el contenedor de Nginx cuando termina el proceso.

**34.** Un compañero propone lanzar Let's Encrypt sin abrir el puerto 80 «porque todo va por HTTPS». ¿Qué le respondes?

- A) Que el reto HTTP-01 va por el puerto 80: cerrarlo impide obtener y renovar el certificado.
- B) Que no importa: Let's Encrypt usa el puerto 443 para el reto, y por eso basta con el HTTPS.
- C) Que se puede resolver pasando `-k` a certbot para que ignore los puertos que estén cerrados.
- D) Que el puerto 80 solo es necesario la primera vez, y después se puede cerrar sin problema.


## 4. HTTPS en Nginx, redirección y HSTS

**35.** Revisas este fichero de Nginx 1.30: `listen 443 ssl http2;`. ¿Qué ocurre al hacer `nginx -t`?

- A) Funciona, pero avisa de que `listen ... http2` está obsoleto; se debe usar `http2 on;`.
- B) Da error y Nginx no arranca, porque el parámetro `http2` ya no existe en la versión 1.30.
- C) Desactiva TLS y deja el servidor atendiendo solo HTTP en el puerto 443 sin cifrado.
- D) Activa HTTP/3 en lugar de HTTP/2, porque en 1.30 el parámetro cambió de significado.

**36.** ¿Para qué sirve `http2 on;` en un `server` con `listen 443 ssl;`?

- A) Activar HTTP/2 (peticiones multiplexadas en una conexión), que los navegadores solo negocian sobre TLS.
- B) Cifrar la conexión con una segunda capa de TLS para que sea más difícil de interceptar.
- C) Permitir que el servidor use varios certificados a la vez en el mismo puerto 443.
- D) Redirigir el tráfico HTTP/1.1 que llega al puerto 80 hacia HTTP/2 en el puerto 443.

**37.** Tu configuración tiene `return 301 https://$host/;` en el servidor del puerto 80. Un usuario entra en `http://alumno.me/producto?id=7`. ¿A dónde llega?

- A) A `https://alumno.me/producto?id=7`: `$host` conserva la ruta y los parámetros de la URL.
- B) A `https://alumno.me/producto`: se conserva la ruta, pero se pierden los parámetros.
- C) A `https://alumno.me/`: se pierde la ruta y los parámetros, porque `$host` solo trae el nombre.
- D) A `http://alumno.me/producto?id=7`: no se redirige porque falta el esquema.

**38.** La redirección de HTTP a HTTPS se hace con 301 y no con 302 porque…

- A) El 302 no puede cambiar el protocolo de la URL, solo puede cambiar la ruta del recurso.
- B) El 301 cifra la respuesta, mientras que el 302 la devuelve en texto plano al cliente.
- C) El 302 solo funciona con HTTP/2, y el puerto 80 no lo negocia nunca.
- D) El 301 es permanente: navegadores y buscadores lo recuerdan y no vuelven a preguntar por HTTP.

**39.** ¿Qué le indica la cabecera `Strict-Transport-Security: max-age=300` al navegador?

- A) Que el certificado del servidor caduca en 300 segundos y debe volver a pedirlo cuando pasen.
- B) Que durante 300 segundos entre a ese dominio solo por HTTPS, aunque el usuario escriba `http://`.
- C) Que cierre la conexión TLS tras 300 segundos de inactividad, para liberar recursos del servidor.
- D) Que reintente hasta 300 veces la conexión HTTPS antes de caer a HTTP si el servidor no responde.

**40.** Un administrador activa HSTS con `max-age=31536000`. Dos semanas después caduca el certificado y nadie lo renueva. ¿Qué experimentan los usuarios que ya habían visitado el sitio?

- A) Entran por HTTP automáticamente, sin ningún aviso, porque el certificado ya no es válido.
- B) Ven un aviso, pero pueden pulsar «continuar de todos modos» para acceder a la web.
- C) El navegador olvida el HSTS cuando caduca el certificado y vuelve a probar con HTTP.
- D) No pueden entrar y no hay botón para saltarse el aviso: el navegador recuerda el HSTS un año.

**41.** Ejecutas `curl --hsts hsts.txt http://localhost/` tras haber visto la cabecera HSTS. No recibes ningún 301 y obtienes directamente la página HTTPS. ¿Por qué?

- A) Que Nginx ha detectado el HSTS y ha dejado de redirigir en el servidor del puerto 80.
- B) Que `curl` recordó el HSTS y cambió a `https://` por su cuenta, sin preguntar al servidor.
- C) Que el 301 se cachea en el servidor y por eso no vuelve a generarse en la segunda petición.
- D) Que `curl` desactiva la verificación del certificado cuando se le pasa la opción `--hsts`.

**42.** Con el HSTS de `localhost` recordado por `curl`, cambias `listen 443 ssl;` por `listen 8443 ssl;`. ¿Qué verías al pedir `http://localhost/`?

- A) Un 301 hacia `https://localhost:8443/`, porque Nginx redirige al nuevo puerto del servidor.
- B) La página normal por HTTP en el puerto 80, porque HSTS no afecta a `localhost`.
- C) Un error de conexión al puerto 443, aunque el 80 siga respondiendo: `curl` ya no intenta HTTP.
- D) Un 502 Bad Gateway generado por el servidor al no encontrar el puerto 443.

**43.** ¿Qué se recomienda al **empezar** a usar HSTS?

- A) `max-age=31536000` desde el primer día, para proteger a los usuarios cuanto antes.
- B) Evitar `always` para que la cabecera solo se envíe en las respuestas correctas.
- C) Desactivarlo en producción y activarlo únicamente durante las pruebas de la práctica.
- D) Valores cortos (por ejemplo 300 s) y subirlos solo cuando todo funciona de forma estable.

**44.** ¿Qué efecto tiene `always` en `add_header Strict-Transport-Security "max-age=300" always;`?

- A) Que obliga al navegador a aplicar HSTS siempre, sin plazo de caducidad.
- B) Que la cabecera se envía también en las respuestas de error (4xx y 5xx), no solo en las correctas.
- C) Que la cabecera se duplica en todas las respuestas, para que no se pierda por el camino.
- D) Que impide que las `location` hijas sobrescriban la cabecera con sus propios valores.

**45.** Un cliente muy antiguo solo soporta TLS 1.0 y entra a tu servidor con `ssl_protocols TLSv1.2 TLSv1.3;`. ¿Qué ocurre?

- A) Se acepta, pero queda un aviso en el log de errores del servidor sobre el protocolo.
- B) La conexión se rechaza en el *handshake*, antes de enviar ningún dato HTTP.
- C) Se acepta y se cifra con el protocolo 1.2, que es el más parecido disponible.
- D) Se redirige a HTTP con un 301, para que el cliente antiguo pueda seguir entrando.

**46.** Compruebas HTTPS con `curl https://localhost/` y obtienes: `curl: (60) SSL certificate problem: unable to get local issuer certificate`. ¿Qué significa?

- A) Que el certificado del servidor ha caducado y debe renovarse antes de poder usarlo.
- B) Que `curl` no puede enlazar el certificado con ninguna CA de su lista de confianza.
- C) Que el puerto 443 está cerrado en el servidor y no responde a ninguna conexión.
- D) Que el servidor no admite TLS 1.2 ni TLS 1.3 y el cliente solo habla esas versiones.

**47.** Necesitas depurar un servidor con certificado de la mini-CA y usas `curl -k`. ¿Qué has desactivado?

- A) La verificación del certificado, es decir, la autenticidad; solo es aceptable para depurar.
- B) El cifrado de la conexión, de modo que los datos viajan en claro hasta el servidor.
- C) La compresión de la respuesta, que impide leer correctamente la salida en el terminal.
- D) La resolución DNS del nombre, que pasa a usarse directamente con la IP del servidor.

**48.** El `server` del puerto 80 solo contiene `return 301 https://$host$request_uri;`. ¿Qué pasa con una petición a `http://localhost/a?x=1`?

- A) Recibe un 200 con la web, y la redirección solo se aplica en el servidor del puerto 443.
- B) Recibe un 301 con `Location: https://localhost/a?x=1`.
- C) Recibe un 403, porque el servidor del puerto 80 queda bloqueado al activar HTTPS.
- D) Recibe un 301 con `Location: https://localhost/`, sin la ruta ni los parámetros.


## 5. Inspeccionar y diagnosticar certificados

**49.** Quieres ver el emisor y el protocolo de un servidor. ¿Qué hace la opción `-servername localhost` de `openssl s_client`?

- A) Indica a qué servidor DNS debe preguntar `s_client` para resolver el nombre `localhost`.
- B) Define el nombre que irá en el campo CN de la respuesta que devuelve el servidor.
- C) Activa la compresión de los certificados para que la cadena viaje más rápido.
- D) Envía el SNI: sin él, un servidor con varios certificados puede devolver el equivocado.

**50.** La salida de `s_client` contiene `Verification error: unable to verify the first certificate`. ¿Qué causa es más probable cuando el servidor tiene un certificado firmado por una intermedia?

- A) Que el certificado del servidor ha caducado y la CA ya no lo reconoce como válido.
- B) Que el servidor envía solo su certificado y no la intermedia: la cadena queda incompleta.
- C) Que el cliente usa TLS 1.3 y el servidor solo admite TLS 1.2 en esa conexión.
- D) Que el puerto 443 está bloqueado por el NSG y la verificación no llega a completarse.

**51.** Tras arreglar la cadena, `openssl s_client ... -showcerts | grep -E "^ *[0-9] s:"` muestra dos líneas. ¿Qué verías?

- A) Dos veces el certificado del servidor, una por cada protocolo que acepta.
- B) Solo la raíz y la intermedia, porque el del servidor se omite en el listado.
- C) La raíz y la clave privada, que se envían juntas para completar la cadena.
- D) `0 s:CN=localhost` (servidor) y `1 s:CN=Intermedia...` (la intermedia).

**52.** ¿Con qué comando ves la fecha de caducidad de un fichero `web.crt`?

- A) `openssl req -in web.crt -noout -dates`
- B) `openssl x509 -in web.crt -noout -dates`
- C) `openssl s_client -in web.crt -dates`
- D) `curl -I --cacert web.crt`

**53.** Quieres un análisis externo completo del HTTPS de un servidor **público**. ¿Qué herramienta usas?

- A) `ab` (ApacheBench), que mide el rendimiento y también puntúa la seguridad del HTTPS.
- B) `htpasswd`, que comprueba si las contraseñas del servidor están bien protegidas por TLS.
- C) SSL Labs (`ssllabs.com/ssltest`), que analiza protocolos y cadena de un servidor accesible.
- D) `nginx -T`, que vuelca la configuración y la valora con una nota de seguridad.

**54.** `curl -v` muestra `subjectAltName: host "localhost" matched cert's "localhost"`. ¿Qué te confirma?

- A) Que la cadena llega a una raíz de confianza y no tiene eslabones sin firmar.
- B) Que el nombre pedido coincide con uno de los nombres del SAN del certificado.
- C) Que el certificado no ha caducado y está dentro de su período de validez.
- D) Que el servidor ha enviado la cabecera HSTS correspondiente al dominio.

**55.** En `openssl s_client -connect localhost:443 -servername localhost -CAfile root.crt`, ¿qué indica `-CAfile root.crt`?

- A) Que `ca.crt` no es la raíz de esa cadena: la CA de `--cacert` no enlaza con el certificado.
- B) Que `root.crt` está caducado y el cliente rechaza cualquier certificado firmado por él.
- C) Que `curl` solo admite una CA y descarta la segunda cuando se le pasa otra.
- D) Que la intermedia necesita `--tlsv1.3` para validarse contra la raíz de clase.

**56.** ¿Qué línea de `s_client` te dice qué versión de TLS se negoció?

- A) `Protocol: TLSv1.3`
- B) `subject=CN=localhost`
- C) `issuer=CN=Mi CA de clase`
- D) `Verification: OK`

**57.** Un compañero dice que su Chrome abre bien tu web con cadena incompleta pero `curl` falla. ¿Qué explicación es razonable?

- A) Chrome ignora siempre los certificados cuando el servidor tiene la cadena incompleta.
- B) `curl` solo acepta certificados autofirmados, y rechaza todos los que lleven cadena.
- C) La cadena incompleta solo afecta a HTTP/2, que `curl` negocia por defecto.
- D) Algunos clientes completan la cadena y otros no; por eso el servidor debe enviarla completa.

**58.** Pides `curl -sI http://localhost/` y ves `Location: https://localhost/`. ¿Qué has comprobado?

- A) La validez del certificado del servidor del puerto 443 y su período de vigencia.
- B) La redirección de HTTP a HTTPS que hace el servidor del puerto 80.
- C) La negociación de TLS y la versión del protocolo que se usará en la conexión.
- D) El HSTS que el navegador recordará para las visitas posteriores al dominio.


## 6. Control de acceso

**59.** Al pedir `/admin/` recibes `HTTP/2 401` con `www-authenticate: Basic realm="Zona privada"`. ¿Qué hará el navegador?

- A) Mostrar un cuadro de usuario y contraseña con «Zona privada» y reenviar con `Authorization`.
- B) Redirigir a una página `/login` y guardar una cookie de sesión con las credenciales.
- C) Cerrar la conexión TLS y volver a abrirla por HTTP para pedir las credenciales.
- D) Mostrar una página de error 403 sin ofrecer ninguna manera de escribir credenciales.

**60.** Para crear `.htpasswd` con bcrypt y el usuario `ana`, y luego añadir a `luis`, ¿qué comandos usas?

- A) `htpasswd -cB .htpasswd ana` y `htpasswd -cB .htpasswd luis`, uno por cada usuario.
- B) `htpasswd -B .htpasswd ana` y `htpasswd -c .htpasswd luis`, para no duplicar entradas.
- C) `htpasswd -cB .htpasswd ana` y después `htpasswd -B .htpasswd luis` (sin `-c`).
- D) `htpasswd -c .htpasswd ana luis`, que crea el fichero con los dos usuarios a la vez.

**61.** ¿Por qué no debe ponerse el fichero `.htpasswd` dentro del `root` de la web?

- A) Nginx no puede leer ficheros que estén dentro del `root` de la web que sirve.
- B) Se borra solo al recargar la configuración del servidor con `nginx -s reload`.
- C) Podría descargarse con una petición a esa ruta; aunque tenga hashes, permitirían fuerza bruta.
- D) Los hashes bcrypt solo funcionan si el fichero está fuera del `root` de la web.

**62.** Capturas el tráfico y ves `Authorization: Basic YW5hOnNlY3JldG8=`. ¿Qué sacas de ahí?

- A) Que es un hash bcrypt de la contraseña, calculado por el navegador antes de enviarla.
- B) Que la contraseña va cifrada con la clave pública del servidor, y solo él puede leerla.
- C) Que decodificando Base64 se obtiene `ana:secreto`: sin TLS, la lectura es trivial.
- D) Que es un token de sesión que caduca solo y no revela la contraseña del usuario.

**63.** Un bloque tiene `allow 10.0.0.0/8; deny all; allow 127.0.0.1;`. Una petición llega desde `127.0.0.1`. ¿Qué respuesta recibe?

- A) 403: gana la primera regla que coincide, y `deny all` está antes que `allow 127.0.0.1`.
- B) 200: las reglas `allow` siempre ganan a `deny`, sea cual sea el orden en que estén.
- C) 401: al no estar en la primera lista, Nginx le pide una contraseña para continuar.
- D) 200: Nginx evalúa todas las reglas y aplica la más específica, que es `allow 127.0.0.1`.

**64.** En el log de errores aparece `access forbidden by rule, client: 192.168.65.1`. ¿Qué ha ocurrido?

- A) Ha fallado la contraseña del usuario y el cliente ha recibido un 401 con `WWW-Authenticate`.
- B) El certificado del servidor ha caducado y el cliente ha tenido que cancelar la conexión.
- C) El backend no ha respondido a tiempo y Nginx ha devuelto un 504 al cliente.
- D) Una regla `allow`/`deny` ha bloqueado a esa IP y el cliente ha recibido un 403.

**65.** Una zona tiene `satisfy any; allow 192.168.1.0/24; deny all; auth_basic ...`. Un cliente desde una IP **no** permitida pide la zona sin credenciales. ¿Qué recibe?

- A) 401, para que pueda autenticarse con contraseña.
- B) 403, porque su IP está denegada y la contraseña ya no se tiene en cuenta en ese caso.
- C) 200, porque con `satisfy any` basta con que se cumpla cualquiera de las dos condiciones.
- D) 502, porque las reglas de IP y de contraseña se contradicen y Nginx no puede decidir.

**66.** Quitas `satisfy any` (el valor por defecto es `satisfy all`) y entras desde una IP permitida **sin** credenciales. ¿Qué ocurre?

- A) Recibes 200, porque tu IP está permitida y con eso basta para acceder a la zona.
- B) Recibes 401: con `all` hay que cumplir la IP **y** la contraseña, y falta la contraseña.
- C) Recibes 403, porque falta la contraseña y Nginx lo trata como acceso prohibido.
- D) Recibes 200 sin que se pida contraseña nunca, porque `all` desactiva `auth_basic`.

**67.** ¿Qué diferencia hay entre un 401 y un 403 en el control de acceso de Nginx?

- A) 401: la IP no está permitida; 403: la contraseña es incorrecta o no se ha enviado.
- B) 401: faltan o son incorrectas las credenciales; 403: una regla (por ejemplo de IP) la prohíbe.
- C) Son sinónimos, y Nginx elige uno u otro según la versión del protocolo que se use.
- D) 401: error del backend; 403: error del certificado del servidor en la conexión TLS.

**68.** Detrás de un proxy inverso, una zona con `allow 10.0.0.0/8; deny all;` bloquea siempre a todos los usuarios reales aunque estén en esa red. ¿Por qué?

- A) Nginx ve la IP del proxy, no la del cliente (que va en `X-Forwarded-For`).
- B) `allow` no admite redes con máscara cuando la petición llega a través de un proxy.
- C) El proxy cambia el puerto de la petición al 80 y por eso las reglas ya no coinciden.
- D) El proxy elimina las reglas de acceso de la configuración al reenviar las peticiones.

**69.** ¿Para qué sirve el texto `"Zona privada"` en `auth_basic "Zona privada";`?

- A) Es el nombre del usuario por defecto que se rellena en el cuadro de identificación.
- B) Es la ruta del fichero de contraseñas que Nginx debe leer para validar las credenciales.
- C) Es la clave con la que se cifra el hash de las contraseñas dentro del fichero.
- D) Se envía como `realm` y el navegador lo muestra en el cuadro de usuario y contraseña.

**70.** ¿Qué ventaja tiene guardar contraseñas con `htpasswd -B` (bcrypt) en vez de en claro?

- A) Permite que el navegador recuerde la contraseña del usuario y no tenga que teclearla.
- B) Hace que Nginx cifre el tráfico en la red de forma automática entre cliente y servidor.
- C) El fichero solo contiene hashes: si se filtra no revela las contraseñas directamente y es costoso de atacar.
- D) Evita la necesidad de usar HTTPS, porque la contraseña ya viaja protegida con bcrypt.


## 7. Cabeceras de seguridad, Apache y casos completos

**71.** ¿Qué hace `X-Content-Type-Options: nosniff`?

- A) Bloquea las peticiones que proceden de otros orígenes distintos al del propio sitio.
- B) Cifra el cuerpo de la respuesta para que solo el navegador pueda interpretarlo.
- C) Impide que el navegador «adivine» el tipo de un fichero: respeta el `Content-Type` del servidor.
- D) Obliga al navegador a usar HTTP/2 cuando el servidor lo tenga disponible.

**72.** ¿Qué ataque se busca evitar con `X-Frame-Options: DENY`?

- A) La inyección SQL, que se produce cuando un formulario envía datos sin validar al servidor.
- B) El robo de la clave privada del servidor mediante una petición especialmente construida.
- C) El *clickjacking*: que otra web cargue la tuya dentro de un `<iframe>` oculto.
- D) La suplantación de DNS, que redirige al usuario hacia un servidor falso del atacante.

**73.** Tienes `add_header X-Frame-Options DENY always;` en el `server` y una `location /otra/ { add_header X-Otra si always; }`. Una petición a `/otra/` devuelve…

- A) Las dos cabeceras, porque `add_header` se acumula entre el `server` y la `location`.
- B) Solo `X-Frame-Options`, porque las `location` no pueden añadir cabeceras propias.
- C) Ninguna de las dos: `add_header` solo funciona en el contexto `http`, no en `server`.
- D) `X-Otra`, pero no `X-Frame-Options`: la `location` define sus `add_header` y no hereda los del `server`.

**74.** Una `location` necesita su propia cabecera y no perder las de seguridad. ¿Cuál es una solución?

- A) Añadir `inherit on;` dentro de la `location` para que herede las cabeceras del `server`.
- B) Mover la `location` fuera del bloque `server`, de modo que dependa del contexto `http`.
- C) Cambiar `add_header` por `proxy_set_header`, que sí se hereda entre todos los niveles.
- D) Repetir las cabeceras dentro de esa `location`, o ponerlas en un fichero común con `include`.

**75.** En Apache, el equivalente de `allow 10.0.0.0/8; deny all;` es…

- A) `Require ip 10.0.0.0/8`
- B) `Allow from 10.0.0.0/8` en `mod_headers`.
- C) `SSLRequire ip 10.0.0.0/8`
- D) `AuthType ip 10.0.0.0/8`

**76.** Para activar HTTPS en Apache, ¿qué activas y qué directivas básicas escribes?

- A) `mod_headers` y `SSLEngine off`, con `SSLCertificateFile` apuntando a la CA raíz del sistema.
- B) `mod_proxy` y `ProxyPass`, indicando el puerto 443 del servidor al que se reenvía.
- C) `mod_rewrite` y `RewriteEngine on`, con una regla que fuerza el esquema `https`.
- D) `mod_ssl` (`a2enmod ssl`) y `SSLEngine on`, `SSLCertificateFile` y `SSLCertificateKeyFile`.

**77.** En Apache, ¿qué directiva sustituye a `add_header X-Frame-Options DENY always;`?

- A) `ProxyAddHeader X-Frame-Options DENY`, que añade la cabecera a las respuestas del proxy.
- B) `SetEnv X-Frame-Options DENY`, que la incluye en todas las respuestas del servidor.
- C) `ExpiresByType X-Frame-Options DENY`, que la envía junto con las cabeceras de caché.
- D) `Header always set X-Frame-Options DENY` (con `mod_headers`).

**78.** En la VM, `https://alumno.me/` funciona con candado, pero `https://www.alumno.me/` muestra un aviso de nombre no coincidente. Pediste el certificado con `certbot ... -d alumno.me`. ¿Qué falta?

- A) Incluir también `-d www.alumno.me`: el certificado solo lleva `alumno.me` en el SAN.
- B) Activar HSTS con un `max-age` mayor, para que el navegador acepte el nombre con `www`.
- C) Añadir `http2 on;` al `server` de `www`, para que negocie el certificado correctamente.
- D) Cambiar el certificado intermedio de Let's Encrypt por otro que admita subdominios.

**79.** Pruebas `curl -sI https://localhost/` y ves `HTTP/2 200` con `strict-transport-security`, pero `curl -sI https://localhost/otra/` solo `x-otra`. ¿Cuál es el diagnóstico?

- A) El servidor no envía HSTS en las subrutas, porque solo se aplica a la raíz del dominio.
- B) El navegador filtra las cabeceras de `/otra/` al tratarse de una ruta secundaria del sitio.
- C) La `location /otra/` define su propio `add_header` y no hereda los del `server`: hay que repetirlos.
- D) `/otra/` no usa TLS, y por eso las cabeceras de seguridad del `server` no se aplican.

**80.** Tu sitio envía HSTS con `max-age=300`. Un usuario lo visita y, un minuto después, HTTPS deja de funcionar (el puerto 80 sigue sirviendo). ¿Cuándo podrá volver a entrar por HTTP?

- A) Inmediatamente, porque el puerto 80 sigue funcionando y el navegador puede usarlo sin problema.
- B) Nunca: HSTS no caduca hasta que el usuario limpia manualmente la caché del navegador.
- C) Cuando el servidor devuelva un 301 desde el puerto 80 hacia la versión HTTPS del sitio.
- D) Cuando pasen los 300 segundos desde su última visita: hasta entonces el navegador exige HTTPS.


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
