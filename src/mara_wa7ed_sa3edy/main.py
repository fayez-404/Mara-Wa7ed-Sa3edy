from mara_wa7ed_sa3edy import *
from pytmx import load_pygame


class Game:
    START = 'start'
    PLAYING = 'playing'
    WON = 'won'
    LOST = 'lost'
    PATROL_START_EVENT = pygame.USEREVENT + 1

    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))
        pygame.display.set_caption("Mara Wa7ed Sa3edy")
        self.running = True
        self.state = self.START

        #groups
        self.all_sprites = AllSprites()
        self.rugs = pygame.sprite.Group()
        self.broken_glass = pygame.sprite.Group()
        self.collide_sprites = pygame.sprite.Group()

        self.clock = pygame.time.Clock()
        self.shared_memory = SharedMemory()
        self.audio = AudioManager()
        self.audio_alerted = False
        self.start_sound_pending = False
        self.fonts = {}
        self.enemies = []
        self.goal_sprite = None

        self.start_screen = pygame.image.load(
            join("images","start-screen.png")
        ).convert()
        self.start_screen = pygame.transform.smoothscale(
            self.start_screen,
            (WINDOW_WIDTH,WINDOW_HEIGHT)
        )

        self.load_enemy_frames()
        self.load_player_frames()
        self.setup()

    def load_enemy_frames(self):
        self.enemy_frames = {'left':[],'right':[],'down':[],'up':[]}
        for state in self.enemy_frames.keys():
            for folder_path,sub_folders,frames in walk(join("images","sa3edy",state)):
                for frame in sorted(frames,key=lambda name : int(name.split('.')[0])):
                    surface = pygame.image.load(join(folder_path,frame)).convert_alpha()
                    surface = pygame.transform.scale_by(surface, 0.60)
                    self.enemy_frames[state].append(surface)

    def load_player_frames(self):
        self.player_frames = {'left':[],'right':[],'down':[],'up':[]}
        for state in self.player_frames.keys():
            for folder_path,sub_folders,frames in walk(join("images","player",state)):
                for frame in sorted(frames,key=lambda name : int(name.split('.')[0])):
                    surface = pygame.image.load(join(folder_path,frame)).convert_alpha()
                    surface = pygame.transform.scale_by(surface, 0.70)
                    self.player_frames[state].append(surface)
    
    def setup(self):
        self.enemies = []
        self.goal_sprite = None

        map = load_pygame(join("data","maps","world2.tmx"))
        for obj in map.get_layer_by_name("Ground").tiles():
            Ground(obj[2],(obj[0]*TILE_WIDTH,obj[1]*TILE_WIDTH),self.all_sprites)

        for obj in map.get_layer_by_name("Rugs"):
            Rugs(obj.image,(obj.x,obj.y),self.all_sprites,self.rugs)

        for obj in map.get_layer_by_name("BrokenGlass"):
            BrokenGlass(pygame.transform.scale(obj.image, (64, 64)),(obj.x,obj.y),self.all_sprites,self.broken_glass)
                

        for obj in map.get_layer_by_name("Objects"):
            Sprite(obj.image,(obj.x,obj.y),self.all_sprites)

        for obj in map.get_layer_by_name("Collisions"):
            CollisionSprite((obj.width,obj.height),(obj.x,obj.y),(self.collide_sprites))
        
        self.grid = initialize_grid_of_the_map((0,0),(64*TILE_WIDTH,64*TILE_WIDTH),STEP_SIZE,self.collide_sprites,self.rugs,self.broken_glass)
        
        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.main_character = Player(self.player_frames,(obj.x,obj.y),400,self.collide_sprites,40,70,self.rugs,self.broken_glass,self.all_sprites)

        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Enemy":
                enemy_id = obj.properties.get("enemy_id")
                enemy = Enemy(
                    self.enemy_frames,
                    (obj.x,obj.y),
                    400,
                    self.main_character,
                    self.collide_sprites,
                    self.grid,
                    self.shared_memory,
                    self.rugs,
                    self.broken_glass,
                    self.all_sprites,
                    enemy_id=enemy_id,
                    waypoints=ENEMY_WAYPOINTS.get(enemy_id, [])
                )
                self.enemies.append(enemy)

        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Goal":
                goal_rect = pygame.Rect(
                    int(obj.x),
                    int(obj.y),
                    int(obj.width),
                    int(obj.height)
                )
                self.goal_sprite = Goal(goal_rect,self.all_sprites)

    def get_font(self,size):
        if size not in self.fonts:
            try:
                self.fonts[size] = pygame.font.Font(FONT_PATH,size)
            except FileNotFoundError:
                self.fonts[size] = pygame.font.Font(None,size)
        return self.fonts[size]

    def draw_text(self,text,size,color,center):
        font = self.get_font(size)
        shadow = font.render(text,False,(0,0,0))
        shadow_rect = shadow.get_rect(center=(center[0] + 3,center[1] + 3))
        self.display_surface.blit(shadow,shadow_rect)

        image = font.render(text,False,color)
        self.display_surface.blit(image,image.get_rect(center=center))

    def draw_start_screen(self):
        self.display_surface.blit(self.start_screen,(0,0))

    def draw_end_screen(self,title,color):
        self.all_sprites.draw(self.main_character.rect.center)

        overlay = pygame.Surface((WINDOW_WIDTH,WINDOW_HEIGHT),pygame.SRCALPHA)
        overlay.fill((8,6,10,190))
        self.display_surface.blit(overlay,(0,0))

        self.draw_text(title,96,color,(WINDOW_WIDTH//2,WINDOW_HEIGHT//2 - 50))
        self.draw_text(
            "PRESS ANY KEY TO PLAY AGAIN",
            32,
            (235,230,220),
            (WINDOW_WIDTH//2,WINDOW_HEIGHT//2 + 55)
        )
        self.draw_text(
            "ESC TO QUIT",
            24,
            (150,145,140),
            (WINDOW_WIDTH//2,WINDOW_HEIGHT//2 + 105)
        )

    def start_game(self):
        if self.state != self.START:
            self.all_sprites.empty()
            self.rugs.empty()
            self.broken_glass.empty()
            self.collide_sprites.empty()
            self.shared_memory = SharedMemory()
            self.setup()

        self.state = self.PLAYING
        self.audio_alerted = False
        self.audio.play_start()

        start_delay = self.audio.start_sound_length_ms()
        if start_delay > 0:
            self.start_sound_pending = True
            pygame.time.set_timer(self.PATROL_START_EVENT,start_delay,loops=1)
        else:
            self.start_sound_pending = False
            self.audio.play_patrol()

    def end_game(self,state):
        self.state = state
        self.audio_alerted = False
        self.start_sound_pending = False
        self.audio.stop_all()

    def check_game_status(self):
        if self.goal_sprite is not None and self.main_character.hitbox.colliderect(self.goal_sprite.rect):
            self.end_game(self.WON)
            return

        for enemy in self.enemies:
            if enemy.hitbox.colliderect(self.main_character.hitbox):
                self.end_game(self.LOST)
                return

    def update_music(self):
        if self.state != self.PLAYING:
            return

        alerted = any(
            enemy.ai_state != enemy.PATROL
            for enemy in self.enemies
        )
        if alerted == self.audio_alerted:
            return

        self.audio_alerted = alerted
        if alerted:
            self.start_sound_pending = False
            self.audio.play_chasing()
        else:
            self.audio.play_patrol()

    def run(self):
        while(self.running):
            dt = self.clock.tick()/1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT :
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if self.state == self.START:
                        self.start_game()
                    elif self.state == self.WON or self.state == self.LOST:
                        if event.key == pygame.K_ESCAPE:
                            self.running = False
                        else:
                            self.start_game()
                elif event.type == self.PATROL_START_EVENT:
                    if self.state == self.PLAYING and self.start_sound_pending and not self.audio_alerted:
                        self.start_sound_pending = False
                        self.audio.play_patrol()

            if self.state == self.PLAYING:
                self.all_sprites.update(dt)
                self.check_game_status()
                self.update_music()

            self.display_surface.fill((24, 21, 28))

            if self.state == self.START:
                self.draw_start_screen()
            elif self.state == self.WON:
                self.draw_end_screen("YOU WIN",(255,214,92))
            elif self.state == self.LOST:
                self.draw_end_screen("GAME OVER",(230,70,70))
            else:
                self.all_sprites.draw(self.main_character.rect.center)

            pygame.display.update()
        pygame.quit()


if __name__ == '__main__' : 
    game = Game()
    game.run()
