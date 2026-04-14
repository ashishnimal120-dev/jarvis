import os
import json
import threading
import logging
from typing import Optional

# Kivy imports
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.utils import get_color_from_hex

# Mobile specific voice
try:
    from plyer import tts
except ImportError:
    tts = None

# Core JARVIS imports
from brain import GroqBrain
import mobile_utils as utils

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("JarvisMobile")

class JarvisMobileApp(App):
    def build(self):
        self.title = "JARVIS AI - Mobile"
        
        # Initialize Brain with error handling
        try:
            self.brain = GroqBrain()
        except Exception as e:
            logger.error(f"Brain Init Error: {e}")
            self.brain = None
            
        self.is_listening = False
        
        # Main Layout
        self.main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header
        self.header = Label(
            text="JARVIS SYSTEMS", 
            font_size='24sp', 
            size_hint_y=0.1,
            color=get_color_from_hex("#00d4ff")
        )
        self.main_layout.add_widget(self.header)
        
        # Chat Display (Scrollable)
        self.scroll_view = ScrollView(size_hint_y=0.6)
        self.chat_history = Label(
            text="Welcome Sir. Mobile systems are online.\n",
            size_hint_y=None,
            halign='left',
            valign='top',
            color=get_color_from_hex("#ffffff"),
            padding=(10, 10)
        )
        self.chat_history.bind(texture_size=self.chat_history.setter('size'))
        self.scroll_view.add_widget(self.chat_history)
        self.main_layout.add_widget(self.scroll_view)
        
        # Text Input for manual commands
        self.input_layout = BoxLayout(orientation='horizontal', size_hint_y=0.1, spacing=5)
        self.user_input = TextInput(
            multiline=False,
            hint_text="Type command here...",
            background_color=get_color_from_hex("#1e1e1e"),
            foreground_color=get_color_from_hex("#ffffff")
        )
        self.user_input.bind(on_text_validate=self.send_text_command)
        self.send_btn = Button(
            text="SEND",
            size_hint_x=0.2,
            background_color=get_color_from_hex("#007acc"),
            on_press=self.send_text_command
        )
        self.input_layout.add_widget(self.user_input)
        self.input_layout.add_widget(self.send_btn)
        self.main_layout.add_widget(self.input_layout)
        
        # Controls
        self.control_layout = BoxLayout(orientation='horizontal', size_hint_y=0.1, spacing=10)
        
        self.voice_btn = Button(
            text="START LISTENING",
            background_color=get_color_from_hex("#007acc"),
            on_press=self.toggle_listening
        )
        self.control_layout.add_widget(self.voice_btn)
        
        self.main_layout.add_widget(self.control_layout)
        
        return self.main_layout

    def add_chat(self, sender, message):
        """Update chat history in UI thread"""
        def update_label(dt):
            self.chat_history.text += f"{sender}: {message}\n"
            # Auto-scroll to bottom
            self.scroll_view.scroll_y = 0
        Clock.schedule_once(update_label)

    def speak(self, text):
        """Mobile friendly TTS using plyer"""
        self.add_chat("JARVIS", text)
        if tts:
            try:
                tts.speak(text)
            except Exception as e:
                logger.error(f"Plyer TTS Error: {e}")
        else:
            logger.warning(f"TTS not available: {text}")

    def send_text_command(self, instance):
        """Handle text commands from the input box"""
        command = self.user_input.text.strip()
        if command:
            self.add_chat("YOU", command)
            self.user_input.text = ""
            threading.Thread(target=self.process_command, args=(command,), daemon=True).start()

    def toggle_listening(self, instance):
        """Toggle voice listening mode"""
        if not self.is_listening:
            self.is_listening = True
            self.voice_btn.text = "STOP LISTENING"
            self.voice_btn.background_color = get_color_from_hex("#ff4b4b")
            threading.Thread(target=self.run_voice_loop, daemon=True).start()
        else:
            self.is_listening = False
            self.voice_btn.text = "START LISTENING"
            self.voice_btn.background_color = get_color_from_hex("#007acc")

    def process_command(self, command):
        """Process command using GroqBrain"""
        if not self.brain:
            self.speak("Sir, I am unable to connect to my brain. Please check your API key.")
            return

        try:
            response = self.brain.chat(command)
            self.speak(response)
        except Exception as e:
            logger.error(f"Processing Error: {e}")
            self.speak(f"Sorry Sir, I encountered an error: {str(e)}")

    def run_voice_loop(self):
        """Background loop for voice recognition (Placeholder for mobile)"""
        self.speak("Voice systems active, Sir.")
        # Note: Mobile STT implementation varies significantly
        # For now, we recommend text input or using a specific mobile STT bridge
        while self.is_listening:
            try:
                # STT Logic for Android would go here (e.g., using pyjnius to call Android Intent)
                logger.info("Voice listening active...")
                # To prevent high CPU usage in loop
                Clock.usleep(1000000) 
            except Exception as e:
                logger.error(f"Voice Loop Error: {e}")
                break

if __name__ == "__main__":
    JarvisMobileApp().run()
