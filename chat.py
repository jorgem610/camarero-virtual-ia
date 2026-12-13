import json
from openai import OpenAI
from config import GROQ_API_KEY, MODEL_CHAT
from tools import TOOLS_CONFIG, run_tool

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY,
)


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


def chat_con_tools(messages, system=None, temperature=0.3):
    fotos = []

    while True:
        mensajes = [{"role": "system", "content": system}] + messages if system else messages

        response = client.chat.completions.create(
            model=MODEL_CHAT,
            messages=mensajes,
            temperature=temperature,
            tools=TOOLS_CONFIG,
        )
        mensaje = response.choices[0].message

        # 📓 apuntar lo que dice el modelo
        asistente = {"role": "assistant", "content": mensaje.content or ""}
        if mensaje.tool_calls:
            asistente["tool_calls"] = [tc.model_dump() for tc in mensaje.tool_calls]
        messages.append(asistente)

        # ¿ya no pide tools? → responde
        if not mensaje.tool_calls:
            return mensaje.content, fotos

        # si pide tools → ejecutarlas
        for tool_call in mensaje.tool_calls:
            args = json.loads(tool_call.function.arguments)
            print(f"   🔧 {args.get('sql')}")
            resultado = run_tool(tool_call.function.name, args)
            print(f"   📦 {resultado}")

            if isinstance(resultado, list):
                for fila in resultado:
                    nombres = [f["nombre"] for f in fotos]
                    if fila.get("imagen_url") and fila.get("nombre") not in nombres:
                        fotos.append(fila)

            # 📓 apuntar el resultado
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(resultado, ensure_ascii=False, default=str),
            })