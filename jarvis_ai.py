#!/usr/bin/env python3
"""
Jarvis AI - Advanced PC Control Assistant
Powered by Groq API with Iron Man persona
"""

import os
import sys
import json
import time
import datetime
import threading
import logging
import asyncio
import tempfile
import pygame
import edge_tts
import speech_recognition as sr
import pyttsx3
import pvporcupine
from pvrecorder import PvRecorder
import struct
import tkinter as tk
from tkinter import scrolledtext
import customtkinter as ctk
import pystray
from PIL import Image
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

# Local imports
from brain import GroqBrain
import utils

# Load environment variables
load_dotenv()

# Initialize Pygame Mixer
pygame.mixer.init()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('jarvis.log'), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class JarvisAI:
    """Main Jarvis AI class with GUI, Voice, and System Tray integration"""
    
    def __init__(self):
        self.config = self.load_config()
        self.setup_voice_recognition()
        self.voice_name = self.config.get('voice_name', 'hi-IN-MadhurNeural')
        
        api_key = self.config.get('api_keys', {}).get('groq') or os.getenv("GROQ_API_KEY")
        self.brain = GroqBrain(api_key=api_key)
        
        self.is_listening = False
        self.wake_word = self.config.get('hotword', 'jarvis').lower()
        self.porcupine_key = os.getenv("PORCUPINE_ACCESS_KEY")
        self.admin_password = self.config.get("admin_password", "jarvis")
        
        # GUI Components
        self.root = None
        self.chat_area = None
        self.stats_labels = {}
        self.last_interaction_time = 0
        self.active_window = 15 # Seconds to stay active after a command
        self.arc_reactor = None
        self.arc_glow_level = 0
        self.is_pulsing = True
        self.is_speaking = False
        self.is_listening = False
        self.arc_spin_angle = 0
        
        # Thread safety for TTS
        self._tts_lock = threading.Lock()
        self.current_engine = None # Reference to current pyttsx3 engine
        
    def stop_all_audio(self):
        """Stop all speech and music immediately"""
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            if self.current_engine:
                self.current_engine.stop()
        except: pass

    def morning_briefing(self):
        """Perform a morning briefing on startup"""
        time.sleep(2) # Wait for GUI to settle
        city = self.config.get('city', 'New Delhi')
        weather_api = self.config.get('api_keys', {}).get('openweathermap')
        news_api = self.config.get('api_keys', {}).get('newsapi')
        user_name = self.brain.user_profile.get("name", "Sir")

        self.speak(f"Hello {user_name}, aap kaise hain? Systems are online and fully operational.")
        
        # Weather
        if weather_api:
            w = utils.get_weather(city, weather_api)
            if w:
                self.speak(f"The weather in {city} is currently {w['temperature']} degrees Celsius with {w['description']}.")
        
        # News
        if news_api:
            n = utils.get_news(news_api)
            if n:
                self.speak(f"Here are the top headlines for today: {', '.join(n[:3])}.")
        
        # Pending Notes
        notes = utils.get_pending_notes()
        if notes:
            self.speak(f"You have {len(notes)} pending notes in your memory, Sir. Should I read them for you?")
        else:
            self.speak("You have no pending notes, Sir. It's a fresh start.")
        
        # Appointments
        events = utils.get_calendar_events(3)
        if events and "credentials.json" not in events[0]:
            self.speak(f"You have {len(events)} upcoming appointments, Sir.")

    def update_dashboard(self):
        """Update the real-time system stats on GUI"""
        while True:
            if self.root and self.stats_labels:
                try:
                    cpu = utils.psutil.cpu_percent()
                    ram = utils.psutil.virtual_memory().percent
                    battery = utils.psutil.sensors_battery()
                    bat_str = f"{battery.percent}%" if battery else "N/A"
                    
                    self.root.after(0, lambda: self.stats_labels['cpu'].configure(text=f"CPU: {cpu}%"))
                    self.root.after(0, lambda: self.stats_labels['ram'].configure(text=f"RAM: {ram}%"))
                    self.root.after(0, lambda: self.stats_labels['bat'].configure(text=f"BAT: {bat_str}"))
                except: pass
            time.sleep(2)

    def animate_arc_reactor(self):
        """Pulsing and Reactive animation for the Arc Reactor HUD"""
        if not self.arc_reactor: return
        
        try:
            # Animation speed depends on state
            anim_speed = 50
            glow_step = 2
            spin_step = 2
            
            if self.is_speaking:
                anim_speed = 20
                glow_step = 5
                spin_step = 10
            elif self.is_listening:
                anim_speed = 30
                glow_step = 8
                spin_step = 5
            
            # Pulsing effect logic
            if self.is_pulsing:
                self.arc_glow_level += glow_step
                if self.arc_glow_level >= 50: self.is_pulsing = False
            else:
                self.arc_glow_level -= glow_step
                if self.arc_glow_level <= 0: self.is_pulsing = True
            
            self.arc_spin_angle += spin_step
            
            # Draw Core
            self.arc_reactor.delete("all")
            center = (60, 60)
            
            # Outer Ring (Always glowing slightly)
            outer_color = "#00d4ff" if not self.is_listening else "#ff4b4b" # Red if listening
            self.arc_reactor.create_oval(10, 10, 110, 110, outline=outer_color, width=2)
            
            # Glowing Inner Ring
            if self.is_speaking:
                glow_hex = f"#{int(50 + self.arc_glow_level):02x}{int(200 + self.arc_glow_level):02x}{255:02x}"
            else:
                glow_hex = f"#{0:02x}{int(150 + self.arc_glow_level):02x}{int(200 + self.arc_glow_level):02x}"
                
            self.arc_reactor.create_oval(25, 25, 95, 95, outline=glow_hex, width=3)
            
            # Triangles/Details with spin
            import math
            for i in range(3):
                angle = math.radians(i * 120 + self.arc_spin_angle)
                x1 = center[0] + 40 * math.cos(angle)
                y1 = center[1] + 40 * math.sin(angle)
                self.arc_reactor.create_line(center[0], center[1], x1, y1, fill=outer_color, width=1)

            # Center Core
            core_color = "#ffffff" if self.is_speaking else "#00d4ff"
            self.arc_reactor.create_oval(45, 45, 75, 75, fill=core_color, outline="#ffffff", width=1)
            
            self.root.after(anim_speed, self.animate_arc_reactor)
        except: pass

    def setup_voice_recognition(self):
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            logger.info("Speech recognition initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize speech recognition: {e}")
            self.recognizer = None

    def speak(self, text: str, interrupt: bool = True):
        if not text.strip(): return
        self.is_speaking = True
        print(f"JARVIS: {text}")
        if self.chat_area:
            self.root.after(0, lambda: self.chat_area.insert(tk.END, f"JARVIS: {text}\n"))
            self.root.after(0, self.chat_area.see, tk.END)
            
        if interrupt: self.stop_all_audio()

        def _speak_worker():
            with self._tts_lock:
                try:
                    # Fast response mode: use local TTS for short or urgent replies
                    if len(text.split()) < 5:
                        self.current_engine = pyttsx3.init()
                        self.current_engine.setProperty('rate', 190)
                        self.current_engine.say(text)
                        self.current_engine.runAndWait()
                        self.is_speaking = False
                        return

                    # High-quality mode: edge-tts
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                    temp_path = temp_file.name
                    temp_file.close()
                    communicate = edge_tts.Communicate(text, self.voice_name)
                    loop.run_until_complete(communicate.save(temp_path))
                    
                    pygame.mixer.music.load(temp_path)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy(): pygame.time.wait(50)
                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()
                    if os.path.exists(temp_path): os.remove(temp_path)
                    loop.close()
                except Exception as e:
                    logger.error(f"Speech error: {e}")
                    # Fallback to local pyttsx3
                    try:
                        self.current_engine = pyttsx3.init()
                        self.current_engine.say(text)
                        self.current_engine.runAndWait()
                    except Exception as fallback_err:
                        logger.error(f"Fallback speech error: {fallback_err}")
                finally:
                    self.is_speaking = False
        
        threading.Thread(target=_speak_worker, daemon=True).start()

    def listen(self, prompt="Listening...") -> Optional[str]:
        if not self.recognizer:
            logger.error("Speech recognizer not initialized.")
            return None
            
        self.is_listening = True
        try:
            # Using PvRecorder as a more reliable alternative to PyAudio on Windows
            recorder = PvRecorder(frame_length=512)
            recorder.start()
            
            print(prompt)
            if self.chat_area:
                self.root.after(0, lambda: self.chat_area.insert(tk.END, f"SYSTEM: {prompt}\n"))
                self.root.after(0, self.chat_area.see, tk.END)

            audio_data = []
            silence_threshold = 500
            silence_limit = 25 # roughly 1 second of silence
            silence_count = 0
            recording_limit = 100 # max 4 seconds
            
            while len(audio_data) < recording_limit:
                frame = recorder.read()
                audio_data.extend(frame)
                
                # Check for silence (simple RMS-like check)
                max_val = max(abs(x) for x in frame)
                if max_val < silence_threshold:
                    silence_count += 1
                else:
                    silence_count = 0
                
                if silence_count > silence_limit and len(audio_data) > 20:
                    break
            
            recorder.stop()
            recorder.delete()
            self.is_listening = False
            
            if not audio_data: return None
            
            # Convert to sr.AudioData
            byte_data = struct.pack("h" * len(audio_data), *audio_data)
            audio = sr.AudioData(byte_data, 16000, 2) # sample_rate=16000, sample_width=2 bytes
            
            text = self.recognizer.recognize_google(audio, language="en-IN").lower()
            
            if self.chat_area:
                self.root.after(0, lambda: self.chat_area.insert(tk.END, f"You: {text}\n"))
                self.root.after(0, self.chat_area.see, tk.END)
                
            return text
        except sr.UnknownValueError:
            self.is_listening = False
            return None
        except Exception as e:
            logger.error(f"PvRecorder Listen error: {e}")
            self.is_listening = False
            return None

    def start_gui(self):
        """Initialize and start the CustomTkinter Modern GUI"""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("JARVIS AI - Modern Interface")
        self.root.geometry("600x500")
        
        # Main Frame
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=15)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        self.header = ctk.CTkLabel(self.main_frame, text="JARVIS SYSTEMS", font=("Orbitron", 24, "bold"), text_color="#00d4ff")
        self.header.pack(pady=10)
        
        # ARC REACTOR HUD
        self.arc_reactor = tk.Canvas(self.main_frame, width=120, height=120, bg="#0b0e14", highlightthickness=0)
        self.arc_reactor.pack(pady=5)
        self.animate_arc_reactor()
        
        # System Dashboard
        self.dashboard_frame = ctk.CTkFrame(self.main_frame, fg_color="#0b0e14", corner_radius=10)
        self.dashboard_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.stats_labels['cpu'] = ctk.CTkLabel(self.dashboard_frame, text="CPU: 0%", font=("Consolas", 12), text_color="#00d4ff")
        self.stats_labels['cpu'].pack(side=tk.LEFT, padx=20, pady=5, expand=True)
        
        self.stats_labels['ram'] = ctk.CTkLabel(self.dashboard_frame, text="RAM: 0%", font=("Consolas", 12), text_color="#00d4ff")
        self.stats_labels['ram'].pack(side=tk.LEFT, padx=20, pady=5, expand=True)
        
        self.stats_labels['bat'] = ctk.CTkLabel(self.dashboard_frame, text="BAT: 100%", font=("Consolas", 12), text_color="#00d4ff")
        self.stats_labels['bat'].pack(side=tk.LEFT, padx=20, pady=5, expand=True)
        
        # Chat Area
        self.chat_area = scrolledtext.ScrolledText(self.main_frame, bg="#0b0e14", fg="#00d4ff", font=("Consolas", 11), borderwidth=0)
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Controls
        btn_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.voice_btn = ctk.CTkButton(btn_frame, text="INITIATE VOICE", command=lambda: threading.Thread(target=self.voice_interaction, daemon=True).start(), corner_radius=20, fg_color="#007acc", hover_color="#005fa3", font=("Segoe UI", 12, "bold"))
        self.voice_btn.pack(side=tk.LEFT, padx=10, expand=True)
        
        self.repair_btn = ctk.CTkButton(btn_frame, text="SELF REPAIR", command=self.self_repair, corner_radius=20, fg_color="#ff4b4b", hover_color="#c93030", font=("Segoe UI", 12, "bold"))
        self.repair_btn.pack(side=tk.LEFT, padx=10, expand=True)

        # Start background threads
        threading.Thread(target=self.setup_tray, daemon=True).start()
        threading.Thread(target=self.run_wake_word, daemon=True).start()
        threading.Thread(target=self.autonomous_monitoring, daemon=True).start()
        threading.Thread(target=self.update_dashboard, daemon=True).start()
        threading.Thread(target=self.morning_briefing, daemon=True).start()
        
        self.speak("Systems initialized. Modern GUI is online, Sir.")
        self.root.mainloop()

    def self_repair(self):
        """Analyze logs and attempt to fix common issues"""
        self.speak("Initiating self-diagnostic protocol, Sir.")
        log_file = 'jarvis.log'
        if not os.path.exists(log_file):
            self.speak("No diagnostic logs found. System integrity appears nominal.")
            return

        with open(log_file, 'r') as f:
            logs = f.readlines()[-20:] # Last 20 lines
        
        if not logs:
            self.speak("Logs are empty. System status is green.")
            return

        self.speak("Analyzing recent anomalies...")
        prompt = f"Analyze these JARVIS system logs and provide a brief technical fix for any errors found: {logs}"
        fix_suggestion = self.brain.chat(prompt)
        self.speak(f"Analysis complete. Recommendation: {fix_suggestion}")
        
        # Simple auto-fix logic for missing folders
        if "FileNotFoundError" in str(logs):
             # Try to ensure common folders exist
             for folder in ['data', 'logs', 'temp']:
                 if not os.path.exists(folder):
                     os.makedirs(folder)
                     self.speak(f"Created missing directory: {folder}")

    def setup_tray(self):
        """Setup system tray icon"""
        image = Image.new('RGB', (64, 64), (0, 0, 0))
        menu = pystray.Menu(
            pystray.MenuItem("Show GUI", lambda: self.root.deiconify()),
            pystray.MenuItem("Hide Console", utils.hide_console),
            pystray.MenuItem("Show Console", utils.show_console),
            pystray.MenuItem("Exit", lambda: os._exit(0))
        )
        icon = pystray.Icon("Jarvis", image, "Jarvis AI", menu)
        icon.run()

    def voice_interaction(self):
        cmd = self.listen("Awaiting your command, Sir...")
        if cmd:
            self.chat_area.insert(tk.END, f"You (voice): {cmd}\n")
            self.handle_input(cmd)

    def run_wake_word(self):
        """Smart Continuous Listening Mode"""
        logger.info("Continuous Listening Mode activated, Sir.")
        while True:
            try:
                # Direct listening without wake word
                text = self.listen(prompt="Listening for commands...")
                if text:
                    # Smart Filter: Check if we are in active window OR if 'Jarvis' is mentioned
                    is_active = (time.time() - self.last_interaction_time) < self.active_window
                    
                    if "jarvis" in text.lower() or is_active:
                        # Check for exit command to stop continuous mode if needed
                        stop_listening_words = ["stop listening", "go to sleep", "shant ho jao", "rest kro"]
                        if any(word in text.lower() for word in stop_listening_words):
                            self.speak("Okay Sir, I'm going into sleep mode. Reactivate from the GUI when needed.")
                            break
                        
                        # Strip 'Jarvis' from text to avoid AI confusion if it's just a prefix
                        clean_text = text.lower().replace("jarvis", "").strip()
                        if clean_text:
                            self.last_interaction_time = time.time()
                            self.handle_input(clean_text)
                    else:
                        logger.debug(f"Ignored noise (inactive window, no keyword): {text}")
                
                # Small pause to avoid CPU hogging
                time.sleep(0.5)
            except Exception as e:
                logger.error(f"Continuous Listen error: {e}")
                time.sleep(2)

    def autonomous_monitoring(self):
        """Periodic system checks"""
        while True:
            try:
                time.sleep(300) # Every 5 minutes
                cpu = utils.psutil.cpu_percent()
                if cpu > 80:
                    self.speak(f"Sir, CPU usage is quite high at {cpu} percent. Should I close some background tasks?")
            except Exception as e:
                logger.error(f"Monitoring error: {e}")

    def handle_input(self, text: str):
        if not text: return
        
        # Macro check
        macros = self.load_macros()
        for trigger, actions in macros.items():
            if trigger in text.lower():
                self.speak(f"Executing macro: {trigger}, Sir.")
                for action in actions:
                    self.execute_pc_command(action)
                return

        # Immediate interruption check
        stop_words = ["stop", "mute", "quiet", "chup", "shant", "bas", "khamosh"]
        if any(word in text.lower() for word in stop_words):
            self.stop_all_audio()
            self.speak("Okay Sir, silent mode activated.")
            return

        # Update last interaction time for smart filtering
        self.last_interaction_time = time.time()

        # Split multiple commands
        commands = [text]
        for sep in [" and ", " then ", " or "]:
            if sep in text:
                commands = text.split(sep)
                break
        
        for cmd in commands:
            cmd = cmd.strip()
            # Advanced manual logic before AI
            if "morning routine" in cmd:
                self.speak("Starting morning routine, Sir.")
                utils.run_command("start chrome")
                utils.run_command("start notepad")
                continue
            elif "admin mode" in cmd:
                self.speak("Please speak the administrator password.")
                p = self.listen("Awaiting password...")
                if p and self.admin_password in p:
                    self.speak("Access granted. Admin mode activated.")
                else:
                    self.speak("Incorrect password. Access denied.")
                continue
            elif "add to startup" in cmd:
                if utils.add_to_startup(): self.speak("I'll be here whenever you start Windows, Sir.")
                else: self.speak("I couldn't register for startup.")
                continue
            elif "coding session" in cmd:
                self.speak("Initiating coding environment, Sir. Good luck with the project.")
                utils.run_command("start code") # Opens VS Code
                utils.play_background_music("lofi hip hop radio")
                utils.google_search("documentation")
                continue
            elif "clean my pc" in cmd or "system cleanup" in cmd:
                self.speak("Starting system cleanup protocol...")
                res = utils.clean_pc()
                self.speak(res)
                continue
            
            # Use AI for everything else
            enhanced_prompt = (
                f"User command: '{cmd}'. "
                "Provide verbal response as JARVIS, then list actions using [ACTION] + JSON. "
                "Available: open_app (app_name), close_app (app_name), system_info, screenshot, "
                "volume_control (direction 'up'/'down'), brightness_control (level 0-100), "
                "wikipedia_search (query), tell_joke, get_news, screen_vision, remember (note), "
                "send_whatsapp (phone_number, message), send_email (to_email, subject, body), "
                "organize_files (directory_path), summarize_pdf (pdf_path), "
                "google_search (query), play_on_youtube (query), "
                "play_music (song_name), stop_music, "
                "pause_music, resume_music, set_volume (level 0.0-1.0), "
                "find_file (filename), "
                "update_profile (key, value), "
                "summarize_emails (limit), "
                "get_calendar_events (limit)."
            )
            response = self.brain.chat(enhanced_prompt)
            
            if "[ACTION]" in response:
                parts = response.split("[ACTION]")
                self.speak(parts[0].strip())
                for action_part in parts[1:]:
                    try:
                        start, end = action_part.find('{'), action_part.rfind('}') + 1
                        if start != -1:
                            action_json = json.loads(action_part[start:end])
                            res = self.execute_pc_command(action_json)
                            self.speak(res)
                    except Exception as action_err:
                        logger.error(f"Action execution error: {action_err}")
                        self.speak("Sir, I encountered an issue executing that command.")
            else:
                self.speak(response)

    def execute_pc_command(self, action_details: Dict[str, Any]) -> str:
        action = action_details.get("action")
        params = action_details.get("params", {})
        try:
            if action == "open_app":
                app = params.get("app_name", "").lower()
                utils.run_command(f"start {app}")
                return f"Opening {app}, Sir."
            elif action == "close_app":
                app = params.get("app_name", "")
                for p in utils.get_running_processes():
                    if app.lower() in p['name'].lower():
                        utils.kill_process(p['pid'])
                        return f"Terminated {app}."
                return f"No process found for {app}."
            elif action == "system_info":
                i = utils.get_system_info()
                return f"Systems nominal. CPU: {i['cpu_count']} cores, Memory: {i['memory_percent']}% used."
            elif action == "screenshot":
                return f"Captured: {utils.take_screenshot_with_region()}"
            elif action == "brightness_control":
                l = params.get("level", 50)
                if utils.set_brightness(l): return f"Brightness: {l}%."
                return "Failed to adjust brightness."
            elif action == "wikipedia_search":
                return utils.search_wikipedia(params.get("query", ""))
            elif action == "tell_joke":
                return utils.get_joke()
            elif action == "screen_vision":
                return self.brain.chat(f"Text on screen: {utils.screen_vision()}. Explain briefly.")
            elif action == "remember":
                if utils.remember(params.get("note", "")): return "Note saved to memory."
                return "Failed to save note."

            elif action == "send_whatsapp":
                number = params.get("phone_number", "")
                message = params.get("message", "")
                return utils.send_whatsapp_message(number, message)

            elif action == "send_email":
                to = params.get("to_email", "")
                subject = params.get("subject", "Message from JARVIS")
                body = params.get("body", "")
                sender = self.config.get('email_user')
                password = self.config.get('email_password')
                return utils.send_email(to, subject, body, sender, password)

            elif action == "organize_files":
                path = params.get("directory_path", os.path.expanduser("~/Desktop"))
                return utils.organize_files(path)

            elif action == "summarize_pdf":
                path = params.get("pdf_path", "")
                text = utils.summarize_pdf(path)
                if "Sir" in text and len(text) < 100: return text # Error message
                summary_prompt = f"Summarize this PDF content briefly for the user: {text[:2000]}"
                return self.brain.chat(summary_prompt)

            elif action == "home_automation":
                device = params.get("device_id", "")
                state = params.get("state", "on")
                return utils.control_home_device(device, state)

            elif action == "google_search":
                return utils.google_search(params.get("query", ""))

            elif action == "play_on_youtube":
                return utils.play_on_youtube(params.get("query", ""))

            elif action == "play_music":
                song = params.get("song_name", "")
                success, data = utils.play_background_music(song)
                if success:
                    url, title = data
                    try:
                        pygame.mixer.music.load(url)
                        pygame.mixer.music.play()
                        return f"Playing {title} in the background, Sir."
                    except Exception as e:
                        self.brain.add_lesson(f"Music playback failed: {str(e)}")
                        return f"Error playing music: {str(e)}"
                self.brain.add_lesson(f"Could not find song: {song}")
                return f"Couldn't find {song} on YouTube."

            elif action == "stop_music":
                pygame.mixer.music.stop()
                return "Music stopped, Sir."

            elif action == "pause_music":
                if utils.pause_music(): return "Music paused, Sir."
                return "No music is currently playing."

            elif action == "resume_music":
                if utils.resume_music(): return "Music resumed, Sir."
                return "No music to resume."

            elif action == "set_volume":
                l = params.get("level", 0.5)
                if utils.set_music_volume(l): return f"Volume set to {int(l*100)}%."
                return "Failed to set volume."

            elif action == "find_file":
                f = params.get("filename", "")
                results = utils.find_file(f)
                if results:
                    return f"Found {len(results)} matches, Sir. The most relevant is {results[0]}."
                return f"I couldn't find any file named {f} in your common folders, Sir."

            elif action == "update_profile":
                key = params.get("key", "fact")
                value = params.get("value", "")
                self.brain.update_profile(key, value)
                return f"I've updated your profile with {key}: {value}, Sir."

            elif action == "summarize_emails":
                limit = params.get("limit", 3)
                user = self.config.get('email_user')
                password = self.config.get('email_password')
                emails = utils.get_recent_emails(user, password, limit)
                if not emails:
                    return "I couldn't find any recent emails or login failed, Sir."
                
                email_content = ""
                for i, e in enumerate(emails):
                    email_content += f"Email {i+1} from {e['from']}. Subject: {e['subject']}. Body: {e['body']}\n\n"
                
                summary_prompt = f"Summarize these emails for the user: {email_content}"
                return self.brain.chat(summary_prompt)

            elif action == "clean_pc":
                return utils.clean_pc()

            elif action == "get_calendar_events":
                limit = params.get("limit", 5)
                events = utils.get_calendar_events(limit)
                return f"Here are your upcoming appointments, Sir: {', '.join(events)}"

            return "Command processed."
        except Exception as e: return f"Error: {str(e)}"

    def load_config(self) -> Dict:
        path = 'config.json'
        if os.path.exists(path):
            with open(path, 'r') as f: return json.load(f)
        return {
            'voice_name': 'hi-IN-MadhurNeural',
            'hotword': 'jarvis',
            'admin_password': 'jarvis',
            'email_user': '',
            'email_password': '',
            'api_keys': {'groq': '', 'newsapi': '', 'openweathermap': ''}
        }

    def load_macros(self) -> Dict:
        """Load custom user macros from macros.json"""
        path = 'macros.json'
        if os.path.exists(path):
            try:
                with open(path, 'r') as f: return json.load(f)
            except: return {}
        # Default macros if file doesn't exist
        defaults = {
            "coding session": [
                {"action": "open_app", "params": {"app_name": "code"}},
                {"action": "play_music", "params": {"song_name": "lofi hip hop radio"}},
                {"action": "google_search", "params": {"query": "python documentation"}}
            ],
            "cleanup system": [
                {"action": "clean_pc", "params": {}}
            ]
        }
        with open(path, 'w') as f: json.dump(defaults, f, indent=4)
        return defaults

if __name__ == "__main__":
    jarvis = JarvisAI()
    jarvis.start_gui()
