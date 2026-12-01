
import speech_recognition as sr
import pyttsx3
import datetime

engine = pyttsx3.init()
def speak(text):
    engine.say(text)
    engine.runAndWait()

r = sr.Recognizer()

def listen():
    with sr.Microphone() as source:
        print("Listening...")
        audio = r.listen(source)
        try:
            text = r.recognize_google(audio)
            print("You said:", text)
            return text.lower()
        except:
            speak("Sorry, I didn't understand.")
            return ""

speak("Hello! I am your Raspberry Pi voice assistant.")

while True:
    command = listen()

    if "time" in command:
        speak("The time is " + datetime.datetime.now().strftime("%H:%M"))
    elif "your name" in command:
        speak("I am Pi Assistant.")
    elif "stop" in command or "bye" in command:
        speak("Goodbye!")
        break
    else:
        speak("I don't know that command yet.")
