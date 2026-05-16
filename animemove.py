import speech_recognition as sr
import pyttsx3
import google.generativeai as genai
import os
from dotenv import load_dotenv
from elevenlabs import ElevenLabs, play
from pythonosc import udp_client
import threading
import time
import math
from threading import Event, Lock
import io
from typing import List

# Load environment variables
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)

# Configure Gemini API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize ElevenLabs TTS client
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

# OSC client setup for sending to VSeeFace (VMC protocol)
osc_client = udp_client.SimpleUDPClient("127.0.0.1", 39539)
print(f"Connected to VSeeFace OSC at 127.0.0.1:39539")

# ---------------------------------------------------------------------------
# Base bone positions (VRM T-pose calibration values)
# ---------------------------------------------------------------------------
HEAD =            ['Head',          -1.4015706650827298e-10, 0.06277978420257568,  0.00786016695201397,  -5.8704785033114604e-08, -1.2984422426143283e-08, 1.3304287449500407e-07, 1.0]
LEFT_EYE =        ['LeftEye',       -0.01358767133206129,    0.050491929054260254, 0.017278257757425308,  0.0, 0.0, 0.0, 1.0]
RIGHT_EYE =       ['RightEye',       0.01358766108751297,    0.0504918098449707,   0.017278261482715607,  0.0, 0.0, 0.0, 1.0]
SPINE =           ['Spine',          5.692062793397764e-32,  0.04807382822036743,  0.011353636160492897,  2.066594504412933e-07, 8.417825370088394e-08, -2.022409351098986e-09, 1.0]
CHEST =           ['Chest',         -1.9279930680469644e-17, 0.10145264863967896,  0.0028613340109586716, -2.201431925641373e-09, -5.882291986836208e-09, -2.2752113526536277e-09, 1.0]
LEFT_UPPER_ARM =  ['LeftUpperArm',  -0.06224152818322182,   -0.008856773376464844, 2.2351741790771484e-08, 0.057419296354055405, 0.07166288048028946, 0.6341037154197693, 0.7677760124206543]
LEFT_LOWER_ARM =  ['LeftLowerArm',  -0.20342965424060822,    0.0,                  -5.203764885663986e-08, -0.08796289563179016, -0.00025092807481996715, 3.0129740480333567e-05, 0.9961236715316772]
LEFT_HAND =       ['LeftHand',      -0.19641609489917755,    1.7663769540376961e-06, 0.00034375640098005533, -0.003351166844367981, -2.3376778699457645e-06, 0.0002500303671695292, 0.9999943971633911]
RIGHT_UPPER_ARM = ['RightUpperArm',  0.06224152818322182,   -0.008856773376464844, 2.2351741790771484e-08, 0.05741172283887863, -0.07165863364934921, -0.634104311466217, 0.7677764296531677]
RIGHT_LOWER_ARM = ['RightLowerArm',  0.20342957973480225,   -1.4901161193847656e-08, -5.005858838558197e-08, -0.08796268701553345, 0.0002496391534805298, -3.0189694371074438e-05, 0.9961237907409668]
RIGHT_HAND =      ['RightHand',      0.19641610980033875,    1.786796929081902e-06, 0.0003437501145526767, -0.0033420096151530743, 2.6237678412144305e-06, -0.0002496282395441085, 0.9999943375587463]


def send_bone(bone_data):
    """Send a bone position or blendshape value via OSC to VSeeFace."""
    if bone_data[0] in ["Blink", "A", "E", "I", "O", "U", "neutral"]:
        osc_client.send_message("/VMC/Ext/Blend/Val", [bone_data[0], bone_data[1]])
        osc_client.send_message("/VMC/Ext/Blend/Apply", [])
    else:
        osc_client.send_message("/VMC/Ext/Bone/Pos", bone_data)
        osc_client.send_message("/VMC/Ext/Bone/Apply", [])


