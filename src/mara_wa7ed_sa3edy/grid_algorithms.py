from mara_wa7ed_sa3edy import *
from collections import deque
import heapq
from itertools import count

def heuristic(a, b):
    """octile distance."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return max(dx,dy) + ((2 ** 0.5)-1)* min(dx,dy)


def get_neighbors(node, grid):
    row, col = node

    directions = [
        (-1, 0),  
        (1, 0),   
        (0, -1),  
        (0, 1),
        (1,1),
        (-1,-1),
        (1,-1),
        (-1,1)
    ]

    neighbors = []

    for dr, dc in directions:
        new_row = row + dr
        new_col = col + dc
        
        # Check grid boundaries
        if not (0 <= new_row < len(grid)):
            continue

        if not (0 <= new_col < len(grid[0])):
            continue

        if dr != 0 and dc != 0 :
            if grid[new_row][col] == 0 or grid[row][new_col] == 0:
                continue 

        # 1 = walkable, 0 = obstacle
        if grid[new_row][new_col] != 0:
            neighbors.append((new_row, new_col))

    return neighbors


def initialize_grid_of_the_map(start_position,end_position,step_size,collision_sprites,rug_sprites,glass_sprites):
    converted_start_pos = convert_to_grid(start_position,step_size)
    converted_end_pos = convert_to_grid(end_position,step_size)
    grid = grid = [[0 for _ in range(converted_end_pos[1] -converted_start_pos[1])] for _ in range(converted_end_pos[0]-converted_start_pos[0])]
    traversing_surface = pygame.surface.Surface((128,70))
    traversing_sprite = Sprite(traversing_surface,(0,0))
    #print(f"grid have :{len(grid)} rows")
    #print(f"grid have :{len(grid[0])} columns")
    for r in range(converted_start_pos[0],converted_end_pos[0]):
        for c in range(converted_start_pos[1],converted_end_pos[1]):
            traversing_sprite.rect.center = (c*step_size,r*step_size)
            if pygame.sprite.spritecollide(traversing_sprite,collision_sprites,dokill=False):
                grid[r][c] = 0
            else : 
                if pygame.sprite.spritecollide(traversing_sprite,glass_sprites,dokill=False):
                    grid[r][c] = 2
                elif pygame.sprite.spritecollide(traversing_sprite,rug_sprites,dokill=False):
                    grid[r][c] = 1.5
                else :
                    grid[r][c] = 1
    return grid

def reconstruct_path(parent, current):
    path = [current]

    while current in parent:
        current = parent[current]
        path.append(current)

    path.reverse()

    return path

def generate_path_bfs(start_pos,end_pos,grid):
    converted_start_pos = convert_to_grid(start_pos,STEP_SIZE)
    converted_end_pos = convert_to_grid(end_pos,STEP_SIZE)
    queue = deque([converted_start_pos])
    parent = {converted_start_pos:None}
    while(len(queue) > 0):
        pos = queue.popleft()
        
        if pos == converted_end_pos :
            return reconstruct_path(parent,pos)
        
        for neighbor in get_neighbors(pos,grid) :
            if neighbor in parent :
                continue
            
            queue.append(neighbor)
            parent[neighbor] = pos      

def generate_path_a_star(start_pos, end_pos,grid):
    converted_start_pos = convert_to_grid(start_pos,STEP_SIZE)
    converted_end_pos = convert_to_grid(end_pos,STEP_SIZE)
    # Check that start and goal are valid
    rows = len(grid)
    cols = len(grid[0])

    for row, col in (converted_start_pos, converted_end_pos):
        if not (0 <= row < rows and 0 <= col < cols):
            return []

        if grid[row][col] == 0:
            return []

    # Priority queue: (f_score, tie_breaker, g_score, node)
    open_set = []
    tie_breaker = count()

    heapq.heappush(
        open_set,
        (heuristic(converted_start_pos, converted_end_pos), next(tie_breaker), 0, converted_start_pos)
    )

    parent = {}

    g_score = {converted_start_pos: 0}

    closed_set = set()

    while open_set:

        f, _, current_g, current = heapq.heappop(open_set)

        if current == converted_end_pos:
            return reconstruct_path(parent, current)

        if current in closed_set:
            continue

        closed_set.add(current)

        for neighbor in get_neighbors(current, grid):

            tentative_g = current_g + grid[neighbor[0]][neighbor[1]]

            if tentative_g < g_score.get(neighbor, float("inf")):

                parent[neighbor] = current

                g_score[neighbor] = tentative_g

                f_score = (
                    tentative_g + heuristic(neighbor, converted_end_pos)
                )

                heapq.heappush(
                    open_set,
                    (
                        f_score,
                        next(tie_breaker),
                        tentative_g,
                        neighbor
                    )
                )

    return []


def valid(pos,parent,grid):
    return pos[0] >= 0 and pos[0] < len(grid) and pos[1] >= 0 and pos[1] < len(grid[0]) and  pos not in parent and grid[pos[0]][pos[1]] == 1

# in screen address the address start with the column index and then the row index 
# unlike the grid address where it starts with row address and then column address 
# so in the convert functions i will flib the positions when converting


def convert_to_screen(pos,step_size):
    return (pos[1] * step_size , pos[0] * step_size )


def convert_to_grid(pos,step_size):
    return (round(pos[1]/step_size),round(pos[0]/step_size))
