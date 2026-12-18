# Heuristic Benchmark & Selection Comparison Report

- **Branch / Revision:** `feature/heuristics` (`8b2b43f`, rebased on `master` `0eb6a24` with all search-algorithm fixes)
- **Interactive HTML Explorer:** [heuristic-benchmark-explorer.html](../artifact/heuristic-benchmark-explorer.html)
- **Total Games Evaluated:** **5,190 games** across five suites:
  - **Pilot Suite:** All 90 TOML configs in [games/benchmarks/](../../games/benchmarks/README.md) (5 games × [6 pairwise + 12 baseline] × 10 episodes = 900 games).
  - **Extended Diagnostic Suite:** 48 jobs (1,230 games) adding randomized openings (breaking deterministic Alpha-Beta ties), larger/rectangular/obstacle boards, and higher episode counts for stochastic games.
  - **Capture the Flag Tie-Breaker Suite:** 32 jobs (500 games) testing 5×7 open/obstacle maps, `score_limit=1`, `alpha-beta d=2`, and `mcts-chance`.
  - **Capture the Flag F4 (`path_defense`) Evaluation Suite:** 36 jobs (620 games) comparing F4 against F1, F2, F3, Default, and Random across all 5 CTF regimes.
  - **Connect Four C4 (`parity_threat_score`) & Pig P4 (`expected_turns`) Suite:** 56 jobs (1,940 games) completing full 4-way round-robins across 6×7 openings, 5×6 `x_in_row=3`, Pig `winscore=30`, `winscore=100`, and `piglet=True` plus baselines.

---

## Executive Summary

> **Key Finding:** In **4 of the 5 games**, the provisional grading entry point in `feature/heuristics` was **outperformed** by another implemented candidate—most dramatically in **Hex (0.75 pts)**, **Dots & Boxes (0.25 pts)**, **Connect Four (0.25 pts)**, and **Pig (0.25 pts)**.

| Game | Weight | Provisional Entry | Top Benchmark Candidate | Head-to-Head Evidence (Extended) | Speed (Median / Move) |
| --- | ---: | --- | --- | --- | --- |
| **Hex** | **0.75** | `heuristic` (H1) | **`two_distance` (H3)** *(locked in)* | **40W–0L** (pilot 5×5), **50W–10L** (openings 5×5), **44W–16L** (4×5) | 18.2 ms (2.2× faster than H2) |
| **Capture the Flag** | **0.50** | `route_progress` (F1) | **`route_progress` (F1) / `flag_possession` (F2)** | F1 undefeated in EM (`3–0` vs F4, `1–0` vs F2); F2 #1 in MCTS (`3–0` vs F4, `2–1` vs F1) | ~2.3–2.6 ms |
| **Connect Four** | **0.25** | `line_score` (C1) | **`positional_score` (C2) / `parity_threat_score` (C4)** | C2 #1 on 6×7 (`66–16–38`, `+0.233`); C4 beats C2 H2H on both 6×7 (`18–6–16`) & 5×6 `x=3` (`18–12`) | 24.2 ms (C2) / 26.9 ms (C4) |
| **Pig** | **0.25** | `progress` (P3) | **`win_probability` (P1)** *(+ P4 fallback)* | P1 #1 overall (`638W–562L`, `+0.063`), #1 at `W=30` & `W=100` (`67–33` vs P3); P4 #2 at `W=100` & #1 in Piglet | 0.59 ms (P1 ~1.1s setup; P4 ~15 ms) |
| **Dots and Boxes** | **0.25** | `heuristic` (D1) | **`chain_control` (D2)** *(locked in)* | **54W–6L (+0.800)** on 3×3 AB d=3; beats D1 **28–2**, D3 **26–4** | 5.8 ms (fastest on 3×3) |

---

## 1. Hex (`hex` — 0.75 pts)

Source: [`hex.py`](../../src/is_openspiel/utilityfns/hex.py) · Algorithm: `alpha-beta` (`depth_limit=2`).

### Pilot Suite (5×5, 10 eps/seat)

