"""
Utility functions for Jarvis AI
"""

import os
import sys
import subprocess
import webbrowser
import pyautogui
import psutil
import platform
import json
import datetime
import requests
import shutil
import ctypes
from typing import List, Optional, Tuple, Dict
import logging
import cv2
import numpy as np
import pytesseract
from PIL import ImageGrab

# Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

logger = logging.getLogger(__name__)

def screen_vision() -> str:
    """Analyze the screen using OCR"""
    try:
        screenshot = pyautogui.screenshot()
        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        text = pytesseract.image_to_string(img)
        return text if text.strip() else "I cannot see any text on screen, Sir."
    except Exception as e:
        logger.error(f"Screen vision error: {e}")
        return f"Error analyzing screen: {str(e)}"

def remember(note: str):
    """Save a note to memory.json"""
    memory_file = "memory.json"
    try:
        if os.path.exists(memory_file):
            with open(memory_file, "r") as f:
                data = json.load(f)
        else:
            data = {}
        data[str(len(data)+1)] = {"note": note, "time": str(datetime.datetime.now())}
        with open(memory_file, "w") as f:
            json.dump(data, f, indent=4)
        return True
    except: return False

def add_to_startup():
    """Add JARVIS to Windows Startup"""
    try:
        startup = os.path.join(os.getenv('APPDATA'), r"Microsoft\Windows\Start Menu\Programs\Startup")
        script = os.path.realpath(sys.argv[0])
        if not os.path.exists(os.path.join(startup, "jarvis.py")):
            shutil.copy(script, startup)
        return True
    except Exception as e:
        logger.error(f"Startup error: {e}")
        return False

def hide_console():
    """Hide the console window"""
    try:
        ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
    except: pass

def show_console():
    """Show the console window"""
    try:
        ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 1)
    except: pass

def check_update(current_version="1.0"):
    """Check for updates from a remote URL"""
    url = "https://example.com/jarvis_version.txt"
    try:
        version = requests.get(url, timeout=3).text.strip()
        return version != current_version
    except: return False

def run_command(cmd: str, shell: bool = True) -> Tuple[bool, str]:
    """
    Run a shell command and return success status and output
    
    Args:
        cmd: Command to execute
        shell: Whether to run in shell mode
        
    Returns:
        Tuple of (success, output)
    """
    try:
        result = subprocess.run(
            cmd, 
            shell=shell, 
            capture_output=True, 
            text=True, 
            encoding='utf-8',
            errors='ignore'
        )
        
        if result.returncode == 0:
            return True, result.stdout.strip()
        else:
            return False, result.stderr.strip()
            
    except Exception as e:
        logger.error(f"Error running command '{cmd}': {e}")
        return False, str(e)

def open_file(filepath: str) -> bool:
    """
    Open a file with default application
    
    Args:
        filepath: Path to file
        
    Returns:
        True if successful
    """
    try:
        if os.path.exists(filepath):
            os.startfile(filepath)
            return True
        else:
            logger.error(f"File not found: {filepath}")
            return False
    except Exception as e:
        logger.error(f"Error opening file {filepath}: {e}")
        return False

def get_running_processes() -> List[dict]:
    """
    Get list of running processes
    
    Returns:
        List of process info dictionaries
    """
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return processes

def kill_process(pid: int) -> bool:
    """
    Kill a process by PID
    
    Args:
        pid: Process ID
        
    Returns:
        True if successful
    """
    try:
        process = psutil.Process(pid)
        process.terminate()
        return True
    except Exception as e:
        logger.error(f"Error killing process {pid}: {e}")
        return False

