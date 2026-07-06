"""
Jarvis - Asistente personal de voz con IA local

Combina:
- Reconocimiento de voz offline (Vosk)
- Un modelo de lenguaje local (LLaMA vía llama-cpp-python)
- Síntesis de voz (pyttsx3)
- Memoria persistente en JSON
- Un router de intenciones para comandos rápidos (hora, fecha, horario, memoria)
  sin necesidad de pasar por el LLM

Todo corre 100% local: no depende de APIs externas ni de internet
una vez descargados los modelos.
"""

import datetime
import os
import queue
import json

import sounddevice as sd
import vosk
import pyttsx3
from llama_cpp import Llama

import config

# =====================
# CONFIGURACIÓN
# =====================

SYSTEM_PROMPT = """
Sos Jarvis, asistente personal del usuario.
Respondés en español.
Sos claro, directo y práctico.
Ayudás con estudio, organización y decisiones.
No divagás. No inventás datos.
Si no sabés algo, lo decís.
"""

# =====================
# MEMORIA
# =====================

def load_memory():
    if not os.path.exists(config.MEMORY_FILE):
        return {"notes": []}
    with open(config.MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(memory):
    with open(config.MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

# =====================
# VOZ (salida)
# =====================

engine = pyttsx3.init()
engine.setProperty("rate", 170)


def hablar(texto):
    print(f"🗣️ Jarvis: {texto}")
    engine.say(texto)
    engine.runAndWait()

# =====================
# VOZ (entrada - Vosk)
# =====================

if not os.path.exists(config.VOSK_MODEL_PATH):
    print("❌ Modelo de Vosk no encontrado. Revisa la ruta en config.py")
    exit()

vosk_model = vosk.Model(config.VOSK_MODEL_PATH)
q = queue.Queue()


def callback(indata, frames, time, status):
    if status:
        print("⚠️", status)
    q.put(bytes(indata))


def escuchar():
    with sd.RawInputStream(
        samplerate=16000,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=callback,
        device=config.AUDIO_DEVICE_INDEX
    ):
        rec = vosk.KaldiRecognizer(vosk_model, 16000)
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                texto = json.loads(rec.Result()).get("text", "")
                if texto:
                    return texto

# =====================
# LLM
# =====================

print("🔁 Cargando modelo LLaMA...")
llm = Llama(model_path=config.LLAMA_MODEL_PATH, n_ctx=2048)
print("✅ Modelo cargado.")

# =====================
# HORARIO SEMANAL (ejemplo, personalizable)
# =====================

horario_semanal = {
    "lunes": [("06:00", "08:00", "Cultura física y deportiva")],
    "martes": [("10:00", "12:00", "Álgebra lineal"), ("16:30", "18:30", "Química")],
    "miércoles": [("06:00", "09:00", "Fundamentos de programación"),
                  ("14:30", "16:30", "Taller de lenguaje")],
    "jueves": [("09:00", "12:00", "Química"), ("19:00", "21:00", "Clase")],
    "viernes": [("10:00", "12:00", "Clase"),
                ("16:30", "18:30", "Taller de lenguaje")],
    "sábado": [],
    "domingo": []
}


def obtener_actividad_actual():
    ahora = datetime.datetime.now()
    dia = ahora.strftime("%A").lower()
    hora = ahora.strftime("%H:%M")
    actividades = horario_semanal.get(dia, [])

    for inicio, fin, nombre in actividades:
        if inicio <= hora <= fin:
            return f"Ahora estás en clase de {nombre}."

    if actividades:
        return "Hoy tenés: " + ", ".join(f"{n} ({i}-{f})" for i, f, n in actividades)

    return "Hoy no tenés clases."

# =====================
# ROUTER DE INTENCIONES
# =====================

def router_intencion(texto):
    texto = texto.lower()

    if texto.startswith(("acuérdate de", "acuerdate de")):
        return "guardar_memoria"
    if "qué recuerdas" in texto or "que recuerdas" in texto:
        return "leer_memoria"
    if texto.startswith("modo estudio"):
        return "modo_estudio"
    if texto in ["salir del modo estudio", "terminar estudio"]:
        return "salir_modo_estudio"
    if "horario" in texto or "clase" in texto:
        return "horario"
    if "hora" in texto:
        return "hora"
    if "fecha" in texto or "día" in texto or "dia" in texto:
        return "fecha"
    if texto in ["salir", "terminar", "adiós", "adios"]:
        return "salir"

    return "llm"

# =====================
# LOOP PRINCIPAL
# =====================

def main():
    modo_estudio = False
    tema_estudio = ""

    hablar("Hola, soy Jarvis. ¿En qué puedo ayudarte?")

    while True:
        texto_usuario = escuchar()
        print(f"🧑 Dijiste: {texto_usuario}")
        accion = router_intencion(texto_usuario)

        if accion == "salir":
            hablar("Hasta luego.")
            break

        if accion == "salir_modo_estudio":
            modo_estudio = False
            tema_estudio = ""
            hablar("Modo estudio desactivado.")
            continue

        if accion == "horario":
            hablar(obtener_actividad_actual())
            continue

        if accion == "hora":
            hablar(f"Son las {datetime.datetime.now().strftime('%H:%M')}.")
            continue

        if accion == "fecha":
            hablar(f"Hoy es {datetime.datetime.now().strftime('%d de %B de %Y')}.")
            continue

        if accion == "guardar_memoria":
            memoria = load_memory()
            recuerdo = texto_usuario.replace("acuérdate de", "").replace("acuerdate de", "").strip()
            memoria["notes"].append({"texto": recuerdo, "fecha": datetime.datetime.now().isoformat()})
            save_memory(memoria)
            hablar("Listo. Lo voy a recordar.")
            continue

        if accion == "leer_memoria":
            memoria = load_memory()
            if not memoria["notes"]:
                hablar("No tengo recuerdos guardados.")
            else:
                hablar("Recuerdo: " + ". ".join(n["texto"] for n in memoria["notes"]))
            continue

        if accion == "modo_estudio":
            modo_estudio = True
            tema_estudio = texto_usuario.replace("modo estudio", "").strip()
            hablar(f"Modo estudio activado. Tema: {tema_estudio}")
            continue

        if modo_estudio:
            prompt = f"""
{SYSTEM_PROMPT}

Estás en MODO ESTUDIO.
Tema: {tema_estudio}

Explicá paso a paso y luego hacé una pregunta corta.

Usuario: {texto_usuario}
Jarvis:
"""
            respuesta = llm(prompt, max_tokens=300, stop=["Usuario:"])
            hablar(respuesta["choices"][0]["text"].strip())
            continue

        # LLM normal (conversación libre, usando memoria como contexto)
        memoria = load_memory()
        recuerdos = "\n".join(f"- {n['texto']}" for n in memoria["notes"])

        prompt = f"""
{SYSTEM_PROMPT}

Recuerdos del usuario:
{recuerdos if recuerdos else "No hay recuerdos."}

Usuario: {texto_usuario}
Jarvis:
"""
        respuesta = llm(prompt, max_tokens=200, stop=["Usuario:"])
        hablar(respuesta["choices"][0]["text"].strip())


if __name__ == "__main__":
    main()
