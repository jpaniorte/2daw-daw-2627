# Planificación de contenidos · UD1 a UD5

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW

Este documento resume qué se ve en cada apartado del módulo, para tener una visión de conjunto antes de preparar la teoría, las diapositivas, las prácticas y los tests de cada semana.

- **UD1 y UD2 ya están impartidas:** aquí se resumen tal como se dieron, a partir de los materiales de `UD1/` y `UD2/`.
- **UD3, UD4 y UD5 son planificación:** cada apartado ocupa una semana de **3 sesiones (2 h de teoría + 1 h de práctica)**. Si algún apartado tiene otra duración, los tiempos se ajustan, pero los contenidos sirven igual.
- **Desde 3.1.1 se trabaja sobre infraestructura real:** cada alumno o alumna tiene su **máquina virtual Ubuntu en Azure** y su **dominio `.me` en Namecheap**, los dos del GitHub Student Developer Pack. Los crea antes, en otra asignatura, siguiendo los dos dosieres de `UD3/3.0 Puesta en marcha/` (ver el apartado 3).

---

## 1. Visión general

Semanas numeradas según el calendario de `index.md`.

| Semana | Apartado                                                            | Idea central                                                       | Práctica                                                  |
| ------ | ------------------------------------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------------- |
| 2      | **1.1.1** Git en local                                              | Guardar la historia de un proyecto                                 | Primer repositorio, commits, `.gitignore` y `git log`     |
| 3      | **1.1.2** Ramas y resolución de conflictos                          | Trabajar en paralelo sin pisarse                                   | Ramas, *merge*, conflictos, `reset` y `revert`            |
| 4      | **1.1.3** Repositorios remotos                                      | Colaborar a través de GitHub                                       | Push, pull, fork y primer *pull request*                  |
| 5      | **1.2.1** Fundamentos de Docker                                     | «En mi máquina funciona» deja de ser un problema                   | Primeros contenedores y su ciclo de vida                  |
| 6      | **1.2.2** Imágenes y Dockerfile                                     | Empaquetar tu propia aplicación                                    | Dockerfile propio, volúmenes y publicación en Docker Hub  |
| 7      | **1.2.3** Docker Compose                                            | Varias piezas que arrancan juntas                                  | Primer *stack* app + base de datos                        |
| 8      | **2.1** Fundamentos web                                             | Redes, HTTP, sesiones y arquitecturas                              | HTTP por dentro con `curl`: cookies y sesiones            |
| 9      | **2.2** Servidores web y de aplicaciones                            | Servidor web delante, aplicaciones detrás; qué es desplegar        | Nginx como proxy y balanceador, CORS, *rolling* y *rollback* |
| 11     | **3.1.1** Instalación y configuración básica de Nginx (y Apache, en teoría) | Poner en marcha un servidor web, entender su configuración y ampliarlo con módulos | Nginx (imagen oficial) en la VM, servir `<alumno>.me`, cargar módulos dinámicos y leer logs |
| 12     | **3.1.2** Hosts virtuales y redirecciones                           | Un servidor, muchas webs; enviar al cliente a otra URL             | Dos subdominios reales y redirecciones 301/302            |
| 13     | **3.2.1** HTTPS y control de acceso                                 | Cifrar la comunicación y decidir quién entra                       | Let's Encrypt, PositiveSSL, HTTPS obligatorio y `/admin`  |
| 14     | **3.2.2** Proxy inverso, monitorización y rendimiento               | El servidor web como puerta de entrada de otras aplicaciones       | Nginx delante de dos backends, logs y prueba de carga     |
| 15     | **4.1** Del artefacto al servidor de aplicaciones                   | Hacer funcionar un artefacto ajeno (Java, PHP, Django, .NET) sin tocarlo | Tomcat y otra pila en Docker, detrás de Nginx        |
| 16     | **4.2** Aplicaciones con base de datos detrás del proxy             | El artefacto pide una base de datos: aplicación + BD + Nginx       | Pila completa con Docker Compose en la VM                 |
| 17     | **4.3** SSH, FTP, DNS y LDAP                                      | Transferir ficheros, administrar en remoto, nombres y usuarios centralizados | Claves SSH, vsftpd, DNS del dominio propio y LDAP |
| 18     | **5.1** Fundamentos de DevOps y primer workflow                   | Automatizar lo que hacíamos a mano                                 | Primer workflow de GitHub Actions                         |
| 19     | **5.2** Artefactos, imágenes Docker y tests en el pipeline        | Construir y publicar solo lo que pasa los tests                    | Pipeline que prueba, construye y publica una imagen       |
| 20     | **5.3** Despliegue por SSH, documentación y proyecto integrador   | El pipeline despliega solo en el servidor y publica la documentación | Despliegue automático en la VM de Azure y documentación |
| 21     | **5.4** Monitorización, seguridad en el pipeline y rollback       | Enterarse antes que el usuario y poder volver atrás                | Trivy, Dependabot, monitor de `/health` y jobs de rollback |
| 22     | **5.5** Plataformas gestionadas: PaaS y BaaS (Vercel y Supabase)  | Lo mismo que en la VM, pero gestionado por otro: ¿cuándo compensa? | Web en Vercel con base de datos en Supabase               |

### Cómo encaja cada unidad

```
UD1: Git     → control de versiones, documentación colaborativa, base de UD5
     Docker  → el entorno de todas las prácticas y la forma de empaquetar
UD2 (teoría) → toda la arquitectura «sobre el papel»: HTTP, servidor web, servidor de aplicaciones, despliegue
UD3          → servidor web real (Apache/Nginx) en la VM: hosts virtuales, HTTPS, proxy inverso
UD4          → servidor de aplicaciones (Tomcat), base de datos y servicios de red (SSH/SFTP/FTP, DNS, LDAP)
UD5          → automatizar todo el despliegue (CI/CD) contra la VM, documentar, vigilarlo y compararlo con un PaaS/BaaS
```

---

## 2. Dos hilos conductores

### 2.1 La aplicación que crece

Una **misma aplicación** que se va completando semana a semana y que termina siendo la base del proyecto integrador:

| Semana | Estado de la aplicación |
|--------|------------------------|
| 1.1.1 – 1.1.3 | Una web personal en un repositorio Git, con ramas y publicada en GitHub |
| 1.2.1 – 1.2.3 | La misma web en un contenedor, con su `Dockerfile` y un `docker-compose.yml` con base de datos |
| 2.1 – 2.2 | Se estudia cómo viaja por HTTP y cómo se sirve detrás de Nginx (entornos de práctica en local) |
| 3.1.1 – 3.1.2 | Una web estática (HTML/CSS) en **`http://<alumno>.me`**, servida por Nginx, en un contenedor, en la VM de Azure, y un segundo sitio en `tienda.<alumno>.me` |
| 3.2.1 | La misma web, ahora solo por **HTTPS con certificado real** y con una zona `/admin` protegida |
| 3.2.2 | Nginx delante de un backend (puede reutilizarse httpbin o la app de la práctica 2.2) |
| 4.1 – 4.2 | La aplicación «Comandas» (WAR en Tomcat y otra pila: PHP, Django o .NET) en su servidor de aplicaciones, con base de datos y detrás de Nginx |
| 4.3 | Se administra y se actualiza en remoto por SSH/SFTP; el dominio se revisa con DNS y `/admin` valida contra LDAP |
| 5.1 – 5.3 | Todo lo anterior se construye, se prueba y se despliega automáticamente en la VM |
| 5.4 | El despliegue se vigila (monitor y alertas), el pipeline bloquea imágenes vulnerables y sabe volver atrás |
| 5.5 | Una segunda versión en Vercel + Supabase para comparar con la VM |

Ventaja: el alumnado entiende cada pieza como parte de un todo, y en el proyecto integrador no empieza de cero.

### 2.2 El restaurante

La analogía empieza en las presentaciones de la UD2 y continúa en las siguientes, para que las diapositivas mantengan la coherencia:

| Apartado | Analogía |
|----------|----------|
| 2.1 | **Comensal** (cliente), **cocina** (servidor), **camarero** (HTTP), **comanda** (petición), **plato** (respuesta), **dirección del local** (IP y puerto), **guía de restaurantes** (DNS) y **número de mesa** (cookie de sesión) |
| 2.2 | **Pan y bebidas** (estático) frente a **plato al momento** (dinámico), **la barra** (servidor web), **los cocineros** (servidor de aplicaciones), **locales satélite** (CDN), **jefe de sala** (balanceador), **lote envasado** (artefacto) y **abrir al público** (desplegar) |
| 3.0 | **Alquilar el local** (la VM en Azure) y **poner el rótulo en la calle** (el dominio) |
| 3.1.1 | **Montar la barra**: instalarla en el local, abrirla y apuntar cada comanda en el libro (log de acceso) y cada incidencia en el parte (log de errores); los **módulos** son electrodomésticos que se enchufan a la barra cuando hacen falta; el camarero (`nginx`) sin llave de un armario no puede servir el plato (403) |
| 3.1.2 | **Una cocina, varias marcas** (hosts virtuales) y el cartel de «nos hemos mudado» (301) |
| 3.2.1 | **Hablar en clave** con el camarero (TLS); el certificado es la **licencia colgada en la pared** que expide el ayuntamiento (CA); el **portero** con la lista de invitados (control de acceso) |
| 3.2.2 | **La barra pasa comandas a la cocina** (proxy inverso), el **jefe de sala** las reparte (balanceo), el **libro de reclamaciones** (logs) y los **platos preparados de antemano** (caché) |
| 4.1 | La **receta empaquetada** (el artefacto) llega del obrador y hay que **contratar al cocinero que sabe prepararla** (servidor de aplicaciones): cada cocina —Java, PHP, Python, .NET— tiene el suyo |
| 4.2 | **La despensa** (base de datos) y el pasillo entre cocina y despensa |
| 4.3 | El **sumiller** (FTP/SFTP), la **llave de la puerta trasera** (SSH), la **guía de restaurantes** (DNS) y el **registro de empleados de la cadena** (LDAP: una sola ficha sirve en todos los locales) |
| 5.1 | Una **cadena de restaurantes** donde cada receta nueva pasa un control de calidad automático (CI) |
| 5.2 | **Lotes envasados y etiquetados** (artefactos) que solo salen si superan la cata (tests) |
| 5.3 | **Abrir un local nuevo de forma automática** y el **manual de la franquicia** (documentación); el proyecto integrador es inaugurar tu propio restaurante |
| 5.4 | El **termómetro de la cámara con alarma** (monitorización), el **control de proveedores** (seguridad de la cadena de suministro) y **retirar un lote** defectuoso (rollback) |
| 5.5 | **Alquilar una cocina equipada** en un mercado gastronómico (PaaS) y **contratar la despensa con servicio** (BaaS) frente a tener el local propio |

