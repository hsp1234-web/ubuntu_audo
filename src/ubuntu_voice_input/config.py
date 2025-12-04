import os
from dataclasses import dataclass

@dataclass
class Config:
    # Model settings
    model_path: str = os.getenv("VOSK_MODEL_PATH", "model")
    
    # Audio settings
    sample_rate: int = 16000
    device_name: str | None = None  # None means default device
    
    # Application settings
    debug_mode: bool = False
    debug_audio_dir: str = "/tmp/ubuntu_voice_input"
    
    # Hotkey settings
    hotkey: str = "<alt>+h"

# Global config instance
config = Config()
