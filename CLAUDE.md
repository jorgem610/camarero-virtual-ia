# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Camarero virtual: chatbot en Streamlit que responde sobre la carta de un bar (platos, precios, alérgenos) haciendo consultas SQL mediante tool use. El código, los prompts, los textos de la interfaz y los commits están en español.

## Comandos

```powershell
.venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py      # web
python main.py            # el mismo bot en consola

python eval.py            # evals: todas las preguntas de eval_dataset.json, con nota media
python -c "from eval import evaluar_pregunta as e; print(e({'pregunta': '¿Tenéis pizza?', 'debe_incluir': ['no']}))"  # una sola pregunta
```

No hay tests unitarios ni linter. `eval.py` es la única comprobación automática: llama a Groq de verdad y necesita la base de datos cargada con la carta real (los valores esperados del dataset dependen de ella). Ejecútalo después de tocar el prompt, las tools o el bucle de chat.

Preparar los datos, en este orden:

```powershell
python crear_bd.py        # BORRA y recrea la tabla platos
python importar_carta.py  # fotos/PDF de carta/ -> carta.json (Gemini)
python revisar.py         # opcional: lista carta.json para revisar los alérgenos a ojo
python cargar_carta.py    # vacía platos y la rellena desde carta.json
python fotos_demo.py      # opcional: pone la foto de ejemplo a todos los platos
```

`crear_bd.py`, `cargar_carta.py` y `fotos_demo.py` actúan sobre lo que apunte `DATABASE_URL`, que puede ser la base Neon de la demo publicada: compruébalo antes de ejecutarlos. `cargar_carta.py` no guarda `imagen_url`, así que al recargar se pierden las fotos.

## Configuración

`config.py` lee cada variable del entorno o `.env` y, si no está, de `st.secrets` (Streamlit Cloud): `GROQ_API_KEY`, `GEMINI_API_KEY`, `DATABASE_URL`, `NOMBRE_BAR`. Los modelos también se definen ahí. Groq se usa con el SDK de `openai` cambiando `base_url`; Gemini solo para importar la carta.

`carta/`, `carta.json`, `*.db` y las imágenes (salvo `imagenes/torrezno.webp`) están en `.gitignore`.

## Arquitectura

Flujo de un mensaje: `app.py` (o `main.py`) → `router.clasificar` → si es `saludo` o `fuera_de_tema`, respuesta fija sin guardarla en el historial del LLM; si es `carta`, bucle de tool use de `chat.py` → `tools.run_tool` → `db.ejecutar_consulta`.

- **El prompt vive en `main.py`** (`SYSTEM`) y lo importan `app.py` y `eval.py`. Se construye al importar el módulo, consultando el esquema y las categorías en la BD: importar `main` falla si no existe la tabla `platos`, y tras recargar la carta hay que reiniciar la app para que vea categorías nuevas.
- **Dos bucles de chat en `chat.py`**: `chat_con_tools` (consola y evals) devuelve `(respuesta, fotos, pasos)`; `chat_con_tools_stream` (web) es un generador de texto que rellena las listas `fotos` y `pasos` que recibe. Comparten `procesar_tool`, pero la lógica del bucle está duplicada: aplica los cambios en ambos. Los evals no cubren la versión en streaming.
- Ambos fuerzan `tool_choice="required"` en la primera vuelta para que el modelo no conteste sin consultar la carta, y modifican `messages` directamente, añadiendo los mensajes del asistente y de las tools.
- **Los platos se enseñan en tarjetas, no en el texto.** Las tarjetas salen de las filas devueltas por el SQL que tengan columna `nombre` (sin repetir). Por eso el prompt obliga a seleccionar `nombre, precio, imagen_url` y prohíbe nombrar platos en la respuesta. `eval.py` puntúa el texto más las tarjetas.
- `db.ejecutar_consulta` solo acepta consultas que empiecen por `SELECT`, devuelve 50 filas como máximo y añade `precio_texto` ("5,50 €") si hay columna `precio`. Los errores vuelven al modelo como texto para que corrija la consulta.
- El SQL generado tiene que servir en SQLite (local) y en Postgres (producción): los ejemplos del prompt usan `LOWER(col) LIKE` por eso.
- En `app.py` hay dos historiales en `session_state`: `messages` (lo que ve el LLM) y `pantalla` (lo que se pinta, con fotos y pasos).

La demo está en Streamlit Community Cloud; `.github/workflows/despertar.yml` la abre cada 6 horas con Playwright para que no se duerma.
