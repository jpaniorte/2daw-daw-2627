---
layout: default
title: "Servidores de aplicaciones — Bloque 4.1: Del artefacto al servidor de aplicaciones (Test)"
permalink: /servidores-aplicaciones/semana-1/test/
---

# Bloque 4.1 — Test: del artefacto al servidor de aplicaciones

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

## Instrucciones

- 80 preguntas con 4 opciones y **una sola respuesta correcta**.
- Puntuación: acierto **+1** · error **−1/3** · en blanco **0**.
- Nota sobre 10 = (aciertos − errores / 3) × 10 / 80. Si el resultado es negativo, la nota es 0.
- Con esta penalización, responder al azar da de media un 0: si no sabes la respuesta, déjala en blanco.
- Tiempo orientativo: 80 minutos.


## 1. El encargo y el modelo común

**1.** Desarrollo te entrega `comandas.war` y su `REQUISITOS.md`. Para que funcione en producción, el administrador propone abrir el WAR y cambiar dentro el nombre del local. ¿Qué principio rompe?

- A) Que los WAR deben firmarse digitalmente antes de copiarlos al servidor de producción.
- B) Que el mismo artefacto sirva en todos los entornos, con la configuración fuera.
- C) Que solo Tomcat 9 permite modificar un WAR ya compilado sin volver a empaquetar.
- D) Ninguno, porque el WAR es un ZIP y editarlo es la forma prevista de configurarlo.

**2.** En el reparto de tareas del bloque, ¿qué entrega **sistemas**?

- A) El código fuente corregido para que funcione con la versión del servidor elegida.
- B) El artefacto compilado y la hoja de requisitos que describe lo que necesita.
- C) Las pruebas unitarias de la aplicación y el informe de cobertura del código.
- D) El entorno: servidor de aplicaciones, configuración, proxy y usuarios.

**3.** De las seis preguntas de la receta de despliegue, ¿cuál corresponde a «conectarlo con Nginx»?

- A) La sexta: estáticos, IP real y HTTPS.
- B) La tercera: dónde va el artefacto dentro del contenedor elegido.
- C) La primera: qué servidor de aplicaciones ejecuta el artefacto.
- D) La quinta: en qué puerto escucha y con qué protocolo habla.

**4.** ¿Qué diferencia a Tomcat de WildFly o Payara?

- A) Tomcat es de pago y los otros son libres, aunque implementan las mismas APIs.
- B) Tomcat implementa Jakarta EE completo, con EJB y JMS, y los otros solo la parte web.
- C) Tomcat solo implementa la parte web de Jakarta EE (Servlets, JSP, WebSocket).
- D) Tomcat solo ejecuta aplicaciones Spring Boot empaquetadas como JAR ejecutables.

**5.** ¿Por qué puedes cambiar Gunicorn por uWSGI sin tocar el código de Django?

- A) Porque uWSGI convierte el código de Django a su propio formato al arrancar.
- B) Porque los dos implementan el mismo contrato, WSGI.
- C) Porque Django incluye los dos servidores y elige uno según la variable DEBUG.
- D) Porque los dos hablan FastCGI con Nginx, igual que PHP-FPM en la pila PHP.

**6.** Asocia cada pila con su contrato entre servidor y aplicación. ¿Cuál es correcta?

- A) Java → WSGI · PHP → Servlets · Python → FastCGI.
- B) Java → Servlets · PHP → FastCGI · Python → WSGI/ASGI.
- C) Java → FastCGI · PHP → WSGI · Python → Servlets.
- D) Java → ASGI · PHP → Servlets · Python → FastCGI.

**7.** En el modelo común, ¿qué hace el **servidor de aplicaciones** que no hace Nginx?

- A) Reparte las peticiones entre varios servidores web.
- B) Resuelve los nombres de los servicios de Docker.
- C) Ejecuta código para generar la respuesta.
- D) Termina TLS y sirve los ficheros estáticos al cliente.

**8.** En Node.js, ¿quién hace de servidor de aplicaciones?

- A) PHP-FPM, que también ejecuta JavaScript a través del protocolo FastCGI.
- B) El propio proceso `node`, que abre su puerto; PM2 puede gestionarlo.
- C) Gunicorn, porque WSGI admite cualquier lenguaje interpretado moderno.
- D) Tomcat, con un conector especial que carga ficheros `.js` como servlets.


