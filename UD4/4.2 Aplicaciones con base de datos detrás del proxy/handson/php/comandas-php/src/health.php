<?php
header('Content-Type: text/plain; charset=UTF-8');
try { bd()->query('SELECT 1'); echo "ok\n"; }
catch (Throwable $e) { http_response_code(503); echo "bd no disponible: " . $e->getMessage() . "\n"; }
