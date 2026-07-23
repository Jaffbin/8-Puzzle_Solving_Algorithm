import random

# Define the goal state and size of the puzzle
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
SIZE = 3  

def blank_index(state):
    return state.index(0)


def get_neighbors(state):
    i = blank_index(state)
    row, col = divmod(i, SIZE)
    moves = []
    
    candidates = [(-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")]
    for dr, dc, name in candidates:
        nr, nc = row + dr, col + dc
        if 0 <= nr < SIZE and 0 <= nc < SIZE:
            j = nr * SIZE + nc
            new_state = list(state)
            new_state[i], new_state[j] = new_state[j], new_state[i]
            moves.append((tuple(new_state), name))
    return moves

# Check if the puzzle is solvable by counting inversions
def is_solvable(state):
    tiles = [t for t in state if t != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


def _goal_positions(goal=GOAL):
    pos = {}
    for idx, val in enumerate(goal):
        pos[val] = divmod(idx, SIZE)
    return pos


_GOAL_POS = _goal_positions(GOAL)


# Heuristic functions to calculate the sum of Manhattan distances
def h_manhattan(state, goal=GOAL):
    total = 0
    goal_pos = _GOAL_POS if goal == GOAL else _goal_positions(goal)
    for idx, val in enumerate(state):
        if val == 0:
            continue
        r1, c1 = divmod(idx, SIZE)
        r2, c2 = goal_pos[val]
        total += abs(r1 - r2) + abs(c1 - c2)
    return total


def generate_puzzle(num_moves, seed=None):
    rng = random.Random(seed)
    state = GOAL
    last_move_inverse = None
    inverse = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
    for _ in range(num_moves):
        neighbors = get_neighbors(state)
        if last_move_inverse:
            neighbors = [n for n in neighbors if n[1] != last_move_inverse] or neighbors
        state, move = rng.choice(neighbors)
        last_move_inverse = inverse[move]
    return state


def render(state):
    rows = []
    for r in range(SIZE):
        row = state[r * SIZE:(r + 1) * SIZE]
        rows.append(" ".join(str(x) if x != 0 else "_" for x in row))
    return "\n".join(rows)


if __name__ == "__main__":
    p = generate_puzzle(20, seed=1)
    print("Sample scrambled puzzle (20 random moves):")
    print(render(p))
    print("Solvable:", is_solvable(p))
    print("Manhattan h:", h_manhattan(p))
    print("Misplaced h:", h_misplaced(p))
