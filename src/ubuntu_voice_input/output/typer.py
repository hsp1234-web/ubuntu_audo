import logging
import time
import pyperclip
from pynput.keyboard import Controller, Key

logger = logging.getLogger(__name__)

class Typer:
    def __init__(self):
        self.keyboard = Controller()

    def type_text(self, text: str):
        """
        Simulate typing the text into the active window using clipboard paste.
        This is more reliable for non-ASCII characters (e.g. Chinese).
        """
        if not text:
            return
            
        logger.info(f"Typing text (via clipboard): {text}")
        try:
            # 1. Copy text to clipboard
            pyperclip.copy(text)
            
            # 2. Wait a bit for clipboard to update
            time.sleep(0.1)
            
            # 3. Simulate Ctrl+V
            with self.keyboard.pressed(Key.ctrl):
                self.keyboard.press('v')
                self.keyboard.release('v')
            
            # 4. Optional: Wait a bit
            time.sleep(0.1)
            
        except Exception as e:
            logger.error(f"Failed to type text: {e}")
            # Fallback to direct typing (might fail for CJK)
            try:
                self.keyboard.type(text)
            except Exception as e2:
                logger.error(f"Fallback typing also failed: {e2}")
