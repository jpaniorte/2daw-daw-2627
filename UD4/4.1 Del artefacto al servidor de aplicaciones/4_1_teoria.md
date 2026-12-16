---
layout: default
title: "Servidores de aplicaciones — Bloque 4.1: Del artefacto al servidor de aplicaciones (Teoría)"
permalink: /servidores-aplicaciones/semana-1/teoria/
---

# Bloque 4.1 — Del artefacto al servidor de aplicaciones

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD4: Implantación de aplicaciones en servidores web

<p><a href="https://gamma.app/docs/41-Del-artefacto-al-servidor-de-aplicaciones-seb4cp243f7rluq" target="_blank" rel="noopener" style="display:inline-block;background:var(--brand);color:#fff;padding:10px 20px;border-radius:8px;font-weight:600;text-decoration:none;">▶ Presentación</a></p>

> En el bloque 3.2.2 pusimos Nginx **delante** de dos backends de juguete (`whoami`). Ahora el backend es de verdad: el equipo de desarrollo te entrega un **artefacto** (un `.war`, una carpeta de PHP, un proyecto Django, una publicación de .NET) y una hoja de requisitos. Tu trabajo **no es programar**: es levantar el servidor de aplicaciones que sabe ejecutarlo, darle la configuración que pide **sin tocar el artefacto**, y conectarlo con el Nginx que ya sabes montar.

Todo se practica en **local con Docker Compose**. En la VM es el mismo `docker-compose.yml`, con el Nginx de la UD3 delante y **sin publicar** el puerto del servidor de aplicaciones a Internet.

## Planificación orientativa

| Sesión | # | Sección |
|--------|---|---------|
| 1 | 1 | El encargo: un artefacto y una hoja de requisitos |
| 1 | 2 | Servidores de aplicaciones: el modelo común |
| 1 | 3 | Tomcat: instalación y estructura |
| 1 | 4 | Aplicaciones web Java: el WAR |
| 2 | 5 | Desplegar en Tomcat |
| 2 | 6 | Configurar Tomcat sin tocar el artefacto |
| 2 | 7 | Seguridad en Tomcat |
| 2 | 8 | Tomcat detrás de Nginx |
| 3 | 9 | PHP: PHP-FPM |
| 3 | 10 | Python: Django + Gunicorn |
| 3 | 11 | .NET: ASP.NET Core + Kestrel |
| 3 | 12 | Las cuatro pilas, cara a cara, y diagnóstico |

## 1. El encargo: un artefacto y una hoja de requisitos

En el restaurante, la **receta empaquetada** llega del obrador central y tú tienes que **contratar al cocinero que sabe prepararla**. Un cocinero de cocina japonesa no sabe hacer paella: cada receta necesita su cocinero. Con el software pasa lo mismo: un `.war` necesita un servidor de aplicaciones Java; un proyecto Django necesita un servidor WSGI.

### 1.1 Desarrollo entrega, sistemas despliega

| Quién | Qué entrega o hace | Ejemplo |
|-------|--------------------|---------|
| Desarrollo | El **artefacto** y la **hoja de requisitos** | `comandas.war` + `REQUISITOS.md` |
| Sistemas (tú) | El **entorno**: servidor de aplicaciones, configuración, proxy, usuarios | Tomcat en Docker, `context.xml`, Nginx |

Recuerda la idea del bloque 2.2: **el mismo artefacto en todos los entornos** (desarrollo, pruebas, producción). Lo que cambia entre entornos —nombres, contraseñas, URL de la base de datos— va **fuera** del artefacto. Si para desplegar tienes que abrir el `.war` y editarlo, algo está mal.

### 1.2 La aplicación de la unidad: «Comandas»

Durante los bloques 4.1 y 4.2 desplegarás **la misma aplicación en cuatro tecnologías**. Todas hacen lo mismo y todas tienen una página **`/estado`** que muestra, en verde o en rojo, si el servidor está bien configurado.

| Versión | Bloque | Qué pide |
|---------|--------|----------|
| **v1** | 4.1 | Servidor de aplicaciones, un parámetro de configuración, estáticos, y saber la IP real y el esquema detrás del proxy |
| **v2** | 4.2 | Lo anterior **más una base de datos** y sesiones que sobrevivan a un reinicio |

Así es la hoja de requisitos de la versión Java v1:

```markdown
# Comandas v1 (Java) — Requisitos de despliegue
- Artefacto: comandas.war (Jakarta EE 10, Servlet 6.0)
- Servidor: Tomcat 10.1 o superior, Java 17
- URL: /comandas
- Configuración (JNDI): comandas/local (String) = nombre del local
- Seguridad: /comandas/admin/* exige el rol «jefe-cocina» (autenticación BASIC)
- Proxy: la aplicación necesita la IP real del cliente y saber si se entró por HTTPS
```

### 1.3 La receta: seis preguntas

Sea cual sea la tecnología, desplegar un artefacto es responder a estas preguntas. Las repetiremos en cada pila:

| # | Pregunta | Ejemplo con Tomcat |
|---|----------|--------------------|
| 1 | ¿Qué servidor de aplicaciones ejecuta este artefacto? | Tomcat 10.1 |
| 2 | ¿Qué imagen de Docker? | `tomcat:10.1-jdk17` |
| 3 | ¿Dónde va el artefacto dentro del contenedor? | `/usr/local/tomcat/webapps/` |
| 4 | ¿Qué configuración va fuera y cómo se la doy? | `conf/Catalina/localhost/comandas.xml`, `tomcat-users.xml` |
| 5 | ¿En qué puerto escucha y con qué protocolo? | 8080, HTTP |
| 6 | ¿Cómo lo conecto con Nginx (estáticos, IP real, HTTPS)? | `proxy_pass` + `RemoteIpValve` |

Las preguntas 1 a 5 son **«levantar un contenedor con lo que mi artefacto necesita»**. La 6 es **«conectarlo con Nginx para que sea accesible»**.

## 2. Servidores de aplicaciones: el modelo común

Repaso del bloque 2.2: el **servidor web** (Nginx) sirve ficheros y reparte peticiones; el **servidor de aplicaciones** **ejecuta código** para generar la respuesta. En el restaurante: la **barra** sirve pan y bebidas; los **cocineros** preparan los platos.

```
Cliente ──HTTPS──▶ Nginx ─────────────▶ Servidor de aplicaciones ──▶ (BD, en 4.2)
                   · TLS                · ejecuta el artefacto
                   · estáticos          · configuración externa
                   · cabeceras X-Forwarded-*
```

### 2.1 Panorama

| Lenguaje | Servidores de aplicaciones | Contrato entre servidor y aplicación |
|----------|----------------------------|--------------------------------------|
| Java | **Tomcat**, Jetty (contenedores de *servlets*); WildFly, GlassFish/Payara, Open Liberty (Jakarta EE completo) | API de *Servlets* (Jakarta EE) |
| PHP | **PHP-FPM**; `mod_php` en Apache; FrankenPHP | FastCGI |
| Python | **Gunicorn**, uWSGI (WSGI); Uvicorn (ASGI, asíncrono) | WSGI / ASGI |
| .NET | **Kestrel** (integrado en ASP.NET Core); IIS en Windows | *Hosting* de ASP.NET Core |
| Node.js | El propio `node` (la app abre su puerto); PM2 para gestionar procesos | — |

