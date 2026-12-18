# Heuristic Benchmark & Selection Comparison Report

- **Branch / Revision:** `feature/heuristics` (`8b2b43f`, rebased on `master` `0eb6a24` with all search-algorithm fixes)
- **Interactive HTML Explorer:** [heuristic-benchmark-explorer.html](../artifact/heuristic-benchmark-explorer.html)
- **Total Games Evaluated:** **2,630 games** across three suites:
  - **Pilot Suite:** All 90 TOML configs in [games/benchmarks/](../../games/benchmarks/README.md) (5 games × [6 pairwise + 12 baseline] × 10 episodes = 900 games).
  - **Extended Diagnostic Suite:** 48 jobs (1,230 games) adding randomized openings (breaking deterministic Alpha-Beta ties), larger/rectangular/obstacle boards, and higher episode counts for stochastic games.
  - **Capture the Flag Tie-Breaker Suite:** 32 jobs (500 games) testing 5×7 open/obstacle maps, `score_limit=1`, `alpha-beta d=2`, and `mcts-chance`.

---

## Executive Summary

> **Key Finding:** In **4 of the 5 games**, the provisional grading entry point in `feature/heuristics` was **outperformed** by another implemented candidate—most dramatically in **Hex (0.75 pts)**, **Dots & Boxes (0.25 pts)**, **Connect Four (0.25 pts)**, and **Pig (0.25 pts)**.

| Game | Weight | Provisional Entry | Top Benchmark Candidate | Head-to-Head Evidence (Extended) | Speed (Median / Move) |
| --- | ---: | --- | --- | --- | --- |
| **Hex** | **0.75** | `heuristic` (H1) | **`two_distance` (H3)** | **40W–0L** (pilot 5×5), **50W–10L** (openings 5×5), **44W–16L** (4×5) | 18.2 ms (2.2× faster than H2) |
| **Capture the Flag** | **0.50** | `route_progress` (F1) | **`route_progress` (F1) / `flag_possession` (F2)** | Both **20W–0L** vs Default, **18W–2D** vs Random; all pairwise draws | ~2.3–2.6 ms |
| **Connect Four** | **0.25** | `line_score` (C1) | **`positional_score` (C2)** | **50W–10D–20L (+0.375)** across 20 openings; beats C1 **28–8** | 22.9 ms (fastest) |
| **Pig** | **0.25** | `progress` (P3) | **`win_probability` (P1)** | **122W–78L (+0.220)** at `winscore=100`; beats P3 **67–33** | 0.58 ms (+~1.1s 1-time cache) |
| **Dots and Boxes** | **0.25** | `heuristic` (D1) | **`chain_control` (D2)** | **54W–6L (+0.800)** on 3×3 AB d=3; beats D1 **28–2**, D3 **26–4** | 5.8 ms (fastest on 3×3) |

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

**Key Takeaway:** `carrier_interception` (F3) is **definitively eliminated**—even on the 5×7 obstacle map it draws ~40% of games vs Default/Random. Between **`route_progress` (F1)** and **`flag_possession` (F2)**, both go **20–0** vs Default and Random on 5×7; F2 closes slightly faster against weak opponents, while **F1 avoids F2's flat plateau when both flags are carried** (keeping a `0.5 * P(home)` gradient instead of `0.0`) and took the only decisive Expectiminimax win (`1–0–39`).

---

## 3. Connect Four (`connect_four` — 0.25 pts)

Source: [`connect_four.py`](../../src/is_openspiel/utilityfns/connect_four.py) · Algorithm: `alpha-beta` (`depth_limit=4`, 6×7 board).

### Pilot Suite (Empty board, 10 eps/seat)
Because `alpha-beta` (`prune_on_equality=True`) is deterministic from the empty board, every pilot pair played the same game 10 times, splitting 10–10 across swapped seats. All three candidates went **20W–0L** vs Default and **20W–0L** vs Random.

