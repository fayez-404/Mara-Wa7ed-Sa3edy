from mara_wa7ed_sa3edy import *
from math import atan2,degrees,radians,ceil,floor,cos,sin,pi


class Enemy(pygame.sprite.Sprite):
    # AI states. These are intentionally separate from self.state,
    # which is only used for the sprite direction (up/down/left/right).
    PATROL = 'patrol'
    CHASING = 'chasing'
    INVESTIGATING = 'investigating'

    def __init__(self,frames,pos,speed,player,collision_sprites,grid,shared_memory,rugs,broken_glass,*groups,enemy_id=None,waypoints=None):
        super().__init__(*groups)
        self.enemy_id = id(self) if enemy_id is None else enemy_id
        self.frames = frames 
        self.frame_index = 0
        # Direction/animation state only. Do not store AI states here.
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
        self.patrol_speed_multiplier = 0.45
        self.speed = self.max_speed
        self.direction = pygame.Vector2(0,1)
        self.is_moving = False
        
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
        self.path_target = None

        #patrol / AI attributes
        self.waypoints = list(waypoints) if waypoints else []
        self.waypoint_index = self._nearest_waypoint_index()
        self.ai_state = self.PATROL
        self.investigate_target = None
        self.investigate_arrived_time = None
        self.investigate_wait_time = 200
        self.investigation_radius = STEP_SIZE * 7
        self.investigation_candidate_count = 12
        self.investigation_candidate_wait_time = 200
        self.investigation_candidates = []
        self.investigation_attempted = set()
        self.investigation_phase = None
        self.investigation_center = None
        self.investigation_claimed_position = None

    def _is_walkable_cell(self,cell):
        row,col = cell
        return (
            0 <= row < len(self.grid)
            and 0 <= col < len(self.grid[0])
            and self.grid[row][col] != 0
        )

    def _nearest_walkable_position(self,pos):
        row,col = convert_to_grid(pos,STEP_SIZE)

        if self._is_walkable_cell((row,col)):
            return (pos[0],pos[1])

        max_radius = max(len(self.grid),len(self.grid[0]))
        for radius in range(1,max_radius):
            for dr in range(-radius,radius+1):
                for dc in range(-radius,radius+1):
                    # Only inspect the ring at this radius.
                    if max(abs(dr),abs(dc)) != radius:
                        continue

                    cell = (row+dr,col+dc)
                    if self._is_walkable_cell(cell):
                        return (cell[1]*STEP_SIZE,cell[0]*STEP_SIZE)

        return None

    def _nearest_waypoint_index(self):
        if not self.waypoints:
            return 0

        center = pygame.Vector2(self.rect.center)
        return min(
            range(len(self.waypoints)),
            key=lambda index: center.distance_to(self.waypoints[index])
        )

    def _generate_investigation_candidates(self,center):
        candidates = []

        for index in range(self.investigation_candidate_count):
            angle = (2 * pi * index) / self.investigation_candidate_count
            point = (
                round(center[0] + cos(angle) * self.investigation_radius),
                round(center[1] + sin(angle) * self.investigation_radius)
            )

            if point in candidates:
                continue

            if self._is_walkable_cell(convert_to_grid(point,STEP_SIZE)):
                candidates.append(point)

        return candidates

    def _release_investigation_claim(self):
        if self.investigation_claimed_position is not None:
            self.shared_memory.release_investigation_position(self.enemy_id)
            self.investigation_claimed_position = None

    def _choose_investigation_candidate(self):
        self._release_investigation_claim()

        for candidate in self.investigation_candidates:
            if candidate in self.investigation_attempted:
                continue

            if self.shared_memory.claim_investigation_position(self.enemy_id,candidate):
                self.investigation_attempted.add(candidate)
                self.investigation_claimed_position = candidate
                return candidate

        return None

    def _start_investigation(self,center):
        self._release_investigation_claim()

        self.investigation_center = tuple(center) if center is not None else None
        self.investigation_candidates = (
            self._generate_investigation_candidates(self.investigation_center)
            if self.investigation_center is not None else []
        )
        self.investigation_attempted = set()
        self.investigation_phase = 'last_seen'
        self.investigate_target = self.investigation_center
        self.investigate_arrived_time = None

    def _find_path_to(self,target):
        start = (self.rect.centerx,self.rect.centery)
        start_cell = convert_to_grid(start,STEP_SIZE)
        include_start = False

        # The current position can be on a blocked grid cell (bad spawn point
        # or standing close to a wall). Start from the closest walkable cell.
        if not self._is_walkable_cell(start_cell):
            snapped_start = self._nearest_walkable_position(start)
            if snapped_start is None:
                return []
            start = snapped_start
            include_start = True

        target = (target[0],target[1])
        target_cell = convert_to_grid(target,STEP_SIZE)
        exact_target = self._is_walkable_cell(target_cell)

        # A moving player can also stand on a blocked grid cell.
        if not exact_target:
            snapped_target = self._nearest_walkable_position(target)
            if snapped_target is None:
                return []
            target = snapped_target

        grid_path = generate_path_a_star(start,target,self.grid)
        if not grid_path:
            return []

        # We are already in the target's cell: move directly to the target.
        if len(grid_path) == 1:
            return [target]

        points = [
            convert_to_screen(cell,STEP_SIZE)
            for cell in grid_path
        ]

        if not include_start:
            points = points[1:]

        if exact_target and points[-1] != target:
            points.append(target)

        return points

    def _update_path(self,target,current_time,moving_target=False):
        target = (target[0],target[1])
        target_changed = self.path_target != target
        cooldown_elapsed = (
            current_time - self.path_generated_time >= self.path_cooldown_generation
        )

        if target_changed or (moving_target and cooldown_elapsed) or (not self.path and cooldown_elapsed):
            self.path = self._find_path_to(target)
            self.path_index = 0
            self.path_target = target
            self.path_generated_time = current_time

    def _set_ai_state(self,new_state):
        if self.ai_state == new_state:
            return

        self.ai_state = new_state
        self.path = []
        self.path_index = 0
        self.path_target = None
        self.path_generated_time = pygame.time.get_ticks()

        if new_state == self.INVESTIGATING:
            last_position = self.shared_memory.get_last_known_position()
            self._start_investigation(last_position)
        elif new_state == self.PATROL:
            self._release_investigation_claim()
            self.investigate_target = None
            self.investigate_arrived_time = None
            self.investigation_phase = None
            self.waypoint_index = self._nearest_waypoint_index()
        else:
            self._release_investigation_claim()
            self.investigate_arrived_time = None

    def _on_path_finished(self,current_time):
        if self.ai_state == self.PATROL:
            if self.waypoints:
                self.waypoint_index = (self.waypoint_index + 1) % len(self.waypoints)
                self.path = []
                self.path_index = 0
                self.path_target = None

        elif self.ai_state == self.INVESTIGATING:
            if self.investigate_arrived_time is None:
                self.investigate_arrived_time = current_time
                return

            wait_time = (
                self.investigate_wait_time
                if self.investigation_phase == 'last_seen'
                else self.investigation_candidate_wait_time
            )

            if current_time - self.investigate_arrived_time < wait_time:
                return

            if self.investigation_phase == 'last_seen':
                # Finished searching the last-seen point. Start checking
                # candidate positions around it.
                self.investigation_phase = 'candidates'
            else:
                # This candidate did not reveal the player. Free it so
                # another enemy can use it, then pick the next one.
                self._release_investigation_claim()

            self.investigate_target = None
            self.investigate_arrived_time = None
            self.path = []
            self.path_index = 0
            self.path_target = None

    def update_ai(self,current_time):
        sees_player = self.can_dect_player()

        self.shared_memory.report_vision(
            self.enemy_id,
            sees_player,
            self.player.rect.center if sees_player else None,
            current_time
        )

        # Either this enemy sees the player, or another enemy shared the alert.
        if sees_player or self.shared_memory.player_detected:
            self._set_ai_state(self.CHASING)

            if sees_player:
                self._update_path(self.player.rect.center,current_time,moving_target=True)
            else:
                last_known_position = self.shared_memory.get_last_known_position()
                if last_known_position is not None:
                    self._update_path(last_known_position,current_time,moving_target=False)
            return

        # The player escaped. Go to the last position where they were seen.
        if self.ai_state == self.CHASING:
            self._set_ai_state(self.INVESTIGATING)

        if self.ai_state == self.INVESTIGATING:
            if self.investigate_target is None:
                if self.investigation_phase == 'last_seen':
                    self.investigate_target = self.investigation_center
                else:
                    self.investigate_target = self._choose_investigation_candidate()

            if self.investigate_target is None:
                self._set_ai_state(self.PATROL)
            else:
                self._update_path(self.investigate_target,current_time,moving_target=False)

                # Skip candidates that cannot be reached from here.
                if self.investigation_phase == 'candidates' and not self.path:
                    self._release_investigation_claim()
                    self.investigate_target = None

        elif self.ai_state == self.PATROL and self.waypoints:
            self._update_path(
                self.waypoints[self.waypoint_index],
                current_time,
                moving_target=False
            )

    def _update_speed(self):
        base_speed = self.max_speed
        if self.ai_state == self.PATROL:
            base_speed *= self.patrol_speed_multiplier

        walking_on_obstacle = False
        for rug in self.rugs:
            if self.hitbox.colliderect(rug):
                self.speed = base_speed * 0.6667
                walking_on_obstacle = True

        for glass in self.broken_glass:
            if self.hitbox.colliderect(glass):
                self.speed = base_speed * 0.5
                walking_on_obstacle = True

        if not walking_on_obstacle:
            self.speed = base_speed

    def follow_path(self,dt,current_time):
        self.is_moving = False

        if self.path_index >= len(self.path):
            if self.path:
                self._on_path_finished(current_time)
            return

        self._update_speed()
        target = self.path[self.path_index]
        difference = pygame.Vector2(target) - pygame.Vector2(self.rect.center)
        step = self.speed * dt

        if difference.length() <= step:
            self.hitbox.center = target
            self.rect.center = self.hitbox.center
            self.path_index += 1
        else:
            self.direction = difference.normalize()
            self.is_moving = True

            self.hitbox.centerx += dt * self.speed * self.direction.x
            self.collisions('H')
            self.hitbox.centery += dt * self.speed * self.direction.y
            self.collisions('V')

            self.rect.center = self.hitbox.center

    def animation(self,dt):
            if self.direction.x != 0 : self.state = 'right' if self.direction.x >0 else 'left'
            if self.direction.y != 0 : self.state = 'down' if self.direction.y >0 else 'up'
            if self.direction.magnitude() > 0 : 
                self.frame_index += 7*dt 
            else :
                self.frame_index = 0
            self.image = self.frames[self.state][int(self.frame_index) % len(self.frames[self.state])]
    
    def update(self,dt):
        current_time = pygame.time.get_ticks()
        self.update_ai(current_time)
        self.follow_path(dt,current_time)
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


    def _get_fov_colors(self):
        if self.ai_state == self.PATROL:
            return (0, 255, 0, 65), (0, 255, 0, 180)
        if self.ai_state == self.CHASING:
            return (255, 0, 0, 65), (255, 50, 50, 180)
        return (255, 255, 0, 65), (255, 255, 0, 180)

    def draw_fov(self, surface, camera_offset):
        origin = pygame.Vector2(self.rect.center)
        points = self.get_fov_points()
        fill_color, line_color = self._get_fov_colors()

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
            fill_color,
            polygon_points
        )

        # Draw the cone boundary.
        pygame.draw.lines(
            fov_surface,
            line_color,
            False,
            screen_points,
            2
        )

        # Draw the two outer edges.
        pygame.draw.line(
            fov_surface,
            line_color,
            screen_origin,
            screen_points[0],
            2
        )

        pygame.draw.line(
            fov_surface,
            line_color,
            screen_origin,
            screen_points[-1],
            2
        )

        surface.blit(fov_surface, (0, 0))
