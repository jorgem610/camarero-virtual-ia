# Camarero virtual con IA

Chatbot que responde preguntas sobre la carta de un bar: platos, precios, bebidas y alérgenos.
Lo he hecho como proyecto personal para practicar lo que aprendí en el curso "Building with the Claude API" de Anthropic, aplicado a un caso real: la carta de un bar de Soria.

## Qué hace

- Lee la carta a partir de fotos o de un PDF y la guarda en una base de datos.
- El cliente pregunta en lenguaje normal ("¿qué montaditos tenéis?", "¿cuál es el vino más caro?") y el chatbot consulta la base de datos para responder.
- Si la pregunta no tiene nada que ver con la carta, lo dice y no responde.
- Tiene una interfaz web de chat que enseña la foto de los platos.

## Cómo funciona

1. Un router clasifica cada mensaje: saludo, pregunta sobre la carta o fuera de tema.
2. Si es sobre la carta, entra un agente que escribe la consulta SQL que necesita, la ejecuta mediante una tool y responde con los resultados.
3. Por seguridad, la tool solo permite consultas SELECT y devuelve como máximo 50 filas.

La base de datos se configura en el `.env`, así que se puede conectar a otra carta o a otra base de datos sin cambiar el código.

## Tecnologías

- Python
- Gemini API (google-genai)
- SQLAlchemy + SQLite
- Pydantic (para que el modelo devuelva datos con un formato fijo)
- Streamlit (interfaz de chat)

## Cómo probarlo

1. Clona el repositorio y crea un entorno virtual:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Crea un archivo `.env` con:

```
GEMINI_API_KEY="tu_clave"
DATABASE_URL="sqlite:///capote.db"
```

3. Mete las fotos de una carta en la carpeta `carta/` y ejecuta:

```
python crear_bd.py
python importar_carta.py
python cargar_carta.py
```

4. Arranca el chat:

```
streamlit run app.py
```

## Lo próximo que quiero añadir

- Información de alérgenos más fiable
- Pruebas automáticas para medir si responde bien
- Fotos de todos los platos
- Publicarlo online con un QR para las mesas