## 2. Tomcat: estructura, WAR y despliegue

**9.** Una aplicación compilada con `javax.servlet` se despliega en Tomcat 10.1. El log dice `Deployment ... has finished in [14] ms`, pero `/legacy/hola` da 404. ¿Por qué?

- A) El despliegue no ha terminado aún: Tomcat tarda un minuto en activar los servlets.
- B) Tomcat 10 solo reconoce `jakarta.*` e ignora en silencio las clases `javax`.
- C) Falta el fichero de contexto, sin el cual Tomcat no publica ninguna ruta de la app.
- D) La aplicación necesita Java 8 y Tomcat 10.1 la arranca con Java 17 sin avisar.

**10.** Para que Tomcat 10.1 convierta automáticamente un WAR `javax`, ¿dónde se copia?

- A) En `webapps.dist/`.
- B) En `lib/` de Tomcat.
- C) En `webapps-javaee/`.
- D) En `work/Catalina/`.

**11.** Arrancas `tomcat:10.1-jdk17` y `curl localhost:8080/` da 404. ¿Qué ocurre?

- A) La imagen necesita un `tomcat-users.xml` válido antes de responder.
- B) El conector HTTP viene comentado y hay que activarlo en `server.xml`.
- C) `webapps/` está vacía: los ejemplos y el Manager están en `webapps.dist/`.
- D) Tomcat escucha en el 8443 por defecto y el 8080 solo redirige allí.

**12.** ¿Dónde van los `.jar` que usa **solo** una aplicación concreta?

- A) En `WEB-INF/lib/` dentro de su WAR.
- B) En `lib/` de Tomcat, junto a `servlet-api.jar`.
- C) En `META-INF/` dentro del propio WAR desplegado.
- D) En `conf/Catalina/localhost/` con su contexto.

**13.** Un usuario pide `http://servidor/comandas/WEB-INF/web.xml`. ¿Qué pasa?

- A) Lo descarga solo si el usuario tiene el rol `manager-gui`.
- B) Lo descarga, porque está dentro del WAR desplegado.
- C) Tomcat nunca sirve `WEB-INF/`: no lo entrega.
- D) Lo descarga si `autoDeploy` está a `true` en el `<Host>`.

**14.** ¿Qué es el **descriptor de despliegue** de una aplicación Java?

- A) `META-INF/MANIFEST.MF`, que indica la clase principal del JAR ejecutable.
- B) `conf/server.xml`, donde sistemas declara los puertos y los hosts virtuales.
- C) `WEB-INF/web.xml`, donde desarrollo declara servlets, filtros y seguridad.
- D) `conf/tomcat-users.xml`, que dice qué usuarios tienen cada rol del servidor.

**15.** El `web.xml` de Comandas exige el rol `jefe-cocina` en `/admin/*`. ¿Quién decide qué usuarios tienen ese rol?

- A) Desarrollo, en el propio `web.xml`.
- B) Nginx, con `auth_basic_user_file`.
- C) Sistemas, en el *realm* del servidor.
- D) El navegador, al guardar la contraseña.

**16.** Copias `tienda#v2.war` en `webapps/`. ¿En qué ruta queda?

- A) `/tienda#v2/`
- B) `/v2/tienda/`
- C) `/tienda-v2/`
- D) `/tienda/v2/`

**17.** Quieres que Comandas responda en `/` y no en `/comandas/`. ¿Qué es lo más limpio?

- A) Desplegar el artefacto con el nombre `ROOT.war`.
- B) Reescribir la ruta en Nginx con `rewrite` y `proxy_redirect`.
- C) Cambiar `appBase` del `<Host>` a la carpeta de la aplicación.
- D) Editar el `web.xml` del WAR para quitarle el prefijo de ruta.

**18.** Con las credenciales correctas, `curl -u admin:... localhost:8080/manager/html` desde el host da 403, y desde dentro del contenedor, 200. ¿Por qué?

- A) El usuario tiene `manager-script` y la interfaz HTML exige otro rol.
- B) Una `RemoteCIDRValve` del Manager solo admite `127.0.0.0/8` y `::1`.
- C) El Manager solo funciona por HTTPS y el host conecta por HTTP plano.
- D) Docker bloquea las peticiones con usuario y contraseña hacia los contenedores.

