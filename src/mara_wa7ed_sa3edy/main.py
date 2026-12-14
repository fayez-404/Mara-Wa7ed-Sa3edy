from mara_wa7ed_sa3edy import *
from pytmx import load_pygame
class Game : 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))
        self.running = True 
        #groups
        self.all_sprites = AllSprites()
        self.rugs = pygame.sprite.Group()
        self.broken_glass = pygame.sprite.Group()
        self.collide_sprites = pygame.sprite.Group()

        self.clock = pygame.time.Clock()
        self.shared_memory = SharedMemory()
        self.setup()

    def load_enemy_frames(self):
        self.enemy_frames = {'left':[],'right':[],'down':[],'up':[]}
        for state in self.enemy_frames.keys():
            for folder_path,sub_folders,frames in walk(join("images","sa3edy",state)):
                for frame in sorted(frames,key=lambda name : int(name.split('.')[0])):
                    surface = pygame.image.load(join(folder_path,frame)).convert_alpha()
                    surface = pygame.transform.scale_by(surface, 0.60)
                    self.enemy_frames[state].append(surface)
    
    def setup(self):
        self.load_enemy_frames()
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
                main_character_surface = pygame.image.load(join("images","0.png")).convert_alpha()
                self.main_character = Player(main_character_surface,(obj.x,obj.y),400,self.collide_sprites,40,0,self.rugs,self.broken_glass,self.all_sprites)
                

        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Enemy":
                Enemy(self.enemy_frames,(obj.x,obj.y),400,self.main_character,self.collide_sprites,self.grid,self.shared_memory,self.rugs,self.broken_glass,self.all_sprites)


    def run(self):
        while(self.running):
            dt = self.clock.tick()/1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT :
                    self.running = False 
            self.display_surface.fill((24, 21, 28))
            self.all_sprites.update(dt)
            self.all_sprites.draw(self.main_character.rect.center)

            pygame.display.update()
        pygame.quit()


if __name__ == '__main__' : 
    game = Game()
    game.run()