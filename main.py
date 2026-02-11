from core.listener import listen
from core.brain import ai_response
from core.speaker import speak

speak("AI assistant ready")

while True:
    command = listen()

    if not command:
        continue

    ai_response(command)