---

## 3. Entorno de trabajo

### 3.1 Recursos del GitHub Student Developer Pack

| Recurso | Oferta | Uso en el módulo |
|---------|--------|------------------|
| **Microsoft Azure** (Azure for Students) | Más de 25 servicios gratuitos y 100 $ de crédito, sin tarjeta. Solo para mayores de 18 años. Se activa con el correo `@alu.edu.gva.es`, sin necesidad del Pack | Una **VM Linux** por alumno, **la misma del Proyecto Intermodular**: el servidor de producción desde 3.1.1 hasta 5.3 |
| **Namecheap** | Dominio `.me` gratis 1 año y un certificado SSL (PositiveSSL) gratis 1 año | El **dominio `<alumno>.me`** desde 3.1.1; el certificado se activa en 3.2.1 |

Todo se prepara **antes de 3.1.1**, en el Proyecto Intermodular, con estas guías:

| Guía | Qué se hace |
|------|-------------|
| `proyectos/maquina-remota.md` (Proyecto, fase 1) | Activar Azure for Students con el correo del centro y comprobar los 100 $ |
| `proyectos/vm-ubuntu.md` (Proyecto, fase 2) | Crear la VM Ubuntu desde *Servicios gratuitos* (tamaño gratuito ya preseleccionado) y conectarse por SSH con clave |
| `UD3/3.0 Puesta en marcha/dosier_azure_vm.md` (dosier 1) | Preparar esa VM para DAW: IP estática, puertos 22/80/443, alias `ssh daw`, actualización, zona horaria, Docker, alerta de presupuesto y prueba del puerto 80 |
| `UD3/3.0 Puesta en marcha/dosier_namecheap_dominio.md` (dosier 2) | Reclamar el `.me`, desactivar la renovación automática, crear los registros DNS hacia la VM, comprobar la propagación y reclamar (sin activar) el certificado |

El **GitHub Student Pack** solo hace falta para Namecheap. Se pide con la cuenta de GitHub creada en 1.1.3, y **la verificación puede tardar días**, así que conviene pedirlo cuanto antes.

El usuario de la VM lo elige cada alumno en el Proyecto (`azureuser`, el del centro…). Para que el material sea igual para todos, el dosier 1 crea el alias **`ssh daw`** en `~/.ssh/config`, y todos los comandos de Despliegue empiezan así.

### 3.2 Arquitectura de trabajo

```
PC del alumno (Git Bash, VS Code, Docker local para probar)
   │  ssh daw  (alias → <usuario>@<alumno>.me, solo con clave)
   ▼
VM Ubuntu Server LTS en Azure, la del Proyecto  (tamaño gratuito, IP pública estática, NSG: 22/80/443)
   ├── Apache / Nginx           (UD3)
   ├── Tomcat + base de datos   (UD4, con Docker Compose)
   └── despliegues de GitHub Actions por SSH (UD5)
DNS en Namecheap: <alumno>.me, www, tienda… → IP de la VM
```

- **Docker local** sigue siendo la herramienta para probar antes de llevar los cambios a la VM y para lo que no necesita Internet (OpenLDAP, vsftpd, pruebas de balanceo).
- **Los servidores se ejecutan con Docker, también en la VM.** El servidor web es **Nginx** con la imagen oficial (`nginx:1.30`), o una imagen propia `FROM nginx:1.30` cuando hay que llevar la configuración dentro. **Apache se estudia en la teoría** (arquitectura, MPM, estructura de Debian, `.htaccess`, equivalencias con Nginx), pero no se monta: los RA no obligan a usar un servidor concreto. Tomcat y las bases de datos, con sus imágenes oficiales (UD4).
- **Docker Desktop y la VM no se comportan igual con los *bind mounts*:** en macOS y Windows los permisos se traducen, así que un 403 por permisos solo se ve en la VM Linux.
- **El fichero `hosts`** (bloque 2.1) queda como respaldo para simular dominios cuando no se pueda tocar el DNS real.
- **Cuenta de GitHub** para la UD5 (GitHub Actions y GitHub Container Registry).

### 3.3 Avisos

- **Coste:** la VM de tamaño gratuito tiene 750 h al mes (una VM encendida todo el mes). Una segunda VM o un tamaño mayor gastan crédito, y la IP pública cuesta unos 3,6 $ al mes. **Despliegue usa la misma VM que el Proyecto, no una segunda.** El dosier 1 configura una **alerta de presupuesto** y pide **no activar el apagado automático** (la VM tiene que estar encendida para renovar certificados y recibir despliegues).
- **Tamaño y arquitectura:** la vía de *Servicios gratuitos* propone B2ats v2 (x64) o B2pts v2 (**Arm**). Quien tenga una VM Arm tendrá que construir sus imágenes también para `linux/arm64` en la UD5; el dosier 1 le pide que lo apunte.
- **Caducidad:** el crédito de Azure, el dominio y el certificado duran 12 meses. Hay que **desactivar la renovación automática del dominio** (después del primer año cuesta unos 20 $).
- **Plan B** para quien no pueda usar Azure (menor de 18 años, cuenta de estudiante sin verificar): VM local con Ubuntu Server (VirtualBox o UTM) y dominio simulado en `hosts`. Pierde Let's Encrypt y el despliegue desde GitHub Actions; en 5.3 se sustituye por un *self-hosted runner*.

---

## 4. Unidad 1 · Git y Docker *(impartida)*

### 1.1.1 Git en local

**Objetivo:** entender qué es un sistema de control de versiones y guardar la historia de un proyecto con Git.

**Contenidos de teoría**

1. **Sistemas de control de versiones:** qué aportan, cuáles existen (centralizados frente a distribuidos) y por qué Git.
2. **Configuración inicial:** `git config` (`user.name`, `user.email`, niveles `--global` y `--local`) y cómo comprobarla.
3. **Crear un repositorio:** `git init` y la carpeta `.git`.
4. **Los tres estados de un fichero:** modificado, preparado (*staging*) y confirmado. `git status`, `git add` y `git commit`.
5. **`.gitignore`:** logs, dependencias, configuración local con datos sensibles y ficheros del sistema o del editor.
6. **Historial:** `git log`, `git log --oneline` y `git diff`.
7. **Buenas prácticas de commits:** commits pequeños y mensajes descriptivos.

**Práctica:** identificarse, crear el primer repositorio, ignorar lo que no toca, hacer el ciclo completo de commits y revisar el historial. Retos: commit selectivo, todos los estados a la vez, un `.gitignore` que no funciona porque el fichero ya estaba versionado, y reconstruir una historia.

**Conceptos clave para el test:** los tres estados, qué guarda `git add` y qué guarda `git commit`, alcance de `git config`, por qué un fichero ya versionado ignora el `.gitignore`, y lectura de `git log`.

---

### 1.1.2 Ramas y resolución de conflictos

**Objetivo:** trabajar en paralelo con ramas, fusionarlas y resolver conflictos, y saber deshacer cambios con seguridad.

**Contenidos de teoría**

1. **`git commit --amend`** para corregir el último commit.
2. **`HEAD`** y cómo se mueve.
3. **Ramas:** `git branch`, `git checkout` (y `git switch`), nombrar bien las ramas (`feature/…`, `fix/…`) y visualizar el historial.
4. **El *detached HEAD***: qué es, qué puede pasar y cómo salir.
5. **Fusionar:** *fast-forward* frente a fusión de tres vías, y `git merge`.
6. **Conflictos:** por qué aparecen, cómo leer los marcadores y los pasos para resolverlos.
7. **Deshacer:** `git reset` (reescribe la historia) frente a `git revert` (crea un commit nuevo).
8. **Estrategias de ramificación** (introducción) y buenas prácticas.

**Práctica:** ramas `fix/…` y `feature/…`, limpieza de ramas, recuperar un fichero de otra rama, *detached HEAD* controlado, provocar y resolver un conflicto y deshacer con `git revert`. Retos: ramas en cascada, el commit que se pierde, *revert* del *revert* y forzar una fusión de tres vías.

**Conceptos clave para el test:** qué es `HEAD`, *fast-forward* frente a tres vías, marcadores de conflicto, `reset` frente a `revert` y riesgos del *detached HEAD*.

---

### 1.1.3 Repositorios remotos

**Objetivo:** colaborar a través de un repositorio remoto en GitHub.

**Contenidos de teoría**

1. **Repositorio remoto** y cuenta de GitHub. **Aquí se aprovecha para pedir el GitHub Student Developer Pack**, que da acceso a Azure y Namecheap en UD3.
2. **Autenticación con GitHub:** tokens de acceso personal y claves SSH (se retoma en 4.3).
3. **`git clone`, `git remote`, `git fetch`, `git pull` y `git push`** (primera subida con *upstream* y push rechazado).
4. **Ramas remotas:** nomenclatura (`origin/main`), crear, subir y sincronizar.
5. **Fork** y cómo mantenerlo actualizado (`upstream`); diferencia entre copiar y hacer fork.
6. ***Pull requests*** en GitHub o GitLab.
7. **Modelos de ramas:** GitFlow, GitLab Flow y *Trunk-Based Development*.

**Práctica:** crear la cuenta y autenticarse, crear el repositorio remoto y conectarlo, clonarlo en otra carpeta (para simular otro ordenador), `fetch` frente a `pull`, provocar y resolver un push rechazado y abrir el primer *pull request*. Retos: conflicto en remoto, fork con `upstream`, *pull request* cruzado, elegir un modelo de ramas y rotar el token.

**Conceptos clave para el test:** `fetch` frente a `pull`, `origin` frente a `upstream`, por qué se rechaza un push, fork frente a clon y diferencias entre los modelos de ramas.

---

### 1.2.1 Fundamentos de Docker

