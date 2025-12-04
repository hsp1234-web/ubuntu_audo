import sounddevice as sd
import queue
import logging
from ubuntu_voice_input.config import config

logger = logging.getLogger(__name__)

class AudioCapture:
    def __init__(self, callback):
        """
        Initialize audio capture.
        
        Args:
            callback: Function to call with audio data chunks.
        """
        self.callback = callback
        self.stream = None
        self.running = False

    def start(self):
        """Start capturing audio."""
        if self.running:
            return
            
        try:
            self.stream = sd.InputStream(
                samplerate=config.sample_rate,
                channels=1,
                callback=self._audio_callback,
                device=config.device_name
            )
            self.stream.start()
            self.running = True
            logger.info("Audio capture started")
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            raise

    def stop(self):
        """Stop capturing audio."""
        if not self.running:
            return
            
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        self.running = False
        logger.info("Audio capture stopped")

    def _audio_callback(self, indata, frames, time, status):
        """Callback for sounddevice."""
        if status:
            logger.warning(f"Audio status: {status}")
        self.callback(indata.copy())
