import sqlite3

conn = sqlite3.connect("capote.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS platos;

CREATE TABLE platos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria TEXT,
    subcategoria TEXT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    precio REAL,
    por_unidad INTEGER,
    alergenos TEXT,
    imagen_url TEXT
);
""")

conn.commit()
conn.close()
print("✅ Tabla 'platos' creada (vacía)")