from mara_wa7ed_sa3edy import *
from pytmx import load_pygame
class Game : 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))
        self.running = True 
        self.all_sprites = AllSprites()
        self.collide_sprites = pygame.sprite.Group()
        self.clock = pygame.time.Clock()

        self.setup()

    def setup(self):
        self.setup_map()
        
        

        
    def setup_map(self):
        map = load_pygame(join("data","maps","world.tmx"))
        for obj in map.get_layer_by_name("Ground").tiles():
            Ground(obj[2],(obj[0]*TILE_WIDTH,obj[1]*TILE_WIDTH),self.all_sprites)

        for obj in map.get_layer_by_name("Objects"):
            Sprite(obj.image,(obj.x,obj.y),self.all_sprites)

        for obj in map.get_layer_by_name("Collisions"):
            CollisionSprite((obj.width,obj.height),(obj.x,obj.y),(self.collide_sprites))

        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                main_character_surface = pygame.image.load(join("images","0.png"))
                self.main_character = Player(main_character_surface,(obj.x,obj.y),400,self.collide_sprites,40,0,self.all_sprites)
        
        

    def run(self):
        while(self.running):
            dt = self.clock.tick()/1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT :
                    self.running = False 
            self.display_surface.fill("black")
            self.all_sprites.update(dt)
            self.all_sprites.draw(self.main_character.rect.center)
            pygame.display.update()
        pygame.quit()


if __name__ == '__main__' : 
    game = Game()
    game.run()