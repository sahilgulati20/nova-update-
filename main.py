from gtts import gTTS
from playsound import playsound
import speech_recognition as sr
import datetime
import random
import os
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from login import click_login_button
from location import enter_location_details
from options import read_ride_options
from confirm_and_request import confirm_and_request_ride

# === FIREBASE SETUP ===
import firebase_admin
from firebase_admin import credentials, firestore

# Path to your Firebase service account key JSON
FIREBASE_CRED_PATH = "C:\\Users\\gulat\\OneDrive\\Desktop\\firebase nova\\nova-agentic-ai\\serviceAccountKey.json"

if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CRED_PATH)
    firebase_admin.initialize_app(cred)
db = firestore.client()

# === GLOBAL LANGUAGE VARIABLE ===
selected_language = "en"   # 'en' for English, 'hi' for Hindi
speech_recognition_lang = "en-IN"

# === LANGUAGE CHOICE FUNCTION ===
def choose_language():
    global selected_language, speech_recognition_lang
    print("\n Choose your language / अपनी भाषा चुनें:")
    print("1. English")
    print("2. हिन्दी")

    recognizer = sr.Recognizer()
    with sr.Microphone() as mic:
        nova_speak("Choose your language: say 1 for English or 2 for Hindi.")
        try:
            recognizer.adjust_for_ambient_noise(mic)
            audio = recognizer.listen(mic, timeout=6, phrase_time_limit=4)
            choice = recognizer.recognize_google(audio, language="en-IN").strip().lower()
            print(f"🗣️ You said: {choice}")

            # Match against known words & numbers for Hindi
            if choice in ["2", "two", "to", "tu", "हिंदी", "hindi", "hindee"]:
                selected_language = "hi"
                speech_recognition_lang = "hi-IN"
                nova_speak("भाषा हिंदी चुनी गई है।")
            elif choice in ["1", "one", "english", "इंग्लिश", "ingleesh"]:
                selected_language = "en"
                speech_recognition_lang = "en-IN"
                nova_speak("Language set to English.")
            else:
                selected_language = "en"
                speech_recognition_lang = "en-IN"
                nova_speak("I did not understand, defaulting to English.")
        except sr.WaitTimeoutError:
            selected_language = "en"
            speech_recognition_lang = "en-IN"
            nova_speak("No response detected. Defaulting to English.")
        except Exception as e:
            print(f"⚠️ Error in choose_language: {e}")
            selected_language = "en"
            speech_recognition_lang = "en-IN"
            nova_speak("Defaulting to English.")


# === COOKIE FUNCTIONS ===
def save_cookies_to_firebase(user_id, driver):
    try:
        cookies = driver.get_cookies()
        db.collection("uber_cookies").document(user_id).set({"cookies": cookies})
        print(f"✅ Cookies saved for {user_id}")
    except Exception as e:
        print(f"⚠️ Failed to save cookies: {e}")

def load_cookies_from_firebase(user_id, driver):
    try:
        doc = db.collection("uber_cookies").document(user_id).get()
        if doc.exists:
            cookies = doc.to_dict().get("cookies", [])
            driver.get("https://m.uber.com/go/home")
            for cookie in cookies:
                try:
                    driver.add_cookie(cookie)
                except:
                    pass
            driver.refresh()
            print(f"✅ Cookies loaded for {user_id}")
            return True
        else:
            print(f"⚠️ No cookies found for {user_id}")
            return False
    except Exception as e:
        print(f"⚠️ Failed to load cookies: {e}")
        return False

# === SPEAK FUNCTION ===
def nova_speak(text):
    print(f"\n🔊 Nova: {text}")
    tts = gTTS(text=text, lang=selected_language)
    filename = f"nova_{random.randint(1000,9999)}.mp3"
    tts.save(filename)
    playsound(filename)
    os.remove(filename)

# === LISTEN FUNCTION ===
def nova_listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as mic:
        print("🎙️ Listening...")
        recognizer.adjust_for_ambient_noise(mic)
        try:
            audio = recognizer.listen(mic, timeout=8, phrase_time_limit=10)
            query = recognizer.recognize_google(audio, language=speech_recognition_lang)
            print(f"🗣️ You said: {query}")
            return query.lower()
        except sr.WaitTimeoutError:
            print("⏱️ No response detected.")
            return ""
        except:
            if selected_language == "hi":
                nova_speak("माफ़ करें, मैं समझ नहीं पाई।")
            else:
                nova_speak("Sorry, I didn't understand.")
            return ""

# === GREETING ===
def get_time_greeting():
    hour = datetime.datetime.now().hour
    if selected_language == "hi":
        if hour < 12:
            return "सुप्रभात, मैं आपकी कैसे मदद कर सकती हूँ?"
        elif hour < 17:
            return "नमस्कार, मैं आपकी कैसे मदद कर सकती हूँ?"
        else:
            return "शुभ संध्या, मैं आपकी कैसे मदद कर सकती हूँ?"
    else:
        if hour < 12:
            return "Good morning, How may I help you?"
        elif hour < 17:
            return "Good afternoon, How may I help you?"
        else:
            return "Good evening, How may I help you?"

