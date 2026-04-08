from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import numpy as np

class VolumeController:
    def __init__(self):
        devices = AudioUtilities.GetSpeakers()
        
        try:
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        except AttributeError:
            interface = devices._dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            
        self.volume = cast(interface, POINTER(IAudioEndpointVolume))
        self.volRange = self.volume.GetVolumeRange()
        self.minVol = self.volRange[0]
        self.maxVol = self.volRange[1]

    def get_current_volume(self):
        return self.volume.GetMasterVolumeLevel()

    def get_volume_percentage(self):
        current_vol = self.get_current_volume()
        return np.interp(current_vol, [self.minVol, self.maxVol], [0, 100])

    def set_volume_by_distance(self, distance):
        vol = np.interp(distance, [50, 300], [self.minVol, self.maxVol])
        volBar = np.interp(distance, [50, 300], [400, 150])
        volPer = np.interp(distance, [50, 300], [0, 100])
        
        self.volume.SetMasterVolumeLevel(vol, None)
        return vol, volBar, volPer