**Contenedor de *servlets* frente a servidor Jakarta EE completo:** Tomcat implementa solo la parte web (*Servlets*, JSP, WebSocket). WildFly o Payara implementan además EJB, JMS, transacciones distribuidas… Para la mayoría de aplicaciones web, Tomcat basta, y es el más usado.

En todos los casos hay un **contrato**: la aplicación se escribe contra una interfaz estándar (Servlet, WSGI, FastCGI…) y **cualquier servidor que la implemente** puede ejecutarla. Por eso puedes cambiar Gunicorn por uWSGI sin tocar el código de Django.

## 3. Tomcat: instalación y estructura

### 3.1 Requisitos: la versión de Java y la de Tomcat

| Tomcat | Java mínimo | Paquetes de la API | Servlet |
|--------|-------------|--------------------|---------|
| 9.0 | 8 | **`javax.*`** (Java EE 8) | 4.0 |
| **10.1** | 11 | **`jakarta.*`** (Jakarta EE 10) | 6.0 |
| 11.0 | 17 | `jakarta.*` (Jakarta EE 11) | 6.1 |

> **Aviso importante:** en 2019 Java EE pasó a la Fundación Eclipse como **Jakarta EE** y los paquetes cambiaron de nombre: `javax.servlet` → `jakarta.servlet`. Tomcat 10 o superior **solo** entiende `jakarta`. Una aplicación antigua (`javax`) necesita Tomcat 9 o una migración (§4.4). Es uno de los errores más frecuentes al desplegar.

### 3.2 Formas de instalarlo

| Forma | Comando | Dónde queda |
|-------|---------|-------------|
| Paquete de la distribución | `apt install tomcat10` | Repartido por `/etc/tomcat10`, `/var/lib/tomcat10`… |
| Archivo oficial | Descargar el `.tar.gz` de tomcat.apache.org y descomprimir | Todo bajo una carpeta (`CATALINA_HOME`) |
| **Docker** (lo que usaremos) | `docker run tomcat:10.1-jdk17` | `/usr/local/tomcat` |

La imagen oficial trae Java incluido: la etiqueta dice qué Tomcat y qué JDK (`10.1-jdk17`, `10.1-jre21`…).

```bash
docker run --rm tomcat:10.1-jdk17 bin/version.sh
# Server version: Apache Tomcat/10.1.63
# OS Name:        Linux
# JVM Version:    17.0.21.1+2
```

### 3.3 Estructura de carpetas

```bash
docker run --rm tomcat:10.1-jdk17 ls
# BUILDING.txt  CONTRIBUTING.md  LICENSE  NOTICE  README.md  RELEASE-NOTES  RUNNING.txt
# bin  conf  filtered-KEYS  lib  logs  native-jni-lib  temp  upstream-KEYS
# webapps  webapps.dist  work
```

| Carpeta | Para qué sirve |
|---------|----------------|
| `bin/` | Scripts de arranque y parada (`catalina.sh`, `startup.sh`, `version.sh`) |
| `conf/` | Configuración del servidor |
| `webapps/` | **Aplicaciones desplegadas** (aquí van los `.war`) |
| `lib/` | **Bibliotecas compartidas** por todas las aplicaciones (la API de *Servlets*, el *pool* de conexiones… y, en 4.2, el *driver* JDBC) |
| `logs/` | `catalina.<fecha>.log`, `localhost_access_log.<fecha>.txt`… |
| `work/` | JSP compiladas y ficheros temporales de cada aplicación |
| `temp/` | Temporales de la JVM |

Los ficheros de `conf/`:

| Fichero | Qué configura |
|---------|---------------|
| `server.xml` | El servidor: puertos, conectores, *hosts*, válvulas globales |
| `tomcat-users.xml` | Usuarios y roles (para el *realm* por defecto) |
| `web.xml` | Valores por defecto para **todas** las aplicaciones (tipos MIME, *servlet* por defecto…) |
| `context.xml` | Valores por defecto del contexto de **todas** las aplicaciones |
| `logging.properties` | Qué se registra y dónde |
| `catalina.properties` | Propiedades del servidor y del cargador de clases |

En `lib/` ves las bibliotecas que Tomcat comparte con las aplicaciones:

```bash
docker run --rm tomcat:10.1-jdk17 ls lib | head
# annotations-api.jar  catalina-ant.jar  catalina-ha.jar  ...  servlet-api.jar  tomcat-dbcp.jar  tomcat-jdbc.jar ...
```

### 3.4 Componentes y `server.xml`

Tomcat se organiza como un árbol de componentes, y `server.xml` lo describe tal cual:

```
Server (puerto 8005: apagado)
└── Service "Catalina"
    ├── Connector  HTTP/1.1  :8080      ← por donde entran las peticiones
    ├── Connector  AJP/1.3   :8009      ← (comentado: desactivado)
    └── Engine "Catalina"               ← procesa las peticiones
        └── Host "localhost" (appBase="webapps")   ← un host virtual
            ├── Context /comandas       ← una aplicación
            └── Context /manager
```

| Componente | Qué es | Analogía |
|------------|--------|----------|
| *Server* | La instancia de Tomcat entera | El restaurante |
| *Service* | Agrupa conectores y un motor | El turno de cocina |
| *Connector* | Escucha en un puerto y un protocolo | La puerta por la que entran las comandas |
| *Engine* | Procesa las peticiones y las reparte a los *hosts* | El jefe de cocina |
| *Host* | Un host virtual (como `server_name` en Nginx) | Una marca del local |
| *Context* | **Una aplicación web** | Una receta concreta |

```bash
docker run --rm tomcat:10.1-jdk17 grep -nE "<Server port|<Connector|<Engine|<Host" conf/server.xml
# 22:<Server port="8005" shutdown="SHUTDOWN">
# 70:    <Connector port="8080" protocol="HTTP/1.1"
# ...
# 123:    <Engine name="Catalina" defaultHost="localhost">
# 143:      <Host name="localhost"  appBase="webapps"
```

### 3.5 Puertos

| Puerto | Uso | Estado por defecto |
|--------|-----|--------------------|
| **8080** | Conector HTTP | Activo |
| **8005** | Apagado: quien envíe `SHUTDOWN` a este puerto **desde la máquina local** apaga Tomcat | Activo, solo en `localhost` |
| 8443 | Conector HTTPS | Comentado |
| 8009 | Conector **AJP** (protocolo binario para Apache `mod_jk`/`mod_proxy_ajp`) | **Comentado**; si se activa, solo escucha en `::1` |

El AJP viene desactivado desde la vulnerabilidad **Ghostcat** (CVE-2020-1938), que permitía leer ficheros de las aplicaciones a través de un AJP expuesto. Con Nginx no lo necesitamos: hablamos HTTP.

### 3.6 Trampas de la imagen Docker

```bash
docker run -d --name tomcat -p 8080:8080 tomcat:10.1-jdk17
curl -s -o /dev/null -w "%{http_code}\n" localhost:8080/
# 404
docker exec tomcat ls webapps webapps.dist
# webapps:
#
# webapps.dist:
# ROOT  docs  examples  host-manager  manager
```

