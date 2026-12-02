# Pathfinding Across Variable-Corridor Mazes: Search-Agent Strategies and Heuristic Tie-Breaking
**1st Semester, AY 2026-2027**  
**Section:** W-3L  
**Faculty-In-Charge:** Asst. Prof. Aldrin Joseph J. Hao  

## Project Description
This repository contains from-scratch Python implementations and benchmark scripts for evaluating grid-based pathfinding across variable-corridor mazes (`maze512` corridor scales `1`, `2`, `4`, `8`, `16`, and `32`) from the Moving AI Lab 2D Pathfinding Benchmarks[cite: 2, 12, 14]. It compares **Breadth-First Search (BFS)**, **Dijkstra's Algorithm**, **Greedy Best-First Search**, and **A\* Search**—including heuristic functions (`octile`, `euclidean`, `manhattan`) and tie-breaking strategies (`fifo`, `high_g`, `low_h`)—measuring suboptimality ratio, execution time, and states expanded/explored.

All core data loading, scenario sampling, search algorithms, and evaluation metrics are implemented without prohibited data or machine learning libraries (`pandas`, `scikit-learn`, etc.), using Python's standard library alongside allowed plotting and array utilities (`NumPy`, `Matplotlib`).

---

## Repository Structure
- `algorithms/` — Pathfinding algorithm implementations (`astar.py`, `bfs.py`, `dijkstra.py`, `greedy.py`).
- `data/` — Grid/scenario loading (`dataloading.py`) and systematic scenario sampling (`sampling.py`).
- `eval/` — Tuning helpers (`tuning.py`), tuning sweep script (`run_tuning.py`), and search visualization renderer (`visuals.py`).
- `runners/` — Bash scripts (`run_astar.sh`, `run_bfs.sh`, `run_dijkstra.sh`, `run_greedy.sh`) for running algorithms across corridor scales.
- `maze-map/` — Moving AI `.map` grid files.
- `maze-scen/` — Moving AI `.scen` scenario files.
- `images/` — Output directory where generated search visualization plots are saved.
- `main.py` — Main entry point for running selected algorithms (`--algo`) on map/scenario instances or across scales.
---

## How to Run the Project

### Prerequisites

* **Python 3** installed (`python` or `python3` in your terminal/shell)
* Allowed packages installed as needed by your scripts (such as `numpy` and `matplotlib` for visualizations/plotting)

### 1. Run a Single Map and Scenario (`main.py`)

From the repository root, run `main.py` with default paths (`maze-map/maze512-32-0.map` and `maze-scen/maze512-32-0.map.scen`) or pass custom map and scenario files:

```bash
python main.py
````

Example: 

```bash
python3 main.py maze-map/maze512-1-0.map maze-scen/maze512-1-0.map.scen --algo astar
```
Generated visualization images are saved to images/, and dataset and search metrics are printed to the terminal.

### 2. Inspect Map and Scenario Summaries

Run data.dataloading as a module from the repository root to print passable cell counts, bucket counts, and optimal path length statistics for a map and scenario pair:

```bash
python3 -m data.dataloading maze-map/maze512-1-0.map maze-scen/maze512-1-0.map.scen
```

### 3. Reproduce Multi-Scale/100-Scenario Benchmarks
Run the algorithm scripts in runners/ from the repository root to execute 100-scenario systematic evaluations (seed=67) across corridor scales 1, 2, 4, 8, 16, and 32:

```bash
./runners/run_astar.sh
./runners/run_dijkstra.sh
./runners/run_greedy.sh
./runners/run_bfs.sh
```

### 4. Run Heuristic & Tie-Breaker Tuning (A* and Greedy)
To sweep heuristic functions and tie-breaking strategies for A* and Greedy across scales 1, 2, 4, 8, 16, and 32 (seed=67):

```bash
python3 -m eval.run_tuning --scenarios 100
```
---
## Group ABCD Members & Contribution Log

- **Alonzo, Joejean**
  - Implemented Dijkstra's algorithm, runner scripts, and tuning
  - Repository layout restructure and constantly updates README
  - Final testing and execution workflows of final paper
  - Assisted in milestone 4 workflows 

- **Busayong, Jose Ephraim**
  - Implemented Greedy algorithm and data loading
  - Tested tuning for Greedy and A*

- **Casuga, Allen Gabriel**
  - Implemented BFS, data loading, and applied the implemented tuning to Greedy and A*
  - Final GitHub page redesign

- **Dimatatac, Karl Margueritte**
  - Implemented A*
  - Created the repository (previous owner, transferred it to Alonzo later on)
  - Setup deployment for GitHub page
  - Oversees milestones workflows
  - Presentation slides
---
## Project Directory
- [Dataset](https://movingai.com/benchmarks/maze/index.html)
- [Final Paper]([https://example.com](https://github.com/joejeadoodee/Pathfinding-Across-Variable-Corridor-Mazes/blob/main/docs/[ABCD]%20CMSC%20170_%20Pathfinding%20Across%20Variable-Corridor%20Mazes_%20%20Search-Agent%20Strategies%20and%20Heuristic%20Tie-Breaking.pdf))
- [GitHub Project Page](https://joejeadoodee.github.io/Pathfinding-Across-Variable-Corridor-Mazes/)
- [Slide Deck]([https://canva.link/zso2yc3nakg6ers](https://canva.link/cmsc-170-lab-project))