**Objetivo:** entender por qué hacen falta los contenedores y manejar su ciclo de vida.

**Contenidos de teoría**

1. **El problema:** «en mi máquina funciona», la separación entre equipos y la cultura DevOps (se retoma en 5.1).
2. **Contenedores frente a máquinas virtuales:** virtualizar el hardware frente a virtualizar el sistema operativo, y cómo se combinan (que es justo lo que se hará en la VM de Azure).
3. **Imagen frente a contenedor**, y el contenedor como imagen + PID 1.
4. **Arquitectura de Docker:** cliente, *daemon* y registros (Docker Hub). Cuidado con la etiqueta `latest`.
5. **Comandos:** `docker run` (`-d`, `-p`, `--name`, `--rm`, `-it`), `ps`, `logs`, `images`, `pull`, `stop` frente a `kill`, y `exec -it`.

**Práctica:** primer contenedor, explorar una imagen de forma interactiva, contenedores de un solo uso, levantar un servidor web y entrar en un contenedor vivo. Retos: dos webs a la vez, el contenedor que se cae solo, limpieza general y diagnóstico a ciegas.

**Conceptos clave para el test:** imagen frente a contenedor, contenedor frente a VM, qué mantiene vivo un contenedor, publicación de puertos y `stop` frente a `kill`.

---

### 1.2.2 Imágenes y Dockerfile

**Objetivo:** construir imágenes propias, persistir datos y publicar en un registro.

**Contenidos de teoría**

1. **Dockerfile:** `FROM` (y por qué evitar `latest`), `WORKDIR`, `COPY` frente a `ADD`, `.dockerignore`, `RUN`, `CMD` frente a `ENTRYPOINT`, `ENV` y `EXPOSE`.
2. **`docker build`** y la caché de capas: lo que cambia menos va primero.
3. **Buenas prácticas:** imágenes pequeñas, *multi-stage builds* y no meter secretos en la imagen.
4. **Etiquetas y versionado:** `docker tag`.
5. **Volúmenes:** *bind mount* frente a volumen gestionado y el flujo de desarrollo con *bind mount*.
6. **Redes básicas y `-p`**.
7. **Publicar en Docker Hub**.
8. **Organización de los repositorios Git con Docker:** uno o dos repositorios.

**Práctica:** primera imagen, ejecutarla y publicarla, una app con dependencias, aprovechar la caché, variables de entorno, *bind mount*, volúmenes con nombre y Docker Hub. Retos: Dockerfile roto (Node, Python o Java), reducir el tamaño de la imagen, dos contenedores que se hablan y el puerto ocupado.

**Conceptos clave para el test:** `RUN`, `CMD` y `ENTRYPOINT`, orden de las instrucciones y caché, `COPY` frente a `ADD`, *bind mount* frente a volumen y riesgos de `latest`.

---

### 1.2.3 Docker Compose

**Objetivo:** describir y levantar una aplicación de varios servicios con un solo fichero.

**Contenidos de teoría**

1. **El problema de las apps reales:** cuántas imágenes hacen falta y cómo se multiplica.
2. **`docker-compose.yml`:** YAML en 30 segundos, estructura mínima, `image` frente a `build`, `ports`, `environment` y ficheros `.env`.
3. **Volúmenes** y *bind mount* para desarrollo.
4. **Redes:** la red por defecto de Compose y la comunicación entre servicios por nombre.
5. **`depends_on`** y el problema de «arrancado pero no listo» (se resuelve con `healthcheck` en 4.2).
6. **Ciclo de vida:** `up`/`down`, `stop`/`start`/`restart`, `ps`, `logs` y `exec`.
7. **Ejemplo completo app + base de datos**, buenas prácticas y para qué sirve en un despliegue real.

**Práctica:** primer `docker-compose.yml`, un segundo servicio, comunicación por nombre, persistencia con volúmenes, `depends_on` y logs, y la app propia con base de datos. Retos: variables desde `.env`, exponer solo lo necesario, migración puntual y *stack* completo desde cero.

**Conceptos clave para el test:** `image` frente a `build`, resolución por nombre de servicio, volúmenes y persistencia, `.env`, `depends_on` y lo que no garantiza, y `down` frente a `stop`.

---

## 5. Unidad 2 · Arquitecturas web *(impartida)*

### 2.1 Fundamentos web: redes, HTTP y arquitecturas

**Objetivo:** entender cómo viaja una petición web, qué hay en un mensaje HTTP, cómo se mantiene el estado y cómo se organizan las arquitecturas web.

**Contenidos de teoría**

1. **Redes y modelos de comunicación:** OSI y TCP/IP.
2. **Cliente-servidor, URL y DNS:** anatomía de una URL y resolución de nombres básica (se amplía en 4.3).
3. **El protocolo HTTP:** métodos, códigos de estado (incluidos 301/302/304/401/502/504) y cabeceras (`Host`, `User-Agent`, `Accept-Encoding`, `WWW-Authenticate`…).
4. **HTTP no tiene estado:** cookies y sesiones; robo de sesión.
5. **Arquitecturas en capas:** 1, 2, 3 y N capas.
6. **Arquitecturas a gran escala:** monolito, SOA, microservicios, orientada a eventos, *serverless* y P2P.
7. **Arquitecturas de diseño interno:** MVC, MVP, MVVM, hexagonal y *Clean/Onion*.
8. **Panorama general:** cuándo usar cada una.

**Práctica:** el protocolo HTTP por dentro con `curl` sobre un entorno de Docker Compose: anatomía de los mensajes, métodos y envío de datos (formulario y JSON), códigos de estado, redirecciones, autenticación básica (401), petición condicional (304), cookies y *cookie jar*, y sesiones (iniciar, usar, robar y cerrar).

**Conceptos clave para el test:** capas de TCP/IP, partes de una URL, estructura de una petición y una respuesta, familias de códigos de estado, cookie frente a sesión, y ventajas e inconvenientes de cada arquitectura.

---

### 2.2 Servidores web, servidores de aplicaciones y despliegue

**Objetivo:** distinguir el servidor web del servidor de aplicaciones, ver el patrón «servidor web delante, aplicaciones detrás» y entender qué significa desplegar.

**Contenidos de teoría**

1. **Contenido estático frente a dinámico.**
2. **Renderizado, CDN y SEO:** CSR, SSR, hidratación, SSG y *cache busting*.
3. **Servidor web (Apache/Nginx) frente a servidor de aplicaciones** (Tomcat, Node.js, Gunicorn, PHP-FPM…): compresión, modelos de concurrencia y *frameworks* de frontend y backend.
4. **CORS:** orígenes, cabeceras `Access-Control-Allow-*` y *preflight*.
5. **Servidor web delante y aplicaciones detrás:** proxy inverso, 502 y 504, balanceo, escalado y *health checks*.
6. **Qué significa desplegar:** dominio, DNS, alojamiento (compartido, VPS, dedicado, IaaS y PaaS), entornos, artefactos versionados (SemVer), y configuración y secretos fuera del artefacto. *La VM de Azure es un IaaS y Namecheap es el registrador del dominio: lo que aquí se ve en teoría se monta en UD3.*
7. **Despliegue con contenedores y estrategias sin corte:** *rolling*, *blue-green*, *canary* y *feature flags* (sin CI/CD todavía, que es la UD5).

**Práctica:** entorno de Compose con Nginx delante de dos instancias de una app Node.js: estático frente a dinámico, CSR frente a SSR, compresión y caché, balanceo, provocar 502 y 504, un fallo de CORS desde otro origen, y desplegar un artefacto versionado con actualización *rolling* y *rollback*.

**Conceptos clave para el test:** estático frente a dinámico, CSR frente a SSR, servidor web frente a servidor de aplicaciones, CORS y *preflight*, 502 frente a 504, tipos de alojamiento, SemVer y estrategias de despliegue.

---

## 6. Unidad 3 · Servidores web

### 3.0 Puesta en marcha *(se hace en el Proyecto Intermodular, antes de 3.1.1)*

Cada alumno o alumna sigue las guías del Proyecto (`proyectos/maquina-remota.md` y `proyectos/vm-ubuntu.md`) y después los dos dosieres de `UD3/3.0 Puesta en marcha/`, y llega a 3.1.1 con:

- una VM Ubuntu Server LTS en Azure (la del Proyecto), accesible con el alias `ssh daw` (clave ed25519, sin contraseña) y con Docker instalado;
- los puertos 22, 80 y 443 abiertos en el grupo de seguridad de red (NSG);
- el dominio `<alumno>.me` con registros A para `@` y `www` apuntando a la IP estática de la VM;
- el certificado PositiveSSL reclamado, pero sin activar.

**Comprobación el primer día de 3.1.1** (5 minutos): `ssh daw 'hostname; docker --version'` y `dig +short <alumno>.me` devuelve la IP de la VM. Quien no lo tenga trabaja ese día con el plan B (apartado 3.3).

---

### 3.1.1 Instalación y configuración básica de Nginx (y Apache, en teoría)

**Objetivo:** conocer los dos servidores web más usados, poner en marcha Nginx en un contenedor en la VM, entender cómo se organiza su configuración, ampliarlo con módulos dinámicos, cambiarlo sin romper el servicio y diagnosticar un problema con sus logs.

**Material:** `UD3/3.1 Configuración de servidores web/3.1.1 Apache y Nginx/3_1_1_teoria.md`

**Contenidos de teoría**

1. **Apache y Nginx frente a frente** (repaso del bloque 2.2): historia, modelo de procesos (MPM *prefork*, *worker* y *event* en Apache; maestro y *workers* con eventos en Nginx), **Apache en una página** (módulos, estructura `*-available` / `*-enabled` de Debian, `.htaccess`, tabla de equivalencias de directivas con Nginx), cuándo elegir cada uno y por qué el curso usa Nginx. Solo descriptivo: Apache no se instala.
2. **Cómo lo ejecutamos: Docker**
   - Tres formas de instalar: paquete del sistema, imagen oficial (`nginx:1.30`) e imagen propia `FROM nginx:1.30`.
   - Sin systemd: Nginx es el **proceso principal** del contenedor (`nginx -g 'daemon off;'`; enlace con el PID 1 de la UD1). Equivalencias entre `systemctl` y `docker`.
   - `reload` (`nginx -s reload`) frente a `restart` (`docker restart`).
   - Un puerto, cuatro capas: NSG de Azure, `ufw` (que Docker se salta), `-p host:contenedor` y `listen`.
