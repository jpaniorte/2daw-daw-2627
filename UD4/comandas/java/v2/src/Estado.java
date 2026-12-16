package comandas;

import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import javax.naming.InitialContext;
import java.io.*;

/** Comandas v2 (Java) — página de diagnóstico del despliegue. */
@WebServlet("/estado")
public class Estado extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res) throws IOException {
        res.setContentType("text/plain; charset=UTF-8");
        PrintWriter o = res.getWriter();
        int ok = 0, total = 0;
        o.println("Comandas v2 · Java");
        o.println("Servidor ....... " + getServletContext().getServerInfo() + " (Java " + System.getProperty("java.version") + ")");
        o.println("Contexto ....... " + (req.getContextPath().isEmpty() ? "/" : req.getContextPath()));
        o.println();

        // 1. Configuración externa (JNDI)
        total++;
        String local = Comun.local();
        if (local != null) { ok++; o.println("[OK]    Configuración «comandas/local» = " + local); }
        else o.println("[FALTA] Configuración «comandas/local»: no está definida en el contexto de Tomcat (ver REQUISITOS.md)");

        // 2. Llega a través de Nginx
        total++;
        String realIp = req.getHeader("X-Real-IP");
        if (realIp != null) { ok++; o.println("[OK]    Llega a través de Nginx (X-Real-IP: " + realIp + ")"); }
        else o.println("[FALTA] Llega a través de Nginx: no hay cabecera X-Real-IP (¿acceso directo o Nginx no la envía?)");

        // 3. IP real
        total++;
        String vista = req.getRemoteAddr();
        if (realIp != null && realIp.equals(vista)) { ok++; o.println("[OK]    IP real del cliente = " + vista); }
        else if (realIp == null) o.println("[FALTA] IP real del cliente: la aplicación ve " + vista + " y no puede compararla (falta X-Real-IP)");
        else o.println("[FALTA] IP real del cliente: la aplicación ve " + vista + " (el proxy), pero el cliente es " + realIp);

        // 4. Base de datos
        total++;
        try { int n = Comun.platos().size(); ok++; o.println("[OK]    Base de datos: conectada (" + n + " platos)"); }
        catch (Exception e) { o.println("[FALTA] Base de datos: " + Comun.error(e)); }

        // Sesión (se comprueba a mano: debe seguir contando tras docker compose down + up)
        HttpSession s = req.getSession();
        Integer v = (Integer) s.getAttribute("visitas");
        v = (v == null) ? 1 : v + 1;
        s.setAttribute("visitas", v);

        o.println();
        o.println("Sesión ......... " + s.getId().substring(0, 8) + " · visitas = " + v);
        o.println("Esquema ........ " + req.getScheme());
        o.println("Resultado ...... " + ok + "/" + total + (ok == total ? "  ✔ todo en verde" : ""));
    }
}
