import logging
from pynput import keyboard
from ubuntu_voice_input.config import config

logger = logging.getLogger(__name__)

class HotkeyListener:
    def __init__(self, hotkeys):
        """
        Args:
            hotkeys: dict of {hotkey_str: callback} or single callback (legacy)
        """
        if callable(hotkeys):
            # Legacy: single callback
            self.hotkeys = {config.hotkey: hotkeys}
        else:
            # New: dict of hotkeys
            self.hotkeys = hotkeys
            
        self.listener = None
        
    def start(self):
        """Start listening for hotkeys."""
        logger.info(f"Listening for hotkeys: {list(self.hotkeys.keys())}")
        
        try:
            self.listener = keyboard.GlobalHotKeys(self.hotkeys)
            self.listener.start()
        except Exception as e:
            logger.error(f"Failed to start hotkey listener: {e}")
            raise

    def stop(self):
        if self.listener:
            self.listener.stop()
            self.listener = None