def get_system_info() -> dict:
    """
    Get comprehensive system information
    
    Returns:
        Dictionary with system info
    """
    info = {
        'platform': platform.platform(),
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'architecture': platform.architecture(),
        'processor': platform.processor(),
        'machine': platform.machine(),
        'node': platform.node(),
    }
    
    # CPU info
    info['cpu_count'] = psutil.cpu_count()
    info['cpu_freq'] = psutil.cpu_freq().current if psutil.cpu_freq() else None
    
    # Memory info
    memory = psutil.virtual_memory()
    info['memory_total'] = memory.total
    info['memory_available'] = memory.available
    info['memory_percent'] = memory.percent
    
    # Disk info
    disk = psutil.disk_usage('/')
    info['disk_total'] = disk.total
    info['disk_used'] = disk.used
    info['disk_free'] = disk.free
    info['disk_percent'] = disk.percent
    
    # Battery info
    try:
        battery = psutil.sensors_battery()
        if battery:
            info['battery_percent'] = battery.percent
            info['battery_plugged'] = battery.power_plugged
            info['battery_time_left'] = battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
    except:
        info['battery_percent'] = None
        info['battery_plugged'] = None
    
    return info

def type_text(text: str, interval: float = 0.1) -> None:
    """
    Type text using keyboard simulation
    
    Args:
        text: Text to type
        interval: Delay between keystrokes in seconds
    """
    pyautogui.write(text, interval=interval)

def press_key(key: str) -> None:
    """
    Press a single key
    
    Args:
        key: Key to press (e.g., 'enter', 'tab', 'esc')
    """
    pyautogui.press(key)

def hotkey(*keys: str) -> None:
    """
    Press combination of keys
    
    Args:
        *keys: Keys to press simultaneously
    """
    pyautogui.hotkey(*keys)

def control_home_device(device_id: str, state: str) -> str:
    """
    Control smart home devices via Home Assistant API
    (Requires HASS_URL and HASS_TOKEN in .env)
    """
    url = os.getenv("HASS_URL")
    token = os.getenv("HASS_TOKEN")
    
    if not url or not token:
        return "Home Assistant configuration missing in .env, Sir."
    
    headers = {
        "Authorization": f"Bearer {token}",
        "content-type": "application/json",
    }
    
    # Example for light control
    domain = "light" if "light" in device_id else "switch"
    service = "turn_on" if state.lower() == "on" else "turn_off"
    
    api_url = f"{url}/api/services/{domain}/{service}"
    data = {"entity_id": device_id}
    
    try:
        response = requests.post(api_url, headers=headers, json=data, timeout=5)
        if response.status_code == 200:
            return f"Device {device_id} is now {state}, Sir."
        return f"Failed to control device. Status code: {response.status_code}"
    except Exception as e:
        return f"Home Automation Error: {str(e)}"

def get_mouse_position() -> Tuple[int, int]:
    """
    Get current mouse position
    
    Returns:
        Tuple of (x, y) coordinates
    """
    return pyautogui.position()

def move_mouse(x: int, y: int, duration: float = 0.5) -> None:
    """
    Move mouse to coordinates
    
    Args:
        x: X coordinate
        y: Y coordinate
        duration: Time to move in seconds
    """
    pyautogui.moveTo(x, y, duration=duration)

def click_mouse(button: str = 'left', clicks: int = 1) -> None:
    """
    Click mouse button
    
    Args:
        button: 'left', 'right', or 'middle'
        clicks: Number of clicks
    """
    pyautogui.click(button=button, clicks=clicks)

def scroll_mouse(clicks: int) -> None:
    """
    Scroll mouse wheel
    
    Args:
        clicks: Positive to scroll up, negative to scroll down
    """
    pyautogui.scroll(clicks)

def take_screenshot_with_region(x: int = None, y: int = None, width: int = None, height: int = None) -> str:
    """
    Take screenshot of specific region
    
    Args:
        x, y, width, height: Region coordinates
        
    Returns:
        Path to saved screenshot
    """
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    
    try:
        if all([x is not None, y is not None, width is not None, height is not None]):
            screenshot = pyautogui.screenshot(region=(x, y, width, height))
        else:
            screenshot = pyautogui.screenshot()
        
        screenshot.save(filename)
        return filename
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return ""

def open_urls(urls: List[str]) -> None:
    """
    Open multiple URLs in browser
    
    Args:
        urls: List of URLs to open
    """
    for url in urls:
        webbrowser.open(url)

