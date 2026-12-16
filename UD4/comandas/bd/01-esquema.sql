-- Comandas v2: esquema inicial y datos de ejemplo.
-- Lo ejecuta MariaDB la PRIMERA vez que arranca (carpeta de datos vacía).
CREATE TABLE platos (
  id     INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(80)  NOT NULL,
  precio DECIMAL(5,2) NOT NULL
);

INSERT INTO platos (nombre, precio) VALUES
  ('Paella valenciana', 13.50),
  ('Arroz a banda',     12.00),
  ('Esgarraet',          7.50),
  ('Coca de mollitas',   4.00);
