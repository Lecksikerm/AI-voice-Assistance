import speech_recognition as sr
import sounddevice as sd
import numpy as np
import wavio
import tempfile
import os

recognizer = sr.Recognizer()

def listen():
    print("Listening...")
    
    # Record audio using sounddevice
    duration = 5  
    sample_rate = 44100
    
    audio_data = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype=np.int16)
    sd.wait()
    
    # Save to temp wav file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
        wavio.write(tmp_file.name, audio_data, sample_rate, sampwidth=2)
        tmp_path = tmp_file.name
    
    try:
        with sr.AudioFile(tmp_path) as source:
            audio = recognizer.record(source)
            command = recognizer.recognize_google(audio)
            print("You:", command)
            os.remove(tmp_path)
            return command.lower()
    except:
        print("Could not understand")
        os.remove(tmp_path)
        return None