from .session import Session, SessionState

class Controller:
    def __init__(self, sessions: dict):
        """
        Args:
            sessions: dict of {model_name: Session}
        """
        self.sessions = sessions
        self.current_model = "sensevoice"  # 預設使用 SenseVoice

    def toggle_dictation(self, model_name=None):
        """
        Toggle between starting and stopping dictation.
        
        Args:
            model_name: 指定使用的模型，None 則使用 current_model
        """
        if model_name:
            self.current_model = model_name
            
        session = self.sessions.get(self.current_model)
        if not session:
            return
            
        if session.state == SessionState.IDLE:
            session.start_session()
        elif session.state == SessionState.LISTENING:
            session.stop_session()
        # Ignore if PROCESSING
