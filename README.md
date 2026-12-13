# Camarero virtual con IA

Chatbot que responde preguntas sobre la carta de un bar: platos, bebidas, precios y alérgenos.
El cliente escanea un QR en la mesa y pregunta desde el móvil, como si hablara con un camarero.

Lo he probado con la carta real de un bar de Soria. Las fotos de los platos son de ejemplo.

**Demo:** https://carta-ia-demo.streamlit.app

## Qué hace

- Responde preguntas como "¿qué montaditos tenéis?" o "¿cuál es el vino más caro?".
- Enseña cada plato en una tarjeta con su foto, nombre y precio.
- Tiene en cuenta empates (si hay varios platos con el precio más bajo, salen todos).
- Si le preguntas algo que no es de la carta, te dice que solo puede ayudarte con la carta.
- Con los alérgenos da lo que pone la carta y siempre recomienda confirmarlo con el personal.
- Un desplegable enseña la consulta SQL que ha hecho el bot por detrás.

## Cómo funciona

1. **Importar la carta:** saco una foto a la carta y Gemini la lee y la convierte en JSON (salida estructurada con Pydantic).
2. **Base de datos:** guardo los platos en Postgres (Neon). Con SQLAlchemy funciona también con SQLite o cualquier otra BD, solo cambiando `DATABASE_URL`.
3. **Router:** antes de nada, un LLM clasifica el mensaje en saludo, carta o fuera de tema. Así no gasto llamadas en lo que no hace falta.
4. **Tool use:** el LLM no conoce la carta. Tiene una herramienta `consultar_carta` para hacer consultas SQL (solo SELECT y con límite de filas). Él decide qué consultar, mi código la ejecuta y le devuelve el resultado.
5. **Web:** chat con Streamlit, publicado en Streamlit Community Cloud.

## Evals

Para comprobar que el bot responde bien, tengo un dataset de preguntas con lo que debe contener cada respuesta (`eval_dataset.json`).
`eval.py` le hace todas las preguntas y le pone nota. Lo uso cada vez que cambio el prompt, para ver si mejora o si he roto algo.

```
python eval.py
📊 Nota media: 10.0/10
```

## Tecnologías

- Python
- Groq (`gpt-oss-120b`) para el chat y el router
- Gemini para leer las fotos de la carta
- SQLAlchemy + Postgres (Neon)
- Pydantic
- Streamlit

## Cómo probarlo en local

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Crea un archivo `.env`:

```
GROQ_API_KEY="tu_clave"
GEMINI_API_KEY="tu_clave"
DATABASE_URL="sqlite:///carta.db"
NOMBRE_BAR="Nombre de tu bar"
```

Mete las fotos de la carta en la carpeta `carta/` y ejecuta:

```bash
python crear_bd.py
python importar_carta.py
python cargar_carta.py
streamlit run app.py
```

## Próximos pasos

- Completar los alérgenos de todos los platos.
- Respuestas en streaming (letra a letra).
- Un frontend propio en Angular con una API en FastAPI.