from mara_wa7ed_sa3edy import *

class AllSprites(pygame.sprite.Group):
    def __init__(self, *sprites):
        super().__init__(*sprites)
        self.display_surface = pygame.display.get_surface()

    def draw(self,pos):
        target_pos = -pygame.Vector2(pos) + pygame.Vector2(WINDOW_WIDTH/2,WINDOW_HEIGHT/2)
        ground_sprites = [sprite for sprite in self.sprites() if hasattr(sprite,"ground")] 
        object_sprites = [sprite for sprite in self.sprites() if not hasattr(sprite,"ground")] 
        for layer in [ground_sprites,object_sprites]:     
            for sprite in sorted(layer,key=lambda sprite :sprite.rect.centery):
                self.display_surface.blit(sprite.image,sprite.rect.topleft+target_pos)
