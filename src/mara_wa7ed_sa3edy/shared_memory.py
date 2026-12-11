from mara_wa7ed_sa3edy import *

class SharedMemory:
    def __init__(self):
        self.player_detected = False

    def player_found(self):
        self.player_detected = True

    def player_escaped(self):
        self.player_detected = False