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

class Goal(pygame.sprite.Sprite):
    def __init__(self,rect,*groups):
        super().__init__(*groups)
        size = (int(rect.width), int(rect.height))
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(self.image, (255, 214, 92, 35), self.image.get_rect())
        pygame.draw.rect(self.image, (255, 214, 92, 180), self.image.get_rect(), 3)
        self.rect = self.image.get_frect(topleft=(int(rect.x), int(rect.y)))
        self.goal = True
