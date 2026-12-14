from mara_wa7ed_sa3edy import *
class Ground(pygame.sprite.Sprite):
    def __init__(self,surf,pos,*groups):
        super().__init__(*groups)
        self.image = surf 
        self.rect = self.image.get_frect(topleft=pos)
        self.ground = True

class Rugs(pygame.sprite.Sprite):
    def __init__(self,surf,pos,*groups):
        super().__init__(*groups)
        self.image = surf 
        self.rect = self.image.get_frect(topleft=pos)
        self.rug= True

class BrokenGlass(pygame.sprite.Sprite):
    def __init__(self,surf,pos,*groups):
        super().__init__(*groups)
        self.image = surf 
        self.rect = self.image.get_frect(topleft=pos)
        self.glass = True

class Sprite(pygame.sprite.Sprite):
    def __init__(self,surf,pos,*groups):
        super().__init__(*groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)

class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self,size,pos,*groups):
        super().__init__(*groups)
        self.image = pygame.surface.Surface(size)
        self.rect = self.image.get_frect(topleft=pos)
