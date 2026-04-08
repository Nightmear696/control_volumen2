from datetime import datetime

class Session:
    def __init__(self):
        self.start_time = datetime.now()
        self.end_time = None
        self.duration = None

    def end_session(self):
        self.end_time = datetime.now()
        self.duration = (self.end_time - self.start_time).total_seconds()

    def to_dict(self):
        return {
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.duration
        }