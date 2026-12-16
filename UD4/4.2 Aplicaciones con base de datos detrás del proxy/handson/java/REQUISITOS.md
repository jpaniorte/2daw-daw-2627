# Comandas v2 · Java — Requisitos de despliegue

Entregamos **`comandas.war`** (v2). Todo lo de la v1 sigue igual (Tomcat 10.1 + Java 17, raíz del dominio en `http://java.localhost/`, `comandas/local`, usuario `jefe` con rol `jefe-cocina`, IP real detrás del proxy). **Novedades:**

## Base de datos
- **MariaDB 11**, base de datos `comandas`, con un **usuario propio** (no `root`).
- El esquema y los datos iniciales están en `initdb/01-esquema.sql`.
- La aplicación pide un recurso JNDI:

| Nombre JNDI | Tipo |
|---|---|
| `jdbc/comandas` | `javax.sql.DataSource` |

- *Driver*: **MariaDB Connector/J** (`org.mariadb.jdbc.Driver`), URL `jdbc:mariadb://<servidor>:3306/comandas`. No va dentro del WAR. Descarga: `https://repo1.maven.org/maven2/org/mariadb/jdbc/mariadb-java-client/3.5.6/mariadb-java-client-3.5.6.jar`
- La contraseña **no** puede estar escrita en ningún fichero del repositorio.

## Sesiones
- Las sesiones de los usuarios (`JSESSIONID`) deben **sobrevivir** a la recreación del contenedor (`docker compose down` + `up`).

## Salud
- `GET /health` responde **200** si la aplicación y la base de datos funcionan, y **503** si no.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`, y un contador de visitas de la sesión.