3. **Nginx con la imagen oficial:** `nginx.conf`, `conf.d/`, `mime.types`, `modules/`; contextos `main`, `events`, `http`, `server` y `location`, en qué contexto va cada directiva y la herencia. Directivas básicas: `listen`, `server_name`, `root`, `index`, `location`, `error_page`.
4. **Módulos: ampliar la funcionalidad** (RA2 b)
   - Módulos estáticos (`nginx -V`) frente a dinámicos (`.so` cargados con `load_module` en el contexto `main`); `nginx -T` para ver la configuración efectiva.
   - Los más populares: los oficiales que trae la imagen (`njs`, `image_filter`, `acme`, `geoip`, `xslt`) y los de terceros (brotli, headers-more, geoip2, ModSecurity, lua/OpenResty, fancyindex, cache-purge, rtmp), cómo se obtienen (paquetes `libnginx-mod-*` de Debian o compilación) y por qué un `.so` tiene que ser de la misma versión.
   - Ejemplos: miniaturas al vuelo con `image_filter` y una respuesta en JavaScript con `njs`.
5. **Cambiar la configuración sin romper nada:** en la imagen (`Dockerfile` con `COPY nginx.conf`), montada (*bind mount* de `conf.d/`, no de ficheros sueltos) o con `docker exec` (solo para probar). Comprobar con `nginx -t` antes de recargar, y por qué una configuración rota tumba el servicio en el **siguiente reinicio**.
6. **Logs**
   - Ubicación (`/var/log/nginx/`) y, en la imagen oficial, enlaces a `/dev/stdout` y `/dev/stderr`; leerlos con `docker logs` (`-f`, `--tail`, `--since`, separar acceso y errores).
   - Leer una línea del log de acceso (formato `main`: IP, fecha, petición, código de estado, tamaño, *referer*, *user-agent* y `X-Forwarded-For`) y del log de errores.
   - En un servidor público aparecen enseguida peticiones de bots y escáneres (`/wp-login.php`, `/.env`…).
7. **Permisos y usuario del servicio** (`nginx`, UID 101): por qué un 403 suele ser un problema de permisos o de una carpeta sin índice, y por qué en Docker Desktop no se ve y en la VM sí.
8. **Primeras medidas de seguridad:** ocultar la versión (`server_tokens off;`) y no activar `autoindex` donde no toca.
9. **Todo junto:** `compose.yaml` con Nginx en el 80 de la VM, `nginx.conf` y `njs/` en la imagen, `conf.d/` y la web montados.

**Práctica (1 h):** en la VM, con Docker Compose: levantar Nginx con la imagen oficial en el puerto 80 para servir una web propia en `http://<alumno>.me`; crear una imagen propia `FROM nginx:1.30` que cargue `image_filter` y `njs`, y probar miniaturas de una foto propia con distintos anchos y el endpoint `/hola`; romper a propósito la configuración (un `;` olvidado, `load_module` dentro de `http`, una directiva sin su módulo) y detectarlo con `nginx -t`; provocar un 403 (permisos y carpeta sin índice) y un 404 y localizarlos con `docker logs`; buscar peticiones de bots en el log de acceso; y comprobar la cabecera `Server` con `curl -I` antes y después de `server_tokens off`.

**Conceptos clave para el test:** MPM de Apache, `.htaccess`, equivalencias Apache ↔ Nginx, proceso principal del contenedor, `reload` frente a `restart`, capas de un puerto (NSG, `-p`, `listen`), contextos de Nginx y herencia de directivas, módulo estático frente a dinámico, `load_module` en `main`, compatibilidad de versión de un `.so`, `nginx -t` y `nginx -T`, dónde cambiar la configuración de un contenedor, formato del log de acceso, `docker logs` y relación entre permisos y error 403.

---

### 3.1.2 Hosts virtuales y redirecciones

**Objetivo:** alojar varias webs en un mismo servidor y saber redirigir al cliente con el código adecuado.

**Contenidos de teoría**

1. **Hosts virtuales**
   - Por nombre (el más habitual), por IP y por puerto.
   - Cómo decide el servidor qué web servir: la **cabecera `Host`** (enlace directo con el bloque 2.1).
   - Apache: `<VirtualHost *:80>`, `ServerName`, `ServerAlias`. Nginx: bloques `server` con `server_name`.
   - El **servidor por defecto**: qué web responde cuando el `Host` no coincide con ninguna (`000-default` en Apache, `default_server` en Nginx). Es un error típico; en la VM se ve al entrar por la IP en vez de por el nombre.
   - **Subdominios reales:** crear `tienda.<alumno>.me` en *Advanced DNS* de Namecheap (registro A o CNAME). El fichero `hosts` queda como respaldo.
2. **Organización de varias webs:** un `DocumentRoot` y unos logs por sitio.
3. **Redirecciones**
   - Repaso de códigos: 301, 302, 303, 307 y 308 (bloque 2.1), y su efecto en buscadores y cachés.
   - Apache: `Redirect`, `RedirectMatch` y `mod_rewrite` (`RewriteEngine`, `RewriteCond`, `RewriteRule`), con nociones básicas de expresiones regulares.
   - Nginx: `return 301`, `rewrite` y cuándo usar cada uno.
   - Casos típicos: de `www` a sin `www` (o al revés), página movida y cambio de estructura de URLs.
   - El peligro de los **bucles de redirección** y de cachear un 301 equivocado en el navegador.
4. **Páginas de error personalizadas:** `ErrorDocument` / `error_page`.
5. **`Alias` y `location`:** servir una carpeta fuera del `DocumentRoot` (por ejemplo, `/docs`).
6. **`.htaccess` en Apache:** qué es, `AllowOverride` y por qué penaliza el rendimiento. Nginx no tiene equivalente.

**Práctica (1 h):** dos webs (`<alumno>.me` y `tienda.<alumno>.me`) en la misma VM, cada una con sus logs; crear el subdominio en Namecheap y comprobarlo con `dig`; redirección 301 de `www.<alumno>.me` a `<alumno>.me`; una 302 temporal por mantenimiento; una página 404 propia; y verificar todo con `curl -I` y `curl -L`, también entrando por la IP para ver el servidor por defecto.

**Conceptos clave para el test:** cabecera `Host` y hosts virtuales, servidor por defecto, registro A frente a CNAME para un subdominio, diferencia entre los tipos de redirección, `Redirect` frente a `RewriteRule`, `return` frente a `rewrite`, `AllowOverride` y bucles de redirección.

---

### 3.2.1 HTTPS y control de acceso

**Objetivo:** obtener e instalar certificados reales, servir las webs de forma cifrada y restringir el acceso a las partes privadas.

**Contenidos de teoría**

1. **Por qué HTTPS:** confidencialidad, integridad y autenticidad. Enlace con la práctica 2.1, donde la autenticación básica viajaba en Base64 legible y la cookie no podía llevar `Secure`.
2. **Cómo funciona TLS (simplificado):** cifrado simétrico y asimétrico, el *handshake*, el certificado X.509 y la cadena de confianza (autoridades raíz, intermedias y certificado del servidor).
3. **Tipos de certificado y cómo se obtienen**
   - **Autofirmado** con `openssl` (para pruebas: el navegador avisa).
   - **mkcert** para tener certificados de confianza en local.
   - **Let's Encrypt y certbot** (protocolo ACME): gratuitos, automáticos, de 90 días y con renovación automática (`certbot renew`, *timer* de systemd). Necesitan un dominio público y el puerto 80 accesible, **que ya tenemos**.
   - **Certificado comercial (PositiveSSL de Namecheap, incluido en el Pack):** el proceso «clásico» de una CA. Generar la clave privada y la **CSR** con `openssl req` (clave de 2048 bits o más), activarlo en Namecheap, **validar el dominio (DCV)** por fichero HTTP, por registro CNAME o por correo, y descargar el certificado y la **cadena intermedia**. Validación DV frente a OV y EV.
   - Comparar los dos: quién lo emite, duración, automatización y coste.
4. **Configuración**
   - Apache: `mod_ssl`, `SSLEngine`, `SSLCertificateFile`, `SSLCertificateKeyFile` (y la cadena).
   - Nginx: `listen 443 ssl`, `ssl_certificate` (con la cadena concatenada), `ssl_certificate_key`.
   - Protocolos: solo TLS 1.2 y 1.3.
   - Redirección de HTTP a HTTPS con 301.
   - **HSTS** (`Strict-Transport-Security`): qué es y su riesgo si se activa mal.
   - Activar HTTP/2.
5. **Inspeccionar un certificado:** `curl -v`, `openssl s_client -connect <alumno>.me:443 -servername …`, el candado del navegador y una prueba externa (SSL Labs).
6. **Control de acceso**
   - **Autenticación básica:** `htpasswd`; Apache con `AuthType Basic` y `Require valid-user`; Nginx con `auth_basic` y `auth_basic_user_file`. Enlace con el 401 y `WWW-Authenticate`.
   - **Restricción por IP:** `Require ip` en Apache; `allow` y `deny` en Nginx.
   - Combinar ambos: por ejemplo, la IP del centro sin contraseña y el resto con ella.
   - Por qué la autenticación básica solo es aceptable sobre HTTPS.
   - Avance: en 4.3 la misma zona se validará contra un directorio LDAP.
7. **Cabeceras de seguridad (introducción):** `X-Content-Type-Options`, `X-Frame-Options` y nociones de `Content-Security-Policy`.

**Práctica (1 h):** obtener con certbot un certificado de Let's Encrypt para `<alumno>.me` y `www`; generar la CSR y activar el PositiveSSL para `tienda.<alumno>.me` (la validación DCV puede tardar: se lanza al principio y se instala al final o como tarea); HTTPS obligatorio con redirección desde HTTP; proteger `/admin` con usuario y contraseña; y comprobar con `curl -v` y `openssl s_client` la cadena, el emisor y los códigos 301, 401 y 200.

