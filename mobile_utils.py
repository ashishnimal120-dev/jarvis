import os
import json
import datetime
import logging

logger = logging.getLogger(__name__)

def remember(note: str):
    """Save a note to memory.json (Mobile compatible)"""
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
    except Exception as e:
        logger.error(f"Memory error: {e}")
        return False

def get_time_info():
    """Get current time/date info"""
    now = datetime.datetime.now()
    return {
        "time": now.strftime("%I:%M %p"),
        "date": now.strftime("%d %B %Y"),
        "day": now.strftime("%A")
    }