**19.** Un pipeline de CI va a desplegar con `curl -T app.war .../manager/text/deploy`. ¿Qué rol necesita su usuario?

- A) `manager-script`
- B) `manager-jmx`
- C) `manager-gui`
- D) `admin-gui`

**20.** ¿Por qué no se dan `manager-gui` y `manager-script` al mismo usuario?

- A) Porque `manager-script` anula los permisos que concede `manager-gui`.
- B) Porque la interfaz de texto solo admite usuarios sin contraseña.
- C) Porque Tomcat no permite que un usuario tenga dos roles a la vez.
- D) Porque la interfaz HTML tiene protección CSRF y la de texto no.

**21.** ¿Cuál es la forma adecuada de llevar el WAR al contenedor en **producción y CI/CD**?

- A) Una imagen propia con `COPY comandas.war /usr/local/tomcat/webapps/`.
- B) Editar el WAR dentro del contenedor con `vi` para ajustar la configuración.
- C) Descargarlo desde la propia aplicación Manager con la interfaz HTML.
- D) `docker cp` tras cada arranque, porque así siempre está la última versión.

**22.** Un despliegue falla porque falta una clase. ¿Dónde lo ves con la imagen Docker?

- A) En `docker logs tomcat`, como `SEVERE` con la excepción.
- B) En `conf/web.xml`, que Tomcat reescribe con el error del despliegue.
- C) En ningún sitio: Tomcat no registra errores de despliegue.
- D) En `localhost_access_log`, con un código 500 en cada línea.

**23.** ¿Qué componente de `server.xml` corresponde a **una aplicación web**?

- A) `Connector`
- B) `Engine`
- C) `Context`
- D) `Service`

**24.** ¿Para qué sirve el puerto 8005 de Tomcat?

- A) Para apagarlo enviando `SHUTDOWN` desde la propia máquina.
- B) Para el conector HTTPS, una vez configurado el almacén de claves.
- C) Para la interfaz de texto del Manager que usan los scripts de CI.
- D) Para el conector AJP que usan Apache `mod_jk` y `mod_proxy_ajp`.


## 3. Configuración y seguridad en Tomcat

**25.** Para el WAR `comandas.war` en el host `localhost`, ¿dónde va el fichero de contexto que escribe sistemas?

- A) `conf/Catalina/localhost/comandas.xml`
- B) `webapps/comandas/META-INF/context.xml`
- C) `conf/context.xml` con un `<Context path="/comandas">`
- D) `conf/Catalina/comandas/localhost.xml`

**26.** Despliegas el artefacto como `ROOT.war` y pones la configuración en `conf/Catalina/localhost/comandas.xml`. `/estado` sigue diciendo `[FALTA]`. ¿Por qué?

- A) `ROOT.war` no admite fichero de contexto: hay que usar `server.xml`.
- B) `<Environment>` solo funciona si la aplicación está en `/comandas`.
- C) El nombre del contexto no coincide: debería llamarse `ROOT.xml`.
- D) Falta reiniciar el contenedor, porque Tomcat no vigila esa carpeta.

**27.** En `<Environment name="comandas/local" ... override="false"/>`, ¿qué hace `override="false"`?

- A) Impide que la aplicación sobrescriba el valor desde su `web.xml`.
- B) Hace que la variable de entorno del contenedor gane sobre el XML.
- C) Obliga a reiniciar Tomcat entero para que el cambio tenga efecto.
- D) Impide que Tomcat recargue la aplicación cuando cambia el fichero.

**28.** Para que Tomcat sustituya `${DB_USER}` por la variable de entorno, ¿qué hace falta?

- A) Usar la sintaxis `%DB_USER%` en lugar de `${DB_USER}` dentro del fichero de contexto.
- B) Nada: Tomcat sustituye todas las variables de entorno en sus XML desde la versión 9.
- C) Declarar la variable en `catalina.properties` con el prefijo `env.` delante del nombre.
- D) `-Dorg.apache.tomcat.util.digester.PROPERTY_SOURCE=...EnvironmentPropertySource` en `JAVA_OPTS`.

**29.** Creas el fichero de contexto con Tomcat ya arrancado. ¿Qué pasa?

