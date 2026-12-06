from mara_wa7ed_sa3edy import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self,surf,pos,speed,player,collision_sprites,grid,*groups):
        super().__init__(*groups)
        self.image = surf 
        self.rect = self.image.get_frect(topleft =pos)
        self.speed = speed 
        self.direction = pygame.Vector2(0,1)
        self.collision_sprites = collision_sprites
        self.player = player

        #path finding attributes
        self.grid = grid
        self.path = [convert_to_screen(x,STEP_SIZE) for x in generate_path_bfs(self.rect.center,self.player.rect.center,STEP_SIZE,self.grid)[1:]]
        self.path_cooldown_generation = 200
        self.path_generated_time = pygame.time.get_ticks()
        self.path_index = 0

    def path_time(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.path_generated_time >= self.path_cooldown_generation:

            grid_path = generate_path_bfs(
                self.rect.center,
                self.player.rect.center,
                STEP_SIZE,
                self.grid
            )

            if grid_path:
                self.path = [
                    convert_to_screen(pos, STEP_SIZE)
                    for pos in grid_path[1:]
                ]
                self.path_index = 0

            self.path_generated_time = current_time

    def update(self,dt):
        if self.path_index >= len(self.path):
            return
        self.path_time()
        difference = pygame.Vector2(self.path[self.path_index]) - pygame.Vector2(self.rect.center) 
        if difference.length() <= self.speed*dt :
            self.rect.center = self.path[self.path_index]
            self.path_index += 1
        else :
            self.direction = difference.normalize()
            self.rect.centerx += dt * self.speed * self.direction.x
            self.collisions('H')
            self.rect.centery += dt * self.speed * self.direction.y
            self.collisions('V')

    def collisions(self,direction):
        for collision in self.collision_sprites : 
            if self.rect.colliderect(collision):
                if direction == 'H' :
                    if self.direction.x > 0 : self.rect.right = collision.rect.left
                    else : self.rect.left = collision.rect.right
                else :
                    if self.direction.y > 0 : self.rect.bottom = collision.rect.top
                    else : self.rect.top = collision.rect.bottom