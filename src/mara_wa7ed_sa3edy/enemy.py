from mara_wa7ed_sa3edy import *
from math import atan2,degrees,radians,ceil,floor

class Enemy(pygame.sprite.Sprite):
    def __init__(self,frames,pos,speed,player,collision_sprites,grid,shared_memory,rugs,broken_glass,*groups):
        super().__init__(*groups)
        self.frames = frames 
        self.frame_index = 0
        self.state = 'down'
        self.image = frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(topleft =pos)
        self.hitbox = pygame.Rect(
            self.rect.left,
            self.rect.top + 70,
            self.rect.width-30,
            self.rect.height - 70
        )
        self.max_speed = speed 
        self.speed = self.max_speed
        self.direction = pygame.Vector2(0,1)
        
        #groups 
        self.collision_sprites = collision_sprites
        self.rugs = rugs 
        self.broken_glass = broken_glass
        
        self.player = player
        self.shared_memory = shared_memory

        #line of sight attributes
        self.max_angle = 90
        self.max_distance = 600
        self.display_surface = pygame.display.get_surface()
        self.gone_missing_cooldown = 50
        self.gone_missing_time = 0

        #path finding attributes
        self.grid = grid
        self.path = []
        self.path_cooldown_generation = 100
        self.path_generated_time = pygame.time.get_ticks()
        self.path_index = 0

    def path_time(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.path_generated_time >= self.path_cooldown_generation:

            grid_path = generate_path_a_star(
                self.rect.center,
                self.player.rect.center,
                self.grid
            )

            if grid_path:
                self.path = [
                    convert_to_screen(pos, STEP_SIZE)
                    for pos in grid_path[1:]
                ]
                self.path_index = 0

            self.path_generated_time = current_time

    def animation(self,dt):
        if self.direction.x != 0 : self.state = 'right' if self.direction.x >0 else 'left'
        if self.direction.y != 0 : self.state = 'down' if self.direction.y >0 else 'up'
        self.frame_index += 7*dt if self.direction.magnitude() >0 else 0
        self.image = self.frames[self.state][int(self.frame_index) % len(self.frames[self.state])]

    def update(self,dt):
        if self.can_dect_player() or (pygame.time.get_ticks() - self.gone_missing_time >= self.gone_missing_cooldown and self.gone_missing_time != 0):
            self.path_time()
        if self.path_index >= len(self.path):
            return
        difference = pygame.Vector2(self.path[self.path_index]) - pygame.Vector2(self.rect.center) 
        if difference.length() <= self.speed*dt :
            self.hitbox.center = self.path[self.path_index]
            self.path_index += 1
        else :
            self.direction = difference.normalize()
            self.hitbox.centerx += dt * self.speed * self.direction.x
            self.collisions('H')
            self.hitbox.centery += dt * self.speed * self.direction.y
            self.collisions('V')

        self.rect.center = self.hitbox.center
        self.animation(dt)
            

    def can_dect_player(self):
        to_player =pygame.Vector2(self.player.rect.center) - pygame.Vector2(self.rect.center)

        if to_player.length() > self.max_distance :
            return False

        angle_diff = self.direction.angle_to(to_player)

        if abs(angle_diff) > self.max_angle/2 :
            return False 

        for sprite in self.collision_sprites : 
            if sprite.rect.clipline(self.rect.center,self.player.rect.center):
                return False 
        self.gone_missing_time = pygame.time.get_ticks()
        return True 

        

    def collisions(self,direction):
        for collision in self.collision_sprites : 
            if self.rect.colliderect(collision):
                if direction == 'H' :
                    if self.direction.x > 0 : self.rect.right = collision.rect.left
                    else : self.rect.left = collision.rect.right
                else :
                    if self.direction.y > 0 : self.rect.bottom = collision.rect.top
                    else : self.rect.top = collision.rect.bottom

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


    def get_fov_points(self, ray_count=90):
        origin = pygame.Vector2(self.rect.center)
        half_angle = self.max_angle / 2

        points = []

        for i in range(ray_count):
            angle = -half_angle + (self.max_angle * i / (ray_count - 1))

            ray_direction = self.direction.rotate(angle)
            ray_end = origin + ray_direction * self.max_distance

            closest_point = ray_end
            closest_distance = self.max_distance

            for sprite in self.collision_sprites:
                clipped = sprite.rect.clipline(origin, ray_end)

                if clipped:
                    # The first intersection is the closest to the ray origin.
                    hit_point = pygame.Vector2(clipped[0])
                    distance = origin.distance_to(hit_point)

                    if distance < closest_distance:
                        closest_distance = distance
                        closest_point = hit_point

            points.append(closest_point)

        return points


    def draw_fov(self, surface, camera_offset):
        origin = pygame.Vector2(self.rect.center)
        points = self.get_fov_points()

        # Convert world coordinates to screen coordinates.
        screen_origin = origin + camera_offset

        screen_points = [
            point + camera_offset
            for point in points
        ]

        # Transparent surface for the FOV.
        fov_surface = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            pygame.SRCALPHA
        )

        polygon_points = [
            screen_origin,
            *screen_points
        ]

        # Fill the vision cone.
        pygame.draw.polygon(
            fov_surface,
            (255, 0, 0, 65),
            polygon_points
        )

        # Draw the cone boundary.
        pygame.draw.lines(
            fov_surface,
            (255, 50, 50, 180),
            False,
            screen_points,
            2
        )

        # Draw the two outer edges.
        pygame.draw.line(
            fov_surface,
            (255, 50, 50, 180),
            screen_origin,
            screen_points[0],
            2
        )

        pygame.draw.line(
            fov_surface,
            (255, 50, 50, 180),
            screen_origin,
            screen_points[-1],
            2
        )

        surface.blit(fov_surface, (0, 0))

        