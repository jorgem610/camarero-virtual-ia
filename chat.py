import json
import logging
from openai import APIError, OpenAI
from config import GROQ_API_KEY, MODEL_CHAT
from tools import TOOLS_CONFIG, run_tool

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY,
)


MAX_INTENTOS = 3
MENSAJE_FALLO = "¡Uy, me he liado un momento! ¿Me lo puedes preguntar otra vez, por favor? 😊"


def se_puede_reintentar(error, intento):
    # A veces el modelo contesta sin llamar a la tool obligatoria y Groq devuelve un 400
    logging.warning("Error de Groq (intento %s de %s): %s", intento, MAX_INTENTOS, error)
    return intento < MAX_INTENTOS and "did not call a tool" in str(error)


def add_user_message(messages, text):
    messages.append({"role": "user", "content": text})


def add_assistant_message(messages, text):
    messages.append({"role": "assistant", "content": text})


def chat(messages, system=None, temperature=0.3):
    if system:
        messages = [{"role": "system", "content": system}] + messages

    response = client.chat.completions.create(
        model=MODEL_CHAT,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


def procesar_tool(nombre, args_texto, tool_call_id, messages, fotos, pasos):
    args = json.loads(args_texto)
    resultado = run_tool(nombre, args)

    pasos.append({
        "sql": args.get("sql"),
        "filas": len(resultado) if isinstance(resultado, list) else resultado,
    })

    if isinstance(resultado, list):
        for fila in resultado:
            nombres = [f["nombre"] for f in fotos]
            if fila.get("nombre") and fila.get("nombre") not in nombres:
                fotos.append(fila)

    messages.append({
        "role": "tool",
        "tool_call_id": tool_call_id,
        "content": json.dumps(resultado, ensure_ascii=False, default=str),
    })


def chat_con_tools(messages, system=None, temperature=0.3):
    fotos = []
    pasos = []
    primera_vuelta = True
    intento = 1
    while True:
        mensajes = [{"role": "system", "content": system}] + messages if system else messages
        try:
            response = client.chat.completions.create(
                model=MODEL_CHAT,
                messages=mensajes,
                temperature=temperature,
                tools=TOOLS_CONFIG,
                tool_choice="required" if primera_vuelta else "auto",
            )
        except APIError as e:
            if se_puede_reintentar(e, intento):
                intento += 1
                continue
            add_assistant_message(messages, MENSAJE_FALLO)
            return MENSAJE_FALLO, fotos, pasos
        primera_vuelta = False

        mensaje = response.choices[0].message
        asistente = {"role": "assistant", "content": mensaje.content or ""}
        if mensaje.tool_calls:
            asistente["tool_calls"] = [tc.model_dump() for tc in mensaje.tool_calls]
        messages.append(asistente)

        if not mensaje.tool_calls:
            return mensaje.content, fotos, pasos

        for tool_call in mensaje.tool_calls:
            procesar_tool(
                tool_call.function.name,
                tool_call.function.arguments,
                tool_call.id,
                messages, fotos, pasos,
            )

def chat_con_tools_stream(messages, fotos, pasos, system=None, temperature=0.3):
    primera_vuelta = True
    intento = 1
    while True:
        mensajes = [{"role": "system", "content": system}] + messages if system else messages
        texto = ""
        llamadas = {}
        # El error puede llegar al crear el stream o mientras se lee
        try:
            stream = client.chat.completions.create(
                model=MODEL_CHAT,
                messages=mensajes,
                temperature=temperature,
                tools=TOOLS_CONFIG,
                tool_choice="required" if primera_vuelta else "auto",
                stream=True,
            )
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta

                if delta.content:
                    texto += delta.content
                    # En la primera vuelta espera: si no consulta la carta, el error llega tras el texto
                    if not primera_vuelta:
                        yield delta.content

                for tc in delta.tool_calls or []:
                    llamada = llamadas.setdefault(tc.index, {"id": "", "nombre": "", "args": ""})
                    if tc.id:
                        llamada["id"] = tc.id
                    if tc.function and tc.function.name:
                        llamada["nombre"] += tc.function.name
                    if tc.function and tc.function.arguments:
                        llamada["args"] += tc.function.arguments
        except APIError as e:
            if primera_vuelta:
                texto = ""
            # Si ya se ha enseñado texto, reintentar lo repetiría en pantalla
            if se_puede_reintentar(e, intento) and not texto:
                intento += 1
                continue
            aviso = f"\n\n{MENSAJE_FALLO}" if texto else MENSAJE_FALLO
            add_assistant_message(messages, texto + aviso)
            yield aviso
            return
        if primera_vuelta and texto:
            yield texto
        primera_vuelta = False

        asistente = {"role": "assistant", "content": texto}
        if llamadas:
            asistente["tool_calls"] = [
                {"id": l["id"], "type": "function",
                 "function": {"name": l["nombre"], "arguments": l["args"]}}
                for l in llamadas.values()
            ]
        messages.append(asistente)

        if not llamadas:
            return

        for l in llamadas.values():
            procesar_tool(l["nombre"], l["args"], l["id"], messages, fotos, pasos)