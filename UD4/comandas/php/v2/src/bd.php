<?php
// Conexión a la base de datos con los datos que aporta sistemas en variables de entorno.
function bd(): PDO {
    static $pdo = null;
    if ($pdo === null) {
        if (!extension_loaded('pdo_mysql')) {
            throw new RuntimeException('falta la extensión pdo_mysql en PHP');
        }
        $dsn = sprintf('mysql:host=%s;port=%s;dbname=%s;charset=utf8mb4',
            getenv('DB_HOST') ?: 'db', getenv('DB_PORT') ?: '3306', getenv('DB_NAME') ?: 'comandas');
        $pdo = new PDO($dsn, getenv('DB_USER') ?: '', getenv('DB_PASSWORD') ?: '',
            [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_TIMEOUT => 3]);
    }
    return $pdo;
}
function platos(): array {
    return bd()->query('SELECT nombre, precio FROM platos ORDER BY id')->fetchAll(PDO::FETCH_NUM);
}
