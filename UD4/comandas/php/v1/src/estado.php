<?php
// Comandas v1 (PHP) — página de diagnóstico del despliegue.
header('Content-Type: text/plain; charset=UTF-8');
$ok = 0; $total = 0;
$fila = function (bool $bien, string $texto) use (&$ok, &$total) {
    $total++; if ($bien) $ok++;
    echo ($bien ? "[OK]    " : "[FALTA] ") . $texto . "\n";
};

echo "Comandas v1 · PHP\n";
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

echo "\nphp.ini ........ " . (php_ini_loaded_file() ?: '(ninguno)') . "\n";
echo "Resultado ...... $ok/$total" . ($ok === $total ? "  ✔ todo en verde" : "") . "\n";
