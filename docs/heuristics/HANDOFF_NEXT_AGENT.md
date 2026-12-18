# Handoff: Heuristic Benchmarking & Final Selection (Connect Four, Pig, Capture the Flag)

## 1. Repository & Branch State

- **Workspace:** `/Users/eloicristofol/udl/MEINF/intelligent-systems/is-openspiel`
- **Branch:** `feature/heuristics` (HEAD `cd53ecd`, already rebased on `master` `0eb6a24` which contains all verified & passing search algorithms: `minimax`, `alpha-beta`, `expectiminimax`, `mcts`, `mcts-chance`).
- **Python Environment:** `.venv/bin/python`, `.venv/bin/ruff`, `.venv/bin/mypy`, `.venv/bin/is-openspiel`.
- **Important Git Note:** There are pre-existing unrelated local modifications carried over from `master` (`src/is_openspiel/base/*`, `engine.py`, `visualization/*`, `docs/artifact/adversarial-search-explorer.html`, etc.). **Do NOT stage or commit those unrelated files** — stage only the heuristic/benchmark files explicitly.

---

## 2. What Is Already Done & Committed (`cd53ecd`)

### Locked-in Games (2 / 5)
1. **Hex (`hex`, 0.75 pts):** Selected **`two_distance` (H3)** as grading entry `heuristic` in `src/is_openspiel/utilityfns/hex.py` (H1 kept as `shortest_path`, H2 as `electrical_resistance`). Documented in module docstring and `docs/heuristics/EXECUTION_LOG.md`.
2. **Dots and Boxes (`dots_and_boxes`, 0.25 pts):** Selected **`chain_control` (D2)** as grading entry `heuristic` in `src/is_openspiel/utilityfns/dots_and_boxes.py` (D1 kept as `capturable_boxes`, D3 as `endgame_value`). Documented in module docstring and `docs/heuristics/EXECUTION_LOG.md`.

### Newly Implemented, Verified, Uncommitted Candidates (Ready to Benchmark)
All three below have verified peer-reviewed papers, pass `ruff check` and `mypy` with 0 errors, and pass unit/invariant checks (symmetry, strict `(-1, 1)` bounds, terminal returns, variable board/game params):

