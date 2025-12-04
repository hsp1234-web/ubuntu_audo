import uuid
import time
from enum import Enum
import logging
from ubuntu_voice_input.audio.capture import AudioCapture
from ubuntu_voice_input.audio.buffer import AudioBuffer
from ubuntu_voice_input.output.typer import Typer

logger = logging.getLogger(__name__)

class SessionState(Enum):
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"

class Session:
    def __init__(self, backend, output_typer: Typer, model_name="sensevoice"):
        self.state = SessionState.IDLE
        self.backend = backend
        self.typer = output_typer
        self.capture = AudioCapture(self._on_audio_data)
        self.buffer = AudioBuffer()
        self.session_id = None
        self.start_time = 0
        self.on_state_change = None
        self.model_name = model_name
        
        # 即時輸入模式：Streaming Whisper 支援
        self.realtime_mode = (model_name == "streaming_whisper")
        self.last_partial = ""
        
    def _set_state(self, new_state):
        self.state = new_state
        if self.on_state_change:
            self.on_state_change(new_state)

    def start_session(self):
        if self.state != SessionState.IDLE:
            return
            
        self.session_id = str(uuid.uuid4())
        self.start_time = time.time()
        self.last_partial = ""
        logger.info(f"Starting session {self.session_id}")
        
        # Set streaming callback if in streaming mode
        if self.realtime_mode and hasattr(self.backend, 'on_transcription'):
            logger.info("Setting up streaming transcription callback")
            self.backend.on_transcription = self._on_streaming_transcription
        
        self.backend.start_session()
        self.capture.start()
        self._set_state(SessionState.LISTENING)

    def stop_session(self):
        if self.state != SessionState.LISTENING:
            return
            
        logger.info("Stopping session...")
        self._set_state(SessionState.PROCESSING)
        self.capture.stop()
        
        final_text = self.backend.get_final_result()
        logger.info(f"Final result: {final_text}")
        
        if self.realtime_mode:
            # 即時模式：輸入 final 與 last_partial 的差異部分
            if final_text and len(final_text) > len(self.last_partial):
                diff = final_text[len(self.last_partial):]
                if diff:
                    self.typer.type_text(diff)
        else:
            # 傳統模式：一次輸入全部
            if final_text:
                self.typer.type_text(final_text)
            
        self._set_state(SessionState.IDLE)
        self.session_id = None

    def _on_audio_data(self, indata):
        if self.state != SessionState.LISTENING:
            return
            
        audio_bytes = self.buffer.process_chunk(indata)
        self.backend.process_audio(audio_bytes)
        
        # 即時模式：邊說邊輸入
        if self.realtime_mode:
            partial = self.backend.get_partial_result()
            if partial and len(partial) > len(self.last_partial):
                # 計算新增的文字
                new_text = partial[len(self.last_partial):]
                if new_text:
                    logger.debug(f"Realtime typing: {new_text}")
                    self.typer.type_text(new_text)
                    self.last_partial = partial
                    
    def _on_streaming_transcription(self, text: str):
        """Streaming Whisper 的即時轉錄回調"""
        if text and self.state == SessionState.LISTENING:
            logger.info(f"Streaming output: {text}")
            self.typer.type_text(text)
