from mara_wa7ed_sa3edy import * 

class Player(pygame.sprite.Sprite):
    def __init__(self,frames,pos,speed,collision_sprites,x_white_space,y_white_space,rugs,broken_glass,*groups):

        self.direction = pygame.Vector2()
        self.max_speed = speed
        self.speed = speed
        
        #groups
        self.collision_sprites = collision_sprites
        self.rugs = rugs 
        self.broken_glass = broken_glass
        
        super().__init__(*groups)
        self.frames = frames 
        self.frame_index = 0
        self.state = "down"
        self.image = self.frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(center=pos)
        self.hitbox = pygame.Rect(
            self.rect.left,
            self.rect.top + y_white_space,
            self.rect.width-x_white_space,
            self.rect.height - y_white_space
        )

    def process_direction(self):
        keys = pygame.key.get_pressed()
        self.direction.x = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.direction.y = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction.magnitude() > 0 else self.direction

    def animation(self,dt):
        if self.direction.x != 0 : self.state = 'right' if self.direction.x >0 else 'left'
        if self.direction.y != 0 : self.state = 'down' if self.direction.y >0 else 'up'
        if self.direction.magnitude() > 0 : 
            self.frame_index += 7*dt 
        else :
            self.frame_index = 0

        self.image = self.frames[self.state][int(self.frame_index) % len(self.frames[self.state])]
    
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

        walking_on_obstacle = False
        for rug in self.rugs : 
            if self.hitbox.colliderect(rug):
                self.speed = self.max_speed * 0.6667
                walking_on_obstacle = True

        for glass in self.broken_glass : 
            if self.hitbox.colliderect(glass):
                self.speed = self.max_speed * 0.5
                walking_on_obstacle = True

        if not walking_on_obstacle : 
            self.speed = self.max_speed
            

    def move(self,dt):
        self.process_direction()
        self.hitbox.centerx += dt * self.speed * self.direction.x
        self.collisions("x-axis")
        self.hitbox.centery += dt * self.speed * self.direction.y
        self.collisions("y-axis")
        self.rect.center = self.hitbox.center

    def update(self,dt):
        self.move(dt)
        self.animation(dt)