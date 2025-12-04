import sys
import argparse
import logging
import threading
import signal

from ubuntu_voice_input.config import config
from ubuntu_voice_input.stt.sensevoice_backend import SenseVoiceBackend
from ubuntu_voice_input.pipeline.session import Session, SessionState
from ubuntu_voice_input.pipeline.controller import Controller
from ubuntu_voice_input.output.typer import Typer
from ubuntu_voice_input.ui.tray import TrayIcon
from ubuntu_voice_input.ui.hotkey import HotkeyListener
from ubuntu_voice_input.ui.floating_indicator import FloatingIndicator
from ubuntu_voice_input.monitoring.healthcheck import run_health_checks

logger = logging.getLogger(__name__)

def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG if config.debug_mode else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def run_daemon():
    """Run as a background daemon with tray icon."""
    print("Starting in daemon mode...")
    
    # Initialize SenseVoice (fast)
    try:
        sensevoice_backend = SenseVoiceBackend(use_traditional=True)
        sensevoice_backend.load_model()
    except Exception as e:
        logger.critical(f"Failed to load SenseVoice: {e}")
        sys.exit(1)
    
    # Initialize SenseVoice (accurate, offline)
    try:
        backend = SenseVoiceBackend(use_traditional=True)
        backend.load_model()
    except Exception as e:
        logger.critical(f"Failed to load SenseVoice: {e}")
        sys.exit(1)

    typer = Typer()
    
    # Single session for SenseVoice
    session = Session(backend, typer, "sensevoice")
    
    # Controller manages the single session
    # We need to adapt Controller to handle single session or dict
    # Let's check Controller implementation first. 
    # If Controller expects a dict, we pass {"sensevoice": session}
    # If we reverted Controller to single session, we pass session.
    # Based on previous edits, Controller takes a dict.
    sessions = {"sensevoice": session}
    controller = Controller(sessions)
    
    # UI Components
    tray = TrayIcon(controller)
    floating_indicator = FloatingIndicator()
    
    # Hook session state changes to tray update and floating indicator
    def on_state_change(new_state):
        tray.update_status(new_state)
        floating_indicator.update_state(new_state)
    
    session.on_state_change = on_state_change
    
    # Hotkey: Alt+H for SenseVoice
    def toggle_sensevoice():
        logger.info("Hotkey: SenseVoice (Start/Stop)")
        controller.toggle_dictation("sensevoice")
    
    hotkey_listener = HotkeyListener({
        "<alt>+h": toggle_sensevoice
    })
    hotkey_listener.start()
    
    # Handle SIGINT/SIGTERM
    def signal_handler(sig, frame):
        logger.info("Received signal, shutting down...")
        hotkey_listener.stop()
        sys.exit(0)
        
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Run Tray (GTK Loop) - this blocks
    tray.run()

def main():
    parser = argparse.ArgumentParser(description="Ubuntu Voice Input (Vosk)")
    parser.add_argument("--daemon", action="store_true", help="Run as a background daemon")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    if args.debug:
        config.debug_mode = True
        
    setup_logging()
    
    if not run_health_checks():
        logger.error("Health checks failed. Please check configuration.")
        sys.exit(1)
    
    if args.daemon:
        run_daemon()
    else:
        # Foreground mode could just be daemon mode without forking? 
        # For this app, "foreground" usually just means running in terminal but still doing the same thing.
        run_daemon()

if __name__ == "__main__":
    main()
