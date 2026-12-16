# Comandas v2 · .NET — Requisitos de despliegue

Entregamos **`comandas-dotnet/`** (v2). Todo lo de la v1 sigue igual (runtime ASP.NET Core 8.0, `Comandas:Local`, sin `root`, IP real detrás del proxy, `http://dotnet.localhost/`). **Novedades:**

## Base de datos
- **MariaDB 11**, base de datos `comandas`, con un **usuario propio** (no `root`). Esquema inicial en `initdb/01-esquema.sql`.
- El *driver* (MySqlConnector) ya va dentro del artefacto.

| Clave | Valor |
|---|---|
| `ConnectionStrings:Comandas` | `Server=<servidor>;Port=3306;Database=comandas;User=<usuario>;Password=<contraseña>` |

La contraseña **no** puede estar escrita en ningún fichero del repositorio.

## Sesiones
- El contador de visitas va en una cookie cifrada con las claves de **Data Protection** de ASP.NET Core. Esas claves se guardan en `$HOME/.aspnet/DataProtection-Keys` y deben **sobrevivir** a la recreación del contenedor (si no, todas las cookies dejan de valer).

## Salud
- `GET /health` responde **200** si la aplicación y la base de datos funcionan, y **503** si no.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`, el contador de visitas y dónde están las claves.
