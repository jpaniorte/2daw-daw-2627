package comandas;

import javax.naming.InitialContext;
import javax.sql.DataSource;
import java.sql.*;
import java.util.*;

public class Comun {
    /** Nombre del local, configurado por sistemas como entrada JNDI. Null si no existe. */
    public static String local() {
        try { return (String) new InitialContext().lookup("java:comp/env/comandas/local"); }
        catch (Exception e) { return null; }
    }

    /** Conexión del pool que publica Tomcat como recurso JNDI jdbc/comandas. */
    public static Connection conexion() throws Exception {
        DataSource ds = (DataSource) new InitialContext().lookup("java:comp/env/jdbc/comandas");
        return ds.getConnection();
    }

    /** Platos de la base de datos: cada fila es {nombre, precio}. */
    public static List<String[]> platos() throws Exception {
        List<String[]> l = new ArrayList<>();
        try (Connection c = conexion();
             ResultSet rs = c.createStatement().executeQuery("SELECT nombre, precio FROM platos ORDER BY id")) {
            while (rs.next()) l.add(new String[]{rs.getString(1), rs.getString(2)});
        }
        return l;
    }

    /** Mensaje corto de una excepción, siguiendo la causa raíz. */
    public static String error(Throwable e) {
        while (e.getCause() != null) e = e.getCause();
        return e.getClass().getSimpleName() + ": " + e.getMessage();
    }
}
