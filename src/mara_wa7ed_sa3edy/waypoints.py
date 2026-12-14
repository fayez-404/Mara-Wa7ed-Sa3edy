# Patrol waypoints for the enemies in data/maps/world2.tmx.
# Coordinates are world-space pixels (x, y) and are aligned to the
# pathfinding grid (STEP_SIZE = 60) so every waypoint is a walkable cell.
#
# The route for each enemy is a closed loop; the enemy walks from one
# waypoint to the next and wraps back to the first one.
ENEMY_WAYPOINTS = {
    # Enemy 1 (chaser) - central living room loop.
    1: (
        (1320, 1500),
        (1200, 1200),
        (1800, 1200),
        (1800, 1500),
    ),
    # Enemy 2 (escape_blocker) - top corridor and exit-side bedroom.
    2: (
        (1920, 420),
        (2700, 420),
        (1500, 300),
        (960, 300),
    ),
    # Enemy 3 (flanker) - right-side room loop.
    3: (
        (2520, 900),
        (2400, 1200),
        (2760, 1200),
        (2760, 1500),
        (2280, 1320),
    ),
    # Enemy 4 (back_blocker) - bottom-center room loop.
    4: (
        (1860, 1860),
        (1980, 1860),
        (1980, 2100),
        (1860, 2100),
    ),
}
