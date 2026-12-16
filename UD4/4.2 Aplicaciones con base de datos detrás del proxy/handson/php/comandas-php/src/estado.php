<?php
// Comandas v2 (PHP) — página de diagnóstico del despliegue.
header('Content-Type: text/plain; charset=UTF-8');
session_start();   // antes de cualquier salida: envía la cookie PHPSESSID
$ok = 0; $total = 0;
$fila = function (bool $bien, string $texto) use (&$ok, &$total) {
    $total++; if ($bien) $ok++;
    echo ($bien ? "[OK]    " : "[FALTA] ") . $texto . "\n";
};

echo "Comandas v2 · PHP\n";
echo "Servidor ....... " . ($_SERVER['SERVER_SOFTWARE'] ?? '?') . " → PHP " . PHP_VERSION . " (" . php_sapi_name() . ")\n\n";

// 1. Configuración externa
$local = getenv('COMANDAS_LOCAL');
$fila($local !== false && $local !== '', $local ? "Configuración COMANDAS_LOCAL = $local"
    : "Configuración COMANDAS_LOCAL: la variable de entorno no está definida (ver REQUISITOS.md)");

// 2. Servido por Nginx mediante FastCGI
$porNginx = php_sapi_name() === 'fpm-fcgi' && str_starts_with($_SERVER['SERVER_SOFTWARE'] ?? '', 'nginx');
$fila($porNginx, $porNginx ? "Llega a través de Nginx por FastCGI"
    : "Llega a través de Nginx por FastCGI: no (" . ($_SERVER['SERVER_SOFTWARE'] ?? 'servidor desconocido') . ")");

// 3. IP real: con FastCGI, Nginx entrega REMOTE_ADDR directamente
$fila(true, "IP real del cliente = " . $_SERVER['REMOTE_ADDR'] . " (FastCGI la entrega sin cabeceras extra)");

// 4. Configuración de producción
$errores = filter_var(ini_get('display_errors'), FILTER_VALIDATE_BOOLEAN) || ini_get('display_errors') === 'stderr';
$fila(!$errores, !$errores ? "display_errors desactivado (php.ini de producción)"
    : "display_errors está activado: los errores se mostrarían al visitante (falta un php.ini de producción)");

// 5. Base de datos
try { $n = count(platos()); $fila(true, "Base de datos: conectada ($n platos)"); }
catch (Throwable $e) { $fila(false, "Base de datos: " . $e->getMessage()); }

// Sesión (se comprueba a mano: debe seguir contando tras docker compose down + up)
$_SESSION['visitas'] = ($_SESSION['visitas'] ?? 0) + 1;

echo "\nSesión ......... " . substr(session_id(), 0, 8) . " · visitas = {$_SESSION['visitas']} · guardada en " . (session_save_path() ?: sys_get_temp_dir()) . "\n";
echo "php.ini ........ " . (php_ini_loaded_file() ?: '(ninguno)') . "\n";
echo "Resultado ...... $ok/$total" . ($ok === $total ? "  ✔ todo en verde" : "") . "\n";