- **`webapps/` está vacía** a propósito: las aplicaciones de ejemplo y el Manager están en `webapps.dist/`. Por eso `/` da **404**: no es que Tomcat no funcione, es que no hay nada desplegado.
- **Se ejecuta como `root`** (`docker exec tomcat id` → `uid=0(root)`). En producción conviene una imagen propia con `USER` (§7.5).

## 4. Aplicaciones web Java: el WAR

### 4.1 Estructura

Un **WAR** (*Web Application Archive*) es un ZIP con una estructura fija:

```bash
jar tf comandas.war
# META-INF/MANIFEST.MF
# WEB-INF/
# WEB-INF/web.xml              ← descriptor de despliegue
# WEB-INF/classes/Estado.class ← código compilado de la aplicación
# WEB-INF/lib/                 ← bibliotecas propias de la aplicación (.jar)
# admin/index.html
# static/estilo.css            ← recursos públicos
```

| Parte | Qué contiene | ¿Accesible por URL? |
|-------|--------------|---------------------|
| Raíz del WAR | HTML, CSS, JS, imágenes, JSP | Sí |
| `WEB-INF/` | Código, bibliotecas, configuración | **No**: Tomcat nunca lo sirve |
| `WEB-INF/web.xml` | **Descriptor de despliegue** | No |
| `WEB-INF/classes/` | Las clases compiladas de la aplicación | No |
| `WEB-INF/lib/` | Los `.jar` que usa **solo esta** aplicación | No |
| `META-INF/context.xml` | (Opcional) configuración del contexto que propone el desarrollador | No |

**`WEB-INF/lib/` frente a `lib/` de Tomcat:** lo que va en el WAR es de la aplicación; lo que va en `lib/` es **del servidor** y lo comparten todas. El *driver* de la base de datos va en `lib/` (lo verás en 4.2) porque lo usa el *pool* de conexiones de Tomcat, no la aplicación.

### 4.2 Componentes web y el descriptor de despliegue

| Componente | Qué hace | Ejemplo |
|------------|----------|---------|
| ***Servlet*** | Una clase Java que recibe una petición y genera la respuesta | `/estado` |
| **JSP** | Una página HTML con código Java incrustado; Tomcat la compila a *servlet* (en `work/`) | `platos.jsp` |
| **Filtro** | Se ejecuta antes y después de los *servlets* (autenticación, compresión, logs) | Un filtro que añade cabeceras |
| ***Listener*** | Reacciona a eventos (arranque de la aplicación, creación de sesiones) | Inicializar una caché |

El **descriptor de despliegue** (`WEB-INF/web.xml`) es el fichero donde el desarrollador **declara** cómo se despliega su aplicación: *servlets*, filtros, páginas de error y **seguridad**. Hoy muchas cosas se declaran con anotaciones en el código (`@WebServlet("/estado")`), pero la seguridad suele quedarse en `web.xml`:

```xml
<web-app xmlns="https://jakarta.ee/xml/ns/jakartaee" version="6.0">
  <display-name>Comandas</display-name>
  <security-constraint>
    <web-resource-collection>
      <web-resource-name>Zona de cocina</web-resource-name>
      <url-pattern>/admin/*</url-pattern>
    </web-resource-collection>
    <auth-constraint><role-name>jefe-cocina</role-name></auth-constraint>
  </security-constraint>
  <login-config><auth-method>BASIC</auth-method><realm-name>Comandas</realm-name></login-config>
  <security-role><role-name>jefe-cocina</role-name></security-role>
</web-app>
```

Fíjate en el reparto: el desarrollador dice «`/admin` exige el rol `jefe-cocina`», pero **no** dice qué usuarios lo tienen. Eso lo decides tú en el servidor (§7).

### 4.3 WAR frente a JAR ejecutable

| | **WAR** | **JAR ejecutable** (Spring Boot) |
|---|---|---|
| Servidor | Externo: Tomcat instalado aparte | **Embebido**: Tomcat va dentro del JAR |
| Arranque | Se copia a `webapps/` | `java -jar app.jar` |
| Varias aplicaciones en un servidor | Sí | No: una aplicación, un proceso |
| Configuración del servidor | `conf/` de Tomcat | `application.properties` y variables de entorno |
| Lo que estudias en este bloque | Todo | El patrón de Django y .NET (§10, §11) |

Con Docker, el JAR ejecutable se ha vuelto muy habitual. Pero el WAR sigue siendo el formato de muchas aplicaciones empresariales, y es el que pide el currículo.

### 4.4 La trampa `javax` / `jakarta`

Desplegamos en Tomcat 10.1 una aplicación antigua compilada con `javax.servlet`:

```bash
docker cp legacy.war tomcat:/usr/local/tomcat/webapps/
docker logs tomcat 2>&1 | grep legacy
# ... Deploying web application archive [/usr/local/tomcat/webapps/legacy.war]
# ... Deployment of web application archive [/usr/local/tomcat/webapps/legacy.war] has finished in [14] ms
curl -s -o /dev/null -w "%{http_code}\n" localhost:8080/legacy/hola
# 404
```

**El log dice que todo ha ido bien, pero la aplicación da 404.** Tomcat 10 busca clases anotadas con `jakarta.servlet.annotation.WebServlet`; las de `javax` las ignora en silencio. Soluciones:

1. Usar **Tomcat 9** (`tomcat:9.0-jdk17`).
2. Pedir a desarrollo que **migre** la aplicación a `jakarta`.
3. Dejar que **Tomcat la convierta**: si copias el WAR en `webapps-javaee/` (en lugar de `webapps/`), Tomcat lo migra automáticamente y lo despliega en `webapps/`:

```bash
docker exec tomcat mkdir -p webapps-javaee
docker cp legacy.war tomcat:/usr/local/tomcat/webapps-javaee/
docker logs tomcat 2>&1 | grep -i migration
# ... Migration.execute Performing migration from source [.../webapps-javaee/legacy.war] ...
# ... Migration.execute Migration completed successfully in [68] milliseconds
curl -s localhost:8080/legacy/hola
# hola
```

## 5. Desplegar en Tomcat

### 5.1 Copiar el WAR en `webapps/`

Con `autoDeploy="true"` (el valor por defecto en `<Host>`), Tomcat vigila `webapps/` y despliega todo lo que aparezca:

```bash
docker cp comandas.war tomcat:/usr/local/tomcat/webapps/
docker exec tomcat ls webapps
# comandas  comandas.war          ← Tomcat lo ha descomprimido
curl -s localhost:8080/comandas/estado
# Servidor: Apache Tomcat/10.1.63
# Java: 17.0.21.1
# Contexto: /comandas
# comandas/local: FALTA (NameNotFoundException)    ← requisito sin cumplir (§6)
# IP cliente: 192.168.65.1
# Esquema: http  secure=false
```

**La ruta de contexto la decide el nombre del fichero:**

| Fichero | URL |
|---------|-----|
| `comandas.war` | `/comandas/` |
| `ROOT.war` | `/` (la raíz) |
| `tienda#v2.war` | `/tienda/v2/` (el `#` es una barra) |

Si pides `/comandas` sin la barra final, Tomcat responde `302` con `Location: /comandas/`.

Para **retirar** una aplicación basta con borrar el `.war`: Tomcat elimina también la carpeta descomprimida.

### 5.2 Formas de llevar el WAR al contenedor

