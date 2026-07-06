# Jarvis - Asistente personal de voz con IA local

Asistente de voz que corre **100% en local**, sin depender de APIs externas ni de conexión a internet una vez descargados los modelos. Escucha comandos de voz, responde por voz, y usa un modelo de lenguaje (LLM) local para conversación libre.

## Funcionalidades

- 🎙️ **Reconocimiento de voz offline** con [Vosk](https://alphacephei.com/vosk/)
- 🧠 **Conversación con IA local** usando un modelo LLaMA cuantizado (formato `.gguf`, vía `llama-cpp-python`) — no requiere API keys ni pagar por tokens
- 🗣️ **Respuesta por voz** con `pyttsx3`
- 💾 **Memoria persistente**: puedes decirle "acuérdate de..." y luego preguntarle "¿qué recuerdas?"
- 📅 **Consulta de horario semanal**, hora y fecha sin pasar por el LLM (respuestas instantáneas para comandos simples)
- 📚 **Modo estudio**: activa un modo donde el asistente explica temas paso a paso y hace preguntas de repaso

## Arquitectura

El sistema usa un **router de intenciones** simple: antes de llamar al modelo de lenguaje (que es más lento y pesado), revisa si el comando es algo simple como "qué hora es" o "acuérdate de esto". Solo si no reconoce el comando, lo manda al LLM para una respuesta conversacional. Esto hace que el asistente responda instantáneamente a comandos frecuentes, y reserve el LLM para cuando realmente se necesita razonamiento.

```
Voz → Vosk (texto) → Router de intenciones → ┬─ Comando simple → respuesta directa
                                              └─ Conversación libre → LLM local → respuesta
                                                                          ↓
                                                                    Síntesis de voz
```

## Instalación

1. Clona el repositorio e instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. Descarga los modelos necesarios:
   - **Modelo de voz en español (Vosk):** [alphacephei.com/vosk/models](https://alphacephei.com/vosk/models) — recomendado `vosk-model-small-es-0.42`
   - **Modelo de lenguaje (.gguf):** cualquier modelo compatible con `llama-cpp-python`, por ejemplo desde [HuggingFace](https://huggingface.co/models?library=gguf)

3. Edita `config.py` con las rutas donde guardaste los modelos:
   ```python
   VOSK_MODEL_PATH = "ruta/a/tu/modelo/vosk"
   LLAMA_MODEL_PATH = "ruta/a/tu/modelo.gguf"
   ```

4. Ejecuta:
   ```bash
   python jarvis.py
   ```

## Comandos de voz de ejemplo

| Dices | Jarvis hace |
|---|---|
| "Qué hora es" | Dice la hora actual |
| "Qué día es hoy" | Dice la fecha actual |
| "Cuál es mi horario" | Consulta el horario semanal configurado |
| "Acuérdate de comprar leche" | Guarda una nota en memoria |
| "Qué recuerdas" | Lee las notas guardadas |
| "Modo estudio álgebra" | Activa modo de explicación paso a paso sobre ese tema |
| "Salir" | Cierra el asistente |
| Cualquier otra cosa | Responde usando el modelo de lenguaje local |

## Notas técnicas

- El horario semanal (`horario_semanal`) es un ejemplo hardcodeado — se puede adaptar fácilmente a cualquier calendario.
- La memoria se guarda en un archivo `memory.json` local, sin necesidad de base de datos.
- El índice del dispositivo de audio (`AUDIO_DEVICE_INDEX` en `config.py`) puede variar según tu equipo. Para listar tus dispositivos de audio disponibles:
  ```python
  import sounddevice as sd
  print(sd.query_devices())
  ```

## Posibles mejoras futuras

- Integrar reconocimiento de voz por wake-word (ej. "Hey Jarvis") en vez de escucha continua
- Agregar más integraciones (calendario, clima, control de aplicaciones)
- Interfaz gráfica opcional además del modo por voz

---
*Proyecto personal — asistente de voz local construido combinando reconocimiento de voz, LLM local y síntesis de voz.*
