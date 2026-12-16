<%@ page contentType="text/html; charset=UTF-8" import="java.util.*, comandas.Comun" %>
<% String local = Comun.local(); if (local == null) local = "(local sin configurar)";
   List<String[]> platos = null; String error = null;
   try { platos = Comun.platos(); } catch (Exception e) { error = Comun.error(e); } %>
<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Comandas · <%= local %></title>
<link rel="stylesheet" href="static/estilo.css"></head>
<body>
  <h1>🍽️ <%= local %></h1>
  <p class="pila">Comandas v2 · Java (Tomcat) + MariaDB</p>
<% if (error != null) { %>
  <p class="error">No hay carta: la base de datos no responde (<%= error %>).</p>
<% } else { %>
  <ul>
<%   for (String[] p : platos) { %>    <li><%= p[0] %> <span><%= p[1] %> €</span></li>
<%   } %>  </ul>
<% } %>
  <p><a href="estado">Estado del despliegue</a> · <a href="admin/">Zona de cocina</a></p>
</body></html>
