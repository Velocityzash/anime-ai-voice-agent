# 🌸 Anime AI Voice Agent

> A real-time conversational AI system featuring an animated anime avatar, Google Gemini AI dialogue, ElevenLabs neural voice, and live bone/blendshape animation via VSeeFace OSC — built for VR, virtual production, and metaverse applications.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Gemini AI](https://img.shields.io/badge/Google-Gemini%202.5-orange?logo=google)](https://ai.google.dev)
[![ElevenLabs](https://img.shields.io/badge/ElevenLabs-TTS-purple)](https://elevenlabs.io)
[![VSeeFace](https://img.shields.io/badge/VSeeFace-OSC%20VMC-pink)](https://www.vseeface.icu)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 📌 Overview

The **Anime AI Voice Agent** is a real-time, voice-driven AI companion featuring a live animated anime avatar. It listens to user speech, generates personality-rich responses using Google Gemini, and delivers them in a high-fidelity neural voice via ElevenLabs — while simultaneously driving a VRM avatar’s bones, blendshapes, and mouth movements via the VMC (Virtual Motion Capture) OSC protocol.

This project bridges **AI, VR, and real-time animation** — relevant for VRChat world/avatar development, virtual streamers (VTubers), XR interactive agents, and metaverse experiences.

---

## 🏗️ Architecture

```
anime-ai-voice-agent/
├── animemove.py        # Core agent: STT → Gemini AI → ElevenLabs TTS + OSC animation
├── write_to_text.py    # OSC listener server — logs incoming VMC messages for debugging
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🎤 Voice Input | `speech_recognition` with ambient noise calibration and timeout handling |
| 🤖 Anime Waifu AI | Google Gemini 2.5 Pro with a cheerful, expressive anime character persona |
| 🔊 Neural TTS | ElevenLabs `eleven_multilingual_v2` with style/stability controls; `pyttsx3` fallback |
| 💬 Lip-Sync | Real-time phoneme-driven mouth blendshape animation (`A`, `E`, `I`, `O`, `U`) synced to TTS audio |
| 🦴 Full Body Animation | Continuous idle animation: head sway, eye movement, spine/chest breathing, arm float |
| 👁️ Auto Blink | Timed blink cycles via `Blink` blendshape at configurable intervals |
| 📡 VMC/OSC Protocol | Bone positions and blendshape values sent over UDP to VSeeFace on port `39539` |
| 📝 OSC Debug Listener | `write_to_text.py` logs all incoming OSC messages for testing and calibration |

---

## 📱 How It Works

```
🎤 User speaks
      ↓
 speech_recognition (Google STT)
      ↓
 Google Gemini 2.5 Pro (anime waifu prompt)
      ↓
 ElevenLabs TTS (audio generation)
      ↓
  ┌─────────────────────────┐
  │ Audio Playback   OSC Animation │
  │ (ElevenLabs play) + AdvancedMouthController │
  │    ↓ VMC Blendshapes (A/E/I/O/U)  │
  │    ↓ VMC Bone Positions (idle)    │
  └─────────────────────────┘
      ↓
 VSeeFace (port 39539) → VRM Avatar
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- [VSeeFace](https://www.vseeface.icu/) running with VMC protocol enabled on port `39539`
- A VRM avatar loaded in VSeeFace
- A microphone
- API keys for Google Gemini and ElevenLabs

### 1. Clone the repository
```bash
git clone https://github.com/Velocityzash/anime-ai-voice-agent.git
cd anime-ai-voice-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# Add your API keys to .env
```

### 5. Configure VSeeFace
- Open VSeeFace → Settings → enable **VMC protocol receiver** on port `39539`
- Load your VRM avatar

### 6. Run the agent
```bash
python animemove.py
```

### Optional: Debug OSC messages
```bash
python write_to_text.py
# Listens on 0.0.0.0:39539 and prints all incoming VMC messages
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
```

> ⚠️ **Never commit your `.env` file.** It is listed in `.gitignore`.

---

## 🧩 Module Breakdown

### `animemove.py` — Main Agent

| Component | Description |
|---|---|
| `speech_to_text()` | Captures microphone audio and transcribes it via Google STT |
| `anime_waifu_chat(text)` | Sends a cheerful anime persona prompt to Gemini 2.5 Pro |
| `speak_text(text)` | Generates ElevenLabs audio and plays it with synchronized mouth animation |
| `idle_pose()` | Continuous background thread: smooth head/spine/arm float + timed blink |
| `AdvancedMouthController` | Phoneme analyzer that maps text to `A/E/I/O/U` blendshapes with timing |
| `send_bone(data)` | Routes OSC messages: `/VMC/Ext/Bone/Pos` for skeleton, `/VMC/Ext/Blend/Val` for blendshapes |

**OSC Bone Set:**
`Head`, `LeftEye`, `RightEye`, `Spine`, `Chest`, `LeftUpperArm`, `LeftLowerArm`, `LeftHand`, `RightUpperArm`, `RightLowerArm`, `RightHand`

### `write_to_text.py` — OSC Debug Listener
- Starts a `ThreadingOSCUDPServer` on `0.0.0.0:39539`
- Maps all `/*` addresses and prints received messages to console
- Used for verifying VMC message output during development

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| AI Model | Google Gemini 2.5 Pro |
| Text-to-Speech | ElevenLabs API + pyttsx3 (fallback) |
| Speech-to-Text | `speech_recognition` (Google Web Speech API) |
| Avatar Protocol | VMC (Virtual Motion Capture) over OSC/UDP |
| Avatar Software | VSeeFace (VRM runtime) |
| OSC Library | `python-osc` |
| Config | python-dotenv |

---

## 🎮 VR / Metaverse Integration Notes

This project uses the **VMC Protocol** — the same protocol used by VTubers and VRChat content creators for full-body tracking. The OSC messages it sends are compatible with:

- **VSeeFace** (VRM avatar renderer)
- **VRChat** (via OSCmooth or direct VMC integration)
- **Warudo** and other VMC-compatible XR apps

To adapt for VRChat OSC directly, update the endpoint in `animemove.py`:
```python
osc_client = udp_client.SimpleUDPClient("127.0.0.1", 9000)  # VRChat default OSC port
```

---

## 🔭 Roadmap

- [ ] WebSocket bridge to stream TTS audio directly to a browser/XR client
- [ ] Persistent memory via conversation history (Gemini chat sessions)
- [ ] Dynamic emotion-to-blendshape mapping (happy/sad/surprised faces)
- [ ] Unity integration for Meta Quest / standalone VR deployment
- [ ] Wake-word detection to replace push-to-talk
- [ ] Multi-language support via ElevenLabs multilingual model

---

## 👤 Author

**Isaiah Brown**  
Computer Science @ Arizona State University  
[github.com/Velocityzash](https://github.com/Velocityzash) · [linkedin.com/in/swe-isaiah-brown](https://linkedin.com/in/swe-isaiah-brown)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