def is_connected_to_internet() -> bool:
    """
    Check internet connectivity
    
    Returns:
        True if connected to internet
    """
    import socket
    try:
        # Try to connect to Google DNS
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except OSError:
        return False

def get_weather(city: str, api_key: str = None) -> Optional[dict]:
    """
    Get weather information for a city
    
    Args:
        city: City name
        api_key: OpenWeatherMap API key
        
    Returns:
        Weather data dictionary or None
    """
    if not api_key:
        logger.warning("No API key provided for weather")
        return None
    
    try:
        import requests
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return {
                'city': data['name'],
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'humidity': data['main']['humidity'],
                'description': data['weather'][0]['description'],
                'wind_speed': data['wind']['speed']
            }
        else:
            logger.error(f"Weather API error: {response.status_code}")
            return None
    except Exception as e:
        logger.error(f"Error getting weather: {e}")
        return None

def set_brightness(level: int) -> bool:
    """Set screen brightness (0-100)"""
    try:
        import screen_brightness_control as sbc
        sbc.set_brightness(level)
        return True
    except Exception as e:
        logger.error(f"Error setting brightness: {e}")
        return False

def get_brightness() -> Optional[int]:
    """Get current screen brightness"""
    try:
        import screen_brightness_control as sbc
        return sbc.get_brightness()[0]
    except Exception as e:
        logger.error(f"Error getting brightness: {e}")
        return None

def search_wikipedia(query: str) -> str:
    """Search Wikipedia and return a summary"""
    try:
        import wikipediaapi
        # Specify a user agent as required by Wikipedia API policy
        wiki = wikipediaapi.Wikipedia('en', user_agent='JarvisAI/1.0 (Sir)')
        page = wiki.page(query)
        if page.exists():
            return page.summary[:500] + "..."
        else:
            return f"I'm sorry Sir, I couldn't find any Wikipedia page for '{query}'."
    except Exception as e:
        logger.error(f"Wikipedia search error: {e}")
        return f"An error occurred while searching Wikipedia: {str(e)}"

def get_joke() -> str:
    """Get a random programmer joke"""
    try:
        import pyjokes
        return pyjokes.get_joke()
    except Exception as e:
        logger.error(f"Error getting joke: {e}")
        return "Why did the programmer quit his job? Because he didn't get arrays."

def get_news(api_key: str = None) -> List[str]:
    """Get top news headlines"""
    if not api_key:
        return ["I need a NewsAPI key to fetch the latest news, Sir."]
    
    try:
        import requests
        url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            articles = response.json().get('articles', [])
            return [a['title'] for a in articles[:5]]
        return ["I couldn't fetch the news at the moment, Sir."]
    except Exception as e:
        logger.error(f"Error getting news: {e}")
        return [f"An error occurred while fetching news: {e}"]

def send_whatsapp_message(phone_number: str, message: str) -> str:
    """Send a WhatsApp message using pywhatkit"""
    try:
        import pywhatkit
        # Sends message instantly (requires WhatsApp Web logged in)
        pywhatkit.sendwhatmsg_instantly(phone_number, message, wait_time=15, tab_close=True)
        return f"WhatsApp message sent to {phone_number}, Sir."
    except Exception as e:
        logger.error(f"WhatsApp error: {e}")
        return f"I couldn't send the WhatsApp message: {str(e)}"

def send_email(to_email: str, subject: str, body: str, sender_email: str = None, sender_password: str = None) -> str:
    """Send an email using yagmail"""
    if not sender_email or not sender_password:
        return "I need your email credentials to send emails, Sir."
    
    try:
        import yagmail
        yag = yagmail.SMTP(sender_email, sender_password)
        yag.send(to=to_email, subject=subject, contents=body)
        return f"Email sent successfully to {to_email}, Sir."
    except Exception as e:
        logger.error(f"Email error: {e}")
        return f"I failed to send the email: {str(e)}"