### Extended Suite (20 randomized 2-ply openings, swapped seats = 40g/pair)

| Candidate | Registry | Total (80g) | Mean Return | Head-to-Head Breakdown | Median ms | Nodes / Move |
| --- | --- | --- | ---: | --- | ---: | ---: |
| **C2 Positional + line** | `positional_score` | **50W–10D–20L** | **+0.375** | **28–4–8** vs C1 · **22–6–12** vs C3 | **22.9** | 440.7 |
| C3 Tactical threats | `tactical_threat_score` | 29W–11D–40L | -0.138 | 17–5–18 vs C1 · 12–6–22 vs C2 | 25.9 | 410.8 |
| C1 Line-pattern | `line_score` *(current)* | 26W–9D–45L | -0.237 | 8–4–28 vs C2 · 18–5–17 vs C3 | 23.0 | 418.5 |

**Key Takeaway:** `positional_score` (C2) combines center-column geometric potential with C1's open-line threat term and **convincingly beats both C1 and C3** across diverse openings at equal speed.

---

## 4. Pig (`pig` — 0.25 pts)

Source: [`pig.py`](../../src/is_openspiel/utilityfns/pig.py) · Algorithm: `expectiminimax` (`depth_limit=3`).

### Pilot Suite (`winscore=30`, 10 eps/seat)

| Candidate | Registry | Pairwise (40g) | vs Default (20g) | vs Random (20g) | Median ms |
| --- | --- | --- | --- | --- | ---: |
| P2 Fixed hold | `fixed_hold` | +0.050 (21W–19L) | +0.500 (15W–5L) | +0.800 (18W–2L) | 0.31 |
| P3 Adaptive hold | `progress` *(current)* | +0.000 (20W–20L) | **+0.900 (19W–1L)** | +0.800 (18W–2L) | 0.37 |
| P1 Win probability | `win_probability` | -0.050 (19W–21L) | +0.800 (18W–2L) | +0.800 (18W–2L) | 0.35 |

### Extended Suite (High-episode runs to reduce dice variance)

| Config | `win_probability` (P1) | `fixed_hold` (P2) | `progress` (P3) | Direct Pairs (P1 vs P3 / P1 vs P2) |
| --- | --- | --- | --- | --- |
| **`winscore=30`** (200g/pair) | **+0.020 (204W–196L)** · 0.30 ms | -0.020 (196W–204L) · 0.30 ms | +0.000 (200W–200L) · 0.31 ms | **104–96** vs P3 · **100–100** vs P2 |
| **`winscore=100`** (100g/pair) | **+0.220 (122W–78L)** · 0.58 ms | +0.010 (101W–99L) · 0.56 ms | -0.230 (77W–123L) · 0.57 ms | **67–33** vs P3 · **55–45** vs P2 |

**Key Takeaway:** At `winscore=30` all three are close, but on standard **`winscore=100`**, `win_probability` (P1) dominates (`67–33` vs `progress`). Trade-off: P1 has a one-time ~1.1s DP table build at `winscore=100` (cached thereafter, so per-move latency is 0.58 ms — identical to P2/P3); setup scales as $O(W^3)$ for very large `winscore`.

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

## Decision Points for Selection

1. **Hex (`heuristic`):** Switch from H1 → **`two_distance` (H3)**? *(Strongest evidence in the entire suite.)*
2. **Dots & Boxes (`heuristic`):** Switch from D1 → **`chain_control` (D2)**? *(54–6 on 3×3 and faster.)*
3. **Connect Four (`line_score`):** Switch from C1 → **`positional_score` (C2)**? *(50–10–20 across openings.)*
4. **Pig (`progress`):** Switch from P3 → **`win_probability` (P1)**? *(67–33 at `winscore=100`; consider an $O(W^3)$ guard fallback to P3 if `W > 120`.)*
5. **Capture the Flag (`heuristic`):** Keep **`route_progress` (F1)** or switch to **`flag_possession` (F2)**? *(F3 is eliminated.)*
