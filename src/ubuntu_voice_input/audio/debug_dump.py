import os
import time
import wave
import logging
from ubuntu_voice_input.config import config

logger = logging.getLogger(__name__)

class DebugDump:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.frames = []
        self.enabled = config.debug_mode

    def add_audio(self, audio_bytes: bytes):
        if not self.enabled:
            return
        self.frames.append(audio_bytes)

    def save(self):
        if not self.enabled or not self.frames:
            return

        timestamp = int(time.time())
        filename = f"{timestamp}_{self.session_id}.wav"
        filepath = os.path.join(config.debug_audio_dir, filename)
        
        os.makedirs(config.debug_audio_dir, exist_ok=True)
        
        try:
            with wave.open(filepath, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit PCM
                wf.setframerate(config.sample_rate)
                wf.writeframes(b''.join(self.frames))
            logger.info(f"Saved debug audio to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save debug audio: {e}")
