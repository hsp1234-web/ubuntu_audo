import logging
import time

logger = logging.getLogger("output_logger")

class OutputLogger:
    def log_output(self, text: str, target_app: str = "unknown"):
        """
        Log the output text for analysis.
        """
        logger.info(f"OUTPUT | Time: {time.time()} | App: {target_app} | Length: {len(text)} | Text: {text}")