# === INTRODUCTION ===
def nova_intro():
    if selected_language == "hi":
        messages = [
            "नमस्ते, मैं नोवा कैब हूँ। आपकी आवाज़ ही मेरा आदेश है।",
            "मैं नोवा हूँ, साहिल द्वारा बनाई गई, आपकी यात्रा में मदद करने के लिए।",
            "नोवा यहाँ है! आपकी यात्रा को आसान और सुगम बनाने के लिए तैयार।"
        ]
    else:
        messages = [
            "Hello, I'm NovaCab. Your voice is my command.",
            "I'm Nova, designed by Sahil to assist you with cabs and conversation.",
            "Nova here! Ready to make your travels smooth and easy."
        ]
    nova_speak(random.choice(messages))

# === SLEEP MODE ===
def sleep_mode():
    if selected_language == "hi":
        nova_speak("स्लीप मोड में जा रही हूँ। जब तैयार हों तो कहें 'वेक अप नोवा'।")
    else:
        nova_speak("Entering sleep mode. Say 'wake up Nova' when you're ready.")
    while True:
        cmd = nova_listen()
        if "wake up nova" in cmd or ("wake" in cmd and "nova" in cmd) or "वेक अप नोवा" in cmd:
            if selected_language == "hi":
                nova_speak("नोवा जाग गई है और तैयार है।")
            else:
                nova_speak("Nova is awake and ready.")
            break

# === OPEN UBER WITH COOKIE PERSISTENCE ===
def open_uber_with_persistence():
    if selected_language == "hi":
        nova_speak("उबर मोबाइल वेबसाइट खोल रही हूँ, कृपया प्रतीक्षा करें।")
    else:
        nova_speak("Opening Uber mobile website. Please wait...")

    try:
        user_id = "test_user"  # Replace with unique ID for each user if needed

        options = uc.ChromeOptions()
        options.add_argument(
            "user-agent=Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 "
            "Mobile/15E148 Safari/604.1"
        )
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        driver = uc.Chrome(version_main=138, options=options)
        driver.set_window_size(420, 900)

        # Try to load cookies from Firebase
        cookies_loaded = load_cookies_from_firebase(user_id, driver)

        if not cookies_loaded:
            driver.get("https://m.uber.com/go/home")
            click_login_button(driver, nova_speak)

            if selected_language == "hi":
                nova_speak("कृपया उबर में मैन्युअल रूप से लॉगिन करें। मैं इसे भविष्य के लिए सेव कर लूंगी।")
            else:
                nova_speak("Please log in to Uber manually. I will save your login for future use.")

            time.sleep(25)  # Give user time to log in
            save_cookies_to_firebase(user_id, driver)

        enter_location_details(driver, nova_speak, nova_listen)
        read_ride_options(driver)
        confirm_and_request_ride(driver)

    except Exception as e:
        print(f"⚠️ Error: {e}")
        if selected_language == "hi":
            nova_speak("उबर मोबाइल वेबसाइट खोलने में विफल।")
        else:
            nova_speak("Failed to open Uber mobile website.")

# === COMMAND HANDLER ===
def handle_command(cmd):
    if "introduce" in cmd or "who are you" in cmd or "परिचय" in cmd or "तुम कौन हो" in cmd or "अपने बारे में बताओ" in cmd or "आप कौन हैं" in cmd or "आपका नाम क्या है" in cmd:
        nova_intro()
    elif "sleep" in cmd or "सो जाओ" in cmd or "नींद" in cmd or "स्लीप" in cmd or "सोना" in cmd or "आराम" in cmd or "विश्राम" in cmd or "विश्राम करना" in cmd or "आराम करना" in cmd:
        sleep_mode()
    elif "exit" in cmd or "quit" in cmd or "बंद" in cmd or "साइन ऑफ" in cmd or "लॉग आउट" in cmd or "खत्म" in cmd or "बंद करना" in cmd or "तुम जा सकते हो" in cmd or "जा सकती हो" in cmd:
        if selected_language == "hi":
            nova_speak("अलविदा। नोवा साइन ऑफ कर रही है।")
        else:
            nova_speak("Goodbye. Nova signing off.")
        return False
    elif "book a cab" in cmd or "open uber" in cmd or "कैब बुक" in cmd or "टैक्सी बुक" in cmd or "राइड बुक" in cmd or "टैक्सी" in cmd or "उबर खोलो" in cmd:
        open_uber_with_persistence()
    else:
        if selected_language == "hi":
            nova_speak("मैंने वह समझा नहीं।")
        else:
            nova_speak("I didn't catch that.")
    return True

# === ASSISTANT LOOP ===
def nova_loop():
    choose_language()
    if selected_language == "hi":
        nova_speak("नोवा तैयार है। शुरू करने के लिए कहें 'वेक अप नोवा'।")
    else:
        nova_speak("Nova is standing by. Say 'wake up Nova' to begin.")
    awake = False

    while True:
        command = nova_listen()
        if not awake:
            if "wake up" in command or ("wake" in command and "nova" in command) or "वेक अप" in command:
                awake = True
                nova_speak(get_time_greeting())
                continue
            else:
                continue

        if not handle_command(command):
            break

# === START NOVA ===
if __name__ == "__main__":
    nova_loop()
