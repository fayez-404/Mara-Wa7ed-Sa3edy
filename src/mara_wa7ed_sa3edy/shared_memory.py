from mara_wa7ed_sa3edy import *


class SharedMemory:
    def __init__(self):
        self.player_detected = False
        self.last_position_discovered = None
        self.last_time_seen = 0
        # Current vision result of every enemy: {enemy_id: bool}
        self._enemy_vision = {}
        # Investigation candidate currently assigned to each enemy:
        # {enemy_id: (x, y)}
        self._investigation_claims = {}

    def report_vision(self, enemy_id, sees_player, player_position=None, current_time=None):
        """Called every frame by each enemy with its own vision result."""
        self._enemy_vision[enemy_id] = bool(sees_player)

        if sees_player:
            if player_position is not None:
                self.last_position_discovered = pygame.Vector2(player_position)
            self.last_time_seen = (
                pygame.time.get_ticks() if current_time is None else current_time
            )

        # The player is detected as long as at least one enemy sees them this frame.
        self.player_detected = any(self._enemy_vision.values())

    def get_last_known_position(self):
        if self.last_position_discovered is None:
            return None
        return tuple(self.last_position_discovered)

    def claim_investigation_position(self, enemy_id, position):
        """Reserve a candidate position so no two enemies search the same one."""
        position = (position[0], position[1])

        for other_id, claimed_position in self._investigation_claims.items():
            if other_id != enemy_id and claimed_position == position:
                return False

        self._investigation_claims[enemy_id] = position
        return True

    def release_investigation_position(self, enemy_id):
        self._investigation_claims.pop(enemy_id, None)
