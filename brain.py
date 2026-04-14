import os
import json
import requests
from typing import List, Dict

class GroqBrain:
    def __init__(self, api_key: str = None, model: str = "llama-3.1-8b-instant"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            # Fallback for .env manual parsing if needed
            if os.path.exists(".env"):
                with open(".env", "r") as f:
                    for line in f:
                        if "GROQ_API_KEY=" in line:
                            self.api_key = line.split("=")[1].strip()
            
        if not self.api_key:
            raise ValueError("Groq API key is missing. Please provide it in .env or config.json")
        
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = model
        self.history_file = "chat_history.json"
        self.profile_file = "user_profile.json"
        self.lessons_file = "lessons.json"
        self.memory: List[Dict[str, str]] = self.load_history()
        self.user_profile: Dict = self.load_profile()
        self.lessons: List[str] = self.load_lessons()
        
        self.system_prompt = {"role": "system", "content": ""}
        self.update_system_prompt()
        self.max_memory = 10

    def load_lessons(self) -> List[str]:
        """Load lessons learned from past errors"""
        if os.path.exists(self.lessons_file):
            try:
                with open(self.lessons_file, "r") as f:
                    return json.load(f)
            except: return []
        return []

    def save_lessons(self):
        """Save lessons learned to file"""
        try:
            with open(self.lessons_file, "w") as f:
                json.dump(self.lessons[-10:], f, indent=4) # Keep last 10 lessons
        except: pass

    def add_lesson(self, lesson: str):
        """Add a new lesson learned from an error"""
        if lesson not in self.lessons:
            self.lessons.append(lesson)
            self.save_lessons()
            self.update_system_prompt()

    def update_system_prompt(self):
        """Update system prompt with latest profile and lessons"""
        self.system_prompt["content"] = (
            "You are JARVIS, an advanced personal AI assistant. "
            "Personality: Sophisticated, intelligent, loyal, and slightly witty. "
            "Language: Speak in simple Hindi mixed with English (Hinglish). "
            "Tone: Polite, friendly, and address the user as 'Sir'. "
            "Capabilities: You have full PC control. You can see the screen, remember notes, "
            "control system settings (volume, brightness), and provide info (weather, news, wikipedia). "
            "Advanced Features: You can send WhatsApp messages, send emails, organize files in folders, "
            "summarize PDF documents, and control smart home devices via home_automation action. "
            "Self-Repair: You can also diagnose and suggest fixes for system errors when asked. "
            "Music: You can play music, pause, resume, and set volume. "
            "Files: You can find files on the PC. "
            "Restrictions: NEVER offer to create websites or write code. If asked, politely decline "
            "and suggest other ways you can assist. "
            "Response Format: Keep answers short and helpful. When performing tasks, confirm briefly "
            "and provide the [ACTION] block if needed. "
            f"User Profile: {json.dumps(self.user_profile)} "
            f"Lessons from past errors: {', '.join(self.lessons)}"
        )

    def load_history(self) -> List[Dict[str, str]]:
        """Load chat history from JSON file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r") as f:
                    return json.load(f)
            except: return []
        return []

    def save_history(self):
        """Save chat history to JSON file"""
        try:
            with open(self.history_file, "w") as f:
                json.dump(self.memory[-20:], f, indent=4) # Keep last 20 for history
        except: pass

    def load_profile(self) -> Dict:
        """Load user profile data"""
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, "r") as f:
                    return json.load(f)
            except: pass
        return {"name": "Sir", "preferences": {}, "facts": []}

    def save_profile(self):
        """Save user profile data"""
        try:
            with open(self.profile_file, "w") as f:
                json.dump(self.user_profile, f, indent=4)
        except: pass

    def update_profile(self, key: str, value: any):
        """Update a specific field in the user profile"""
        if key == "fact":
            self.user_profile["facts"].append(value)
        else:
            self.user_profile[key] = value
        self.save_profile()
        # Update system prompt with new profile info
        self.update_system_prompt()

    def chat(self, user_input: str) -> str:
        """Process user input using direct requests (Android stable)"""
        # Add user message to memory
        self.memory.append({"role": "user", "content": user_input})
        
        # Keep memory within limits for API calls
        messages_for_api = self.memory[-self.max_memory:]

        # Prepare messages for API
        messages = [self.system_prompt] + messages_for_api

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1024,
            "top_p": 1,
            "stream": False
        }

        try:
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            jarvis_response = result['choices'][0]['message']['content']
            
            # Add assistant response to memory
            self.memory.append({"role": "assistant", "content": jarvis_response})
            
            # Persist history
            self.save_history()
            
            return jarvis_response
            
        except Exception as e:
            return f"I'm sorry Sir, I encountered an error: {str(e)}"

    def clear_memory(self):
        """Clear conversation history"""
        self.memory = []
        if os.path.exists(self.history_file):
            os.remove(self.history_file)

