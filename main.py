import subprocess
import sys
import os

def install_dependencies():
    print("Checking and installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        if "pvrecorder" in str(e).lower() or "wheel" in str(e).lower():
            print("\n" + "!"*50)
            print("ERROR: PvRecorder installation failed.")
            print("Please try: pip install pvrecorder")
            print("!"*50 + "\n")
        return False

def check_env():
    if not os.path.exists(".env"):
        print("Creating .env file. Please add your keys to it.")
        with open(".env", "w") as f:
            f.write("GROQ_API_KEY=your_groq_key_here\n")
            f.write("PORCUPINE_ACCESS_KEY=your_porcupine_key_here\n")
        return False
    
    with open(".env", "r") as f:
        content = f.read()
        if "your_groq_key_here" in content or "GROQ_API_KEY=" not in content:
            print("Please update the GROQ_API_KEY in your .env file.")
            return False
    return True

if __name__ == "__main__":
    install_dependencies()
    if check_env():
        print("Starting JARVIS Ultimate GUI...")
        try:
            from jarvis_ai import JarvisAI
            jarvis = JarvisAI()
            jarvis.start_gui()
        except Exception as e:
            print(f"JARVIS encountered an error: {e}")