- A) Tomcat se detiene con `SEVERE` porque hay dos contextos para el mismo WAR.
- B) Tomcat lo detecta y vuelve a desplegar la aplicación con la nueva configuración.
- C) Nada hasta reiniciar el contenedor: los contextos solo se leen al arrancar.
- D) Tomcat lo ignora porque la aplicación ya tiene un `META-INF/context.xml`.

**30.** `luis` tiene contraseña correcta pero solo el rol `camarero`. Pide `/comandas/admin/`. ¿Qué responde Tomcat?

- A) 403
- B) 401
- C) 404
- D) 302

**31.** Cambias `tomcat-users.xml` con Tomcat 10.1 en marcha. ¿Qué ocurre?

- A) Nada hasta reiniciar el contenedor de Tomcat entero.
- B) Falla, porque el fichero está bloqueado mientras Tomcat se ejecuta.
- C) Tomcat repliega todas las aplicaciones y las vuelve a desplegar.
- D) Lo recarga solo (`Reloading memory user database`).

**32.** Quieres que los usuarios de Tomcat salgan del directorio de la empresa. ¿Qué *realm* usas?

- A) `UserDatabaseRealm`
- B) `JNDIRealm`
- C) `LockOutRealm`
- D) `DataSourceRealm`

**33.** ¿Qué es una **válvula** (*Valve*) en Tomcat?

- A) Un componente del servidor que intercepta las peticiones antes que la aplicación.
- B) Un tipo de conector que limita el ancho de banda de cada conexión entrante.
- C) Un *realm* especial que valida certificados de cliente en lugar de contraseñas.
- D) Un filtro que el desarrollador declara en `web.xml` y viaja dentro del WAR.

**34.** ¿Dónde es lo habitual terminar TLS en una pila Tomcat + Nginx?

- A) En los dos, con el mismo certificado PEM.
- B) En Tomcat, con un *keystore* en el 8443.
- C) En Nginx, con los PEM de Let's Encrypt.
- D) En el conector AJP, que ya va cifrado.

**35.** ¿Cuál de estas medidas **no** forma parte del bastionado de Tomcat del bloque?

- A) Copiar `examples` y `docs` de `webapps.dist/` para tener ayuda en producción.
- B) No publicar el 8080 a Internet: solo Nginx habla con Tomcat por la red interna.
- C) Ejecutarlo con un usuario sin privilegios en una imagen propia con `USER`.
- D) No exponer el Manager: no desplegarlo, o usarlo solo por un túnel SSH.

**36.** ¿Por qué el conector AJP viene comentado desde 2020?

- A) Porque AJP no admite HTTP/2 y los navegadores lo rechazan.
- B) Por Ghostcat (CVE-2020-1938): permitía leer ficheros de las apps.
- C) Porque Nginx dejó de soportarlo y ya ningún proxy lo utiliza.
- D) Porque consumía el puerto 8080 y chocaba con el conector HTTP.


## 4. Tomcat detrás de Nginx

**37.** Detrás de Nginx, sin más configuración, `/estado` de Tomcat muestra `IP cliente: 172.18.0.3`. ¿De quién es esa IP?

- A) Del propio contenedor de Tomcat.
- B) Del cliente, vista a través del NAT.
- C) Del contenedor de Nginx.
- D) De la puerta de enlace de Docker.

**38.** ¿Qué añade la IP real y el esquema a Tomcat detrás del proxy?

- A) `<Valve className="org.apache.catalina.valves.RemoteCIDRValve"/>`
- B) `<Valve className="org.apache.catalina.valves.AccessLogValve"/>`
- C) `<Valve className="org.apache.catalina.valves.RemoteAddrValve"/>`
- D) `<Valve className="org.apache.catalina.valves.RemoteIpValve"/>`

**39.** Un cliente de Internet envía su propio `X-Forwarded-For: 1.2.3.4` directo a Tomcat. ¿Por qué `RemoteIpValve` no se lo cree?

- A) Porque la cabecera solo es válida si va acompañada de `X-Real-IP` coincidente.
- B) Solo atiende cabeceras llegadas desde proxies de confianza (`internalProxies`).
- C) Porque Tomcat borra todas las cabeceras X-* antes de pasar la petición a la app.
- D) Porque comprueba la firma digital que Nginx añade a cada cabecera reenviada.

