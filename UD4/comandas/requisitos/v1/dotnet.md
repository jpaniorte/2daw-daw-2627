# Comandas v1 · .NET — Requisitos de despliegue

Entregamos la carpeta **`comandas-dotnet/`**, resultado de `dotnet publish` (publicación *framework-dependent*). No hay que modificarla.

## Servidor
- **Runtime de ASP.NET Core 8.0** (no hace falta el SDK). Se arranca con `dotnet Comandas.dll`.
- La aplicación sirve sus propios estáticos (`wwwroot/`).
- La aplicación debe responder en `http://dotnet.localhost/`.

## Configuración
| Clave | Valor |
|---|---|
| `Comandas:Local` | El nombre del local (en `appsettings.json` está vacía) |

## Seguridad
- No debe ejecutarse como `root`.

## Proxy
- El proxy debe enviar `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`.
- Necesitamos la **IP real del cliente**. La aplicación usa el *middleware* estándar de cabeceras reenviadas de ASP.NET Core, que se activa por configuración.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`. El despliegue está terminado cuando sale **todo en verde**.