| Candidate | Registry | Pairwise (40g) | vs Default (20g) | vs Random (20g) | Median ms | p95 ms | Nodes / Move |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| **H3 Two-distance** | `two_distance` | **+1.000 (40W–0L)** | **+1.000 (20W–0L)** | **+1.000 (20W–0L)** | 22.2 | 52.3 | 214.6 |
| H2 Resistance | `electrical_resistance` | +0.000 (20W–20L) | +1.000 (20W–0L) | +1.000 (20W–0L) | 47.7 | 103.1 | 231.8 |
| H1 Shortest path | `heuristic` *(current)* | -1.000 (0W–40L) | +1.000 (20W–0L) | +0.900 (19W–1L) | 14.1 | 28.8 | 198.3 |

### Extended Suite (15 randomized 2-ply openings, swapped seats = 30g/pair)

| Board | `two_distance` (H3) | `electrical_resistance` (H2) | `heuristic` (H1) | Direct Pairs (H3 vs H2 / H3 vs H1) |
| --- | --- | --- | --- | --- |
| **5×5** (`d=2`) | **+0.667 (50W–10L)** · 18.2 ms | +0.000 (30W–30L) · 40.2 ms | -0.667 (10W–50L) · 10.2 ms | **23–7** vs H2 · **27–3** vs H1 |
| **4×5** (`d=2`) | **+0.467 (44W–16L)** · 8.1 ms | +0.133 (34W–26L) · 18.6 ms | -0.600 (12W–48L) · 5.4 ms | **20–10** vs H2 · **24–6** vs H1 |

**Key Takeaway:** `two_distance` (H3) is a **clear, dominant winner** on both square and rectangular boards, beating `electrical_resistance` decisively while running **2.2× faster** (no linear-system solve). The current default `heuristic` (H1) is easily the weakest of the three.

---

## 2. Capture the Flag (`capture_the_flag` — 0.50 pts)

Source: [`capture_the_flag.py`](../../src/is_openspiel/utilityfns/capture_the_flag.py) · Pilot: 3×5 empty grid, `score_limit=2`, `horizon=50`, `expectiminimax` (`depth_limit=1`).

### Pilot Suite (3×5, 10 eps/seat)

| Candidate | Registry | Pairwise (40g) | vs Default (20g) | vs Random (20g) | Median ms | p95 ms | Nodes / Move |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| **F1 Route progress** | `route_progress` *(current)* | +0.000 (0W–40D–0L) | **+1.000 (20W–0D–0L)** | **+0.900 (18W–2D–0L)** | **2.29** | 12.43 | 75.0 |
| **F2 Flag possession** | `flag_possession` | +0.000 (0W–40D–0L) | **+1.000 (20W–0D–0L)** | **+0.900 (18W–2D–0L)** | 2.57 | 11.87 | 75.0 |
| F3 Carrier exposure | `carrier_interception` | +0.000 (0W–40D–0L) | +0.400 (8W–12D–0L) | +0.450 (9W–11D–0L) | 2.42 | 12.20 | 75.0 |

### Extended & Tie-Breaker Suite (500 additional games)

| Regime | `route_progress` (F1) vs `flag_possession` (F2) | Notes |
| --- | --- | --- |
| **3×5 obstacle grid** (`EM d=1`, `horizon=60`, 40g) | `0W–40D–0L` | All pairs drew |
| **3×5 grid** (`AB d=2`, `score_limit=1 & 2`, 60g) | `0W–60D–0L` | Symmetrical carrier stalemate |
| **5×7 open grid** (`score_limit=1`, `EM d=1`, 40g) | `0W–40D–0L` | Symmetrical carrier stalemate |
| **5×7 obstacle grid** (`score_limit=1`, `EM d=1`, 40g) | **F1 +0.025 (`1W–39D–0L`)** | Only decisive Expectiminimax win |
| **3×5 MCTS-Chance** (`40 sims`, `rollout_depth=6`, 20g) | **F2 +0.050 (`2W–17D–1L`)** | Essentially tied |
| **5×7 obstacles vs Default** (`score_limit=2`, 20g) | **F1: 20W–0L** (`85.9` steps) · **F2: 20W–0L** (`82.3` steps) | F3 only `11W–9D` (`171.6` steps) |
| **5×7 obstacles vs Random** (`score_limit=2`, 20g) | **F1: 20W–0L** (`81.1` steps) · **F2: 20W–0L** (`75.5` steps) | F3 only `13W–7D` (`153.3` steps) |

### F4 (`path_defense` — Chen, Zhou & Tomlin 2017) Comparison (620 additional games)