**40.** Tomcat está parado y pides la aplicación a través de Nginx. ¿Qué código recibes?

- A) 503
- B) 404
- C) 502
- D) 504

**41.** Recién hecho `docker compose up`, la primera petición a Tomcat da 502 y a los pocos segundos funciona. ¿Explicación más probable?

- A) Docker aún no había creado la red frontal.
- B) El WAR se corrompe en la primera petición.
- C) Nginx cachea el 502 durante unos segundos.
- D) Tomcat aún estaba arrancando y desplegando.

**42.** Los estáticos de una aplicación Java están dentro del WAR. ¿Qué opción del bloque **no** es válida?

- A) Extraerlos a un volumen que monte Nginx, si el tráfico lo justifica.
- B) Que Nginx los lea directamente del `.war` con `alias` a la ruta del fichero.
- C) Que los sirva Tomcat: basta con el `proxy_pass` de todas las rutas.
- D) Que Nginx los guarde en caché con `proxy_cache` y `expires` en su `location`.

**43.** Si reescribes la ruta en Nginx (`proxy_pass http://tomcat:8080/comandas/;`) para servir la app en `/`, ¿qué hay que corregir además?

- A) El certificado TLS, que deja de ser válido al cambiar la ruta de la aplicación.
- B) El `server.xml` de Tomcat, para declarar un segundo `<Host>` con la ruta raíz.
- C) Nada: Tomcat detecta la reescritura por la cabecera Host y adapta sus rutas solo.
- D) Las cookies y redirecciones que siguen llevando `/comandas` (`proxy_cookie_path`, `proxy_redirect`).

**44.** En la práctica, el `server` por defecto de Nginx tiene `return 444;`. ¿Qué hace `curl` contra él?

- A) Recibe la conexión cerrada sin respuesta (`Empty reply from server`).
- B) Recibe un código HTTP 444 con una página de error estándar de Nginx.
- C) Queda esperando hasta que se agota el tiempo de conexión configurado.
- D) Recibe una redirección 301 al primer `server_name` del fichero.


## 5. PHP-FPM

**45.** Desde otro contenedor, `curl http://php:9000/` da `Connection reset by peer`. ¿Por qué?

- A) El puerto de PHP-FPM es el 9001.
- B) PHP-FPM solo escucha en `127.0.0.1`.
- C) PHP-FPM habla FastCGI, no HTTP.
- D) Falta publicar el 9000 en Compose.

**46.** ¿Qué directiva de Nginx conecta con PHP-FPM?

- A) `grpc_pass php:9000;`
- B) `proxy_pass http://php:9000;`
- C) `uwsgi_pass php:9000;`
- D) `fastcgi_pass php:9000;`

**47.** Nginx responde `File not found.` con 404 para `index.php`. ¿Cuál es una causa típica?

- A) El fichero `index.php` tiene permisos 644 y PHP-FPM exige que sea ejecutable.
- B) Nginx necesita la extensión `pdo_mysql` para poder pasar ficheros a PHP-FPM.
- C) Falta `SCRIPT_FILENAME` o el código no está en la misma ruta en el contenedor de PHP.
- D) PHP-FPM no tiene `php.ini` y por eso no sabe en qué carpeta buscar los scripts.

**48.** ¿Por qué Nginx y PHP-FPM montan **el mismo código en la misma ruta**?

- A) Nginx sirve los estáticos y FPM busca el `.php` en su propio sistema de ficheros.
- B) Porque PHP-FPM reenvía a Nginx los estáticos que encuentra junto al código.
- C) Porque Docker no permite que dos contenedores usen rutas distintas en un volumen.
- D) Porque Nginx compila el código PHP antes de enviárselo a FPM por FastCGI.

**49.** ¿Qué valor tiene `display_errors` en `php:8.3-fpm` sin tocar nada?

- A) No existe: FPM no puede mostrar errores al visitante.
- B) `1`: no hay `php.ini` y se usan los valores internos.
- C) `Off` solo para FPM y `On` solo para la línea de comandos.
- D) `0`: la imagen trae el `php.ini` de producción activado.

**50.** ¿Cómo se activa la configuración de producción de PHP en una imagen propia?

