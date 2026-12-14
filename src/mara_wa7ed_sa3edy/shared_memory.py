from mara_wa7ed_sa3edy import *

class SharedMemory:
    def __init__(self):
        self.player_detected = False
        self.last_position_discovered = None
        self.last_time_seen = 0
