<?php
// Controlador frontal: todas las peticiones dinámicas entran por aquí.
$ruta = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
switch ($ruta) {
    case '/':        require __DIR__ . '/../src/inicio.php'; break;
    case '/estado':  require __DIR__ . '/../src/estado.php'; break;
    default:         http_response_code(404); echo "No encontrado\n";
}
