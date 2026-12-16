package comandas;

import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.sql.Connection;

/** /health: 200 si la aplicación y la base de datos responden; 503 si no. */
@WebServlet("/health")
public class Health extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res) throws IOException {
        res.setContentType("text/plain; charset=UTF-8");
        try (Connection c = Comun.conexion()) {
            c.createStatement().execute("SELECT 1");
            res.getWriter().println("ok");
        } catch (Exception e) {
            res.setStatus(503);
            res.getWriter().println("bd no disponible: " + Comun.error(e));
        }
    }
}