def get_recent_emails(email_user: str, email_password: str, limit: int = 5) -> List[dict]:
    """Fetch recent emails from Gmail using IMAP"""
    if not email_user or not email_password:
        return []
    
    import imaplib
    import email
    from email.header import decode_header
    
    emails = []
    try:
        # Connect to Gmail
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_user, email_password)
        mail.select("inbox")
        
        # Search for all emails
        status, messages = mail.search(None, "ALL")
        if status != "OK":
            return []
            
        # Get latest IDs
        message_ids = messages[0].split()[-limit:]
        
        for msg_id in reversed(message_ids):
            status, data = mail.fetch(msg_id, "(RFC822)")
            if status != "OK":
                continue
                
            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)
            
            # Decode subject
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else "utf-8")
            
            # Decode sender
            from_ = msg.get("From")
            
            # Get body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode()
                        break
            else:
                body = msg.get_payload(decode=True).decode()
            
            emails.append({
                "from": from_,
                "subject": subject,
                "body": body[:500] # Limit body size
            })
            
        mail.logout()
        return emails
    except Exception as e:
        logger.error(f"IMAP Email error: {e}")
        return []

def organize_files(directory_path: str) -> str:
    """Organize files in a directory by their extension"""
    if not os.path.exists(directory_path):
        return f"The directory {directory_path} does not exist, Sir."
    
    try:
        formats = {
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp"],
            "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx"],
            "Videos": [".mp4", ".mkv", ".mov", ".avi"],
            "Audio": [".mp3", ".wav", ".aac"],
            "Archives": [".zip", ".rar", ".7z"],
            "Programs": [".exe", ".msi"]
        }
        
        count = 0
        for filename in os.listdir(directory_path):
            filepath = os.path.join(directory_path, filename)
            if os.path.isfile(filepath):
                ext = os.path.splitext(filename)[1].lower()
                for folder, exts in formats.items():
                    if ext in exts:
                        dest_folder = os.path.join(directory_path, folder)
                        os.makedirs(dest_folder, exist_ok=True)
                        shutil.move(filepath, os.path.join(dest_folder, filename))
                        count += 1
                        break
        return f"Organized {count} files in {directory_path}, Sir."
    except Exception as e:
        logger.error(f"File organizer error: {e}")
        return f"Error organizing files: {str(e)}"

def find_file(filename: str, search_path: str = None) -> List[str]:
    """
    Search for a file in the system
    
    Args:
        filename: Name or partial name of the file
        search_path: Base directory to search (defaults to User Home)
    """
    if not search_path:
        search_path = os.path.expanduser("~")
        
    found_files = []
    try:
        # Optimization: Only search common user folders first
        common_folders = ['Desktop', 'Documents', 'Downloads', 'Videos', 'Music']
        for folder in common_folders:
            path = os.path.join(os.path.expanduser("~"), folder)
            if os.path.exists(path):
                for root, dirs, files in os.walk(path):
                    for name in files:
                        if filename.lower() in name.lower():
                            found_files.append(os.path.join(root, name))
                    if len(found_files) > 5: break # Limit results for speed
            if len(found_files) > 5: break
            
        return found_files
    except Exception as e:
        logger.error(f"File search error: {e}")
        return []

def play_on_youtube(query: str) -> str:
    """Play a video on YouTube using pywhatkit"""
    try:
        import pywhatkit
        pywhatkit.playonyt(query)
        return f"Playing {query} on YouTube, Sir."
    except Exception as e:
        logger.error(f"YouTube error: {e}")
        return f"I couldn't play {query} on YouTube: {str(e)}"

def play_background_music(query: str) -> Tuple[bool, str]:
    """Get YouTube audio URL for background playback"""
    try:
        import yt_dlp
        ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'default_search': 'ytsearch1',
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=False)
            if 'entries' in info:
                video = info['entries'][0]
            else:
                video = info
            
            url = video['url']
            title = video['title']
            return True, (url, title)
    except Exception as e:
        logger.error(f"Background music error: {e}")
        return False, str(e)