| Regime | F4 vs F1 (`route_progress`) | F4 vs F2 (`flag_possession`) | F4 vs F3 (`carrier_interception`) | F4 Baselines |
| --- | --- | --- | --- | --- |
| **Pilot 3×5** (`score_limit=2`, EM d=1) | `0W–20D–0L` | `0W–20D–0L` | `0W–20D–0L` | vs Default: **15W–5D** · vs Random: **15W–5D** |
| **5×7 open** (`score_limit=1`, EM d=1, 40g) | **-0.075 (`0W–37D–3L`)** | **-0.025 (`0W–39D–1L`)** | **+0.150 (`6W–34D–0L`)** | — |
| **5×7 obstacles** (`score_limit=1`, EM d=1, 40g) | `0W–40D–0L` | `0W–40D–0L` | `0W–40D–0L` | vs Default: **20W–0L** (`73.1`s) · vs Random: **20W–0L** (`75.6`s) |
| **3×5** (`score_limit=1`, AB d=2, 40g) | `0W–40D–0L` | `0W–40D–0L` | `0W–40D–0L` | — |
| **3×5 MCTS-Chance** (`40 sims`, `d=6`, 20g) | **+0.100 (`3W–16D–1L`)** | **-0.150 (`0W–17D–3L`)** | — | — |

**Key Takeaway (4-way CTF comparison):**
- Both defensive heuristics (**F3** and **F4**) underperform the pure offensive-tempo heuristics (**F1** and **F2**) at shallow search depths because chasing/detouring costs tempo while the opponent grabs your flag. F4 clearly outperforms F3 (**6–0** on 5×7 open, **20–0** vs 5×7 baselines) and beats F1 under MCTS-Chance (**3–1**), but loses to F1 (**0–3**) and F2 (**0–1**) on 5×7 open and drops to **15W–5D** on 3×5 baselines.
- **Finalists:** **`route_progress` (F1)** is undefeated in Expectiminimax (`3–0` vs F4, `1–0` vs F2 on 5×7 obstacles, `20–0` vs Default on both maps); **`flag_possession` (F2)** is #1 under MCTS-Chance (`3–0` vs F4, `2–1` vs F1) and fastest to close vs Random (`75.5` steps).

---

## 3. Connect Four (`connect_four` — 0.25 pts)

Source: [`connect_four.py`](../../src/is_openspiel/utilityfns/connect_four.py) · Algorithm: `alpha-beta` (`depth_limit=4`, 6×7 board).

### Pilot Suite (Empty board, 10 eps/seat)
Because `alpha-beta` (`prune_on_equality=True`) is deterministic from the empty board, every pilot pair played the same game 10 times. All four candidates (C1–C4) went **20W–0L** vs Default and **20W–0L** vs Random. On the empty board, C4 (`parity_threat_score`) beat C3 **20W–0L** (from both seats), drew C2 **0W–20D–0L**, and split C1 **10W–10L**.

### Extended Suite — Standard 6×7 (20 randomized 2-ply openings, swapped seats = 40g/pair, full 4-way RR, 240g)

| Candidate | Registry | Total (120g) | Mean Return | Head-to-Head Breakdown | Median ms | p95 ms | Nodes / Move |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| **C2 Positional + line** | `positional_score` | **66W–16D–38L** | **+0.233** | **28–4–8** vs C1 · **22–6–12** vs C3 · 16–6–18 vs C4 | **24.15** | 98.85 | 449.4 |
| **C4 Parity threats** | `parity_threat_score` | **62W–17D–41L** | **+0.175** | **18–6–16** vs C2 · **29–3–8** vs C3 · 15–8–17 vs C1 | 26.94 | 113.75 | 452.5 |
| C1 Line-pattern | `line_score` *(current)* | 43W–17D–60L | -0.142 | 17–8–15 vs C4 · 18–5–17 vs C3 · 8–4–28 vs C2 | 22.47 | 89.33 | 419.9 |
| C3 Tactical threats | `tactical_threat_score` | 37W–14D–69L | -0.267 | 17–5–18 vs C1 · 12–6–22 vs C2 · 8–3–29 vs C4 | 26.66 | 99.46 | 423.9 |

### Alternate Board — 5×6 `x_in_row=3` (15 randomized 2-ply openings, swapped seats = 30g/pair, full 4-way RR, 180g)