- A) `php-fpm --production` en el `command`
- B) `ENV PHP_ENV=production` en el Dockerfile
- C) `docker-php-ext-install production`
- D) `cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"`

**51.** `getenv('COMANDAS_LOCAL')` devuelve el valor del `environment` de Compose. ¿Por qué funciona en FPM?

- A) Porque PHP-FPM lee el `.env` del proyecto al arrancar el *pool*.
- B) Porque Nginx reenvía todas las variables de entorno por FastCGI.
- C) La imagen oficial configura `clear_env = no` en el *pool*.
- D) Porque `php.ini-production` copia el entorno en `$_SERVER`.

**52.** PHP ve en verde la IP real del cliente **sin** configurar cabeceras. ¿Por qué?

- A) La imagen trae un módulo `remoteip` como el de Apache, ya activo.
- B) PHP-FPM consulta a Docker qué IP tenía la conexión original.
- C) PHP lee `X-Forwarded-For` y lo copia en `REMOTE_ADDR` por defecto.
- D) Por FastCGI, Nginx pasa `REMOTE_ADDR` con la IP del cliente.

**53.** En `www.conf` de la imagen, `pm.max_children = 5`. ¿Qué significa?

- A) Como máximo 5 contenedores de PHP-FPM.
- B) Cinco reinicios antes de dar el *pool* por caído.
- C) Como máximo 5 *workers* de Nginx por cada FPM.
- D) Como máximo 5 peticiones PHP a la vez.

**54.** En el artefacto PHP, ¿qué carpeta debe ser la raíz web (`root` de Nginx)?

- A) `vendor/`
- B) `public/`
- C) La raíz del proyecto
- D) `src/`


## 6. Django con Gunicorn y .NET con Kestrel

**55.** Arrancas `gunicorn comandas.wsgi` sin opciones en un contenedor y Nginx da 502 (`Connection refused`). ¿Por qué?

- A) Gunicorn escucha por defecto en el 8080 y Nginx apunta al 8000.
- B) Gunicorn necesita el `--workers` explícito; sin él no acepta conexiones.
- C) Gunicorn escucha por defecto en `127.0.0.1:8000`, solo dentro de su contenedor.
- D) Gunicorn solo habla WSGI y Nginx necesita `uwsgi_pass` para hablar con él.

**56.** ¿Cuántos *workers* de Gunicorn se recomiendan en una máquina de 2 núcleos?

- A) 2
- B) 8
- C) 4
- D) 5

**57.** ¿Por qué `python manage.py runserver` no se usa en producción?

- A) Porque no sabe leer `settings.py` y solo usa valores por defecto internos.
- B) Porque necesita `DEBUG=0` y entonces no puede servir ninguna página.
- C) Porque solo escucha en IPv6 y Nginx necesita una dirección IPv4 válida.
- D) Es el servidor de desarrollo: un proceso, sin seguridad y con recarga de código.

**58.** Con `DJANGO_DEBUG=1`, Gunicorn y sin Nginx sirviendo `/static/`, ¿qué da `/static/cocina/estilo.css`?

- A) 302: redirige a la carpeta de `collectstatic`.
- B) 404: Django no sirve estáticos bajo Gunicorn.
- C) 200: con `DEBUG` activo Django sirve los estáticos.
- D) 500: falta el volumen compartido con Nginx.

**59.** ¿Qué hace `python manage.py collectstatic`?

- A) Borra los estáticos que no usa ninguna plantilla.
- B) Comprime los estáticos y los incrusta en el `wsgi.py`.
- C) Sube los estáticos a Nginx a través de su API interna.
- D) Reúne los estáticos de todas las apps en `STATIC_ROOT`.

**60.** Una petición llega con `Host: app.ejemplo.me`, que no está en `ALLOWED_HOSTS`. ¿Qué responde Django?

- A) 400
- B) 404
- C) 421
- D) 403

**61.** En la práctica, con `proxy_pass http://django:8000;` sin cabeceras, Django da `Invalid HTTP_HOST header: 'django:8000'`. ¿Qué lo arregla?

- A) `proxy_set_header X-Real-IP $remote_addr;`
- B) `proxy_set_header Host $host;`
- C) `proxy_set_header X-Forwarded-Proto $scheme;`
- D) `proxy_http_version 1.1;`

