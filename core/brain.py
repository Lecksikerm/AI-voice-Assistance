from core.speaker import speak
import datetime
import webbrowser
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Initialize Gemini model
model = genai.GenerativeModel('gemini-pro')

def ai_response(command):
    command = command.lower()

    # ===== YOUR EXISTING COMMANDS (instant, no API call) =====
    
    if "hello" in command or "hi" in command:
        speak("Hello. How can I assist you today?")
        return

    elif "how are you" in command:
        speak("I am functioning perfectly")
        return

    elif "your name" in command:
        speak("My name is Nexus, your AI assistant")
        return

    elif "who created you" in command:
        speak("I was created using Python as an internship project")
        return

    elif "time" in command:
        now = datetime.datetime.now().strftime("%H:%M")
        speak(f"The time is {now}")
        return

    elif "date" in command or "today" in command:
        today = datetime.date.today()
        speak(f"Today's date is {today}")
        return

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")
        return

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://google.com")
        return

    elif "open github" in command:
        speak("Opening GitHub")
        webbrowser.open("https://github.com")
        return

    elif "open vscode" in command or "open visual studio" in command:
        speak("Opening Visual Studio Code")
        os.system("code")
        return

    elif "open chrome" in command:
        speak("Opening Chrome")
        os.system("start chrome")
        return

    elif "stop" in command or "exit" in command:
        speak("Shutting down. Goodbye.")
        exit()

    # ===== NEW: AI-POWERED RESPONSE FOR ANY QUESTION =====
    else:
        try:
            prompt = f"You are Nexus, a helpful AI voice assistant. Keep your response concise (1-2 sentences) for voice output. User asked: {command}"
            
            response = model.generate_content(prompt)
            answer = response.text.strip()
            
            speak(answer)
            
        except Exception as e:
            speak("I'm having trouble connecting to my knowledge base. Please check your internet connection.")
            print(f"Error: {e}")