| Candidate | Registry | Total (90g) | Mean Return | Head-to-Head Breakdown | Median ms | p95 ms | Nodes / Move |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| **C4 Parity threats** | `parity_threat_score` | **49W–0D–41L** | **+0.089** | **18–0–12** vs C2 · **16–0–14** vs C3 · 15–0–15 vs C1 | **4.42** | **27.17** | 183.0 |
| C1 Line-pattern | `line_score` *(current)* | 47W–0D–43L | +0.044 | 15–0–15 vs C4 · 16–0–14 vs C2 · 16–0–14 vs C3 | 5.94 | 29.37 | 188.9 |
| C3 Tactical threats | `tactical_threat_score` | 45W–0D–45L | +0.000 | 17–0–13 vs C2 · 14–0–16 vs C1 · 14–0–16 vs C4 | 6.55 | 37.87 | 182.8 |
| C2 Positional + line | `positional_score` | 39W–0D–51L | -0.133 | 14–0–16 vs C1 · 13–0–17 vs C3 · 12–0–18 vs C4 | 7.21 | 32.72 | 199.8 |

**Key Takeaway (4-way Connect Four comparison):**
- **C2 (`positional_score`)** and **C4 (`parity_threat_score`)** clearly separate from C1 and C3.
- On standard **6×7**, **C2** posts the highest field score (`+0.233` vs `+0.175`) and is slightly faster (`24.2 ms` vs `26.9 ms`).
- However, **C4 (`parity_threat_score`)** **beats C2 head-to-head on both boards** (`18–6–16` on 6×7 and `18–0–12` on 5×6 `x_in_row=3`), ranks **#1 on the alternate 5×6 `x_in_row=3` board** (`+0.089`, fastest at `4.42 ms`) where C2 drops to last (`-0.133`), and leads overall across all 420 opening games (`111W–17D–82L`, `+0.138` vs C2's `105W–16D–89L`, `+0.076`).

---

## 4. Pig (`pig` — 0.25 pts)

Source: [`pig.py`](../../src/is_openspiel/utilityfns/pig.py) · Algorithm: `expectiminimax` (`depth_limit=3`).

### Pilot Suite (`winscore=30`, 10 eps/seat)

| Candidate | Registry | Pairwise (40g) | vs Default (20g) | vs Random (20g) | Median ms |
| --- | --- | --- | --- | --- | ---: |
| P2 Fixed hold | `fixed_hold` | +0.050 (21W–19L) | +0.500 (15W–5L) | +0.800 (18W–2L) | 0.31 |
| P3 Adaptive hold | `progress` *(current)* | +0.000 (20W–20L) | **+0.900 (19W–1L)** | +0.800 (18W–2L) | 0.37 |
| P1 Win probability | `win_probability` | -0.050 (19W–21L) | +0.800 (18W–2L) | +0.800 (18W–2L) | 0.35 |
| P4 Expected turns | `expected_turns` | *(see extended 4-way)* | +0.800 (18W–2L) | +0.800 (18W–2L) | 0.34 |

### Extended Suite — Full 4-Way Round-Robins (2,400 games)

| Config | `win_probability` (P1) | `expected_turns` (P4) | `fixed_hold` (P2) | `progress` (P3) |
| --- | --- | --- | --- | --- |
| **`winscore=30`** (200g/pair, 1,200g) | **+0.043 (313W–287L)** · 0.32 ms | -0.077 (277W–323L) · 0.34 ms | +0.020 (306W–294L) · 0.32 ms | +0.013 (304W–296L) · 0.32 ms |
| **`winscore=100`** (100g/pair, 600g) | **+0.127 (169W–131L)** · 0.59 ms | **+0.087 (163W–137L)** · 0.60 ms | +0.007 (151W–149L) · 0.57 ms | -0.220 (117W–183L) · 0.58 ms |
| **`winscore=30, piglet=True`** (100g/pair, 600g) | +0.040 (156W–144L) · 0.09 ms | **+0.060 (159W–141L)** · 0.09 ms | -0.107 (134W–166L) · 0.09 ms | +0.007 (151W–149L) · 0.09 ms |
| **Combined (2,400g)** | **+0.063 (638W–562L)** | -0.002 (599W–601L) | -0.015 (591W–609L) | -0.047 (572W–628L) |

