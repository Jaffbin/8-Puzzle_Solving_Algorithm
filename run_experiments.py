import csv
import json
import statistics as stats

from puzzle import generate_puzzle, is_solvable, render
from search_algorithms import bfs, greedy_best_first, astar

TEST_CASES = [
    ("T1", "Easy", 6, 101),
    ("T2", "Easy", 6, 102),
    ("T3", "Easy", 8, 103),
    ("T4", "Easy", 8, 104),
    ("T5", "Medium", 12, 201),
    ("T6", "Medium", 12, 202),
    ("T7", "Medium", 14, 203),
    ("T8", "Medium", 14, 204),
    ("T9",  "Hard", 20, 301),
    ("T10", "Hard", 22, 302),
]


def build_puzzles():
    puzzles = []
    for tid, level, depth, seed in TEST_CASES:
        state = generate_puzzle(depth, seed=seed)
        assert is_solvable(state), f"{tid} generated an unsolvable state!"
        puzzles.append((tid, level, depth, state))
    return puzzles


ALGORITHMS = [
    ("BFS", lambda s: bfs(s)),
    ("Greedy", lambda s: greedy_best_first(s)),
    ("A*", lambda s: astar(s)),
]


def run_experiment(puzzles):
    rows = []
    for tid, level, depth, state in puzzles:
        for algo_name, algo_fn in ALGORITHMS:
            r = algo_fn(state)
            rows.append({
                "test_id": tid, "difficulty": level, "scramble_depth": depth,
                "algorithm": algo_name, "solved": r.solved,
                "path_cost_moves": r.path_cost,
                "nodes_expanded": r.nodes_expanded,
                "nodes_generated": r.nodes_generated,
                "max_frontier_size": r.max_frontier_size,
                "exec_time_ms": round(r.exec_time_ms, 4),
            })
    return rows


def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    summary = {}
    algos = sorted(set(r["algorithm"] for r in rows))
    levels = ["Easy", "Medium", "Hard", "Overall"]
    for algo in algos:
        summary[algo] = {}
        for level in levels:
            subset = [r for r in rows if r["algorithm"] == algo and
                      (level == "Overall" or r["difficulty"] == level)]
            if not subset:
                continue
            summary[algo][level] = {
                "avg_cost": round(stats.mean(r["path_cost_moves"] for r in subset), 2),
                "avg_expanded": round(stats.mean(r["nodes_expanded"] for r in subset), 2),
                "avg_generated": round(stats.mean(r["nodes_generated"] for r in subset), 2),
                "avg_frontier": round(stats.mean(r["max_frontier_size"] for r in subset), 2),
                "avg_time_ms": round(stats.mean(r["exec_time_ms"] for r in subset), 4),
                "solved_rate": round(100 * sum(1 for r in subset if r["solved"]) / len(subset), 1),
            }
    return summary


def print_table(rows):
    headers = ["Test", "Level", "Depth", "Algorithm", "Cost", "Expanded", "Generated", "Frontier", "Time(ms)"]
    widths = [6, 8, 6, 10, 6, 9, 10, 9, 10]
    def fmt(vals):
        return " | ".join(str(v).ljust(w) for v, w in zip(vals, widths))
    print(fmt(headers))
    print("-" * (sum(widths) + 3 * (len(widths) - 1)))
    for r in rows:
        print(fmt([r["test_id"], r["difficulty"], r["scramble_depth"], r["algorithm"],
                    r["path_cost_moves"], r["nodes_expanded"], r["nodes_generated"],
                    r["max_frontier_size"], r["exec_time_ms"]]))


if __name__ == "__main__":
    puzzles = build_puzzles()

    print("=== Test Puzzles ===")
    for tid, level, depth, state in puzzles:
        print(f"{tid} ({level}, scrambled {depth} moves):")
        print(render(state))
        print()

    rows = run_experiment(puzzles)
    save_csv(rows, "results.csv")

    print("=== Full Results Table (computed live, just now) ===")
    print_table(rows)

    summary = summarize(rows)
    with open("results.json", "w") as f:
        json.dump({
            "rows": rows, "summary": summary,
            "puzzles": [{"test_id": t, "difficulty": l, "depth": d, "state": list(s)}
                        for t, l, d, s in puzzles],
        }, f, indent=2)

    print("\n=== Summary (Overall averages across all 10 puzzles) ===")
    for algo, levels in summary.items():
        m = levels["Overall"]
        print(f"{algo:10s}: cost={m['avg_cost']:.2f} expanded={m['avg_expanded']:.2f} "
              f"generated={m['avg_generated']:.2f} frontier={m['avg_frontier']:.2f} "
              f"time={m['avg_time_ms']:.4f}ms solved={m['solved_rate']}%")

    print("\nSaved: results.csv, results.json")
