from mara_wa7ed_sa3edy import *


class AudioManager:
    def __init__(self):
        self.start_sound = None
        self.patrol_sound = None
        self.chasing_sound = None
        self.start_channel = None
        self.music_channel = None

        if not pygame.mixer.get_init():
            return

        sound_folder = join("data", "sound")
        self.start_sound = pygame.mixer.Sound(join(sound_folder, "start sound.mp3"))
        self.start_sound.set_volume(0.6)
        self.patrol_sound = pygame.mixer.Sound(join(sound_folder, "patrol music.mp3"))
        self.patrol_sound.set_volume(0.7)
        self.chasing_sound = pygame.mixer.Sound(join(sound_folder, "chasing music.mp3"))

    def start_sound_length_ms(self):
        if self.start_sound is None:
            return 0
        return int(self.start_sound.get_length() * 1000) + 50

    def play_start(self):
        self.stop_all()
        if self.start_sound is not None:
            self.start_channel = self.start_sound.play()

    def play_patrol(self):
        self.stop_all()
        if self.patrol_sound is not None:
            self.music_channel = self.patrol_sound.play(loops=-1)

    def play_chasing(self):
        self.stop_all()
        if self.chasing_sound is not None:
            self.music_channel = self.chasing_sound.play(loops=-1)

    def stop_all(self):
        if self.start_channel is not None:
            self.start_channel.stop()
            self.start_channel = None
        if self.music_channel is not None:
            self.music_channel.stop()
            self.music_channel = None
