from mara_wa7ed_sa3edy import * 

class Player(pygame.sprite.Sprite):
    def __init__(self,surf,pos,speed,collision_sprites,x_white_space,y_white_space,*groups):

        self.direction = pygame.Vector2()
        self.speed = speed
        self.collision_sprites = collision_sprites
        super().__init__(*groups)
        self.image = surf 
        self.rect = self.image.get_frect(center=pos)
        self.hitbox = self.rect.inflate(-x_white_space,-y_white_space)

    def process_direction(self):
        keys = pygame.key.get_pressed()
        self.direction.x = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.direction.y = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction.magnitude() > 0 else self.direction

    def collisions(self,direction):
        for collision in self.collision_sprites : 
            if self.hitbox.colliderect(collision):
                if direction == "x-axis" : 
                    if self.direction.x > 0 : self.hitbox.right = collision.rect.left
                    else : self.hitbox.left = collision.rect.right
                else :
                    if self.direction.y > 0 : self.hitbox.bottom = collision.rect.top
                    else : self.hitbox.top = collision.rect.bottom
                self.rect.center = self.hitbox.center

    def move(self,dt):
        self.process_direction()
        self.hitbox.centerx += dt * self.speed * self.direction.x
        self.collisions("x-axis")
        self.hitbox.centery += dt * self.speed * self.direction.y
        self.collisions("y-axis")
        self.rect.center = self.hitbox.center

    def update(self,dt):
        self.move(dt)