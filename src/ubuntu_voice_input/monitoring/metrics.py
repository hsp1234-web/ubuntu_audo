from dataclasses import dataclass

@dataclass
class SessionMetrics:
    duration: float
    latency: float
    partial_updates: int
    has_error: bool
    
class MetricsCollector:
    def __init__(self):
        self.sessions = []
        
    def record_session(self, metrics: SessionMetrics):
        self.sessions.append(metrics)
        # TODO: Maybe log to file or expose via API