| Forma | Cómo | Cuándo |
|-------|------|--------|
| `docker cp` | `docker cp comandas.war tomcat:/usr/local/tomcat/webapps/` | Pruebas rápidas; se pierde al recrear el contenedor |
| Volumen | `volumes: ["./webapps:/usr/local/tomcat/webapps"]` | Desarrollo y prácticas |
| **Imagen propia** | `FROM tomcat:10.1-jdk17` + `COPY comandas.war /usr/local/tomcat/webapps/` | **Producción y CI/CD** (UD5): la imagen *es* el artefacto final |

### 5.3 La aplicación Manager

El **Manager** es una aplicación web que viene con Tomcat para desplegar, parar y retirar aplicaciones sin acceder a los ficheros. En la imagen Docker hay que copiarla primero:

```bash
docker exec tomcat cp -r webapps.dist/manager webapps/
```

Exige un usuario con alguno de estos roles en `tomcat-users.xml`:

| Rol | Da acceso a |
|-----|-------------|
| `manager-gui` | La interfaz HTML (`/manager/html`) |
| `manager-script` | La interfaz de texto (`/manager/text/...`), pensada para scripts y CI |
| `manager-jmx` | La interfaz JMX |
| `manager-status` | Solo la página de estado |

```xml
<!-- conf/tomcat-users.xml -->
<tomcat-users xmlns="http://tomcat.apache.org/xml" version="1.0">
  <role rolename="manager-gui"/>
  <role rolename="manager-script"/>
  <user username="admin"      password="S3creta!"   roles="manager-gui"/>
  <user username="despliegue" password="Otra!Clave" roles="manager-script"/>
</tomcat-users>
```

> No des `manager-gui` y `manager-script` al mismo usuario: la interfaz HTML está protegida contra CSRF y la de texto no.

**Trampa:** aun con el usuario bien puesto, desde fuera del contenedor el Manager responde **403**:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -u 'admin:S3creta!' localhost:8080/manager/html
# 403
docker exec tomcat curl -s -o /dev/null -w "%{http_code}\n" -u 'admin:S3creta!' localhost:8080/manager/html
# 200
```

El Manager trae su propio `META-INF/context.xml` con una válvula que **solo admite conexiones desde la propia máquina**:

```xml
<Valve className="org.apache.catalina.valves.RemoteCIDRValve"
       allow="127.0.0.0/8,::1/128" />
```

Desde el host, la petición llega al contenedor con la IP de la red de Docker, no con `127.0.0.1`. **No abras la válvula:** usa la interfaz de texto desde dentro, o un **túnel SSH** cuando Tomcat esté en la VM (`ssh -L 8080:localhost:8080 daw`, lo verás a fondo en 4.3).

Desplegar con la interfaz de texto (lo que haría un pipeline):

```bash
curl -u 'despliegue:Otra!Clave' -T comandas.war \
  "http://localhost:8080/manager/text/deploy?path=/comandas&update=true"
# OK - Deployed application at context path [/comandas]
curl -u 'despliegue:Otra!Clave' http://localhost:8080/manager/text/list
# OK - Listed applications for virtual host [localhost]
# /comandas:running:0:comandas
# /manager:running:0:manager
```

### 5.4 Logs

| Log | Qué contiene | En Docker |
|-----|--------------|-----------|
| `catalina.out` / `catalina.<fecha>.log` | Arranque, despliegues, errores de las aplicaciones | `docker logs tomcat` (va a la salida estándar) |
| `localhost_access_log.<fecha>.txt` | Una línea por petición (como el `access.log` de Nginx) | `logs/` dentro del contenedor |
| `manager.<fecha>.log` | Operaciones del Manager | `logs/` |

```bash
docker logs tomcat 2>&1 | grep -E "SEVERE|WARNING"     # errores y avisos
docker exec tomcat ls logs
# catalina.2026-12-16.log  localhost_access_log.2026-12-16.txt  manager.2026-12-16.log
```

Un despliegue fallido aparece como `SEVERE` con la excepción (una clase que falta, un `web.xml` mal formado…). Un despliegue que **no falla pero no funciona** (el caso `javax`) no deja rastro: por eso existe `/estado`.

## 6. Configurar Tomcat sin tocar el artefacto

### 6.1 El fichero de contexto

La configuración de **una** aplicación (su *Context*) puede estar en dos sitios:

| Dónde | Quién lo escribe | Prioridad |
|-------|------------------|-----------|
| `META-INF/context.xml` dentro del WAR | Desarrollo (valores por defecto) | Menor |
| **`conf/Catalina/localhost/<app>.xml`** | **Sistemas** | **Mayor**: si existe, se usa este |

La ruta sigue el árbol de componentes: `conf/<Engine>/<Host>/<contexto>.xml`. Para `comandas.war` en el host `localhost`, el fichero es `conf/Catalina/localhost/comandas.xml`.

El requisito `comandas/local` de la hoja se cumple con una entrada `<Environment>`, que la aplicación lee por JNDI:

```xml
<!-- conf/Catalina/localhost/comandas.xml -->
<Context>
  <Environment name="comandas/local" value="Bar Paco"
               type="java.lang.String" override="false"/>
</Context>
```

En cuanto el fichero aparece, Tomcat **vuelve a desplegar** la aplicación con la nueva configuración:

```bash
docker logs tomcat 2>&1 | grep -E "Undeploying|descriptor"
# ... HostConfig.undeploy Undeploying context [/comandas]
# ... HostConfig.deployDescriptor Deploying deployment descriptor [/usr/local/tomcat/conf/Catalina/localhost/comandas.xml]
curl -s localhost:8080/comandas/estado | grep local
# comandas/local: Bar Paco
```

`override="false"` impide que la aplicación sobrescriba este valor desde su `web.xml`.

### 6.2 Variables de entorno en la configuración de Tomcat

Las contraseñas no deberían escribirse en un XML. Tomcat puede sustituir `${VARIABLE}` por variables de entorno si se activa esta opción de la JVM:

```yaml
# docker-compose.yml (extracto)
environment:
  DB_USER: comandas
  JAVA_OPTS: "-Dorg.apache.tomcat.util.digester.PROPERTY_SOURCE=org.apache.tomcat.util.digester.EnvironmentPropertySource"
```

```xml
<Environment name="comandas/usuario" value="${DB_USER}" type="java.lang.String"/>
```

Lo usarás en 4.2 para la contraseña de la base de datos. Por la misma vía (`JAVA_OPTS` o `CATALINA_OPTS`) se ajusta la memoria de la JVM: `-Xms256m -Xmx512m`.

### 6.3 Montarlo en Docker Compose

```yaml
services:
  tomcat:
    image: tomcat:10.1-jdk17
    volumes:
      - ./webapps:/usr/local/tomcat/webapps
      - ./conf/Catalina/localhost/comandas.xml:/usr/local/tomcat/conf/Catalina/localhost/comandas.xml:ro
      - ./conf/tomcat-users.xml:/usr/local/tomcat/conf/tomcat-users.xml:ro