**Conceptos clave para el test:** cadena de confianza, autofirmado frente a CA, CSR y clave privada, métodos de DCV, Let's Encrypt frente a certificado comercial, requisitos de Let's Encrypt, HSTS, redirección a HTTPS, `htpasswd`, autenticación básica frente a restricción por IP y por qué la básica requiere HTTPS.

---

### 3.2.2 Proxy inverso, monitorización y rendimiento

**Objetivo:** usar el servidor web como puerta de entrada de otras aplicaciones, vigilar su funcionamiento y medir y mejorar su rendimiento.

**Contenidos de teoría**

1. **Proxy inverso**
   - Proxy directo frente a proxy inverso.
   - Nginx: `proxy_pass`. Apache: `mod_proxy`, `ProxyPass`, `ProxyPassReverse` y `ProxyPreserveHost`.
   - Cabeceras que hay que reenviar: `Host`, `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`. Por qué sin ellas la aplicación cree que todas las peticiones vienen del proxy.
   - **Terminación TLS:** HTTPS hasta Nginx y HTTP interno hasta la aplicación.
   - Diagnóstico de los errores **502** y **504** (bloque 2.1).
2. **Balanceo de carga**
   - Nginx: bloque `upstream`, estrategias *round robin*, `least_conn`, `ip_hash` y pesos (`weight`).
   - Comprobaciones de salud **pasivas** en Nginx de código abierto (`max_fails`, `fail_timeout`). Las activas son de la versión comercial NGINX Plus.
   - El problema de la sesión cuando hay varios backends (enlace con las sesiones del bloque 2.1).
3. **Monitorización**
   - Logs de acceso y de error, formatos personalizados (`log_format` / `LogFormat`) y el tiempo de respuesta (`$request_time`).
   - Análisis rápido con `tail -f`, `grep` y `awk` (por ejemplo, contar códigos de estado) y con **GoAccess**.
   - Páginas de estado: `mod_status` y `stub_status` (restringidas por IP).
   - Qué vigilar: errores 5xx, tiempo de respuesta y peticiones por segundo. Las métricas de la VM en el portal de Azure (CPU, red).
4. **Rendimiento**
   - **Compresión:** `gzip` en Nginx y `mod_deflate` en Apache (enlace con `Accept-Encoding` y `Content-Encoding`).
   - **Caché del navegador:** `Cache-Control`, `Expires` y `ETag`, y su relación con el código 304.
   - **Caché en el proxy:** `proxy_cache`, como introducción.
   - Ajustes básicos: `worker_processes`, `worker_connections` y `keepalive`.
   - **Pruebas de carga** con `ab` (ApacheBench): medir antes y después de cada cambio. *Lanzarlas contra la propia VM o en local, nunca contra servidores ajenos; la VM gratuita es pequeña y los créditos de CPU de la serie B se agotan.*

**Práctica (1 h):** Nginx como proxy inverso, con HTTPS, de dos backends idénticos en contenedores en la VM (httpbin o la app de la práctica 2.2). El alumnado comprueba el balanceo, apaga un backend y observa el comportamiento, provoca un 502 y lo localiza en el log, activa la compresión y compara tamaños, y mide con `ab` antes y después de activar la caché.

**Conceptos clave para el test:** proxy directo frente a inverso, cabeceras `X-Forwarded-*`, terminación TLS, estrategias de balanceo, comprobaciones de salud pasivas, 502 frente a 504, compresión, `Cache-Control` y lectura de resultados de `ab`.

---

## 7. Unidad 4 · Servidores de aplicaciones y servicios de red

> **Enfoque de 4.1 y 4.2: partir del artefacto.** El equipo de desarrollo entrega un artefacto y una hoja de requisitos (`REQUISITOS.md`); el alumnado levanta el servidor de aplicaciones en Docker con lo que el artefacto necesita, le da la configuración **sin tocar el artefacto** y lo conecta con el Nginx que ya sabe montar. La misma aplicación, **«Comandas»**, existe en cuatro tecnologías (Java/WAR en Tomcat, PHP en PHP-FPM, Django en Gunicorn y .NET en Kestrel) y en dos versiones (**v1** sin base de datos en 4.1; **v2** con MariaDB en 4.2). Cada una tiene una página `/estado` que muestra en verde o rojo si el servidor está bien configurado. Tomcat se estudia a fondo (lo exige el RA3); las otras tres, por comparación. En la práctica: **Tomcat obligatorio y una pila más a elegir**.

### 4.1 Del artefacto al servidor de aplicaciones

**Objetivo:** dado un artefacto y su hoja de requisitos, levantar en Docker el servidor de aplicaciones que lo ejecuta, configurarlo desde fuera y publicarlo detrás de Nginx, en Java (a fondo), PHP, Django y .NET.

**Contenidos de teoría** (3 sesiones: S1 §1–4, S2 §5–8, S3 §9–12)