**Key Takeaway (4-way Pig comparison):**
- **`win_probability` (P1)** is the **#1 overall heuristic** (`638W–562L`, `+0.063`), finishing **#1 at `winscore=30`**, **#1 at `winscore=100`** (`67–33` vs `progress`, `55–45` vs `fixed_hold`), and **#2 on `piglet=True`** (`67–33` vs `fixed_hold`).
- **`expected_turns` (P4)** is a strong **#2 at `winscore=100`** (`+0.087`, beating `progress` `60–40` and even edging P1 `53–47`) and **#1 on `piglet=True`** (`+0.060`, beating P1 `58–42`), with **$O(W^2)$ (~15 ms)** setup instead of P1's $O(W^3)$ (~1.1 s). It loses at short `winscore=30` (`-0.077`) because solitaire expected turns ignores two-player race urgency when scores are close to the goal.
- **Recommended Architecture:** Select **`win_probability` (P1)** as `progress`, with an automatic fallback to **`expected_turns` (P4)** when `winscore > 120` (avoiding $O(W^3)$ setup cost on huge goals while keeping $O(W^2)$ optimality).

---

## 5. Dots and Boxes (`dots_and_boxes` — 0.25 pts)

Source: [`dots_and_boxes.py`](../../src/is_openspiel/utilityfns/dots_and_boxes.py).

### Pilot Suite (2×2, `expectiminimax d=3`, 10 eps/seat)

| Candidate | Registry | Pairwise (40g) | vs Default (20g) | vs Random (20g) | Median ms | Nodes / Move |
| --- | --- | --- | --- | --- | ---: | ---: |
| **D2 Chain control** | `chain_control` | **+0.075 (19W–5D–16L)** | +0.650 (14W–5D–1L) | +0.800 (16W–4D–0L) | 9.86 | 402.8 |
| D1 Capturable boxes | `heuristic` *(current)* | -0.025 (17W–5D–18L) | +0.600 (13W–6D–1L) | +0.850 (17W–3D–0L) | **6.65** | 415.8 |
| D3 Endgame value | `endgame_value` | -0.050 (16W–6D–18L) | **+0.750 (15W–5D–0L)** | **+0.900 (18W–2D–0L)** | 11.19 | 434.6 |

### Extended Suite (3×3, `alpha-beta d=3`, 15 randomized 6-ply openings = 30g/pair)

| Candidate | Registry | Total (60g) | Mean Return | Head-to-Head Breakdown | Median ms | Nodes / Move |
| --- | --- | --- | ---: | --- | ---: | ---: |
| **D2 Chain control** | `chain_control` | **54W–0D–6L** | **+0.800** | **28–2** vs D1 · **26–4** vs D3 | **5.81** | **291.0** |
| D3 Endgame value | `endgame_value` | 20W–0D–40L | -0.333 | 16–14 vs D1 · 4–26 vs D2 | 14.14 | 367.5 |
| D1 Capturable boxes | `heuristic` *(current)* | 16W–0D–44L | -0.467 | 2–28 vs D2 · 14–16 vs D3 | 8.17 | 378.1 |

**Key Takeaway:** On 3×3 where chains and double-cross handouts actually occur, **`chain_control` (D2)** is in a completely different league (**54W–6L**), because D3 (`endgame_value`) only activates on *unopened* long-chain/loop endgames and falls back to D1 as soon as a chain is opened, whereas D2 handles **both** opened and unopened chains/loops.

---

## Final Locked-In Selections (5 / 5)

1. **Hex (`hex:heuristic`, 0.75 pts):** **`two_distance` (H3)** *(H1 retained as `shortest_path`)*.
2. **Capture the Flag (`capture_the_flag:heuristic`, 0.50 pts):** **`route_progress` (F1)** *(undefeated in Expectiminimax, smooth double-carry gradient)*.
3. **Connect Four (`connect_four:line_score`, 0.25 pts):** **`parity_threat_score` (C4)** *(beats C2 H2H on both 6×7 and 5×6 `x=3`, #1 overall across both boards; C1 retained as `window_line_score`)*.
4. **Pig (`pig:progress`, 0.25 pts):** **`win_probability` (P1)** with automatic `winscore > 120` fallback to **`expected_turns` (P4)** *(#1 overall across 2,400 games, $O(W^2)$ fallback for large goals; P3 retained as `adaptive_hold`)*.
5. **Dots & Boxes (`dots_and_boxes:heuristic`, 0.25 pts):** **`chain_control` (D2)** *(54–6 on 3×3 and fastest; D1 retained as `capturable_boxes`)*.
