from google import genai
from google.genai import types
from config import GEMINI_API_KEY, MODEL
from tools import TOOLS_CONFIG, run_tool

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(api_version="v1beta"),
)

def add_user_message(messages, text):
    messages.append({"role": "user", "parts": [{"text":text}]})

def add_assitant_message(messages, text):
    messages.append({"role":"model", "parts": [{"text":text}]})

def chat(messages, system=None, temperature=0.3):
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=temperature,
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=messages,
        config=config,
    )
    return response.text

def chat_con_tools(messages, system=None, temperature=0.3):
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=temperature,
        tools=[TOOLS_CONFIG],
    )
    fotos = []                                         

    while True:
        response = client.models.generate_content(
            model=MODEL, contents=messages, config=config,
        )
        messages.append(response.candidates[0].content)

        if not response.function_calls:
            return response.text, fotos                

        for llamada in response.function_calls:
            print(f"   🔧 {llamada.args.get('sql')}") 
            resultado = run_tool(llamada)
            print(f"   📦 {resultado}") 
            if isinstance(resultado, list):            
                for fila in resultado:
                    if fila.get("imagen_url") and fila not in fotos:
                        fotos.append(fila)
            messages.append(types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                    name=llamada.name, response={"result": resultado},
                )],
            ))


def chat_con_tools_stream(messages, system=None, temperature=0.3):
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=temperature,
        tools=[TOOLS_CONFIG],
    )

    while True:
        partes = []
        llamadas = []

        for chunk in client.models.generate_content_stream(
            model=MODEL, contents=messages, config=config,
        ):
            if not chunk.candidates or not chunk.candidates[0].content:
                continue
            for parte in chunk.candidates[0].content.parts or []:
                partes.append(parte)
                if parte.function_call:
                    llamadas.append(parte.function_call)
                elif parte.text:
                    print(parte.text, end="", flush=True)

        messages.append(types.Content(role="model", parts=partes))

        if not llamadas:
            print("\n")
            return

        for llamada in llamadas:
            print(f"   🔧 {llamada.args.get('sql')}")
            resultado = run_tool(llamada)
            messages.append(types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                    name=llamada.name,
                    response={"result": resultado},
                )],
            ))