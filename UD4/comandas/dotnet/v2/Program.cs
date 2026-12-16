// Comandas v2 (.NET): la carta y la página de diagnóstico del despliegue.
using System.Net;
using System.Text;
using Microsoft.AspNetCore.DataProtection;
using MySqlConnector;
using Microsoft.AspNetCore.Mvc;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDataProtection();   // claves en $HOME/.aspnet/DataProtection-Keys
var app = builder.Build();

app.UseStaticFiles();   // sirve wwwroot/

string? Local() => string.IsNullOrWhiteSpace(app.Configuration["Comandas:Local"]) ? null : app.Configuration["Comandas:Local"];
string Html(string s) => WebUtility.HtmlEncode(s);

// Base de datos: la cadena de conexión la aporta sistemas (ConnectionStrings:Comandas)
async Task<List<(string, string)>> Platos()
{
    var cadena = app.Configuration.GetConnectionString("Comandas");
    if (string.IsNullOrWhiteSpace(cadena)) throw new InvalidOperationException("la cadena de conexión ConnectionStrings:Comandas está vacía");
    await using var con = new MySqlConnection(cadena);
    await con.OpenAsync();
    await using var cmd = new MySqlCommand("SELECT nombre, precio FROM platos ORDER BY id", con);
    await using var r = await cmd.ExecuteReaderAsync();
    var l = new List<(string, string)>();
    while (await r.ReadAsync()) l.Add((r.GetString(0), r.GetDecimal(1).ToString("0.00")));
    return l;
}
string Error(Exception e) => $"{e.GetType().Name}: {e.Message}";

app.MapGet("/health", async () =>
{
    try { await Platos(); return Results.Text("ok\n"); }
    catch (Exception e) { return Results.Text($"bd no disponible: {Error(e)}\n", statusCode: 503); }
});

app.MapGet("/", async () =>
{
    var local = Local() ?? "(local sin configurar)";
    List<(string, string)> platos = new(); string? error = null;
    try { platos = await Platos(); } catch (Exception e) { error = Error(e); }
    var sb = new StringBuilder();
    sb.Append($"<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><title>Comandas · {Html(local)}</title>");
    sb.Append("<link rel=\"stylesheet\" href=\"/css/estilo.css\"></head><body>");
    sb.Append($"<h1>🍽️ {Html(local)}</h1><p class=\"pila\">Comandas v2 · .NET (Kestrel) + MariaDB</p>");
    if (error != null) sb.Append($"<p class=\"error\">No hay carta: la base de datos no responde ({Html(error)}).</p>");
    sb.Append("<ul>");
    foreach (var (n, p) in platos) sb.Append($"<li>{Html(n)} <span>{p} €</span></li>");
    sb.Append("</ul><p><a href=\"/estado\">Estado del despliegue</a></p></body></html>");
    return Results.Content(sb.ToString(), "text/html; charset=utf-8");
});

app.MapGet("/estado", async (HttpContext c, [FromServices] IDataProtectionProvider dp) =>
{
    int ok = 0, total = 0;
    var o = new StringBuilder();
    void Fila(bool bien, string texto) { total++; if (bien) ok++; o.AppendLine((bien ? "[OK]    " : "[FALTA] ") + texto); }

    o.AppendLine("Comandas v2 · .NET");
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

    try { var n = (await Platos()).Count; Fila(true, $"Base de datos: conectada ({n} platos)"); }
    catch (Exception e) { Fila(false, $"Base de datos: {Error(e)}"); }

    // Sesión: un contador en una cookie cifrada con las claves de Data Protection.
    // Si las claves se pierden al recrear el contenedor, la cookie deja de valer y vuelve a 1.
    var protector = dp.CreateProtector("Comandas.Visitas");
    int visitas = 0;
    if (c.Request.Cookies.TryGetValue("comandas_visitas", out var cifrada))
        try { visitas = int.Parse(protector.Unprotect(cifrada)); } catch { visitas = 0; }
    visitas++;
    c.Response.Cookies.Append("comandas_visitas", protector.Protect(visitas.ToString()), new CookieOptions { HttpOnly = true });
    var claves = Path.Combine(Environment.GetEnvironmentVariable("HOME") ?? "~", ".aspnet", "DataProtection-Keys");

    o.AppendLine();
    o.AppendLine($"Sesión ......... visitas = {visitas} · claves de cifrado en {claves}");
    o.AppendLine($"Esquema ........ {c.Request.Scheme}");
    o.AppendLine($"Resultado ...... {ok}/{total}" + (ok == total ? "  ✔ todo en verde" : ""));
    return Results.Text(o.ToString(), "text/plain; charset=utf-8");
});

app.Run();