def pause_music() -> bool:
    """Pause the current music playback"""
    try:
        import pygame
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
            return True
        return False
    except: return False

def resume_music() -> bool:
    """Resume the paused music playback"""
    try:
        import pygame
        pygame.mixer.music.unpause()
        return True
    except: return False

def set_music_volume(level: float) -> bool:
    """Set music volume (0.0 to 1.0)"""
    try:
        import pygame
        pygame.mixer.music.set_volume(level)
        return True
    except: return False

def google_search(query: str) -> str:
    """Perform a Google search using pywhatkit"""
    try:
        import pywhatkit
        pywhatkit.search(query)
        return f"Searching Google for '{query}', Sir."
    except Exception as e:
        logger.error(f"Google search error: {e}")
        return f"I couldn't search for '{query}': {str(e)}"

def get_pending_notes() -> List[str]:
    """Get all notes from memory.json"""
    memory_file = "memory.json"
    notes = []
    try:
        if os.path.exists(memory_file):
            with open(memory_file, "r") as f:
                data = json.load(f)
                for item in data.values():
                    notes.append(item.get("note", ""))
        return notes
    except Exception as e:
        logger.error(f"Error getting notes: {e}")
        return []

def clean_pc() -> str:
    """Clear temporary files and recycle bin"""
    import os
    import shutil
    import ctypes
    
    deleted_count = 0
    temp_paths = [
        os.environ.get('TEMP'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Temp'),
        os.path.expanduser('~\\AppData\\Local\\Microsoft\\Windows\\Explorer') # Thumbnails
    ]
    
    # 1. Clear Temp folders
    for path in temp_paths:
        if path and os.path.exists(path):
            for root, dirs, files in os.walk(path):
                for f in files:
                    try:
                        os.remove(os.path.join(root, f))
                        deleted_count += 1
                    except: pass
                for d in dirs:
                    try:
                        shutil.rmtree(os.path.join(root, d))
                    except: pass
    
    # 2. Empty Recycle Bin (Windows)
    try:
        SHEmptyRecycleBin = ctypes.windll.shell32.SHEmptyRecycleBinW
        SHEmptyRecycleBin(None, None, 1 | 2 | 4) # SHERB_NOCONFIRMATION | SHERB_NOPROGRESSUI | SHERB_NOSOUND
    except: pass
    
    return f"Sir, system cleanup complete. I've cleared approximately {deleted_count} temporary files and emptied the recycle bin."

def summarize_pdf(pdf_path: str) -> str:
    """Read and return text from a PDF for the AI to summarize"""
    if not os.path.exists(pdf_path):
        return f"I couldn't find the PDF at {pdf_path}, Sir."
    
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            # Read first 5 pages to avoid token limits
            for i in range(min(5, len(reader.pages))):
                text += reader.pages[i].extract_text()
        return text if text.strip() else "The PDF seems to be empty or an image-based scan, Sir."
    except Exception as e:
        logger.error(f"PDF error: {e}")
        return f"I couldn't read the PDF: {str(e)}"

def get_calendar_events(limit: int = 5) -> List[str]:
    """Get upcoming events from Google Calendar (Requires credentials.json)"""
    import datetime
    import os.path
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                return ["Sir, I need 'credentials.json' for Google Calendar access."]
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)
        now = datetime.datetime.utcnow().isoformat() + 'Z'
        events_result = service.events().list(calendarId='primary', timeMin=now,
                                              maxResults=limit, singleEvents=True,
                                              orderBy='startTime').execute()
        events = events_result.get('items', [])
        
        if not events:
            return ["No upcoming events found, Sir."]
        
        formatted_events = []
        for event in events:
            start = event['startTime'].get('dateTime', event['startTime'].get('date'))
            formatted_events.append(f"{event['summary']} at {start}")
        return formatted_events
    except Exception as e:
        logger.error(f"Calendar error: {e}")
        return [f"Calendar Error: {str(e)}"]