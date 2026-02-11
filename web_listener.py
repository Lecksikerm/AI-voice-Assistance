from flask import Flask, render_template_string, request, jsonify
import datetime
import webbrowser
import os
from dotenv import load_dotenv
from google import genai


load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("⚠️ GEMINI_API_KEY not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

app = Flask(__name__)


AVAILABLE_MODEL = None

if API_KEY:
    try:
        models = client.models.list()
        for m in models:
            if "generateContent" in str(m.supported_actions):
                AVAILABLE_MODEL = m.name
                break

        if AVAILABLE_MODEL:
            print(f"✅ Using Gemini model: {AVAILABLE_MODEL}")
        else:
            print("⚠️ No compatible Gemini model found.")

    except Exception as e:
        print(f"⚠️ Model detection failed: {e}")


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Nexus Voice Assistant</title>
<style>
body { font-family: Arial; text-align: center; padding: 50px; background: #1a1a2e; color: white; }
button { font-size: 24px; padding: 20px 40px; border-radius: 50%; border: none; cursor: pointer; background: #e94560; }
button.listening { background: #4ecca3; animation: pulse 1s infinite; }
@keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.1); } 100% { transform: scale(1); } }
#status { margin: 20px; font-size: 18px; color: #aaa; }
#you { color: #4ecca3; font-size: 20px; }
#assistant { color: #f9a825; font-size: 20px; min-height: 30px; }
</style>
</head>
<body>
<h1>🎙️ Nexus Voice Assistant</h1>
<button id="micBtn" onclick="toggleListening()">🎤</button>
<p id="status">Click microphone to start</p>
<p id="you"></p>
<p id="assistant"></p>

<script>
let recognition;
let isListening = false;

function toggleListening() {
    if (isListening) stopListening();
    else startListening();
}

function startListening() {

    // 🔴 Check browser support first
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        document.getElementById('status').textContent =
            "Speech Recognition not supported in this browser. Use Google Chrome.";
        return;
    }

    recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.continuous = false;

    recognition.onstart = function() {
        isListening = true;
        document.getElementById('micBtn').classList.add('listening');
        document.getElementById('status').textContent = 'Listening...';
    };

    recognition.onresult = function(event) {
        const command = event.results[0][0].transcript;
        document.getElementById('you').textContent = 'You: ' + command;
        document.getElementById('status').textContent = 'Processing...';

        fetch('/process', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({command: command})
        })
        .then(res => res.json())
        .then(data => {
            document.getElementById('assistant').textContent = 'Assistant: ' + data.response;
            document.getElementById('status').textContent = 'Click microphone again';
            speak(data.response);
        })
        .catch(err => {
            document.getElementById('status').textContent = 'Backend error occurred';
            console.error(err);
        });

        stopListening();
    };

    recognition.onerror = function(event) {
        console.log("Speech error:", event.error);

        if (event.error === "not-allowed") {
            document.getElementById('status').textContent =
                "Microphone permission denied. Allow access and refresh.";
        }
        else if (event.error === "no-speech") {
            document.getElementById('status').textContent =
                "No speech detected. Try again.";
        }
        else {
            document.getElementById('status').textContent =
                "Speech recognition error: " + event.error;
        }

        stopListening();
    };

    recognition.start();
}

function stopListening() {
    if (recognition) recognition.stop();
    isListening = false;
    document.getElementById('micBtn').classList.remove('listening');
}

function speak(text) {
    const utterance = new SpeechSynthesisUtterance(text);
    window.speechSynthesis.speak(utterance);
}
</script>

</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/process", methods=["POST"])
def process():
    data = request.get_json()
    command = data.get("command", "")
    response = get_ai_response(command)
    return jsonify({"response": response})



def get_ai_response(command):
    command = command.lower().strip()

    # Basic local commands
    if command in ["exit", "stop", "goodbye"]:
        return "Goodbye!"

    if command in ["hello", "hi", "hey"]:
        return "Hello! How can I help you?"

    if "time" in command:
        return f"The time is {datetime.datetime.now().strftime('%H:%M')}."

    if "date" in command or "today" in command:
        return f"Today's date is {datetime.date.today()}."

    if command.startswith("open "):
        if "youtube" in command:
            webbrowser.open("https://youtube.com")
            return "Opening YouTube."
        if "google" in command:
            webbrowser.open("https://google.com")
            return "Opening Google."
        if "github" in command:
            webbrowser.open("https://github.com")
            return "Opening GitHub."

    # Gemini AI fallback
    try:
        if not API_KEY:
            return "Gemini API key missing."

        if not AVAILABLE_MODEL:
            return "No Gemini model available for this project."

        response = client.models.generate_content(
            model=AVAILABLE_MODEL,
            contents=f"You are Nexus, a voice assistant. Reply in 1-2 short sentences. User: {command}"
        )

        if response and hasattr(response, "text") and response.text:
            return response.text.strip()

        return "No response generated."

    except Exception as e:
        print("Gemini API Error:", e)

        error_text = str(e).lower()
        if "quota" in error_text:
            return "API quota exceeded. Enable billing in Google Cloud."
        if "not found" in error_text:
            return "Requested model not available."
        if "api key" in error_text:
            return "Invalid Gemini API key."

        return "AI service temporarily unavailable."

if __name__ == "__main__":
    print("=" * 50)
    print("🎙️ Nexus Voice Assistant Started")
    print("Open http://localhost:5000")
    print("=" * 50)

    app.run(debug=True, host="0.0.0.0", port=5000)

