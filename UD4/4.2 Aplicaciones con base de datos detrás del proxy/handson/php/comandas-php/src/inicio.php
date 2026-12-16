<?php
$local = getenv('COMANDAS_LOCAL') ?: '(local sin configurar)';
$error = null;
try { $platos = platos(); } catch (Throwable $e) { $platos = []; $error = $e->getMessage(); }
?><!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Comandas · <?= htmlspecialchars($local) ?></title>
<link rel="stylesheet" href="/static/estilo.css"></head>
<body>
  <h1>🍽️ <?= htmlspecialchars($local) ?></h1>
  <p class="pila">Comandas v2 · PHP (PHP-FPM) + MariaDB</p>
<?php if ($error): ?>  <p class="error">No hay carta: la base de datos no responde (<?= htmlspecialchars($error) ?>).</p>
<?php endif; ?>  <ul>
<?php foreach ($platos as [$n, $p]): ?>    <li><?= htmlspecialchars($n) ?> <span><?= htmlspecialchars($p) ?> €</span></li>
<?php endforeach; ?>  </ul>
  <p><a href="/estado">Estado del despliegue</a></p>
</body></html>