1. **El encargo:** desarrollo entrega el artefacto y los requisitos; sistemas pone el entorno. La receta de seis preguntas: qué servidor, qué imagen, dónde va el artefacto, qué configuración va fuera, qué puerto y protocolo, y cómo se conecta con Nginx.
2. **Servidores de aplicaciones: el modelo común.** Repaso del 2.2 y panorama (Tomcat, Jetty, WildFly, GlassFish; PHP-FPM; Gunicorn/uWSGI/Uvicorn; Kestrel); contenedor de *servlets* frente a Jakarta EE completo; el contrato (Servlet, FastCGI, WSGI).
3. **Tomcat:** versiones de Java y **`javax` frente a `jakarta`**; instalación (paquete, archivo, imagen `tomcat:10.1-jdk17`); estructura (`bin/`, `conf/`, `webapps/`, `lib/` compartida, `logs/`, `work/`); componentes *Server/Service/Connector/Engine/Host/Context* en `server.xml`; puertos 8080 y 8005, AJP desactivado (Ghostcat); trampas de la imagen (`webapps/` vacía, `webapps.dist/`, se ejecuta como `root`).
4. **El WAR:** estructura (`WEB-INF/`, `web.xml` como descriptor de despliegue, `classes/`, `lib/`), componentes web (*servlets*, JSP, filtros, *listeners*), WAR frente a JAR ejecutable de Spring Boot, y la trampa `javax` (se despliega «bien» y da 404; `webapps-javaee/` la migra sola).
5. **Desplegar en Tomcat:** copiar a `webapps/` (ruta de contexto = nombre del WAR, `ROOT.war`), volumen o imagen propia; el **Manager** (roles `manager-gui`/`manager-script`, `RemoteCIDRValve` que solo admite `localhost`, túnel SSH, despliegue con `/manager/text/deploy`); logs.
6. **Configurar sin tocar el artefacto:** `conf/Catalina/localhost/<app>.xml` (`<Environment>`), variables de entorno en la configuración (`EnvironmentPropertySource`), `JAVA_OPTS`.
7. **Seguridad:** *realms* (`UserDatabaseRealm`, `DataSourceRealm`, `JNDIRealm`, `LockOutRealm`); `security-constraint` en `web.xml` (desarrollo) frente a usuarios y roles en `tomcat-users.xml` (sistemas); válvulas (`RemoteAddrValve`/`RemoteCIDRValve`, `AccessLogValve`, `RemoteIpValve`, `ErrorReportValve`); TLS con *keystore* frente a TLS en Nginx; bastionado.
8. **Tomcat detrás de Nginx:** `proxy_pass`, sin publicar el 8080, `RemoteIpValve` para la IP real y el esquema, estáticos dentro del WAR, aplicación en la raíz, 502.
9. **PHP-FPM:** el artefacto es código fuente (`public/`, `vendor/`); FPM habla **FastCGI** en el 9000 (`fastcgi_pass`, `SCRIPT_FILENAME`); no sirve estáticos (Nginx y FPM comparten el código); la imagen no trae `php.ini`; `REMOTE_ADDR` llega ya con la IP real.
10. **Django + Gunicorn:** WSGI; `runserver` no es para producción; Gunicorn escucha por defecto en `127.0.0.1` (`--bind 0.0.0.0:8000`); configuración por variables de entorno (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`); `collectstatic` + volumen + `alias`; `SECURE_PROXY_SSL_HEADER`.
11. **ASP.NET Core + Kestrel:** `dotnet publish` (*framework-dependent* frente a *self-contained*), imágenes `sdk` y `aspnet`, puerto 8080, configuración `appsettings.json` < variables `Seccion__Clave`, usuario `app`, `ASPNETCORE_FORWARDEDHEADERS_ENABLED`.
12. **Las cuatro pilas, cara a cara**, y tabla de diagnóstico síntoma → causa.

**Práctica (1 h):** con «Comandas» v1, levantar Tomcat en Docker y desplegar el WAR hasta que `/estado` salga entero en verde: fichero de contexto con el parámetro, usuarios y rol para `/admin`, Manager accesible solo por túnel (despliegue de un segundo WAR, el `javax`, que hay que diagnosticar en los logs) y Nginx delante con `RemoteIpValve`. Después, **una pila más a elegir** (PHP, Django o .NET) con su `docker-compose.yml` y su Nginx.

**Conceptos clave para el test:** la receta de seis preguntas, componentes y estructura de Tomcat, ficheros de configuración y su función, `lib/` compartida, WAR frente a JAR ejecutable, descriptor de despliegue, `javax` frente a `jakarta`, roles y válvula del Manager, *realms*, válvulas, ruta de contexto, puertos por defecto, FastCGI frente a HTTP, quién sirve los estáticos en cada pila y cómo ve cada una la IP real y el HTTPS detrás del proxy.

---

### 4.2 Aplicaciones con base de datos detrás del proxy

**Objetivo:** la v2 del artefacto pide una base de datos: montar la pila completa (Nginx, aplicación y BD) con Docker Compose, conectar cada tecnología con la BD de forma segura, y probar, medir y hacer copias de la aplicación desplegada.

**Contenidos de teoría** (4 sesiones: S1 §1–4, S2 §5–6, S3 §7–8, S4 §9–12)

1. **Comandas v2:** los requisitos nuevos (BD, recurso de conexión, sesiones persistentes, `/health`).
2. **Las tres capas montadas de verdad:** Nginx → aplicación → BD; solo Nginx publica puertos (y en la VM, además, el NSG).
3. **La BD en Docker:** imágenes y variables (`MARIADB_*`, `MYSQL_*`, `POSTGRES_*`), scripts de `/docker-entrypoint-initdb.d/` (solo la primera vez), **persistencia con volúmenes** y qué hace `down -v`; en MariaDB 11 los clientes son `mariadb` y `mariadb-dump`.
4. **Secretos fuera del artefacto y del repositorio:** `.env` en `.gitignore`, `.env.example`, `docker compose config`, gestores de secretos.
5. **Conectar cada artefacto con la BD:** Java (JDBC, *pool*, `<Resource>` JNDI en `context.xml`, **el *driver* en `lib/`**), PHP (PDO y la extensión `pdo_mysql`, que la imagen no trae), Django (`DATABASES` y `mysqlclient`) y .NET (`ConnectionStrings__X`).
6. **Migraciones** (Flyway, `migrate` de Django, EF Core…) frente a `initdb`, y su relación con el *rollback* (2.2).
7. **Sesiones:** `JSESSIONID` y *timeout* en `web.xml`; **`PersistentManager`** con `FileStore` en un volumen (o `JDBCStore`); dónde guardan las sesiones PHP, Django y .NET; sesiones pegajosas (`ip_hash`) frente a compartidas (3.2.2).
8. **Docker Compose de la pila completa:** redes `frontal` e `interna` (`internal: true`), la BD sin `ports`, `depends_on` con `condition: service_healthy`, `healthcheck` de cada imagen (no todas traen `curl`), `restart`.
9. **En la VM:** `app.<alumno>.me`, certificado y `server` con TLS en Nginx, cabeceras reenviadas y el bucle de redirecciones si la aplicación no sabe que llegó por HTTPS.
10. **Pruebas:** `/health` (*liveness* frente a *readiness*), `ab` contra lo estático frente a lo dinámico, tiempos en los logs (`$upstream_response_time`, `%D`).
11. **Copias de seguridad:** `mariadb-dump` / `pg_dump` y restauración, copia del volumen con la BD parada, copia antes de migrar.
12. **Diagnóstico de la pila:** 502, 504, *driver* ausente, `Access denied` (las variables de la BD solo se aplican al crearla), nombre del servicio, datos o sesiones que se pierden, bucle de redirecciones.

**Práctica (1 h):** en la VM, un `docker-compose.yml` con Nginx, «Comandas» v2 (Tomcat y la pila elegida en 4.1) y MariaDB, servido en `https://app.<alumno>.me`; credenciales en `.env`; volúmenes persistentes; comprobar que los datos y las sesiones sobreviven a un `docker compose down` y `up`; medir con `ab` lo estático frente a lo dinámico; hacer y restaurar una copia con `mariadb-dump`; y provocar y diagnosticar un 502 parando la aplicación.

**Conceptos clave para el test:** tres capas y redes internas, volúmenes y persistencia, `initdb`, `depends_on` frente a `healthcheck`, secretos en variables de entorno, *pool* y `DataSource`, dónde va el *driver* en cada pila, migraciones, sesiones persistentes, terminación TLS en el proxy, `/health`, copias de seguridad.

---

### 4.3 SSH, FTP, DNS y LDAP

**Objetivo:** conocer los servicios de red que intervienen en un despliegue: transferir ficheros, administrar servidores en remoto, gestionar el dominio y centralizar la autenticación de usuarios.

> Es el apartado más amplio y tiene **3 sesiones** en el calendario, independientes de 4.1 y 4.2. Reparto: **sesión 1** SSH, SFTP/`rsync` y DNS sobre el dominio propio (en la VM); **sesión 2** FTP con vsftpd, FTPS y WebDAV (en local con Docker); **sesión 3** LDAP (en local con Docker). Si hace falta recortar, FTP se queda en lo imprescindible para el RA4 (anónimo, activo/pasivo, FTPS) y LDAP en el ejemplo de autenticación.

**Contenidos de teoría**

1. **SSH**
   - Arquitectura cliente-servidor (OpenSSH) y huella del servidor (`known_hosts`).
   - **Autenticación con claves:** repaso de la clave creada en el dosier (`ssh-keygen -t ed25519`), `ssh-copy-id`, `authorized_keys` y sus permisos. Crear un segundo usuario y darle acceso.
   - Endurecer `sshd_config`: `PasswordAuthentication no` y `PermitRootLogin no`. **En la VM de Azure se ven ataques reales:** `journalctl -u ssh` o `/var/log/auth.log`, y `fail2ban` bloqueándolos.
   - Transferir ficheros: `scp`, `sftp` y `rsync`.
   - Fichero `~/.ssh/config` y túneles (`ssh -L`), ya usados en 4.1.
2. **FTP**
   - Funcionamiento: canal de control (21) y canal de datos; modo **activo** frente a **pasivo**, y por qué el pasivo es el habitual con cortafuegos y NAT (en Azure habría que abrir el rango pasivo en el NSG: por eso se monta en Docker en local).
   - Problema principal: credenciales y datos **sin cifrar**.
   - Servidor de referencia `vsftpd`: usuarios y **grupos locales**, enjaular en el directorio personal (`chroot_local_user`), **acceso anónimo** (`anonymous_enable`, carpeta de solo lectura y de subida), **permisos** (`umask`, `write_enable`) y **cuotas** de disco (`quota`, `setquota`) y de ancho de banda.
   - Clientes: en línea de comandos (`ftp`, `lftp`, `curl ftp://…`) y gráficos (FileZilla).
   - **El navegador como cliente:** Chrome y Firefox retiraron el soporte de FTP en 2021. Hoy se cubre con clientes web o con servicios de transferencia integrados en el servidor web.
   - **Transferencia integrada en el servidor web:** **WebDAV** con `mod_dav` en Apache (o `dav` en Nginx), protegido con HTTPS y autenticación, y accesible desde el navegador y desde el explorador de archivos.
   - Uso de la transferencia de ficheros en el despliegue: subir una web estática (y su automatización en 5.3).
3. **FTPS frente a SFTP**
   - FTPS: FTP sobre TLS (explícito por el 21 o implícito por el 990); `ssl_enable` en vsftpd.
   - SFTP: un protocolo distinto, que funciona **sobre SSH** (puerto 22).
4. **DNS en la práctica** (amplía el bloque 2.1)
   - Sistema de nombres jerárquico: raíz, TLD (`.me`), dominio y subdominio, y el proceso de resolución (resolutor recursivo, servidores autoritativos y caché).
   - Registros: A, AAAA, CNAME, MX, TXT, NS, SOA, PTR y CAA.
   - TTL y propagación.
   - Consultas con `dig` y `nslookup`, incluido `dig +trace <alumno>.me`.
   - **Sobre el dominio propio:** qué registros ha hecho falta crear para el despliegue (A de `@`, CNAME de `www`, subdominios de 3.1.2, CNAME de la DCV de 3.2.1), qué son los NS de Namecheap y por qué un registro CAA puede bloquear a Let's Encrypt.
   - Opcional: un servidor DNS sencillo en local (`dnsmasq` o `bind9`).
5. **Servicio de directorio (LDAP)**
   - Qué es un servicio de directorio y para qué sirve: **autenticación centralizada** de usuarios en una red. Ejemplos: OpenLDAP, Active Directory y Microsoft Entra ID (el que usa la cuenta de Azure).
   - Estructura lógica: árbol (DIT), entradas, `dn`, `dc`, `ou`, `cn`, `uid`, `objectClass` y atributos; esquemas `inetOrgPerson` y `posixAccount`.
   - Ficheros básicos: formato **LDIF** y configuración del servidor (`cn=config`).
   - Herramientas: `ldapsearch`, `ldapadd` y `ldapmodify`; un cliente gráfico (phpLDAPadmin o Apache Directory Studio).
   - **Adaptarlo al despliegue:** una `ou=usuarios` y un grupo `cn=admins` para la aplicación; la cuenta de servicio que usa el servidor web para buscar; y LDAPS o StartTLS para que las contraseñas no viajen en claro.
   - Integración: Apache con `mod_authnz_ldap` (`AuthLDAPURL`, `Require ldap-group`) protegiendo `/admin` (retoma 3.2.1) y Tomcat con `JNDIRealm` (retoma 4.1).

**Práctica (sesiones de 1 h):**
- *SSH/SFTP:* crear un segundo usuario en la VM con su clave, desactivar el acceso por contraseña, revisar los intentos de acceso en los logs, instalar `fail2ban`, y subir la web estática por SFTP y con `rsync`.
- *FTP (en local, con Docker):* vsftpd con usuarios enjaulados y acceso anónimo de solo lectura; probar el modo activo y el pasivo con `curl`; capturar la contraseña en claro con `tcpdump` y activar FTPS obligatorio; y publicar una carpeta por WebDAV (Apache) y abrirla desde el explorador de archivos.
- *DNS:* consultar con `dig` los registros A, CNAME, NS, MX y TXT del dominio propio y de uno real, bajar y subir un TTL y medir la propagación, y seguir una resolución con `+trace`.
- *LDAP:* OpenLDAP en Docker, cargar usuarios, grupos y una cuenta de servicio con LDIF (con su ACL de lectura), buscar con `ldapsearch`, proteger `/admin` de Apache con `Require ldap-group` y el `/admin` del `comandas.war` de 4.1 con `JNDIRealm`; dar de alta y de baja a un usuario y ver el efecto en los dos.

**Conceptos clave para el test:** puertos de cada protocolo, FTP activo frente a pasivo, acceso anónimo y enjaulado, FTPS frente a SFTP, WebDAV, clave pública frente a privada, `authorized_keys`, endurecimiento de SSH, jerarquía y proceso de resolución DNS, tipos de registro DNS con su uso, estructura de un `dn`, LDIF y autenticación centralizada.

---

## 8. Unidad 5 · Integración y despliegue continuos (CI/CD)

### 5.1 Fundamentos de DevOps y primer workflow

**Objetivo:** entender qué es DevOps y crear una primera automatización con GitHub Actions.

**Contenidos de teoría**

1. **Qué es DevOps:** cultura y prácticas (colaboración entre desarrollo y operaciones, automatización, medición y mejora continua; se planteó en 1.2.1). El ciclo planificar → programar → construir → probar → publicar → desplegar → operar → monitorizar.
2. **CI y CD, sin confusiones**
   - **Integración continua:** cada cambio se compila y se prueba automáticamente.
   - **Entrega continua:** el artefacto siempre queda listo para desplegar, pero el paso a producción es manual.
   - **Despliegue continuo:** cada cambio que supera el pipeline llega solo a producción.
   - Enlace con el bloque 2.2: despliegue continuo no es lo mismo que despliegue *rolling*.
3. **GitHub Actions**
   - Conceptos: *workflow*, evento (*trigger*), *job*, *step*, *runner* y *action*.
   - Estructura de un fichero en `.github/workflows/*.yml` y sintaxis YAML básica (vista en 1.2.3).
   - Eventos: `push`, `pull_request`, `workflow_dispatch` y `schedule`.
   - Actions del Marketplace (`actions/checkout`) y la importancia de **fijar versiones**.
   - Variables y **secretos** del repositorio.
   - Leer los logs de una ejecución y entender por qué falla.
4. **Buenas prácticas:** ramas, *pull requests* (1.1.3) y proteger la rama principal para que no se pueda fusionar si el pipeline falla.

**Práctica (1 h):** crear un repositorio con la web del proyecto, un primer workflow que se ejecute en cada `push` y valide el HTML (o ejecute un *linter*), provocar un fallo y corregirlo, y lanzar el workflow a mano con `workflow_dispatch`.

**Conceptos clave para el test:** diferencia entre CI, entrega continua y despliegue continuo; elementos de un workflow; eventos; uso de secretos; y por qué fijar versiones de las actions.

---

### 5.2 Artefactos, imágenes Docker y tests en el pipeline

**Objetivo:** que el pipeline pruebe la aplicación, construya un artefacto versionado y lo publique solo si los tests pasan.

**Contenidos de teoría**

1. **Repaso del artefacto** (bloque 2.2): inmutable, versionado y el mismo en todos los entornos.
2. **Tests en el pipeline**
   - Tipos: unitarios, de integración y *end-to-end* (concepto).
   - Ejecutarlos según el lenguaje: `mvn test`, `npm test`, `pytest` o `phpunit`.
   - **Fallar rápido:** si un test falla, el pipeline se detiene y no se genera el artefacto.
3. **Construir y publicar imágenes Docker**
   - Actions oficiales de Docker: `docker/login-action`, `docker/metadata-action` y `docker/build-push-action`.
   - Registros: Docker Hub (1.2.2) y **GitHub Container Registry** (`ghcr.io`).
   - **Etiquetado:** SemVer, *hash* del commit y por qué evitar `latest` en producción (UD1 y bloque 2.2).
   - Arquitectura de la imagen: si la VM es Arm (B2pts v2), hay que construir para `linux/arm64` (`docker/setup-qemu-action` y `platforms`).
4. **Otros artefactos:** subir ficheros generados con `actions/upload-artifact` (un WAR, un informe de tests).
5. **Pipelines con varios jobs:** dependencias entre jobs (`needs`) y caché de dependencias para acelerar.

**Práctica (1 h):** ampliar el workflow para que ejecute los tests, construya la imagen Docker de la aplicación y la publique en `ghcr.io` etiquetada con la versión y el commit; romper un test a propósito y comprobar que la imagen ya no se publica.

**Conceptos clave para el test:** orden lógico del pipeline, *fail fast*, etiquetado de imágenes, `needs`, registros de contenedores y diferencia entre artefacto e imagen.

---

### 5.3 Despliegue por SSH, documentación y proyecto integrador

**Objetivo:** cerrar el ciclo con un despliegue automático en la VM de Azure, publicar la documentación del proyecto y presentar el proyecto integrador.

**Contenidos de teoría**

1. **El job de despliegue**
   - Depende de los anteriores: solo se despliega lo que se ha probado y construido.
   - **Usuario de despliegue** en la VM (`deploy`, en el grupo `docker`, sin `sudo`) con su propia clave; la clave privada se guarda como **secreto** del repositorio y la huella del servidor como variable (`known_hosts`), sin desactivar la comprobación de la huella (4.3).
   - Dos estrategias:
     - **Con contenedores:** conectar por SSH y ejecutar `docker compose pull` y `docker compose up -d` con la nueva etiqueta.
     - **Sin contenedores:** copiar ficheros con `rsync` o SFTP (por ejemplo, una web estática) y recargar el servicio.
   - El puerto 22 de la VM tiene que aceptar conexiones de los *runners* de GitHub, cuyas IP cambian; se compensa con solo clave, `fail2ban` y un usuario sin privilegios.
2. **Entornos en GitHub:** `staging` y `production`, con aprobación manual para producción (entrega continua).
3. **Comprobar después de desplegar:** una petición a `https://<alumno>.me/health` y fallar si no responde con 200 (bloque 2.2).
4. **Rollback** y **seguridad del pipeline:** se ven a fondo en 5.4. Aquí basta con saber volver a desplegar la etiqueta anterior a mano y con no imprimir secretos.
5. **Documentación de la aplicación web**
   - Herramientas para generar documentación: a partir del código (Javadoc, JSDoc, phpDocumentor, Sphinx) y sitios de documentación (MkDocs, Docusaurus).
   - Formatos: Markdown, HTML y PDF; plantillas (por ejemplo, la plantilla del `README.md` de las prácticas y las de *issues* y *pull requests* de GitHub).
   - Herramientas colaborativas: el propio repositorio, *pull requests*, wiki de GitHub y GitHub Pages.
   - Un job del pipeline que genera la documentación y la publica en GitHub Pages (o en `docs.<alumno>.me`).
   - Accesibilidad y seguridad de la documentación en el control de versiones: qué es público y qué no, y no publicar secretos (1.1.1).

**Práctica (1 h):** crear el usuario `deploy` en la VM, completar el pipeline con un job que despliegue por SSH, comprobar que un cambio en el repositorio llega solo a `https://<alumno>.me` y añadir un job que publique la documentación con MkDocs.

**Proyecto integrador (propuesta):** desplegar la aplicación del curso en la VM y el dominio propios, con todos los elementos vistos:

| Requisito | Unidad |
|-----------|--------|
| Repositorio Git con ramas, *pull requests* y rama principal protegida | UD1 y UD5 |
| Nginx como proxy inverso con HTTPS (certificado real) y redirección desde HTTP | UD3 |
| Al menos un host virtual adicional (subdominio) y una zona con acceso restringido | UD3 |
| Aplicación en un servidor de aplicaciones con base de datos persistente | UD4 |
| Configuración y secretos fuera del código | UD2 y UD4 |
| Acceso al servidor solo por clave SSH | UD4 |
| Pipeline con tests, imagen versionada y despliegue automático | UD5 |
| Documentación generada y publicada: arquitectura, cómo desplegar y cómo hacer rollback | Todas |

> **Infraestructura:** con la VM de Azure accesible desde Internet, GitHub Actions entra por SSH sin más. Quien siga el plan B (VM local) usa un *self-hosted runner* instalado en su equipo, que ejecuta el pipeline desde dentro de la red.
>
> **Antes de que caduque:** el crédito, el dominio y el certificado duran un año. Al acabar el curso, el alumnado decide si borra el grupo de recursos y deja caducar el dominio, o si los mantiene pagando.

**Conceptos clave para el test:** dependencias entre jobs, gestión de claves en el pipeline, entornos y aprobaciones, comprobación después de desplegar y herramientas de generación de documentación.

### 5.4 Monitorización, seguridad en el pipeline y jobs de rollback

**Objetivo:** que el despliegue automático sea **fiable**: enterarse de que algo falla antes que los usuarios, impedir que llegue a producción código o imágenes con vulnerabilidades conocidas y poder **volver atrás** con un clic, o solo.

**Contenidos de teoría**

1. **Monitorización**
   - Qué vigilar: **disponibilidad** (¿responde?), **latencia** (¿cuánto tarda?), **errores** (5xx en el log) y **recursos** (CPU, memoria, disco de la VM).
   - Comprobaciones externas de `/health` (4.2): un monitor como **Uptime Kuma** en Docker, o un workflow con `schedule` que haga `curl` cada pocos minutos. **Alertas** por correo, Telegram o Discord.
   - Métricas: `stub_status` de Nginx (3.2.2), `docker stats` y, como ampliación, **Prometheus + Grafana**.
   - Logs: `docker compose logs`, rotación (`logging.options.max-size`) para que no llenen el disco y búsqueda de errores en el log de Nginx.
2. **Seguridad en el pipeline** (cadena de suministro)
   - **Mínimo privilegio** del workflow: bloque `permissions:` (por defecto `contents: read`) y secretos solo en los jobs y entornos que los necesitan.
   - **Fijar las *actions*** por versión o por SHA: una *action* de terceros ejecuta código con tus secretos.
   - **Dependencias:** Dependabot (avisos y *pull requests* de actualización, también de las *actions*).
   - **Escaneo de imágenes** con **Trivy**: el job falla si la imagen tiene vulnerabilidades `CRITICAL`.
   - **Secretos en el código:** *push protection* de GitHub y `gitleaks`. Si se escapa uno, se cambia (4.2).
   - Opcional: análisis de código (CodeQL) y un escaneo con **OWASP ZAP** (*baseline*) contra `staging`.
3. **Jobs de rollback**
   - Requisito: **imágenes inmutables** etiquetadas con el SHA o la versión (5.2), nunca solo `latest`.
   - **Rollback manual:** un workflow con `workflow_dispatch` y un parámetro `version` que vuelve a desplegar esa etiqueta.
   - **Rollback automático:** si la comprobación posterior al despliegue (`/health`, 5.3) falla, un job con `if: failure()` despliega la etiqueta anterior.
   - **Azul-verde** con Nginx (2.2): se levanta la versión nueva al lado, se cambia el `upstream` y se recarga; volver atrás es cambiarlo otra vez.
   - El límite: **la base de datos**. Volver al artefacto anterior es fácil; deshacer una migración no siempre (4.2 §6): copia antes de desplegar y migraciones que solo añaden.

**Práctica (1 h):** sobre el pipeline de 5.3, añadir Trivy (y provocar el fallo con una imagen base antigua), activar Dependabot, poner `permissions:` mínimos, montar un monitor de `/health` con alerta, y crear el workflow de rollback manual y el rollback automático cuando falla la comprobación posterior al despliegue (se provoca desplegando una versión rota).

**Conceptos clave para el test:** métricas de disponibilidad y latencia, comprobaciones de salud y alertas, `permissions` y fijado de *actions*, Dependabot, escaneo de imágenes, *push protection*, imágenes inmutables, rollback manual y automático, azul-verde y el problema de las migraciones.

### 5.5 Plataformas gestionadas: PaaS y BaaS (Vercel y Supabase)

**Objetivo:** comparar todo lo montado a mano en la VM con plataformas que lo dan hecho, y saber elegir.

**Contenidos de teoría**

1. **Modelos de servicio** (repaso de 2.2): IaaS (la VM de Azure), **PaaS** (subes el código y la plataforma lo ejecuta), **BaaS** (base de datos, usuarios y ficheros como servicio) y SaaS. Quién se encarga de qué en cada uno (responsabilidad compartida).
2. **Vercel (PaaS)**
   - Importar el repositorio de GitHub: cada `push` a `main` despliega en producción y **cada *pull request* tiene su URL de vista previa** (entrega continua sin escribir el pipeline).
   - *Build* automático, CDN, **HTTPS automático** y **dominio propio** con un registro DNS en Namecheap (4.3).
   - **Variables de entorno** por entorno (*production*, *preview*, *development*): los secretos, fuera del código (4.2).
   - Funciones *serverless*, límites del plan gratuito (Hobby: uso no comercial) y *rollback* con un clic (promover un despliegue anterior).
3. **Supabase (BaaS)**
   - **PostgreSQL gestionado**: copias, actualizaciones y conexiones resueltas por la plataforma (frente a MariaDB en Docker de 4.2).
   - API REST generada a partir de las tablas, **autenticación** como servicio (correo, GitHub…; comparar con LDAP de 4.3) y almacenamiento de ficheros.
   - **Claves:** la `anon` es pública y va en el navegador; la `service_role` es secreta y nunca sale del servidor. La seguridad real la ponen las **políticas RLS** (*Row Level Security*) de cada tabla.
   - Límites del plan gratuito (el proyecto se pausa tras días sin uso).
4. **VM frente a PaaS/BaaS**: coste, control, rendimiento, **dependencia del proveedor** (*lock-in*), portabilidad y qué se aprende. Equivalentes: Netlify, Render, Railway, Firebase, Azure App Service y Static Web Apps.

**Práctica (1 h):** desplegar en Vercel una web sencilla (estática o con una función) conectada a una tabla `platos` en Supabase, con política RLS de solo lectura y las claves en las variables de Vercel; abrir un *pull request* y revisar su vista previa; publicarla en `app2.<alumno>.me`; y escribir en el `README.md` la comparación con el despliegue en la VM.

**Conceptos clave para el test:** IaaS, PaaS, BaaS y SaaS, responsabilidad compartida, despliegues de vista previa, variables por entorno, dominio propio en un PaaS, PostgreSQL gestionado, clave `anon` frente a `service_role`, RLS, límites de los planes gratuitos y *lock-in*.

---

## 9. Correspondencia con los resultados de aprendizaje

Resultados de aprendizaje y criterios de evaluación del módulo 0614 (RD 686/2010, BOE de 12 de junio de 2010), resumidos.

### RA1 · Implanta arquitecturas web analizando y aplicando criterios de funcionalidad

| Criterio | Apartados |
|----------|-----------|
| a) Arquitecturas web: características, ventajas e inconvenientes | 2.1, 2.2 |
| b) Fundamentos y protocolos de un servidor web | 2.1, 3.1.1 |
| c) Instalación y configuración básica de servidores web | 2.2 (práctica), 3.1.1 |
| d) Clasificación de los principales servidores de aplicaciones | 2.2, 4.1 |
| e) Instalación y configuración básica de servidores de aplicaciones | 4.1 |
| f) Pruebas de funcionamiento de servidores web y de aplicaciones | 3.1.1, 3.2.2, 4.2 |
| g) Estructura y recursos de una aplicación web | 2.2, 4.1 (WAR y descriptor de despliegue) |
| h) Requerimientos del proceso de implantación | 2.2, 3.0, 4.2 |
| i) Documentación de la instalación y configuración | `README.md` de cada práctica, 5.3 |

