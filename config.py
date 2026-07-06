"""
Configuración de Jarvis.

Edita las rutas de abajo según donde tengas guardados tus modelos.
"""

# Ruta al modelo de reconocimiento de voz (Vosk)
# Descarga el modelo en español desde: https://alphacephei.com/vosk/models
VOSK_MODEL_PATH = r"C:\Users\USER\OneDrive\Documentos\vosk-model-small-es-0.42\vosk-model-small-es-0.42"

# Ruta al modelo de lenguaje (formato .gguf, compatible con llama-cpp-python)
# Ejemplo de modelo usado: capybarahermes-2.5-mistral-7b.Q4_K_M.gguf
LLAMA_MODEL_PATH = r"C:\Users\USER\Downloads\capybarahermes-2.5-mistral-7b.Q4_K_M.gguf"

# Archivo donde se guardan los recuerdos del asistente
MEMORY_FILE = "memory.json"

# Índice del dispositivo de audio de entrada (micrófono).
# Si tienes problemas de audio, ejecuta este código para listar tus dispositivos:
#   import sounddevice as sd; print(sd.query_devices())
AUDIO_DEVICE_INDEX = 2