def idle_pose():
    """Continuous idle animation: head sway, eye movement, breathing, arm float, and blink."""
    last_blink_time = time.time()
    blink_interval = 5.0

    while True:
        try:
            for t in range(100):
                current_time = time.time()
                t_norm = t / 100.0

                # Head sway
                head_y    = HEAD[2] + 0.06 * math.sin(t_norm * 2 * math.pi)
                head_pitch = HEAD[5] + 0.03 * math.sin(t_norm * 2 * math.pi)
                head_roll  = HEAD[7] + 0.015 * math.cos(t_norm * 2 * math.pi)
                send_bone([HEAD[0], HEAD[1], head_y, HEAD[3], HEAD[4], head_pitch, HEAD[6], head_roll])

                # Eye movement
                left_eye_x  = LEFT_EYE[1]  + 0.005 * math.cos(t_norm * 2 * math.pi)
                right_eye_x = RIGHT_EYE[1] + 0.005 * math.sin(t_norm * 2 * math.pi)
                send_bone([LEFT_EYE[0],  left_eye_x,  LEFT_EYE[2],  LEFT_EYE[3],  LEFT_EYE[4],  LEFT_EYE[5],  LEFT_EYE[6],  LEFT_EYE[7]])
                send_bone([RIGHT_EYE[0], right_eye_x, RIGHT_EYE[2], RIGHT_EYE[3], RIGHT_EYE[4], RIGHT_EYE[5], RIGHT_EYE[6], RIGHT_EYE[7]])

                # Breathing (spine + chest)
                spine_y   = SPINE[2] + 0.08 * math.cos(t_norm * 2 * math.pi)
                spine_roll = SPINE[7] + 0.015 * math.sin(t_norm * 2 * math.pi)
                send_bone([SPINE[0], SPINE[1], spine_y, SPINE[3], SPINE[4], SPINE[5], SPINE[6], spine_roll])

                chest_y   = CHEST[2] + 0.08 * math.sin(t_norm * 2 * math.pi)
                chest_roll = CHEST[7] + 0.015 * math.cos(t_norm * 2 * math.pi)
                send_bone([CHEST[0], CHEST[1], chest_y, CHEST[3], CHEST[4], CHEST[5], CHEST[6], chest_roll])

                # Arm float
                left_hand_y  = LEFT_HAND[2]  + 0.03 * math.sin(t_norm * 2 * math.pi)
                right_hand_y = RIGHT_HAND[2] + 0.03 * math.cos(t_norm * 2 * math.pi)
                send_bone([LEFT_HAND[0],  LEFT_HAND[1],  left_hand_y,  LEFT_HAND[3],  LEFT_HAND[4],  LEFT_HAND[5],  LEFT_HAND[6],  LEFT_HAND[7]])
                send_bone([RIGHT_HAND[0], RIGHT_HAND[1], right_hand_y, RIGHT_HAND[3], RIGHT_HAND[4], RIGHT_HAND[5], RIGHT_HAND[6], RIGHT_HAND[7]])

                # Blink
                if current_time - last_blink_time >= blink_interval:
                    send_bone(["Blink", 1.0])
                    time.sleep(0.065)
                    send_bone(["Blink", 0.0])
                    time.sleep(0.065)
                    last_blink_time = current_time

                time.sleep(0.1)
        except KeyboardInterrupt:
            break


def speech_to_text():
    """Capture microphone audio and return transcript string."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Please speak now...")
        audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
        print("Done listening")

    try:
        text = recognizer.recognize_google(audio, language='en-US')
        print(f"You said: {text}")
        return text
    except sr.WaitTimeoutError:
        print("Sorry, I couldn't hear you.")
    except sr.UnknownValueError:
        print("Sorry, I couldn't understand that.")
    except sr.RequestError:
        print("Sorry, there was an issue with the speech recognition service.")
    return None


def anime_waifu_chat(user_speech_text):
    """Generate a cheerful anime waifu response via Gemini 2.5 Pro."""
    if user_speech_text:
        try:
            prompt = f"""You are an AI anime waifu. Please talk to the user in a cheerful, cute, and energetic tone,
like a sparkling anime character. Avoid using emojis and keep responses natural and engaging.

User's message: {user_speech_text}"""
            model = genai.GenerativeModel('gemini-2.5-pro')
            response = model.generate_content(prompt)
            if hasattr(response, 'parts'):
                return ' '.join(part.text for part in response.parts)
            elif hasattr(response, 'candidates') and response.candidates:
                return response.candidates[0].content.parts[0].text
            else:
                return "Gomen nasai! I couldn't generate a proper response!"
        except Exception as e:
            return f"Oh no! Something went wrong: {str(e)}"
    return "Oh no, I didn't catch that! Can you say it again, please?"


def speak_text(text):
    """Convert text to speech with ElevenLabs and drive avatar mouth animation."""
    if not text:
        return 0.0

    try:
        print(f"Converting text to speech: {text[:50]}...")
        audio = client.text_to_speech.convert(
            text=text,
            voice_id="jBpfuIE2acCO8z3wKNLl",
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings={"stability": 0.5, "similarity_boost": 0.75}
        )
        print("Audio generated — playing with mouth sync...")
        play(audio)
        return 1.0

    except Exception as e:
        print(f"ElevenLabs TTS error: {e}")
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if len(voices) > 1:
                engine.setProperty('voice', voices[1].id)
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 0.9)
            engine.say(text)
            engine.runAndWait()
            return 1.0
        except Exception as fallback_error:
            print(f"Fallback TTS error: {fallback_error}")
            return 0.0


if __name__ == "__main__":
    print("Starting Anime AI Voice Agent...")
    print("Talk to your anime waifu! Press Ctrl+C to stop.")

    # Start idle animation in background
    animation_thread = threading.Thread(target=idle_pose, daemon=True)
    animation_thread.start()

    while True:
        try:
            output_of_speech = speech_to_text()
            if output_of_speech:
                response = anime_waifu_chat(output_of_speech)
                print(f"AI Waifu says: {response}")
                speak_text(response)
                print("Ready for next conversation... (Press Ctrl+C to stop)")
        except KeyboardInterrupt:
            print("\nProgram stopped. Goodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Continuing conversation...")
            continue