### RA2 · Gestiona servidores web con criterios de acceso seguro

| Criterio | Apartados |
|----------|-----------|
| a) Parámetros de administración más importantes | 3.1.1 |
| b) Módulos: activación y configuración | 3.1.1 (módulos dinámicos de Nginx con `load_module`: `image_filter`, `njs`), 3.1.2 (`mod_rewrite`), 3.2.1 (`mod_ssl`), 3.2.2 (`mod_proxy`, `mod_deflate`, `mod_status`), 4.3 (`mod_dav`, `mod_authnz_ldap`) |
| c) Sitios virtuales | 3.1.2 |
| d) Autenticación y control de acceso | 3.2.1, 4.3 (LDAP) |
| e) Obtención e instalación de certificados digitales | 3.2.1 (Let's Encrypt y PositiveSSL) |
| f) Comunicaciones seguras entre cliente y servidor | 3.2.1 (TLS, HSTS, redirección a HTTPS) |
| g) Pruebas de funcionamiento y rendimiento | 3.2.2 (`ab`, logs, GoAccess) |
| h) Documentación de configuración, administración segura y recomendaciones | `README.md` de las prácticas de UD3 |
| i) Ajustes para implantar aplicaciones en el servidor web | 3.2.2 (proxy inverso), 4.2 |

