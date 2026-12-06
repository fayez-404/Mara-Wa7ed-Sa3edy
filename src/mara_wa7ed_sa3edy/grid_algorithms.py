from mara_wa7ed_sa3edy import *
from collections import deque

neighbours = [
    (0,1),
    (1,0),
    (0,-1),
    (-1,0),
    (1,1),
    (-1,-1),
    (1,-1),
    (-1,1)
    ]

def initialize_grid_of_the_map(start_position,end_position,step_size,collision_sprites):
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
                grid[r][c] = 1
    return grid

def generate_path_bfs(start_pos,end_pos,step_size,grid):
    converted_start_pos = convert_to_grid(start_pos,step_size)
    converted_end_pos = convert_to_grid(end_pos,step_size)
    queue = deque([converted_start_pos])
    parent = {converted_start_pos:None}
    while(len(queue) > 0):
        pos = queue.popleft()
        if pos == converted_end_pos :
            path = []
            curr = converted_end_pos
            while curr != None :
                path.append(curr)
                curr = parent[curr]
            return path[::-1]
        for neighbor in neighbours :
            next_pos = (neighbor[0]+pos[0],neighbor[1]+pos[1])
            if valid(next_pos,parent,grid):
                if neighbor[0] != 0 and neighbor[1] != 0 :
                    if grid[next_pos[0]][pos[1]] == 0 or grid[pos[0]][next_pos[1]] == 0:
                        continue 
                queue.append(next_pos)
                parent[next_pos] = pos      

def valid(pos,parent,grid):
    return pos[0] >= 0 and pos[0] < len(grid) and pos[1] >= 0 and pos[1] < len(grid[0]) and  pos not in parent and grid[pos[0]][pos[1]] == 1

# in screen address the address start with the column index and then the row index 
# unlike the grid address where it starts with row address and then column address 
# so in the convert functions i will flib the positions when converting


def convert_to_screen(pos,step_size):
    return (pos[1] * step_size , pos[0] * step_size )


def convert_to_grid(pos,step_size):
    return (round(pos[1]/step_size),round(pos[0]/step_size))
