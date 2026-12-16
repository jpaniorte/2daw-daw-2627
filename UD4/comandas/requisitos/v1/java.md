# Comandas v1 · Java — Requisitos de despliegue

Entregamos **`comandas.war`**. No hay que modificarlo: todo lo que cambia entre entornos se configura en el servidor.

## Servidor
- **Tomcat 10.1** o superior (la aplicación usa `jakarta.servlet`, Servlet 6.0) con **Java 17**.
- La aplicación debe responder en la **raíz** del dominio: `http://java.localhost/` (no en `/comandas/`).

## Configuración
| Nombre JNDI | Tipo | Valor |
|---|---|---|
| `comandas/local` | `java.lang.String` | El nombre del local (el que queráis) |

## Seguridad
- `/admin/` exige el rol **`jefe-cocina`** (autenticación BASIC, ya declarada en `WEB-INF/web.xml`).
- Debe existir el usuario **`jefe`** con ese rol. La contraseña la decide sistemas.

## Proxy
- La aplicación estará detrás de un proxy inverso que debe enviar `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`.
- Necesitamos que la aplicación vea la **IP real del cliente** (`request.getRemoteAddr()`), no la del proxy.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`. El despliegue está terminado cuando sale **todo en verde**.