### RA3 · Implanta aplicaciones web en servidores de aplicaciones de forma segura

| Criterio | Apartados |
|----------|-----------|
| a) Componentes y servicios del servidor de aplicaciones | 4.1 |
| b) Archivos de configuración y bibliotecas compartidas | 4.1 (`conf/`, `lib/`), 4.2 (*driver* JDBC) |
| c) Cooperación con el servidor web | 4.2 (Nginx delante de Tomcat, `RemoteIpValve`) |
| d) Mecanismos de seguridad | 4.1 (*realms*, válvulas, conector TLS, Manager) |
| e) Componentes web | 4.1 (*servlets*, JSP, filtros) |
| f) Ajustes para el despliegue | 4.1, 4.2 |
| g) Pruebas de funcionamiento y rendimiento de la aplicación desplegada | 4.2 (`/health`, `ab`) |
| h) Documentación de administración del servidor de aplicaciones | `README.md` de las prácticas de 4.1 |
| i) Documentación del despliegue | 4.2, 5.3 |

### RA4 · Administra servidores de transferencia de archivos

| Criterio | Apartados |
|----------|-----------|
| a) Instalación y configuración | 4.3 (vsftpd) |
| b) Usuarios y grupos para el acceso remoto | 4.3 (vsftpd y usuarios SSH) |
| c) Acceso anónimo | 4.3 |
| d) Modo activo y pasivo | 4.3 |
| e) Clientes en línea de comandos y gráficos | 4.3 (`lftp`/`curl`, FileZilla, `sftp`) |
| f) Protocolo seguro de transferencia | 4.3 (SFTP y FTPS), 5.3 |
| g) Transferencia integrada en servidores web | 4.3 (WebDAV) |
| h) El navegador como cliente | 4.3 (WebDAV y cliente web; FTP retirado de los navegadores) |
| i) Documentación del servicio | `README.md` de la práctica de 4.3 |

### RA5 · Verifica la ejecución de aplicaciones web comprobando los servicios de red

| Criterio | Apartados |
|----------|-----------|
| a) Sistemas de nombres jerárquicos | 2.1, 4.3 |
| b) Configuración del servidor de nombres según la aplicación | 3.0, 3.1.2, 3.2.1 (DCV), 4.3 (sobre el dominio propio) |
| c) Función, elementos y estructura del servicio de directorio | 4.3 |
| d) Configuración y personalización del servicio de directorio | 4.3 (LDIF, `ou` y grupos) |
| e) El directorio como autenticación centralizada | 4.3 |
| f) Parámetros del directorio para validar usuarios de la aplicación | 4.3 (`mod_authnz_ldap`, `JNDIRealm`) |
| g) Documentación de las adaptaciones en los servicios de red | `README.md` de la práctica de 4.3 |

### RA6 · Elabora la documentación de la aplicación web con herramientas de documentación y control de versiones

| Criterio | Apartados |
|----------|-----------|
| a) Herramientas de generación de documentación | 5.3 |
| b) Documentar componentes con los generadores de cada plataforma | 5.3 (Javadoc y similares) |
| c) Diferentes formatos | 5.3 (Markdown, HTML y PDF) |
| d) Herramientas colaborativas | 1.1.3 (*pull requests*), 5.3 (wiki, GitHub Pages) |
| e) Instalar, configurar y usar un sistema de control de versiones | 1.1.1 – 1.1.3 |
| f) Accesibilidad y seguridad de lo almacenado en el control de versiones | 1.1.1 (`.gitignore`), 1.1.3 (tokens y repositorios privados), 5.3 |
| g) Documentar la instalación y uso del control de versiones | 1.1.3, `README.md` del repositorio del proyecto |

> **Criterios de documentación** (RA1 i, RA2 h, RA3 h–i, RA4 i, RA5 g, RA6 g): cada práctica de UD3 y UD4 se entrega con un `README.md` en el repositorio del alumno que explique qué se ha instalado, cómo se ha configurado y qué recomendaciones de uso seguro se aplican. Ese conjunto de `README.md` es la base de la documentación del proyecto integrador.

---

## 10. Material que se puede preparar para cada semana

Siguiendo el formato de la UD2:

| Material | Formato |
|----------|---------|
| Dosieres de puesta en marcha (preparar la VM y dominio) | Markdown, en `UD3/3.0 Puesta en marcha/` (ya preparados; continúan las guías de `proyectos/`) |
| Teoría desarrollada | Markdown (`ud3_1_1_teoria.md`, …) |
| Diapositivas | PowerPoint editable, con el hilo del restaurante |
| Práctica de 1 h con entorno preparado | Markdown y `docker-compose.yml`, con los pasos sobre la VM y la alternativa en local |
| Plantilla de `README.md` de entrega | Markdown, la misma para todas las prácticas de UD3 y UD4 |
| Solucionario de la práctica | Markdown, solo para el docente |
| Test tipo test | Markdown, con solucionario explicado |
