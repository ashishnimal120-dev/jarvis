# Jarvis AI - PC Control Assistant

A voice-controlled AI assistant for Windows PC control, inspired by Iron Man's Jarvis.

## Features

### Voice Control
- **Voice Recognition**: Listen to voice commands using Google Speech Recognition
- **Text-to-Speech**: Respond with natural-sounding voice using pyttsx3
- **Hotword Detection**: Wake Jarvis with "Jarvis" keyword (configurable)

### PC Control Commands
- **Open Applications**: Launch browsers, Spotify, Notepad, Calculator, etc.
- **Web Search**: Search Google, YouTube, or any website
- **System Control**: Volume up/down, mute, take screenshots
- **Power Management**: Shutdown, restart, sleep/hibernate
- **Mouse/Keyboard Control**: Type text, press keys, click, scroll

### System Monitoring
- **System Status**: CPU, memory, disk usage monitoring
- **Battery Status**: Check battery level and charging status
- **Process Management**: View and kill running processes
- **Network Info**: Check internet connectivity

### Utilities
- **Time/Date**: Current time and date announcement
- **Weather**: Get weather information (requires API key)
- **File Operations**: Open files with default applications
- **Custom Commands**: Extensible command system

## Installation

### Prerequisites
- Python 3.7 or higher
- Windows 10/11 (some features are Windows-specific)
- Microphone for voice input
- Speakers for voice output

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Additional Setup for Windows
1. **Pyaudio Installation** (if you encounter issues):
   ```bash
   pip install pipwin
   pipwin install pyaudio
   ```

2. **For better volume control**, install NirCmd:
   - Download from: https://www.nirsoft.net/utils/nircmd.html
   - Add to PATH or place in project directory

## Configuration

Edit `config.json` to customize:
- Voice speed and volume
- Hotword and wake settings
- Application paths
- API keys for weather and other services

## Usage

### Basic Usage
```bash
python jarvis_ai.py
```

### Command Examples
- "Jarvis, open Chrome"
- "Search for Python tutorials"
- "What's the system status?"
- "Take a screenshot"
- "What time is it?"
- "Volume up"
- "Shutdown computer"

### Exit
Say "exit", "quit", "stop", or "goodbye" to terminate Jarvis.

## Project Structure

```
jarvis_ai.py      # Main application
utils.py          # Utility functions
config.json       # Configuration file
requirements.txt  # Python dependencies
README.md         # This file
```

## Extending Jarvis

### Adding New Commands
1. Edit `jarvis_ai.py` and add a new method to the `JarvisAI` class
2. Register the command in the `register_commands()` method:
   ```python
   self.register_command(
       keywords=["your", "command", "keywords"],
       description="Description of command",
       action=self.your_method_name,
       requires_args=True/False
   )
   ```

### Custom Actions
Create custom actions in `utils.py` and import them into the main script.

## Troubleshooting

### Common Issues

1. **"No module named 'pyaudio'"**
   - Install using pipwin: `pip install pipwin && pipwin install pyaudio`

2. **Microphone not detected**
   - Check microphone permissions in Windows Settings
   - Ensure microphone is not being used by another application

3. **Speech recognition errors**
   - Check internet connection (Google Speech Recognition requires internet)
   - Try speaking clearly and slowly

4. **Volume control not working**
   - Install NirCmd and add to PATH
   - Or use keyboard volume keys as fallback

### Logs
Check `jarvis.log` for detailed error messages and debugging information.

## License

This project is for educational and personal use. Feel free to modify and distribute.

## Acknowledgments

- Inspired by Iron Man's Jarvis AI
- Uses Google Speech Recognition for voice-to-text
- pyttsx3 for text-to-speech
- psutil for system monitoring
- pyautogui for GUI automation

## Future Enhancements

- [ ] GUI interface with system tray icon
- [ ] Machine learning for better command recognition
- [ ] Integration with smart home devices
- [ ] Scheduled tasks and reminders
- [ ] Email and notification reading
- [ ] Camera and facial recognition
- [ ] Natural language processing for complex commands