```

El WAR no se ha tocado: toda la configuración entra desde fuera.

## 7. Seguridad en Tomcat

### 7.1 *Realms*: de dónde salen los usuarios

Un ***realm*** (dominio de seguridad) es la «base de datos» de usuarios, contraseñas y roles que Tomcat consulta para autenticar. Se declara en `server.xml` y puede cambiarse **sin tocar la aplicación**:

| *Realm* | Usuarios en… | Cuándo |
|---------|--------------|--------|
| `UserDatabaseRealm` | `conf/tomcat-users.xml` | Por defecto; pocos usuarios |
| `DataSourceRealm` | Tablas de una base de datos | Los usuarios ya están en la BD de la aplicación |
| `JNDIRealm` | Un directorio **LDAP** | Autenticación centralizada de la empresa (4.3) |
| `LockOutRealm` | (Envuelve a otro) | Bloquea un usuario tras varios fallos seguidos |

La configuración por defecto ya combina los dos primeros conceptos:

```xml
<Realm className="org.apache.catalina.realm.LockOutRealm">
  <Realm className="org.apache.catalina.realm.UserDatabaseRealm" resourceName="UserDatabase"/>
</Realm>
```

### 7.2 Roles y `security-constraint`

El desarrollador declaró en `web.xml` que `/admin/*` exige el rol `jefe-cocina` (§4.2). Tú creas los usuarios:

```xml
<!-- conf/tomcat-users.xml -->
<role rolename="jefe-cocina"/>
<user username="ana"  password="ana123"  roles="jefe-cocina"/>
<user username="luis" password="luis123" roles="camarero"/>
```

```bash
curl -s -o /dev/null -w "%{http_code}\n" localhost:8080/comandas/admin/
# 401                                     ← sin credenciales
curl -s -o /dev/null -w "%{http_code}\n" -u ana:xx localhost:8080/comandas/admin/
# 401                                     ← contraseña incorrecta
curl -s -o /dev/null -w "%{http_code}\n" -u luis:luis123 localhost:8080/comandas/admin/
# 403                                     ← autenticado, pero sin el rol
curl -s -o /dev/null -w "%{http_code}\n" -u ana:ana123 localhost:8080/comandas/admin/
# 200
```

**401 frente a 403**, como en el bloque 3.2.1: 401 es «no sé quién eres»; 403 es «sé quién eres y no puedes pasar».

Tomcat 10.1 vigila `tomcat-users.xml` y lo **recarga solo** al cambiar:

```
INFO ... MemoryUserDatabase.backgroundProcess Reloading memory user database [UserDatabase] from updated source [file:/usr/local/tomcat/conf/tomcat-users.xml]
```

> Las contraseñas de `tomcat-users.xml` están en claro. Tomcat permite guardarlas cifradas con un `CredentialHandler` (y el script `bin/digest.sh`), pero para algo serio lo correcto es un *realm* LDAP (4.3).

### 7.3 Válvulas: filtros de peticiones

Una **válvula** (*Valve*) es un componente que intercepta **todas** las peticiones de un *Engine*, un *Host* o un *Context* antes de que lleguen a la aplicación. Es como un filtro, pero del servidor, no de la aplicación.

| Válvula | Qué hace | Ejemplo |
|---------|----------|---------|
| `RemoteAddrValve` | Permite o deniega por IP (expresión regular) | `allow="127\.\d+\.\d+\.\d+"` |
| `RemoteCIDRValve` | Igual, con notación CIDR | El Manager: `allow="127.0.0.0/8,::1/128"` |
| `AccessLogValve` | Escribe el log de acceso | Viene activa en `server.xml` |
| `RemoteIpValve` | Toma la IP y el esquema de `X-Forwarded-*` | Detrás de Nginx (§8) |
| `ErrorReportValve` | Genera las páginas de error | `showServerInfo="false"` oculta la versión |

### 7.4 HTTPS: ¿en Tomcat o en Nginx?

Tomcat puede servir HTTPS con un conector en el 8443 y un **almacén de claves** (*keystore*):

```bash
keytool -genkeypair -alias tomcat -keyalg RSA -keysize 2048 \
        -keystore conf/comandas.p12 -storetype PKCS12 -validity 365
```

```xml
<Connector port="8443" protocol="org.apache.coyote.http11.Http11NioProtocol"
           SSLEnabled="true" maxThreads="150">
  <SSLHostConfig>
    <Certificate certificateKeystoreFile="conf/comandas.p12"
                 certificateKeystorePassword="${KEYSTORE_PASS}" type="RSA"/>
  </SSLHostConfig>
</Connector>
```

| | TLS en Tomcat | **TLS en Nginx** (terminación en el proxy, 3.2.2) |
|---|---|---|
| Certificados | En un *keystore* de Java | Los PEM de Let's Encrypt que ya tienes |
| Renovación | Hay que convertir y recargar | Certbot lo hace solo |
| Varias aplicaciones | Un certificado por servidor | Un solo punto para todas |
| Cuándo | Tomcat expuesto directamente, o cifrado también en la red interna | **Lo habitual**, y lo que haremos |

### 7.5 Lista de bastionado

- **El Manager no se expone**: o no se despliega en producción, o solo se usa por túnel SSH.
- **Sin aplicaciones de ejemplo** (`examples`, `docs`): la imagen Docker ya no las despliega; no las copies de `webapps.dist/`.
- **No ejecutar como `root`**: imagen propia con un usuario sin privilegios:

  ```dockerfile
  FROM tomcat:10.1-jdk17
  RUN useradd -r -u 1001 tomcat && chown -R tomcat /usr/local/tomcat
  USER tomcat
  COPY --chown=tomcat comandas.war /usr/local/tomcat/webapps/
  ```
- **No publicar el 8080** a Internet: solo Nginx habla con Tomcat, por la red interna de Docker.
- **AJP desactivado** (ya viene así) y puerto de apagado solo en local (o `port="-1"` para desactivarlo).
- **No mostrar la versión** en las páginas de error (`ErrorReportValve` con `showServerInfo="false"`).

## 8. Tomcat detrás de Nginx

La parte de Nginx ya la conoces (3.2.2). Solo cambia el destino:

```nginx
server {
    listen 80;
    location / {
        proxy_pass http://tomcat:8080;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```yaml
services:
  tomcat:
    image: tomcat:10.1-jdk17
    # sin "ports": Tomcat solo es accesible desde la red interna
    volumes: [...]
  nginx:
    image: nginx:1.30
    ports: ["80:80"]
    volumes: ["./nginx.conf:/etc/nginx/conf.d/default.conf:ro"]
```

### 8.1 La IP real y el esquema: `RemoteIpValve`

Nginx envía las cabeceras, pero **Tomcat no las usa si nadie se lo dice**:

```bash
curl -s localhost/comandas/estado | tail -2
# IP cliente: 172.18.0.3          ← la IP del contenedor de Nginx, no la del cliente
# Esquema: http  secure=false
```

Esto rompe los logs, el control de acceso por IP y las redirecciones (la aplicación cree que todo llega por HTTP y genera enlaces `http://`). La solución es una válvula en el contexto:

```xml
<!-- conf/Catalina/localhost/comandas.xml -->
<Context>
  <Environment name="comandas/local" value="Bar Paco" type="java.lang.String" override="false"/>
  <Valve className="org.apache.catalina.valves.RemoteIpValve"/>
</Context>
```

```bash
curl -s localhost/comandas/estado | tail -2
# IP cliente: 192.168.65.1        ← el cliente real (aquí, el host de Docker Desktop)
# Esquema: http  secure=false
```

Cuando Nginx termine TLS y mande `X-Forwarded-Proto: https`, Tomcat lo verá así:

```
# IP cliente: 203.0.113.7
# Esquema: https  secure=true
```

**¿Y si un cliente envía un `X-Forwarded-For` falso?** `RemoteIpValve` solo hace caso a las cabeceras que llegan **desde un proxy de confianza** (`internalProxies`). Por defecto confía en las redes privadas (10.x, 172.16–31.x, 192.168.x, 127.x), que es donde vive Nginx en Docker. Si las cabeceras llegan desde otra IP, las ignora. Y Nginx **sobrescribe** `X-Forwarded-Proto` con `$scheme`, así que el cliente tampoco puede falsearlo a través del proxy.

### 8.2 Estáticos

Los estáticos de Java están **dentro del WAR**, así que Nginx no los tiene. Opciones:

| Opción | Cómo | Comentario |
|--------|------|------------|
| Que los sirva Tomcat | `proxy_pass` de todo | Lo más simple; Tomcat sirve estáticos con soltura |
| Que Nginx los guarde en caché | `proxy_cache` y `expires` en `location /comandas/static/` (3.2.2) | Tomcat los sirve una vez y Nginx los repite |
| Extraerlos a un volumen | Copiar la carpeta `static/` del WAR desplegado a un volumen que monta Nginx | Más trabajo; solo si hay mucho tráfico |

### 8.3 La aplicación en la raíz

Si la aplicación debe responder en `https://app.<alumno>.me/` y no en `/comandas/`, lo limpio es **renombrar el artefacto a `ROOT.war`** (en el `COPY` del Dockerfile o en el volumen). Reescribir la ruta en Nginx (`proxy_pass http://tomcat:8080/comandas/;`) también funciona, pero las cookies de sesión y las redirecciones de la aplicación siguen llevando `/comandas` y hay que corregirlas (`proxy_cookie_path`, `proxy_redirect`).

### 8.4 502

Si Tomcat está parado o todavía arrancando, Nginx responde **502** y lo deja escrito en su log:

```
connect() failed (113: No route to host) while connecting to upstream ... upstream: "http://172.18.0.2:8080/comandas/estado"
```

Tomcat tarda unos segundos en arrancar y en desplegar: un 502 justo después de `docker compose up` suele ser solo eso. En 4.2 lo resolveremos con `healthcheck`.

## 9. PHP: PHP-FPM

### 9.1 El artefacto

PHP **no se compila**: el artefacto es el **código fuente**, normalmente con la carpeta `vendor/` (las dependencias instaladas con Composer) y una carpeta `public/` que es la única que debe ser accesible por web.

```
comandas-php/
├── public/            ← raíz web: index.php, static/
│   ├── index.php
│   └── static/estilo.css
├── src/               ← código que NO debe ser accesible por URL
├── vendor/            ← dependencias (composer install --no-dev)
└── REQUISITOS.md
```

### 9.2 El servidor: PHP-FPM

**PHP-FPM** (*FastCGI Process Manager*) es un proceso maestro que mantiene un ***pool*** de procesos PHP preparados. Nginx le pasa cada petición a un proceso libre.

| Pregunta | Respuesta |
|----------|-----------|
| Imagen | `php:8.3-fpm` |
| Dónde va el artefacto | `/var/www/html` |
| Puerto y protocolo | **9000, FastCGI** (no HTTP) |
| Configuración | `php.ini`, el *pool* (`php-fpm.d/www.conf`) y variables de entorno |

```bash
docker run --rm php:8.3-fpm cat /usr/local/etc/php-fpm.d/zz-docker.conf
# [global]
# daemonize = no
# [www]
# listen = 9000
docker run --rm php:8.3-fpm grep -E "^(user|group|pm|pm\.max_children)" /usr/local/etc/php-fpm.d/www.conf
# user = www-data
# group = www-data
# pm = dynamic
# pm.max_children = 5        ← como máximo 5 peticiones PHP a la vez
```

El proceso maestro corre como `root`, pero las peticiones las atienden los procesos hijos con el usuario `www-data`.

**PHP-FPM no habla HTTP:**

```bash
docker run --rm --network <red> curlimages/curl:8.11.1 -sS http://php:9000/
# curl: (56) Recv failure: Connection reset by peer
```

No se le puede hacer `curl` ni poner un `proxy_pass`: hace falta un servidor web que hable **FastCGI**.

### 9.3 Configuración fuera del artefacto

**`php.ini`: la imagen no trae ninguno.** PHP funciona con los valores internos, que están pensados para desarrollo:

```bash
docker run --rm php:8.3-fpm php -r 'echo php_ini_loaded_file() ?: "(sin php.ini)", PHP_EOL;
  echo ini_get("display_errors"), " | ", ini_get("upload_max_filesize"), " | ", ini_get("memory_limit"), PHP_EOL;'
# (sin php.ini)
# 1 | 2M | 128M
```

`display_errors = 1` muestra los errores (rutas, consultas SQL…) **al visitante**. La imagen trae dos plantillas; en producción se usa la de producción:

```dockerfile
FROM php:8.3-fpm
RUN cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
```

…o se monta un fichero propio en `/usr/local/etc/php/conf.d/comandas.ini` con solo lo que cambia (`upload_max_filesize = 20M`, `memory_limit = 256M`).

**Variables de entorno:** la imagen oficial configura `clear_env = no`, así que las variables del contenedor llegan a PHP (`getenv('COMANDAS_LOCAL')`).

**Extensiones:** la imagen trae pocas. Se añaden con el script de la imagen: `RUN docker-php-ext-install pdo_mysql` (la necesitarás en 4.2).

### 9.4 Conectarlo con Nginx: FastCGI

```nginx
server {
    listen 80;
    root /var/www/html/public;
    index index.php;

    location / {
        try_files $uri $uri/ /index.php?$query_string;   # estático si existe; si no, PHP
    }
    location ~ \.php$ {
        fastcgi_pass php:9000;                            # FastCGI, no proxy_pass
        include fastcgi_params;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    }
}
```

```yaml
services:
  php:
    image: php:8.3-fpm
    environment:
      COMANDAS_LOCAL: "Bar Paco"
    volumes: ["./comandas-php:/var/www/html"]
  nginx:
    image: nginx:1.30
    ports: ["80:80"]
    volumes:
      - ./comandas-php:/var/www/html:ro          # ¡el mismo código!
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
```

**Los estáticos los sirve Nginx**, porque PHP-FPM no sabe servirlos. Por eso **los dos contenedores montan el mismo código** en la misma ruta: Nginx sirve `static/estilo.css` y pasa `index.php` a FPM, que lo busca en **su** sistema de ficheros.

```bash
curl -sI localhost/static/estilo.css | grep -E "^HTTP|^Server"
# HTTP/1.1 200 OK
# Server: nginx/1.30.9          ← lo ha servido Nginx
curl -s localhost/
# Servidor: nginx/1.30.9 / fpm-fcgi
# PHP: 8.3.37
# COMANDAS_LOCAL: Bar Paco
# IP cliente (REMOTE_ADDR): 192.168.65.1
# HTTPS: off
```

**El error más típico:** `File not found.` con un 404. Pasa si falta la línea `SCRIPT_FILENAME` (no viene en `fastcgi_params`) o si la ruta del `root` de Nginx **no existe en el contenedor de PHP**. FPM recibe una ruta y no encuentra el fichero.

**La IP real, gratis:** por FastCGI, Nginx pasa `REMOTE_ADDR` con la IP del cliente (está en `fastcgi_params`), y `HTTPS=on` cuando la conexión es cifrada. PHP no necesita ninguna configuración de proxy.

## 10. Python: Django + Gunicorn

### 10.1 El artefacto

Un proyecto Django es **código fuente** más la lista de dependencias (`requirements.txt`). En la práctica, el artefacto que se despliega suele ser **la imagen Docker** construida con ese código.

```
comandas-django/
├── manage.py
├── comandas/          ← el proyecto: settings.py, urls.py, wsgi.py
├── cocina/            ← una app: views.py, static/, templates/
├── requirements.txt   ← Django, gunicorn...
└── REQUISITOS.md
```

### 10.2 El servidor: Gunicorn (WSGI)

**WSGI** es el contrato entre servidores y aplicaciones web de Python: el servidor llama a la función `application` del fichero `comandas/wsgi.py`. **Gunicorn** es el servidor WSGI más usado: un proceso maestro y varios ***workers***.

> `python manage.py runserver` es el servidor de **desarrollo** de Django: un solo proceso, sin seguridad, recarga el código al cambiar. **Nunca** en producción.

| Pregunta | Respuesta |
|----------|-----------|
| Imagen | `python:3.12-slim` + `pip install -r requirements.txt` (con `gunicorn` dentro) |
| Dónde va el artefacto | Donde diga el Dockerfile (`/app`) |
| Puerto y protocolo | **8000, HTTP** |
| Configuración | **Variables de entorno** que lee `settings.py` |

**Trampa:** por defecto, Gunicorn solo escucha en `127.0.0.1`:

```bash
docker run --rm comandas-django gunicorn comandas.wsgi
# [INFO] Starting gunicorn 23.0.0
# [INFO] Listening at: http://127.0.0.1:8000 (9)
```

Dentro de un contenedor, `127.0.0.1` es **el propio contenedor**: Nginx no puede llegar y responde **502** (`connect() failed (111: Connection refused)`). Hay que escuchar en todas las interfaces:

```bash
gunicorn comandas.wsgi --bind 0.0.0.0:8000 --workers 3
# [INFO] Listening at: http://0.0.0.0:8000 (8)
```

Número de *workers* recomendado: `2 × núcleos + 1`.

### 10.3 Configuración fuera del artefacto

`settings.py` es código, así que no se edita al desplegar: debe **leer** lo que cambia de las variables de entorno.

```python
# comandas/settings.py (extracto: lo escribe desarrollo)
import os
SECRET_KEY    = os.environ["DJANGO_SECRET_KEY"]
DEBUG         = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
STATIC_ROOT   = "/app/staticfiles"
```

| Variable | Para qué | Si falla |
|----------|----------|----------|
| `DJANGO_SECRET_KEY` | Firma de sesiones y *tokens* | Si se filtra, se pueden falsificar sesiones |
| `DJANGO_DEBUG` | Modo depuración | `1` en producción enseña el código y la configuración en cada error |
| `DJANGO_ALLOWED_HOSTS` | Nombres de dominio que acepta | Un `Host` que no está en la lista → **400 Bad Request** |

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "Host: app.ejemplo.me" localhost/estado/
# 400
```

### 10.4 Estáticos: `collectstatic`

Detrás de Gunicorn, Django **no sirve los estáticos** (ni con `DEBUG=True`: eso solo lo hace `runserver`, el servidor de desarrollo):

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://django:8000/static/cocina/estilo.css
# 404
```

Los estáticos están repartidos por las carpetas `static/` de cada app (y del panel de administración). `collectstatic` los **reúne** en `STATIC_ROOT`, y Nginx los sirve desde ahí mediante un volumen compartido:

```yaml
services:
  django:
    image: comandas-django
    command: sh -c "python manage.py collectstatic --noinput && gunicorn comandas.wsgi --bind 0.0.0.0:8000 --workers 3"
    environment:
      DJANGO_SECRET_KEY: "cámbiame"
      DJANGO_ALLOWED_HOSTS: "localhost,app.alumno.me"
      COMANDAS_LOCAL: "Bar Paco"
    volumes: ["estaticos:/app/staticfiles"]
  nginx:
    image: nginx:1.30
    ports: ["80:80"]
    volumes:
      - estaticos:/srv/static:ro
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
volumes:
  estaticos:
```

```
# docker compose logs django
128 static files copied to '/app/staticfiles'.
```

```nginx
server {
    listen 80;
    location /static/ {
        alias /srv/static/;               # estáticos: Nginx
    }
    location / {
        proxy_pass http://django:8000;    # lo demás: Gunicorn
        proxy_set_header Host              $host;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 10.5 Detrás del proxy

```bash
curl -s localhost/estado/
# Servidor: gunicorn/23.0.0
# Python: 3.12.16 Django: 5.2.20
# COMANDAS_LOCAL: Bar Paco
# IP cliente (REMOTE_ADDR): 172.18.0.2      ← Nginx
# X-Forwarded-For: 192.168.65.1             ← el cliente real, en la cabecera
# Esquema: http  secure=False
```

- **El esquema (HTTPS):** se le dice a Django qué cabecera indica HTTPS. Si no, al poner TLS en Nginx la aplicación creerá que todo es HTTP (redirecciones infinitas, cookies `Secure` que no se envían):

  ```python
  SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
  CSRF_TRUSTED_ORIGINS = ["https://app.alumno.me"]      # formularios por HTTPS
  ```

  Con eso, una petición con `X-Forwarded-Proto: https` da `Esquema: https  secure=True`.

- **La IP:** Django **no** sustituye `REMOTE_ADDR` por `X-Forwarded-For`. La aplicación debe leer la cabecera (un *middleware* propio o una biblioteca), y solo cuando viene del proxy. Es una decisión de desarrollo; tú te aseguras de que Nginx la envíe.

## 11. .NET: ASP.NET Core + Kestrel

### 11.1 El artefacto: `dotnet publish`

Una aplicación ASP.NET Core se **compila** y se **publica**. El resultado es una carpeta:

```bash
dotnet publish -c Release -o publish
ls publish
# Comandas  Comandas.deps.json  Comandas.dll  Comandas.pdb  Comandas.runtimeconfig.json
# appsettings.json  web.config  wwwroot
```

| Fichero | Qué es |
|---------|--------|
| `Comandas.dll` | La aplicación compilada |
| `*.deps.json`, `*.runtimeconfig.json` | Dependencias y versión del *runtime* que necesita |
| `appsettings.json` | Configuración por defecto |
| `wwwroot/` | Estáticos |
| `web.config` | Solo para IIS (Windows); en Linux se ignora |

Hay dos tipos de publicación: ***framework-dependent*** (la normal: necesita el *runtime* de .NET instalado) y ***self-contained*** (incluye el *runtime*: más pesada, no necesita nada).

### 11.2 El servidor: Kestrel

**Kestrel** es el servidor HTTP que va **dentro** de toda aplicación ASP.NET Core (como el Tomcat embebido de Spring Boot). La aplicación se arranca con `dotnet Comandas.dll`.

| Pregunta | Respuesta |
|----------|-----------|
| Imagen | `mcr.microsoft.com/dotnet/aspnet:8.0` (solo *runtime*). Para compilar: `.../dotnet/sdk:8.0` |
| Dónde va el artefacto | La carpeta de `publish`, en `/app` |
| Puerto y protocolo | **8080, HTTP** |
| Configuración | `appsettings.json` < `appsettings.{Entorno}.json` < **variables de entorno** |

```bash
docker run --rm mcr.microsoft.com/dotnet/aspnet:8.0 sh -c 'env | grep ASPNETCORE; id app'
# ASPNETCORE_HTTP_PORTS=8080
# uid=1654(app) gid=1654(app) groups=1654(app)
```

```
# docker compose logs dotnet
      Now listening on: http://[::]:8080
      Hosting environment: Production
```

- **Puerto 8080** desde .NET 8 (antes era el 80), fijado por `ASPNETCORE_HTTP_PORTS`.
- La imagen arranca como `root`, pero **trae el usuario `app`**, preparado para no usar privilegios: `user: app` en Compose o `USER app` en el Dockerfile.
- **No trae `curl`**: tenlo en cuenta para los `healthcheck` de 4.2.

### 11.3 Configuración fuera del artefacto

La configuración es jerárquica (`Comandas:Local`). Cualquier clave se puede sobrescribir con una variable de entorno cambiando `:` por **doble guion bajo** `__`:

```json
// appsettings.json (dentro del artefacto: valores por defecto)
{ "Comandas": { "Local": "Local por defecto" } }
```

```yaml
environment:
  Comandas__Local: "Bar Paco"            # gana a appsettings.json
  ASPNETCORE_ENVIRONMENT: "Production"   # carga appsettings.Production.json si existe
```

### 11.4 Detrás del proxy

```yaml
services:
  dotnet:
    image: mcr.microsoft.com/dotnet/aspnet:8.0
    working_dir: /app
    command: ["dotnet", "Comandas.dll"]
    user: app
    environment:
      Comandas__Local: "Bar Paco"
    volumes: ["./publish:/app:ro"]
  nginx:
    image: nginx:1.30
    ports: ["80:80"]
    volumes: ["./nginx.conf:/etc/nginx/conf.d/default.conf:ro"]
```

El `nginx.conf` es el mismo `proxy_pass` de Tomcat apuntando a `http://dotnet:8080`. **Los estáticos** de `wwwroot/` los sirve Kestrel si la aplicación lo activa (`app.UseStaticFiles()`), así que basta con el `proxy_pass` (o caché en Nginx, como en Tomcat).

Sin más, Kestrel ve la IP de Nginx:

```
IP cliente: ::ffff:172.18.0.3
Esquema: http  https=False
```

ASP.NET Core tiene un *middleware* (`ForwardedHeaders`) que lee `X-Forwarded-For` y `X-Forwarded-Proto`. Por seguridad, solo acepta las cabeceras si vienen de `localhost`, y en Docker Nginx es otro contenedor. La forma más sencilla de activarlo **sin tocar el código** es una variable de entorno:

```yaml
environment:
  ASPNETCORE_FORWARDEDHEADERS_ENABLED: "true"
```

```
IP cliente: 192.168.65.1
Esquema: https  https=True          ← con X-Forwarded-Proto: https
```

Esta variable hace que acepte las cabeceras **de cualquiera**: solo es segura si Kestrel **no** está publicado y únicamente Nginx puede hablar con él. Si se expone, el desarrollador debe configurar `KnownProxies` o `KnownNetworks` en el código.

## 12. Las cuatro pilas, cara a cara, y diagnóstico

### 12.1 La receta, por pila

| | Java | PHP | Python (Django) | .NET |
|---|---|---|---|---|
| **Artefacto** | `comandas.war` | Código fuente + `vendor/` | Código + `requirements.txt` (o la imagen) | Carpeta de `dotnet publish` |
| **Servidor de aplicaciones** | Tomcat | PHP-FPM | Gunicorn | Kestrel |
| **Imagen** | `tomcat:10.1-jdk17` | `php:8.3-fpm` | `python:3.12-slim` + pip | `dotnet/aspnet:8.0` |
| **Puerto · protocolo** | 8080 · HTTP | 9000 · **FastCGI** | 8000 · HTTP | 8080 · HTTP |
| **Directiva de Nginx** | `proxy_pass` | **`fastcgi_pass`** | `proxy_pass` | `proxy_pass` |
| **Configuración externa** | `conf/Catalina/localhost/<app>.xml`, `tomcat-users.xml` | `php.ini`, *pool*, variables de entorno | Variables de entorno → `settings.py` | Variables de entorno (`Seccion__Clave`) → `appsettings.json` |
| **¿Quién puede servir los estáticos?** | Tomcat (están dentro del WAR) | **Solo Nginx** (volumen con el código) | **Solo Nginx** (`collectstatic` + volumen) | Kestrel (`wwwroot`) |
| **IP real y HTTPS** | `RemoteIpValve` | Nada: FastCGI ya pasa `REMOTE_ADDR` y `HTTPS` | `SECURE_PROXY_SSL_HEADER`; la IP, en la aplicación | `ASPNETCORE_FORWARDEDHEADERS_ENABLED` |
| **Usuario por defecto** | `root` | Maestro `root`, hijos `www-data` | `root` | `root` (existe `app`) |
| **Trampa estrella** | `javax` frente a `jakarta` | `SCRIPT_FILENAME` y el mismo `root` en ambos | `--bind 0.0.0.0` y `ALLOWED_HOSTS` | `ForwardedHeaders` solo confía en `localhost` |

### 12.2 Síntoma → causa

| Síntoma | Causa probable | Dónde mirar |
|---------|----------------|-------------|
| 404 en `/` de Tomcat recién instalado | `webapps/` vacía en la imagen Docker | `docker exec ... ls webapps` |
| El log dice «Deployment ... has finished» y la aplicación da 404 | Aplicación `javax` en Tomcat 10+ | Paquetes del WAR; `webapps-javaee/` |
| 403 en el Manager con credenciales correctas | `RemoteCIDRValve` del Manager: solo `localhost` | Túnel SSH o interfaz de texto desde dentro |
| 401 / 403 en `/admin` | Sin credenciales o contraseña mala / usuario sin el rol | `tomcat-users.xml` frente a `web.xml` |
| `/estado` dice que falta un parámetro | No existe el fichero de contexto o el nombre no coincide | `conf/Catalina/localhost/<app>.xml` |
| 502 de Nginx | Backend parado, arrancando o escuchando en `127.0.0.1` | `docker compose ps`, log de errores de Nginx |
| `Connection reset by peer` contra el 9000 | Hablarle HTTP a PHP-FPM | Usar `fastcgi_pass` |
| `File not found.` en PHP | Falta `SCRIPT_FILENAME` o el código no está en la misma ruta en los dos contenedores | `nginx.conf` y volúmenes |
| 400 en Django | Dominio fuera de `ALLOWED_HOSTS` | Variables de entorno |
| CSS sin cargar en Django | Falta `collectstatic`, el volumen o el `alias` | `docker compose logs django`, `location /static/` |
| La aplicación ve siempre `172.x.x.x` como IP | El servidor no está configurado para fiarse de `X-Forwarded-For` | §8.1, §10.5, §11.4 |
