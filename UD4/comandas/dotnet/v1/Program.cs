// Comandas v1 (.NET): la carta y la página de diagnóstico del despliegue.
using System.Net;
using System.Text;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.UseStaticFiles();   // sirve wwwroot/

string? Local() => string.IsNullOrWhiteSpace(app.Configuration["Comandas:Local"]) ? null : app.Configuration["Comandas:Local"];
string Html(string s) => WebUtility.HtmlEncode(s);

app.MapGet("/", () =>
{
    var local = Local() ?? "(local sin configurar)";
    var platos = new[] { ("Paella", "12,50"), ("Gazpacho", "6,00"), ("Tortilla de patatas", "8,00") };
    var sb = new StringBuilder();
    sb.Append($"<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><title>Comandas · {Html(local)}</title>");
    sb.Append("<link rel=\"stylesheet\" href=\"/css/estilo.css\"></head><body>");
    sb.Append($"<h1>🍽️ {Html(local)}</h1><p class=\"pila\">Comandas v1 · .NET (Kestrel)</p><ul>");
    foreach (var (n, p) in platos) sb.Append($"<li>{Html(n)} <span>{p} €</span></li>");
    sb.Append("</ul><p><a href=\"/estado\">Estado del despliegue</a></p></body></html>");
    return Results.Content(sb.ToString(), "text/html; charset=utf-8");
});

app.MapGet("/estado", (HttpContext c) =>
{
    int ok = 0, total = 0;
    var o = new StringBuilder();
    void Fila(bool bien, string texto) { total++; if (bien) ok++; o.AppendLine((bien ? "[OK]    " : "[FALTA] ") + texto); }

    o.AppendLine("Comandas v1 · .NET");
    o.AppendLine($"Servidor ....... Kestrel (.NET {Environment.Version}), entorno {app.Environment.EnvironmentName}");
    o.AppendLine();

    var local = Local();
    Fila(local != null, local != null ? $"Configuración Comandas:Local = {local}"
        : "Configuración Comandas:Local: está vacía en appsettings.json y no llega por variable de entorno (ver REQUISITOS.md)");

    string? realIp = c.Request.Headers["X-Real-IP"].FirstOrDefault();
    Fila(realIp != null, realIp != null ? $"Llega a través de Nginx (X-Real-IP: {realIp})"
        : "Llega a través de Nginx: no hay cabecera X-Real-IP (¿acceso directo o Nginx no la envía?)");

    var ip = c.Connection.RemoteIpAddress;
    var vista = (ip != null && ip.IsIPv4MappedToIPv6 ? ip.MapToIPv4() : ip)?.ToString() ?? "?";
    if (realIp != null && realIp == vista) Fila(true, $"IP real del cliente = {vista}");
    else if (realIp != null) Fila(false, $"IP real del cliente: la aplicación ve {vista} (el proxy), pero el cliente es {realIp}");
    else Fila(false, $"IP real del cliente: la aplicación ve {vista} y no puede compararla (falta X-Real-IP)");

    var usuario = Environment.UserName;
    Fila(usuario != "root", usuario != "root" ? $"Se ejecuta sin privilegios (usuario {usuario})"
        : "Se ejecuta como root: la imagen trae un usuario sin privilegios que no se está usando");

    o.AppendLine();
    o.AppendLine($"Esquema ........ {c.Request.Scheme}");
    o.AppendLine($"Resultado ...... {ok}/{total}" + (ok == total ? "  ✔ todo en verde" : ""));
    return Results.Text(o.ToString(), "text/plain; charset=utf-8");
});

app.Run();
