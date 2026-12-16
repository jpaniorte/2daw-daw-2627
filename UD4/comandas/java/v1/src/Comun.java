package comandas;

import javax.naming.InitialContext;

public class Comun {
    /** Nombre del local, configurado por sistemas como entrada JNDI. Null si no existe. */
    public static String local() {
        try { return (String) new InitialContext().lookup("java:comp/env/comandas/local"); }
        catch (Exception e) { return null; }
    }
}