**62.** ¿Para qué sirve `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`?

- A) Para que Django sepa que la petición llegó por HTTPS al proxy.
- B) Para que Django rechace cualquier petición que llegue por HTTP.
- C) Para que Nginx añada la cabecera `X-Forwarded-Proto` por su cuenta.
- D) Para que Django cifre la conexión con Nginx usando TLS mutuo.

**63.** ¿Sustituye Django `REMOTE_ADDR` por el valor de `X-Forwarded-For` automáticamente?

- A) Sí, siempre que `DEBUG` esté desactivado en `settings.py`.
- B) Sí, si `ALLOWED_HOSTS` contiene el nombre del proxy.
- C) No: debe hacerlo la aplicación (un *middleware*), y solo si viene del proxy.
- D) Sí, con `SECURE_PROXY_SSL_HEADER` también se toma la IP.

**64.** ¿En qué puerto escucha una aplicación en `mcr.microsoft.com/dotnet/aspnet:8.0`?

- A) 8080, por `ASPNETCORE_HTTP_PORTS`.
- B) 5000, el puerto de `dotnet run`.
- C) 443, porque Kestrel exige HTTPS.
- D) 80, como en todas las versiones de .NET.

**65.** En `appsettings.json` hay `{ "Comandas": { "Local": "..." } }`. ¿Qué variable de entorno lo sobrescribe?

- A) `Comandas.Local`
- B) `Comandas__Local`
- C) `Comandas:Local`
- D) `COMANDAS_LOCAL`

**66.** La imagen `aspnet:8.0` arranca como `root`. ¿Qué ofrece para no hacerlo?

- A) La variable `ASPNETCORE_ROOTLESS=true`, que cambia de usuario.
- B) Nada: hay que crear un usuario con `useradd` en otra imagen.
- C) El usuario `www-data`, como las imágenes de PHP y Nginx.
- D) El usuario `app` (uid 1654): `user: app` en Compose.

**67.** Con `ASPNETCORE_FORWARDEDHEADERS_ENABLED=true`, ¿cuándo deja de ser seguro?

- A) Si Kestrel se publica y otros pueden hablar con él directamente.
- B) Si el contenedor se ejecuta con el usuario `app` en lugar de root.
- C) Si la aplicación usa `appsettings.Production.json` con otro puerto.
- D) Si Nginx envía `X-Real-IP` además de `X-Forwarded-For` a la vez.

**68.** ¿Qué fichero de `dotnet publish` se ignora en Linux?

- A) `Comandas.runtimeconfig.json`
- B) `appsettings.json`
- C) `web.config`
- D) `Comandas.dll`


## 7. Casos completos

**69.** Tabla de la práctica: ¿qué pila **solo** puede servir sus estáticos a través de Nginx?

- A) Solo Java.
- B) Java y .NET.
- C) Las cuatro.
- D) PHP y Django.

**70.** ¿En qué pila la IP real del cliente llega **sin** ajustar nada en el servidor de aplicaciones?

- A) Kestrel
- B) PHP-FPM
- C) Tomcat
- D) Gunicorn

**71.** En `/estado` de .NET aparece `[FALTA] Se ejecuta como root`. ¿Qué cambias?

- A) `USER root` en un Dockerfile propio.
- B) `ASPNETCORE_HTTP_PORTS=80` en el entorno.
- C) `ASPNETCORE_ENVIRONMENT=Production`.
- D) `user: app` en el servicio de Compose.

**72.** PHP muestra `[FALTA] display_errors está activado`. ¿Qué haces sin tocar el artefacto?

- A) Arrancar PHP-FPM con `--no-errors` en el `command` del servicio.
- B) Poner `fastcgi_intercept_errors on;` en el `location` de Nginx.
- C) Añadir `ini_set('display_errors', 0)` al `index.php` del artefacto.
- D) Construir una imagen que copie `php.ini-production` como `php.ini`.

**73.** Django: tras poner `DJANGO_DEBUG=0`, todas las peticiones dan 400. ¿Qué falta?

