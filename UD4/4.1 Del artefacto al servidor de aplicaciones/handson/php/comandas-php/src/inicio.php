<?php
$local = getenv('COMANDAS_LOCAL') ?: '(local sin configurar)';
$platos = [['Paella', '12,50'], ['Gazpacho', '6,00'], ['Tortilla de patatas', '8,00']];
?><!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Comandas · <?= htmlspecialchars($local) ?></title>
<link rel="stylesheet" href="/static/estilo.css"></head>
<body>
  <h1>🍽️ <?= htmlspecialchars($local) ?></h1>
  <p class="pila">Comandas v1 · PHP (PHP-FPM)</p>
  <ul>
<?php foreach ($platos as [$n, $p]): ?>    <li><?= $n ?> <span><?= $p ?> €</span></li>
<?php endforeach; ?>  </ul>
  <p><a href="/estado">Estado del despliegue</a></p>
</body></html>
