import heapq
import time
from collections import deque
from dataclasses import dataclass
from typing import List, Optional

from puzzle import GOAL, get_neighbors, h_manhattan


@dataclass
class SearchResult:
    algorithm: str          
    solved: bool
    moves: Optional[List[str]]      
    path_cost: int                 
    nodes_expanded: int
    nodes_generated: int
    max_frontier_size: int
    exec_time_ms: float

    @property
    def solution_length(self):
        return len(self.moves) if self.moves else 0


def _reconstruct(came_from, start, goal_state):
    moves = []
    state = goal_state
    while came_from[state] is not None:
        prev_state, move = came_from[state]
        moves.append(move)
        state = prev_state
    moves.reverse()
    return moves



def bfs(start, goal=GOAL, max_expansions=200000):
    t0 = time.perf_counter()
    if start == goal:
        return SearchResult("BFS", True, [], 0, 0, 1, 1, 0.0)

    frontier = deque([start])
    came_from = {start: None}
    nodes_expanded = 0
    nodes_generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        state = frontier.popleft()
        nodes_expanded += 1
        if nodes_expanded > max_expansions:
            break
        for new_state, move in get_neighbors(state):
            if new_state not in came_from:
                came_from[new_state] = (state, move)
                nodes_generated += 1
                if new_state == goal:
                    moves = _reconstruct(came_from, start, goal)
                    dt = (time.perf_counter() - t0) * 1000
                    return SearchResult("BFS", True, moves, len(moves),
                                         nodes_expanded, nodes_generated,
                                         max_frontier, dt)
                frontier.append(new_state)

    dt = (time.perf_counter() - t0) * 1000
    return SearchResult("BFS", False, None, -1, nodes_expanded,
                         nodes_generated, max_frontier, dt)



def greedy_best_first(start, goal=GOAL, max_expansions=200000):
    t0 = time.perf_counter()
    label = "Greedy"

    if start == goal:
        return SearchResult(label, True, [], 0, 0, 1, 1, 0.0)

    counter = 0
    frontier = [(h_manhattan(start, goal), counter, start)]
    came_from = {start: None}
    visited = set()
    nodes_expanded = 0
    nodes_generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        _, _, state = heapq.heappop(frontier)
        if state in visited:
            continue
        visited.add(state)
        nodes_expanded += 1
        if nodes_expanded > max_expansions:
            break

        for new_state, move in get_neighbors(state):
            if new_state not in came_from:
                came_from[new_state] = (state, move)
                nodes_generated += 1
                if new_state == goal:
                    moves = _reconstruct(came_from, start, goal)
                    dt = (time.perf_counter() - t0) * 1000
                    return SearchResult(label, True, moves, len(moves),
                                         nodes_expanded, nodes_generated,
                                         max_frontier, dt)
                if new_state not in visited:
                    counter += 1
                    heapq.heappush(frontier, (h_manhattan(new_state, goal), counter, new_state))

    dt = (time.perf_counter() - t0) * 1000
    return SearchResult(label, False, None, -1, nodes_expanded,
                         nodes_generated, max_frontier, dt)



def astar(start, goal=GOAL, max_expansions=200000):
    t0 = time.perf_counter()
    label = "A*"

    if start == goal:
        return SearchResult(label, True, [], 0, 0, 1, 1, 0.0)

    counter = 0
    g0 = 0
    frontier = [(g0 + h_manhattan(start, goal), g0, counter, start)]
    came_from = {start: None}
    best_g = {start: 0}
    visited = set()
    nodes_expanded = 0
    nodes_generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        f, g, _, state = heapq.heappop(frontier)
        if state in visited:
            continue
        visited.add(state)
        nodes_expanded += 1
        if nodes_expanded > max_expansions:
            break

        if state == goal:
            moves = _reconstruct(came_from, start, goal)
            dt = (time.perf_counter() - t0) * 1000
            return SearchResult(label, True, moves, g, nodes_expanded,
                                 nodes_generated, max_frontier, dt)

        for new_state, move in get_neighbors(state):
            new_g = g + 1
            if new_state not in best_g or new_g < best_g[new_state]:
                best_g[new_state] = new_g
                came_from[new_state] = (state, move)
                counter += 1
                nodes_generated += 1
                heapq.heappush(frontier, (new_g + h_manhattan(new_state, goal), new_g, counter, new_state))

    dt = (time.perf_counter() - t0) * 1000
    return SearchResult(label, False, None, -1, nodes_expanded,
                         nodes_generated, max_frontier, dt)


if __name__ == "__main__":
    from puzzle import generate_puzzle
    p = generate_puzzle(15, seed=3)
    for algo, fn in [("BFS", lambda s: bfs(s)),
                      ("Greedy", lambda s: greedy_best_first(s)),
                      ("A*", lambda s: astar(s))]:
        r = fn(p)
        print(f"{algo}: solved={r.solved} cost={r.path_cost} "
              f"expanded={r.nodes_expanded} time={r.exec_time_ms:.3f}ms")