- A) Definir `DJANGO_SECRET_KEY`, porque sin DEBUG la de ejemplo da 400.
- B) Cambiar `--bind` a `0.0.0.0`, porque sin DEBUG solo escucha en local.
- C) Definir `DJANGO_ALLOWED_HOSTS` con el nombre por el que se accede.
- D) Ejecutar `collectstatic`, porque sin DEBUG no hay plantillas de error.

**74.** Java: `/estado` dice `[FALTA] Llega a través de Nginx: no hay cabecera X-Real-IP`. Accedes por `http://java.localhost/`. ¿Qué falta?

- A) `proxy_set_header X-Real-IP $remote_addr;` en Nginx.
- B) Un `server_name java.localhost` en el `server` por defecto.
- C) La `RemoteIpValve` en el fichero de contexto de Tomcat.
- D) Publicar el puerto 8080 de Tomcat en el `compose.yaml`.

**75.** Un alumno publica `8080:8080` en Tomcat «para probar». ¿Qué regla de la práctica incumple y qué riesgo tiene?

- A) Ninguna, porque Tomcat ya filtra por IP las peticiones que no vienen de Nginx.
- B) Solo Nginx publica puertos: Tomcat quedaría accesible sin pasar por el proxy.
- C) La de no tocar el artefacto, porque Tomcat reescribe el WAR al publicarlo.
- D) La de usar `ROOT.war`, porque con el puerto publicado la ruta pasa a ser `/8080`.

**76.** Comparas las cuatro pilas. ¿Cuál es la **trampa estrella** de cada una según el bloque?

- A) Java: `SCRIPT_FILENAME` · PHP: `ForwardedHeaders` · Django: `javax`/`jakarta` · .NET: `ALLOWED_HOSTS`.
- B) Java: `javax`/`jakarta` · PHP: `SCRIPT_FILENAME` · Django: `--bind` y `ALLOWED_HOSTS` · .NET: `ForwardedHeaders`.
- C) Java: `ForwardedHeaders` · PHP: `javax`/`jakarta` · Django: `SCRIPT_FILENAME` · .NET: `--bind`.
- D) Java: `--bind` · PHP: `ALLOWED_HOSTS` · Django: `SCRIPT_FILENAME` · .NET: `javax`/`jakarta`.

**77.** En el log de Nginx: `connect() failed (111: Connection refused) while connecting to upstream, upstream: "http://172.18.0.4:8000/"`. El contenedor de Django está *Up*. ¿Primera sospecha?

- A) El `server_name` de Nginx no coincide con `ALLOWED_HOSTS` de Django.
- B) Gunicorn escucha en `127.0.0.1` en lugar de `0.0.0.0`.
- C) Falta `collectstatic` y Gunicorn no acepta conexiones hasta que termine.
- D) Django está en modo DEBUG y rechaza las conexiones del proxy.

**78.** Tras montar `ROOT.xml` con `<Environment>`, `/estado` de Java sigue en `[FALTA]` y el log no menciona el descriptor. El volumen es `./java/ROOT.xml:/usr/local/tomcat/conf/ROOT.xml`. ¿Qué pasa?

- A) Falta reiniciar Nginx para que Tomcat vuelva a desplegar la aplicación.
- B) Tomcat no puede leer ficheros montados en modo solo lectura en `conf/`.
- C) El fichero debe llamarse `context.xml` para que Tomcat lo aplique.
- D) Está en `conf/` y no en `conf/Catalina/localhost/`, así que Tomcat no lo lee.

**79.** PHP: el CSS da 200 pero `curl -sI` muestra `Server: nginx`. ¿Es correcto?

- A) No: debería mostrar `Server: php-fpm` porque el CSS es de la app.
- B) No: indica que `try_files` no llega a pasar la petición a FPM.
- C) Sí: los estáticos los sirve Nginx; FPM solo ejecuta `.php`.
- D) Sí, pero solo porque falta `fastcgi_pass` en ese `location`.

**80.** En `/estado` de .NET: `IP cliente: ::ffff:172.18.0.3`. ¿Qué significa el prefijo `::ffff:`?

- A) Es una IPv4 escrita como IPv6: Kestrel escucha en `[::]`.
- B) Que la petición ha llegado cifrada a través de un túnel IPv6.
- C) Que el cliente está en otra red de Docker distinta de la de Nginx.
- D) Que `ForwardedHeaders` está activo y ha reescrito la dirección.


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
