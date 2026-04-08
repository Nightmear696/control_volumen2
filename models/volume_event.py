from datetime import datetime

class VolumeEvent:
    def __init__(self, old_volume, new_volume, distance):
        self.timestamp = datetime.now()
        self.old_volume = float(old_volume)
        self.new_volume = float(new_volume)
        self.distance = float(distance)

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "old_volume": self.old_volume,
            "new_volume": self.new_volume,
            "distance": self.distance
        }