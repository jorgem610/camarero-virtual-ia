from sqlalchemy import create_engine, inspect, text
from config import DATABASE_URL

engine = create_engine(DATABASE_URL)

def obtener_esquema():
    inspector = inspect(engine)
    texto = ""

    for tabla in inspector.get_table_names():
        texto += f"Tabla: {tabla}\n"
        for columna in inspector.get_columns(tabla):
            texto += f" -{columna['name']} ({columna['type']})\n"

    return texto

def ejecutar_consulta(sql):
    consulta = sql.strip().rstrip(";")
    if not consulta.lower().startswith("select"):
        return "Error: solo se permiten consultas SELECT."
    with engine.connect() as conn:
        resultado = conn.execute(text(consulta))
        filas = resultado.fetchmany(50)
        columnas = list(resultado.keys())
    datos = [dict(zip(columnas, fila)) for fila in filas]
    for fila in datos:
        if isinstance(fila.get("precio"), (int, float)):
            fila["precio_texto"] = f"{fila['precio']:.2f} €".replace(".", ",")
    return datos

def obtener_categorias():                                         
    filas = ejecutar_consulta("SELECT DISTINCT categoria FROM platos")
    return ", ".join(f["categoria"] for f in filas)