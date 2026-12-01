import argparse
import csv
import os
import time
from eval.visuals import visualize_search
from data.dataloading import load_instance
from data.sampling import sample_scenarios_systematic
from algorithms.astar import Astar
from algorithms.dijkstra import Dijkstra
from algorithms.bfs import BFS
from algorithms.greedy import Greedy

ALGO_REGISTRY = {
    "dijkstra": ("Dijkstra", Dijkstra),
    "bfs": ("BFS", BFS),
    "astar": ("Astar", Astar),
    "greedy": ("Greedy", Greedy),
}

CSV_HEADERS = [
    "Map",
    "Scale",
    "Algorithm",
    "Num_Scenarios",
    "Avg_Suboptimality",
    "Avg_Time_ms",
    "Avg_States_Expanded",
    "Pct_Passable_Explored",
]


def extract_scale(map_name: str) -> str:
    """Extract corridor scale from map names like 'maze512-32-0.map'."""
    parts = map_name.replace(".map", "").split("-")
    return parts[1] if len(parts) >= 2 else "unknown"


def append_summary_csv(csv_path: str, row: list) -> None:
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(CSV_HEADERS)
        writer.writerow(row)


def run_on_instance(
    map_file: str,
    scenario_file: str,
    selected_algos: dict,
    csv_path: str | None = None,
) -> None:
    print(f"Loading instance from {map_file} and {scenario_file}...")
    grid, scenarios = load_instance(map_file, scenario_file)

    if not scenarios:
        print("Error: No valid scenarios found for this map instance!")
        return

    test_cases = sample_scenarios_systematic(scenarios, target_count=100, seed=67)
    print(f"Sampled {len(test_cases)} scenarios across buckets.\n")

    os.makedirs("images", exist_ok=True)
    total_passable = grid.num_passable()
    scale = extract_scale(grid.name)

    for algo_name, search_fn in selected_algos.items():
        print(f"=== Running {algo_name} ===")

        # Untimed warm-up run on the first sampled scenario to avoid cold-cache skew
        if test_cases:
            search_fn(grid, test_cases[0][1])

        total_ratio = 0.0
        valid_ratios = 0
        total_time = 0.0
        total_expanded = 0

        for scen_num, scen in test_cases:
            s_time = time.perf_counter()
            path, cost, states_expanded = search_fn(grid, scen)
            e_time = time.perf_counter()

            final_time = e_time - s_time
            total_time += final_time
            total_expanded += len(states_expanded) if states_expanded else 0

            if scen.optimal_length > 0 and cost < float("inf"):
                total_ratio += cost / scen.optimal_length
                valid_ratios += 1

            if (scen_num, scen) == test_cases[-1]:
                print_run_metrics(grid, scenarios, scen_num, scen, cost, states_expanded, final_time)
                output_filename = f"{grid.name}_scen{scen_num}_{algo_name.lower()}.png"
                visualize_search(
                    grid=grid,
                    scenario=scen,
                    explored_coords=states_expanded,
                    path=path,
                    output_dir="images",
                    filename=output_filename,
                )

        avg_ratio = (total_ratio / valid_ratios) if valid_ratios else float("inf")
        avg_time_ms = (total_time / len(test_cases)) * 1000.0
        avg_expanded = total_expanded / len(test_cases)
        pct_explored = (avg_expanded / total_passable * 100.0) if total_passable > 0 else 0.0

        print(
            f"\n[{algo_name} Summary] Avg Suboptimality (cost/opt): {avg_ratio:.4f} | "
            f"Avg Time: {avg_time_ms:.3f} ms | Avg Expanded: {avg_expanded:.1f} "
            f"({pct_explored:.2f}% of passable)\n"
        )

        if csv_path:
            append_summary_csv(
                csv_path,
                [
                    grid.name,
                    scale,
                    algo_name,
                    len(test_cases),
                    f"{avg_ratio:.4f}",
                    f"{avg_time_ms:.3f}",
                    f"{avg_expanded:.1f}",
                    f"{pct_explored:.2f}",
                ],
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("map_file", nargs="?", help="Optional path to .map file")
    parser.add_argument("scenario_file", nargs="?", help="Optional path to .scen file")
    parser.add_argument(
        "--algo",
        choices=["all", "dijkstra", "bfs", "astar", "greedy"],
        default="all",
        help="Algorithm to run (default: all)",
    )
    parser.add_argument(
        "--csv",
        default="results_summary.csv",
        help="Path to output CSV summary file (default: results_summary.csv)",
    )
    args = parser.parse_args()

    if (args.map_file is None) != (args.scenario_file is None):
        parser.error("Provide both map_file and scenario_file, or neither.")

    if args.algo == "all":
        selected_algos = {name: fn for name, fn in ALGO_REGISTRY.values()}
    else:
        display_name, fn = ALGO_REGISTRY[args.algo]
        selected_algos = {display_name: fn}

    if args.map_file and args.scenario_file:
        run_on_instance(args.map_file, args.scenario_file, selected_algos, csv_path=args.csv)
        return

    corr_widths = [1, 2, 4, 8, 16, 32]
    for w in corr_widths:
        filespec = f"{w}-0"
        map_file = f"maze-map/maze512-{filespec}.map"
        scenario_file = f"maze-scen/maze512-{filespec}.map.scen"
        run_on_instance(map_file, scenario_file, selected_algos, csv_path=args.csv)


def print_run_metrics(grid, scenarios, scenario_num, scenario_sample, cost, states_expanded=None, runtime=0.0):
    max_problem_length = max((s.optimal_length for s in scenarios), default=0.0)
    total_map_states = grid.num_passable()
    subopt = (cost / scenario_sample.optimal_length) if scenario_sample.optimal_length > 0 else float("inf")
    expanded_count = len(states_expanded) if states_expanded else 0
    pct_explored = (expanded_count / total_map_states * 100.0) if total_map_states > 0 else 0.0

    print("\n--- Dataset and Search Metrics ---")
    print(f"Map Name: {grid.name}")
    print(f"Scenario Index: {scenario_num} (Bucket {scenario_sample.bucket})")
    print(f"Start State: {scenario_sample.start}")
    print(f"Goal State: {scenario_sample.goal}\n")
    print(f"Algorithm Cost: {cost:.2f}")
    print(f"Optimal Cost (from .scen): {scenario_sample.optimal_length:.2f}\n")
    print(f"Max Problem Length (Optimal): {max_problem_length:.2f}")
    print(f"Suboptimality Ratio (cost/opt): {subopt:.5f}")
    print(f"Total Valid States in Map: {total_map_states}")
    print(f"States Expanded by Search: {expanded_count} ({pct_explored:.2f}%)")
    print(f"Run Time: {runtime:.6f} s\n")


if __name__ == "__main__":
    main()