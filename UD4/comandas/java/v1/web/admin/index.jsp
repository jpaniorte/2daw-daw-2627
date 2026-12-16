<%@ page contentType="text/html; charset=UTF-8" %>
<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Zona de cocina</title>
<link rel="stylesheet" href="../static/estilo.css"></head>
<body><h1>👨‍🍳 Zona de cocina</h1>
<p>Hola, <strong><%= request.getRemoteUser() %></strong>. Tienes el rol <code>jefe-cocina</code>.</p>
<p><a href="../">Volver</a></p></body></html>
