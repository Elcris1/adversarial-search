# Adversarial Search on OpenSpiel

- **Author:** Eloi Cristofol
- **Date:** 2026-12-18
- **Course:** Intelligent Systems — 2026–2027 MEINF, Universitat de Lleida (UdL)

---

## Use of AI

AI tools were used during this project as a support and research assistant for:
- Generating interactive HTML artifacts to visualize and better understand the search algorithms ([adversarial-search-explorer.html](docs/artifact/adversarial-search-explorer.html)) and compare heuristic benchmarks ([heuristic-benchmark-explorer.html](docs/artifact/heuristic-benchmark-explorer.html)).
- Researching and validating academic literature for candidate evaluation heuristics.
- Implementing candidate heuristics, running comparative benchmark suites, and analyzing the resulting win/loss and latency data.

All search algorithms, final design choices, and code reviews were verified and tested locally against the project requirements.

---

## 1. Search Algorithms

I started by studying the five required adversarial search algorithms (`minimax`, `alpha-beta`, `expectiminimax`, `mcts`, and `mcts-chance`) using the baseline explanations and interfaces in the provided project API (`docs/provided-api.pdf`).

I initially implemented each agent on its own, and through further implementations and iterations I was able to reuse shared functionality across them—factoring out common search utilities (such as tree-search helpers, tie-breaking, and chance/simultaneous-node handling) and building `mcts-chance` directly on top of `mcts`. I verified that:
- `alpha-beta` produces the exact same actions and backed-up values as `minimax` at equal depth while expanding strictly fewer nodes.
- All tree-search agents handle non-alternating turns (e.g. *Dots and Boxes*), chance nodes (e.g. *Pig*), and simultaneous-move games wrapped as chance layers (e.g. *Capture the Flag*) without hardcoding game-specific rules.
- `mcts` and `mcts-chance` respect the `num_simulations` budget, handle UCB1 selection/expansion/simulation/backpropagation properly, and never mutate the input state.

---

## 2. Evaluation Heuristics

For the five games, I followed a structured heuristic selection workflow:
1. **Literature research:** Identified and documented 3–4 peer-reviewed heuristic candidates per game (see [docs/heuristics/README.md](docs/heuristics/README.md)).
2. **Implementation:** Implemented each candidate with AI assistance, ensuring strict terminal ordering (wins strictly above all non-terminals, losses strictly below), support for variable board/game parameters, and proper chance-node handling.
3. **Benchmarking & analysis:** Executed **5,190 games** across pilot TOML configs, randomized openings (to break deterministic Alpha-Beta ties), alternate board sizes/variants, and higher episode counts for stochastic games.
4. **Final selection:** Wired the best-performing candidate for each game to its required grading entry point and documented the decision in each module's docstring:

| Game | Grading Entry | Selected Heuristic | Summary of Evidence |
| --- | --- | --- | --- |
| **Hex** | `hex:heuristic` | `two_distance` (H3) | 40W–0L pilot, 50W–10L on 5×5 openings, 44W–16L on 4×5; 2.2× faster than H2 |
| **Capture the Flag** | `capture_the_flag:heuristic` | `route_progress` (F1) | Undefeated in Expectiminimax across 3×5 & 5×7 open/obstacle maps; smooth double-carry gradient |
| **Connect Four** | `connect_four:line_score` | `parity_threat_score` (C4) | Beats C2 head-to-head on both 6×7 (18–6–16) and 5×6 `x_in_row=3` (18–12); #1 combined (+0.138) |
| **Pig** | `pig:progress` | `win_probability` (P1) + `expected_turns` (P4) fallback | #1 overall across 2,400 games (+0.063), 67–33 vs P3 at `winscore=100`; $O(W^2)$ fallback for `winscore > 120` |
| **Dots and Boxes** | `dots_and_boxes:heuristic` | `chain_control` (D2) | 54W–6L (+0.800) on 3×3 openings (28–2 vs D1, 26–4 vs D3); fastest at 5.8 ms/move |

Full benchmark tables and per-match logs are available in [docs/heuristics/BENCHMARK_REPORT.md](docs/heuristics/BENCHMARK_REPORT.md) and [docs/heuristics/EXECUTION_LOG.md](docs/heuristics/EXECUTION_LOG.md).

---

## Development Workflow & Code Quality

- **Formatting & Linting:** `uv run ruff format` and `uv run ruff check` kept clean across all implemented modules (`agents/`, `utils/`, `utilityfns/`).
- **Static Typing:** Checked with `uv run mypy` (0 errors across all implemented agent, utility, and heuristic files).
- **Version Control:** Managed with Git using feature branches (`master` for search algorithms and core fixes; `feature/heuristics` for heuristic research, implementation, benchmarking, and selection).

### Running Examples

```bash
uv run is-openspiel games/tic_tac_toe-random.toml
uv run is-openspiel games/connect4-minimax.toml -v
uv run is-openspiel games/pig-expectiminimax.toml -v --vis-mode plain
```
