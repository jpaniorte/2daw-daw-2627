# Cómo generar un bloque completo (teoría, presentaciones, práctica, test y exámenes)

Receta que seguimos en la UD3 (referencia viva: `UD3/3.1 Configuración de servidores web/3.1.2 Hosts virtuales y redirecciones/`). Un «bloque» es un tema como `3.1.2`; los ficheros llevan el prefijo `3_1_2_`. Para sustituir en los ejemplos: `<UD>` = carpeta del bloque, `<p>` = prefijo (`3_2_1`), `N` = número de semana de la web.

## Principios

- **`<p>_teoria.md` es la fuente de verdad.** Todo lo demás (diapositivas, práctica, test) se deriva de ella; si cambia la teoría, se revisa lo derivado.
- **Orden estricto, con una parada humana entre pasos.** Nunca saltarse un paso ni generar lo siguiente sin que el paso previo esté aprobado.
- **No hay MCP de Gamma** (comprobado). Las dos presentaciones en gamma.app las crea el profesor a mano; Claude prepara el texto de partida y espera el enlace.
- Todo se practica en **`localhost` con Docker** (sin dominio ni VM), salvo lo que solo puede hacerse en la VM (p. ej. Let's Encrypt), que se declara aparte y se marca como tal.
- Español, tono de clase, analogía del **restaurante** de `ra.md` (cada bloque tiene su metáfora en la tabla de `ra.md`).
- Fuente del temario: la sección del bloque en `ra.md` (objetivo, contenidos, práctica, «conceptos clave para el test»). Se respeta su alcance.

## Pasos

### 0. Preparación
1. Leer en `ra.md` el bloque (contenidos, práctica, conceptos clave) y la fila del calendario en `index.md`.
2. Leer el bloque anterior (teoría y práctica) para enlazar con lo ya visto y no repetir.
3. Carpeta: `UD3/<sección>/<bloque>/`. Número de semana de la web: 3.1.1 → `semana-1`, 3.1.2 → `semana-2`, 3.2.1 → `semana-3`, 3.2.2 → `semana-4`.
   **UD4 y UD5 usan dos niveles** (4.1, 4.2, 4.3 · 5.1, 5.2, 5.3, sin subbloques; UD5 con permalinks propios cuando se genere): carpeta `UD4/<bloque>/`, prefijo `4_1_`, permalinks `/servidores-aplicaciones/semana-N/…` (4.1 → `semana-1`, 4.2 → `semana-2`, 4.3 → `semana-3`) y, en `_config.yml`, cada bloque lleva `pages` directamente (sin `subs`). En 4.1 y 4.2 todo parte de un **artefacto** («Comandas» v1/v2 en Java, PHP, Django y .NET) que se despliega sin tocarlo. El código fuente está en `UD4/comandas/` (`java|php|django|dotnet/v1|v2`, `requisitos/`, `bd/`) y **`UD4/comandas/build.sh`** compila los 8 artefactos con Docker y regenera `handson/` y `4_X_handson.zip` de 4.1 y 4.2. Cada app tiene `/estado` con `[OK]`/`[FALTA]` (la IP real se comprueba contra `X-Real-IP`, que funciona igual en Docker Desktop y en Linux). La solución de referencia de cada práctica está en `<bloque>/solucion/` (ignorada por git); se prueba descomprimiendo el zip en una carpeta limpia y copiando encima la solución.

### 1. Idea general (por pantalla) → **PARADA 1**
Antes de escribir nada, contar en la conversación, en pocas líneas por bloque: qué problema resuelve, esquema de secciones, qué se practicará y los 3–5 errores típicos que se provocarán. El profesor corrige el enfoque. No se crea fichero todavía.

### 2. `<p>_teoria.md` → **PARADA 2**
- Front matter Jekyll:
  ```yaml
  ---
  layout: default
  title: "Servidores Web — Bloque 3.2.1: HTTPS y control de acceso (Teoría)"
  permalink: /servidores-web/semana-N/teoria/
  ---
  ```
- Estructura: `# Bloque X — Título` · línea de módulo (`**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web`) · cita de entrada que enlaza con el bloque anterior · aviso de dónde se prueba (localhost / VM) · tabla «Planificación orientativa» · secciones numeradas (`## 1.`, `### 1.1`) · `## Resumen` con viñetas.
- Cada concepto se ve con **comando y salida esperada** (`curl -sI`, `openssl s_client`, `nginx -t`…), tablas comparativas (Nginx / Apache) y «trampas» reales. Las salidas se **han de comprobar ejecutando** en Docker/local; no inventar.
- Las secciones numeradas son las que cita después el solucionario («Apartado de la teoría: §3»).
- Se añade al menú en `_config.yml` (`nav` → UD3 → su `subs`) la entrada `Teoría` apuntando al permalink (luego se cambia por el enlace de Gamma, como en 3.1.1 y 3.1.2).

### 3. Diapositivas de la teoría (**las hace el profesor en gamma.app**) → **PARADA 3**
- Claude indica qué pegar en Gamma (normalmente el contenido de `<p>_teoria.md`) y sugiere el título.
- El profesor devuelve el **enlace de Gamma** (y a veces el texto exportado). Claude lo pone en `_config.yml` como `{ title: "Teoría", url: "https://gamma.app/docs/...", external: true }`.
- La práctica se escribe **en función de las diapositivas**: se lee lo que el profesor haya cambiado o cortado respecto a `teoria.md` (si pega la exportación) y se ajusta la práctica a eso.

### 4. `<p>_practicas.md`
- Front matter con `permalink: /servidores-web/semana-N/practicas/` y título `... (Prácticas)`.
- Estructura de 3.1.2: título creativo (`# Práctica 3.1.2 — Una cocina, varias marcas`) · módulo · botón a la presentación de la práctica (se añade en el paso 5) · `## Objetivos` · `## Cómo funciona esta práctica` · tabla de tiempos por parte · `## 0. Preparación` · partes numeradas con tiempo (`## 1. … (15 min)`) · `## Ampliación` · `## Al terminar` con tabla Evidencias/Preguntas.
- Convenciones:
  - **Puntos de control 🧑‍🏫 obligatorios** (como en 3.1.2): el profesor revisa en la pantalla del alumno lo hecho **hasta ese momento** antes de que siga. Mínimo **3 por práctica** (uno cada 1–2 partes; 5 si hay parte en la VM), cada uno con el texto `🧑‍🏫 **Punto de control N:** enseña al profesor …` listando **exactamente qué debe poder mostrar** el alumno (comandos y códigos), y colocado al final de la parte que cierra. La tabla de tiempos y «Al terminar» deben mencionarlos («Y que los N puntos de control 🧑‍🏫 están revisados por el profesor»).
  - **preguntas ❓ P1, P2…** y **evidencias 📸 E1, E2…**; se entrega un documento con comando + solo el fragmento relevante de la salida.
  - Todo reproducible con `docker compose` y `curl` en `localhost`; recarga con `docker compose exec web nginx -t && docker compose exec web nginx -s reload`.
  - Cada parte provoca un fallo a propósito y obliga a diagnosticarlo en el log.
  - Termina con «No borres nada» si el siguiente bloque continúa sobre lo hecho.
- Una práctica puede tener **dos partes**: la parte en `localhost` (Docker, todo comprobable) y una parte **en la VM** (lo que solo se puede hacer con dominio real, p. ej. Let's Encrypt y PositiveSSL en 3.2.1). La parte de la VM se marca con su propio tiempo y se entrega aparte.
- **Verificar la práctica entera ejecutándola** antes de darla por buena: todas las salidas y códigos que se citan deben salir realmente.
- Si hace falta material de partida (ver `3.1.1 Apache y Nginx/handson/`), crear `handson/{taller,solucion}` + `README.md` y comprimir en `<p>_handson.zip`; enlazarlo en el menú como «Prácticas (zip)».

### 5. Presentación de la práctica (**la hace el profesor en gamma.app**; opcional) → **PARADA 4**
- **Es opcional.** Si el profesor decide publicar la práctica solo como Markdown (sin Gamma), se omite este paso y el botón: la práctica se sirve desde su permalink. Preguntarlo al empezar el bloque.
- El profesor crea la presentación a partir de `<p>_practicas.md`; devuelve el enlace.
- Claude añade al principio de `practicas.md` el botón:
  ```html
  <p><a href="https://gamma.app/docs/..." target="_blank" rel="noopener" style="display:inline-block;background:var(--brand);color:#fff;padding:10px 20px;border-radius:8px;font-weight:600;text-decoration:none;">▶ Abrir la presentación de la práctica</a></p>
  ```
  (colocado justo debajo de la línea de `**Módulo:**`).

### 6. Banco de test y solucionario
Se redactan a partir de **todos** los md y de las presentaciones (teoría + práctica + errores de la práctica).
- `<p>_test.md` — front matter `permalink: /servidores-web/semana-N/test/`. Instrucciones fijas: **80 preguntas**, 4 opciones, una correcta; acierto +1, error −1/3, blanco 0; nota = (aciertos − errores/3) × 10 / 80; 80 minutos. Secciones `## 1.` … `## 7. Casos completos`, preguntas `**N.** enunciado` + `- A) …` `- B) …`, y al final `## Hoja de respuestas` (tabla 8×10).
- `<p>_test_sol.md` — por cada pregunta, exactamente este formato (lo lee `simulacro.py`):
  ```
  **12. C)** Texto de la opción correcta.

  Explicación (por qué es esa y por qué fallan las otras).

  *Apartado de la teoría: §3.*
  ```
- **La respuesta correcta NO puede ser la más larga** (es el defecto más común y el primero que explotan los alumnos). Medirlo antes de dar el banco por bueno: en 3.2.1/3.2.2 la primera versión tenía la correcta más larga en el 90 % de las preguntas; el objetivo es ≲ 40 %, con longitud media de correctas y falsas casi igual. Los distractores llevan su propia «razón» plausible (con *porque…*) y las correctas se recortan; el detalle va en la explicación. Las preguntas de respuesta corta (un número, un comando, un código) mantienen **todas** las opciones cortas.
- **Dificultad alta**: preguntas de caso («este fichero produce este error, ¿por qué?»), lectura de logs y salidas de `curl`/`openssl`, distractores plausibles y de longitud parecida. Nada de «cuál es el puerto de HTTPS». Las 4 opciones sin patrón fijo: **repartir las correctas** entre A–D (~20 cada una) y mezclar posiciones.
- Un enunciado con bloque de código debe poder aplanarse a una línea (el simulacro no pinta ```); preferir código en línea.
- Comprobar antes de entregar: 80 preguntas numeradas sin huecos, 80 soluciones, reparto de letras equilibrado y que cada afirmación técnica es cierta (ejecutar lo dudoso).
- `*_test_sol.md` está en `.gitignore` (no se publica); `_test.md` sí.

### 7. Simulacro HTML y exámenes PDF
```bash
# Simulacro interactivo (usa la plantilla de 3.1.2; solo cambian el título y las preguntas)
python3 simulacro.py "UD3/<sección>/<bloque>" <p> --titulo "servidores web, bloque 3.2.1: HTTPS y control de acceso"

# 20 versiones de examen A4 + solucionario, en PDF (no se versionan)
python3 examenes.py "UD3/<sección>/<bloque>" <p> --titulo "servidores web bloque 3.2.1: HTTPS y control de acceso" --pie "UD3: Servidores web"
```
- `simulacro.py` (reproduce byte a byte el simulacro de 3.1.2) crea `<p>_simulacro.html`. Revisar que abre y puntúa.
- `examenes.py` crea `<p>_examen.md`, `<p>_examen_sol.md` y `pdf/<p>_examen.pdf`, `pdf/<p>_examen_sol.pdf` con Marp (instalado en `/opt/homebrew/bin/marp`). Todos están ignorados por git.
- Añadir al menú el simulacro: `{ title: "Simulacro", url: "/UD3/<carpeta con %20 y %C3%B3>/<p>_simulacro.html", external: true }`.

### 8. Menú, comprobación y commit
- `_config.yml` → entradas del bloque: **Teoría** (Gamma, externo), **Prácticas** (`/servidores-web/semana-N/practicas/`), **Test** (`/servidores-web/semana-N/test/`), **Simulacro** (HTML, externo) y, si hay, **Prácticas (zip)**. Seguir el patrón de `u3b1s2`.
- Comprobar que la web compila (`bundle exec jekyll build`) y los permalinks no chocan.
- Commit en español, en el estilo del repo: `UD3 3.2.1: teoría, práctica, test (80 preguntas) y simulacro; entradas en el menú`. No añadir a git `*_test_sol.md`, los exámenes ni `pdf/` (excepto `*_teoria.pdf`).

## Resumen de paradas

| Parada | Qué se aprueba | Quién avanza |
|---|---|---|
| 1 | Idea general de los bloques (por pantalla) | Profesor |
| 2 | `teoria.md` | Profesor |
| 3 | Diapositivas de la teoría en Gamma (enlace) | **Profesor (Gamma)** |
| 4 | Presentación de la práctica en Gamma (enlace) | **Profesor (Gamma)** |
| — | Test, solucionario, simulacro, exámenes, menú | Claude |

## Ficheros de un bloque terminado

```
<p>_teoria.md          fuente de verdad (web + Gamma)
<p>_practicas.md       práctica guiada con puntos de control, P y E
<p>_test.md            80 preguntas
<p>_test_sol.md        solucionario con explicación y §  (ignorado por git)
<p>_simulacro.html     simulacro interactivo
<p>_examen(.md|_sol.md) y pdf/…   exámenes (ignorados por git)
handson/ + <p>_handson.zip        (solo si la práctica lleva material de partida)
```

## Cómo se generó el banco en 3.2.x (reproducible)

Las preguntas se escribieron en un script temporal (no se versiona) con la forma `(sección, enunciado, correcta, [3 falsas], explicación, §)`, y un renderizador que:
1. reparte las letras correctas de forma **exactamente equilibrada** (20 A, 20 B, 20 C, 20 D) con una semilla fija y mezcla las falsas;
2. escribe `<p>_test.md` (con instrucciones y hoja de respuestas) y `<p>_test_sol.md` en el formato exacto de arriba.
Después: `simulacro.py` y `examenes.py` (paso 7). Para volver a generar tras cambiar una pregunta hay que repetir los tres, porque `examenes.py` y el simulacro leen el test y el solucionario.

## Lecciones de la práctica y la teoría (comprobadas ejecutando)

- **Probar siempre en Docker** lo que se cuenta: comandos, códigos y mensajes de error. Nginx 1.30 (`nginx:1.30`), `traefik/whoami` como backend (devuelve las cabeceras que recibe; `?wait=5s` simula lentitud) y `httpd:2.4` solo para `htpasswd`/`ab`.
- Un Nginx con `ssl_certificate` que apunta a ficheros que no existen **no arranca**: la práctica empieza solo en HTTP y añade HTTPS cuando ya hay certificados.
- `openssl` y `curl` de macOS (LibreSSL) no soportan `-addext`/`-ext`: la práctica ejecuta todo **dentro del contenedor** (`docker compose exec web bash`).
- En la imagen oficial `access.log` y `error.log` son enlaces a stdout/stderr: no se pueden leer con `grep` dentro (se cuelga); se leen con `docker compose logs web`, o se define un fichero de log propio.
- Dentro del contenedor el alumno es `127.0.0.1`: sirve para demostrar el 403 por IP sin segundo cliente.
- Docker Desktop (Mac) tarda unos segundos en fallar al conectar con un contenedor **parado** (*No route to host*); en Linux falla al instante. Para provocar un 502 limpio, apuntar a un puerto cerrado; añadir `proxy_connect_timeout 2s` si se apaga un backend.
- Round robin sin `zone` en el `upstream` reparte de forma irregular con varios *workers* (p. ej. 13/7 en 20 peticiones); con `zone` sale 10/10.
- La parte que solo puede hacerse en la VM (Let's Encrypt real, PositiveSSL) **no se puede verificar desde aquí**: marcarla como no probada y pedir al profesor que la pruebe antes de clase.
- **vsftpd en Docker** (4.3): base `debian:bookworm-slim` (el de Alpine se cae con TLS), `init: true` en el servicio (sin él, `Exited (139)` tras la primera sesión FTPS), **sin comentarios al final de línea** en `vsftpd.conf` (sale `Exited (2)` sin mensaje) y `require_ssl_reuse=NO` para el `curl` de macOS (error 522). El modo activo desde el host se cuelga por el NAT de Docker. La contraseña en claro se captura con `nicolaka/netshoot` en `--net container:<ftp>`.
- **OpenLDAP** (4.3): `osixia/openldap:1.5.0` (multiarquitectura). Sus ACL solo dejan leer a uno mismo y al admin: la cuenta de servicio necesita una regla `olcAccess` (`ldapmodify -Y EXTERNAL -H ldapi:///`). Su TLS exige certificado de cliente: StartTLS/LDAPS no se practican. `mod_ldap` cachea 10 min (una baja no se nota hasta reiniciar Apache); `JNDIRealm` no cachea. La solución tiene `prueba.sh`, que comprueba toda la parte local.
