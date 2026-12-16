<%@ page contentType="text/html; charset=UTF-8" import="comandas.Comun" %>
<% String local = Comun.local(); if (local == null) local = "(local sin configurar)"; %>
<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Comandas · <%= local %></title>
<link rel="stylesheet" href="static/estilo.css"></head>
<body>
  <h1>🍽️ <%= local %></h1>
  <p class="pila">Comandas v1 · Java (Tomcat)</p>
  <ul>
    <li>Paella <span>12,50 €</span></li>
    <li>Gazpacho <span>6,00 €</span></li>
    <li>Tortilla de patatas <span>8,00 €</span></li>
  </ul>
  <p><a href="estado">Estado del despliegue</a> · <a href="admin/">Zona de cocina</a></p>
</body></html>
