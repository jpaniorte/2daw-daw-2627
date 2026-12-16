# Comandas v1 · PHP — Requisitos de despliegue

Entregamos la carpeta **`comandas-php/`**. No hay que modificarla.

## Servidor
- **PHP 8.3** con **PHP-FPM**.
- La **raíz web** es `comandas-php/public/`. La carpeta `src/` **no** debe ser accesible por URL.
- `public/index.php` es el controlador frontal: toda petición que no sea un fichero existente de `public/` debe llegar a él.
- Los estáticos están en `public/static/`.
- La aplicación debe responder en `http://php.localhost/`.

## Configuración
| Variable de entorno | Valor |
|---|---|
| `COMANDAS_LOCAL` | El nombre del local |

## Producción
- Debe funcionar con la configuración de **producción** de PHP (`php.ini-production`): los errores **no** se muestran al visitante.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`. El despliegue está terminado cuando sale **todo en verde**, y la hoja de estilos `GET /static/estilo.css` responde 200.
