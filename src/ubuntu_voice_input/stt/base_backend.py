from abc import ABC, abstractmethod

class BaseBackend(ABC):
    @abstractmethod
    def load_model(self):
        """Load the STT model."""
        pass

    @abstractmethod
    def start_session(self):
        """Start a new recognition session."""
        pass

    @abstractmethod
    def process_audio(self, audio_data: bytes) -> bool:
        """
        Process a chunk of audio data.
        
        Returns:
            bool: True if a final result is available, False otherwise.
        """
        pass

    @abstractmethod
    def get_partial_result(self) -> str:
        """Get the current partial transcript."""
        pass

    @abstractmethod
    def get_final_result(self) -> str:
        """Get the final transcript for the session."""
        pass