1. **Capture the Flag — F4 (`path_defense`)**
   - Code: `src/is_openspiel/utilityfns/capture_the_flag.py`
   - Paper doc: `docs/heuristics/capture_the_flag/chen-2017-path-defense.md` (Chen, Zhou & Tomlin 2017, *IEEE TAC*, `10.1109/TAC.2016.2577619`).
   - **Already benchmarked** (36 jobs, 620 games) and added to `docs/heuristics/BENCHMARK_REPORT.md` and `docs/artifact/heuristic-benchmark-explorer.html`.
   - **Summary:** F4 beats F3 (`6–0` on 5×7 open) and beats F1 under MCTS-Chance (`3–1`), but loses to F1 (`0–3`) and F2 (`0–1`) on 5×7 open and gets `15W–5D` vs 3×5 baselines. Finalists for CTF are **`route_progress` (F1)** (undefeated in Expectiminimax, no flat plateau when both flags are carried) vs **`flag_possession` (F2)** (#1 in MCTS-Chance).

2. **Connect Four — C4 (`parity_threat_score`)** *(NEEDS BENCHMARKING)*
   - Code: `src/is_openspiel/utilityfns/connect_four.py`
   - Paper doc: `docs/heuristics/connect_four/allis-1988-knowledge-based-connect-four.md` (Allis 1988, VU Amsterdam IR-163 / *ICCA Journal* 11(4), `10.3233/ICG-1988-11410`; Uiterwijk et al. 1989).
   - Technique: Allis odd/even row threat parity, shadowed/useless threat filtering, stacked vertical double threats, hard override for immediate wins/forks (`±[0.95, 0.99)`), plus geometric positional weights + open-window development (`0.94 * _bounded(raw)`).
   - Existing leader to beat: **`positional_score` (C2)** (`50W–10D–20L`, `+0.375` across 20 randomized 2-ply openings at Alpha-Beta depth 4).

3. **Pig — P4 (`expected_turns`)** *(NEEDS BENCHMARKING)*
   - Code: `src/is_openspiel/utilityfns/pig.py`
   - Paper doc: `docs/heuristics/pig/haigh-2000-optimal-strategy.md` (Haigh & Roters 2000, *Journal of Applied Probability* 37(4), `10.1239/jap/1014843089`).
   - Technique: Exact $O(W^2)$ policy-iteration solitaire minimum expected turns-to-win $T(r, k)$ (~15 ms setup at `W=100` vs ~1.1 s for P1's $O(W^3)$), mapped via `0.99 * (t_opp - (t_own - 0.5)) / (t_opp + (t_own - 0.5))`.
   - Existing leader to beat: **`win_probability` (P1)** (`122W–78L`, `+0.220` at `winscore=100`, `67–33` vs P3, `55–45` vs P2).

---

## 3. Exact Tasks Remaining for the Next Clean Agent

### Task 1: Prepare New Benchmark / Test Configs for C4 and P4
- Add pairwise & baseline test runs (and optionally TOMLs under `games/benchmarks/connect_four/` and `games/benchmarks/pig/`) covering:
  - **Connect Four (`parity_threat_score` vs `positional_score`, `line_score`, `tactical_threat_score`, `default`, `random`):**
    - Pilot empty board (`6×7`, `alpha-beta d=4`, 10 eps/seat) + baselines (Default & Random, 10 eps/seat).
    - **Randomized openings** (20 distinct 2-ply openings, swapped seats = 40 games/pair, `alpha-beta d=4`, `6×7`) — critical because Alpha-Beta from empty board is deterministic.
    - **Alternate board config** (`5×6`, `x_in_row=3`, 15 openings/seat = 30 games/pair, `alpha-beta d=4`) to verify generalization to non-standard dimensions.
  - **Pig (`expected_turns` vs `win_probability`, `fixed_hold`, `progress`, `default`, `random`):**
    - `winscore=30` (`expectiminimax d=3`, 100 eps/seat = 200 games/pair) + baselines (Default & Random, 10 eps/seat).
    - `winscore=100` (`expectiminimax d=3`, 50 eps/seat = 100 games/pair) — standard Pig goal where P1 separated from P2/P3.
    - Optional: `winscore=30, piglet=True` or `diceoutcomes=4` sanity/comparison check.
  - Record per-move median/p95 latency (ms) and mean expanded nodes per move (using a lightweight `TimedAgent` wrapper around `run_step` / `run_match` in `ProcessPoolExecutor`).

### Task 2: Run the Benchmark Batch & Log the Results
- Execute all C4 and P4 benchmark jobs in parallel across CPU workers.
- Append the exact per-match execution tables and per-heuristic aggregated summaries for **Connect Four**, **Pig**, and **Capture the Flag** to `docs/heuristics/EXECUTION_LOG.md` (matching the existing Hex and Dots & Boxes sections).

### Task 3: Update the Report & Interactive HTML Artifact
- Update `docs/heuristics/BENCHMARK_REPORT.md` with C4 and P4 results (and updated total game count).
- Update `docs/artifact/heuristic-benchmark-explorer.html` to include `parity_threat_score` (C4) in Connect Four and `expected_turns` (P4) in Pig (tables, return/latency bars, head-to-head cards, and interactive selection pad).

### Task 4: Final Decision & Heuristic Selection in Python Files
- Present the final Connect Four (C1–C4), Pig (P1–P4), and Capture the Flag (F1–F4) results to the user to confirm final selections.
- Once confirmed, wire the winning candidate to the required assignment grading entry point (matching `docs/assignment-statement.pdf` §1.2):
  - `connect_four`: **`line_score`** (0.25 pts) — if C2 or C4 wins, rename C1 to e.g. `window_line_score` and make `line_score` delegate to the winner.
  - `pig`: **`progress`** (0.25 pts) — if P1 or P4 wins, rename P3 to e.g. `adaptive_hold` and make `progress` delegate to the winner (if P1 is chosen, consider a `goal > 120` guard falling back to P4 `expected_turns` or P3 to avoid $O(W^3)$ blowup).
  - `capture_the_flag`: **`heuristic`** (0.50 pts) — keep delegating to `route_progress` (F1) or switch to `flag_possession` (F2) per user's decision.
- Add a brief selection docstring at the top of `connect_four.py`, `pig.py`, and `capture_the_flag.py` referencing `docs/heuristics/BENCHMARK_REPORT.md` and `docs/heuristics/EXECUTION_LOG.md` (matching `hex.py` and `dots_and_boxes.py`).
- Verify `ruff check`, `mypy`, and registry resolution across all 5 files in `src/is_openspiel/utilityfns/`.

### Task 5: Commit the Changes
- Stage **only** the heuristic, docs, benchmark, and HTML artifact files (leaving unrelated local working-tree modifications untouched) and commit cleanly to `feature/heuristics`.
