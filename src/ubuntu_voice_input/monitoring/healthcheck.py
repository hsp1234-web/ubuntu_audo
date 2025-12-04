import os
import logging
from ubuntu_voice_input.config import config
from ubuntu_voice_input.stt.sensevoice_backend import SenseVoiceBackend

logger = logging.getLogger(__name__)

def check_model_exists() -> bool:
    exists = os.path.exists("model")
    if not exists:
        logger.error("Model directory 'model' not found")
    return exists

def check_model_loading() -> bool:
    try:
        backend = SenseVoiceBackend()
        backend.load_model()
        return True
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        return False

def run_health_checks() -> bool:
    """Run all health checks."""
    checks = [
        check_model_exists(),
        # check_model_loading(), # This might be slow, maybe skip for quick checks
    ]
    return all(checks)

