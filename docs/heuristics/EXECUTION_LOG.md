# Heuristic Benchmark Execution Log (All 5 Games)

- **Branch:** `feature/heuristics` (rebased on `master` `0eb6a24` with all search-algorithm fixes)
- **Environment:** Python 3.14.6, OpenSpiel (`pyspiel`), macOS arm64
- **Final Locked-In Selections (5 / 5):**
  - **Hex (`hex:heuristic`):** `two_distance` (H3; H1 retained as `shortest_path`, H2 as `electrical_resistance`)
  - **Dots and Boxes (`dots_and_boxes:heuristic`):** `chain_control` (D2; D1 retained as `capturable_boxes`, D3 as `endgame_value`)
  - **Connect Four (`connect_four:line_score`):** `parity_threat_score` (C4; C1 retained as `window_line_score`)
  - **Pig (`pig:progress`):** `win_probability` (P1) with automatic `expected_turns` (P4) fallback for `winscore > 120` (P3 retained as `adaptive_hold`)
  - **Capture the Flag (`capture_the_flag:heuristic`):** `route_progress` (F1)

*(Note: In the Pilot TOML execution tables below, `heuristic` refers to the original provisional entry point before selection — H1 `shortest_path` for Hex and D1 `capturable_boxes` for Dots and Boxes.)*

## 1. Hex (`hex`)

### Pilot TOML Executions (18 configs, 10 episodes each)

| Config | Category | Player 0 | Player 1 | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `default-vs-electrical_resistance.toml` | baselines | `default` | `electrical_resistance` | -1.000 | 0W-0D-10L | 0.17 (91.2) | 46.41 (156.8) | 3.12 |
| `default-vs-heuristic.toml` | baselines | `default` | `heuristic` | -1.000 | 0W-0D-10L | 0.19 (61.0) | 9.82 (83.6) | 0.72 |
| `default-vs-two_distance.toml` | baselines | `default` | `two_distance` | -1.000 | 0W-0D-10L | 0.14 (73.6) | 25.08 (160.2) | 1.69 |
| `electrical_resistance-vs-default.toml` | baselines | `electrical_resistance` | `default` | +1.000 | 10W-0D-0L | 73.53 (231.0) | 0.35 (121.2) | 4.46 |
| `electrical_resistance-vs-random.toml` | baselines | `electrical_resistance` | `random` | +1.000 | 10W-0D-0L | 70.62 (232.3) | 0.00 (0.0) | 4.88 |
| `heuristic-vs-default.toml` | baselines | `heuristic` | `default` | +1.000 | 10W-0D-0L | 5.86 (90.0) | 0.18 (113.2) | 0.35 |
| `heuristic-vs-random.toml` | baselines | `heuristic` | `random` | +1.000 | 10W-0D-0L | 8.20 (120.6) | 0.00 (0.0) | 0.69 |
| `random-vs-electrical_resistance.toml` | baselines | `random` | `electrical_resistance` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 45.67 (168.6) | 3.05 |
| `random-vs-heuristic.toml` | baselines | `random` | `heuristic` | -0.800 | 1W-0D-9L | 0.00 (0.0) | 6.20 (86.4) | 0.53 |
| `random-vs-two_distance.toml` | baselines | `random` | `two_distance` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 24.90 (172.2) | 1.68 |
| `two_distance-vs-default.toml` | baselines | `two_distance` | `default` | +1.000 | 10W-0D-0L | 31.65 (229.4) | 0.14 (121.2) | 2.03 |
| `two_distance-vs-random.toml` | baselines | `two_distance` | `random` | +1.000 | 10W-0D-0L | 32.81 (227.5) | 0.00 (0.0) | 1.86 |
| `electrical_resistance-vs-heuristic.toml` | pairwise | `electrical_resistance` | `heuristic` | +1.000 | 10W-0D-0L | 54.58 (236.2) | 16.91 (232.5) | 3.71 |
| `electrical_resistance-vs-two_distance.toml` | pairwise | `electrical_resistance` | `two_distance` | -1.000 | 0W-0D-10L | 41.42 (208.0) | 13.45 (159.3) | 3.80 |
| `heuristic-vs-electrical_resistance.toml` | pairwise | `heuristic` | `electrical_resistance` | -1.000 | 0W-0D-10L | 11.37 (167.0) | 42.72 (187.4) | 2.92 |
| `heuristic-vs-two_distance.toml` | pairwise | `heuristic` | `two_distance` | -1.000 | 0W-0D-10L | 13.82 (177.2) | 27.71 (218.2) | 2.15 |
| `two_distance-vs-electrical_resistance.toml` | pairwise | `two_distance` | `electrical_resistance` | +1.000 | 10W-0D-0L | 22.62 (241.2) | 52.00 (295.8) | 3.77 |
| `two_distance-vs-heuristic.toml` | pairwise | `two_distance` | `heuristic` | +1.000 | 10W-0D-0L | 25.10 (239.8) | 14.32 (216.5) | 2.06 |

### Extended 5×5 Randomized Openings (Alpha-Beta d=2, 15 2-ply openings/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `electrical_resistance` | `heuristic` | 15 | +0.867 | 14W-0D-1L | 34.41 (154.5) | 9.23 (128.7) | 3.19 |
| `electrical_resistance` | `two_distance` | 15 | -0.200 | 6W-0D-9L | 31.34 (143.7) | 13.50 (123.3) | 4.99 |
| `heuristic` | `electrical_resistance` | 15 | -0.200 | 6W-0D-9L | 10.73 (143.3) | 44.21 (166.0) | 4.29 |
| `heuristic` | `two_distance` | 15 | -0.733 | 2W-0D-13L | 9.94 (134.8) | 17.79 (143.9) | 2.66 |
| `two_distance` | `electrical_resistance` | 15 | +0.867 | 14W-0D-1L | 21.48 (163.8) | 50.73 (203.5) | 5.67 |
| `two_distance` | `heuristic` | 15 | +0.867 | 14W-0D-1L | 20.23 (164.8) | 10.90 (146.2) | 2.43 |

### Extended 4×5 Rectangular Randomized Openings (Alpha-Beta d=2, 15 2-ply openings/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `electrical_resistance` | `heuristic` | 15 | +1.000 | 15W-0D-0L | 22.04 (105.3) | 6.79 (107.1) | 1.57 |
| `electrical_resistance` | `two_distance` | 15 | +0.333 | 10W-0D-5L | 16.02 (95.3) | 6.47 (89.8) | 2.21 |
| `heuristic` | `electrical_resistance` | 15 | -0.200 | 6W-0D-9L | 3.98 (72.4) | 14.03 (91.7) | 1.60 |
| `heuristic` | `two_distance` | 15 | -0.200 | 6W-0D-9L | 3.81 (71.6) | 7.39 (87.5) | 1.10 |
| `two_distance` | `electrical_resistance` | 15 | +1.000 | 15W-0D-0L | 8.61 (91.3) | 22.36 (117.0) | 1.98 |
| `two_distance` | `heuristic` | 15 | +1.000 | 15W-0D-0L | 9.79 (102.3) | 7.19 (116.8) | 1.11 |

### Per-Heuristic Aggregated Results

| Heuristic | Suite | Total W-D-L | Mean Return | Median ms / Move | Mean Nodes / Move |
| --- | --- | --- | ---: | ---: | ---: |
| `electrical_resistance` | `pilot_pairwise` | 20W-0D-20L | +0.000 | 47.68 ms | 231.8 |
| `heuristic` | `pilot_pairwise` | 0W-0D-40L | -1.000 | 14.11 ms | 198.3 |
| `two_distance` | `pilot_pairwise` | 40W-0D-0L | +1.000 | 22.22 ms | 214.6 |
| `electrical_resistance` | `hex_5x5_openings_d2` | 30W-0D-30L | +0.000 | 40.17 ms | 166.9 |
| `heuristic` | `hex_5x5_openings_d2` | 10W-0D-50L | -0.667 | 10.20 ms | 138.2 |
| `two_distance` | `hex_5x5_openings_d2` | 50W-0D-10L | +0.667 | 18.25 ms | 149.0 |
| `electrical_resistance` | `hex_4x5_openings_d2` | 34W-0D-26L | +0.133 | 18.62 ms | 102.3 |
| `heuristic` | `hex_4x5_openings_d2` | 12W-0D-48L | -0.600 | 5.44 ms | 92.0 |
| `two_distance` | `hex_4x5_openings_d2` | 44W-0D-16L | +0.467 | 8.06 ms | 92.7 |

## 2. Dots and Boxes (`dots_and_boxes`)

### Pilot TOML Executions (18 configs, 10 episodes each)

| Config | Category | Player 0 | Player 1 | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `chain_control-vs-default.toml` | baselines | `chain_control` | `default` | +1.000 | 10W-0D-0L | 7.27 (372.3) | 0.87 (490.5) | 1.11 |
| `chain_control-vs-random.toml` | baselines | `chain_control` | `random` | +1.000 | 10W-0D-0L | 3.83 (392.2) | 0.00 (0.0) | 1.16 |
| `default-vs-chain_control.toml` | baselines | `default` | `chain_control` | -0.300 | 1W-5D-4L | 0.60 (496.7) | 6.05 (334.7) | 0.89 |
| `default-vs-endgame_value.toml` | baselines | `default` | `endgame_value` | -0.500 | 0W-5D-5L | 0.60 (512.5) | 5.88 (326.3) | 0.86 |
| `default-vs-heuristic.toml` | baselines | `default` | `heuristic` | -0.200 | 1W-6D-3L | 0.59 (485.7) | 4.24 (342.4) | 0.68 |
| `endgame_value-vs-default.toml` | baselines | `endgame_value` | `default` | +1.000 | 10W-0D-0L | 5.21 (369.9) | 0.89 (495.1) | 1.52 |
| `endgame_value-vs-random.toml` | baselines | `endgame_value` | `random` | +1.000 | 10W-0D-0L | 5.44 (372.7) | 0.00 (0.0) | 1.48 |
| `heuristic-vs-default.toml` | baselines | `heuristic` | `default` | +1.000 | 10W-0D-0L | 2.29 (368.4) | 0.88 (498.3) | 1.16 |
| `heuristic-vs-random.toml` | baselines | `heuristic` | `random` | +1.000 | 10W-0D-0L | 2.32 (379.7) | 0.00 (0.0) | 0.84 |
| `random-vs-chain_control.toml` | baselines | `random` | `chain_control` | -0.600 | 0W-4D-6L | 0.00 (0.0) | 4.50 (322.4) | 0.79 |
| `random-vs-endgame_value.toml` | baselines | `random` | `endgame_value` | -0.800 | 0W-2D-8L | 0.00 (0.0) | 3.67 (313.8) | 0.72 |
| `random-vs-heuristic.toml` | baselines | `random` | `heuristic` | -0.700 | 0W-3D-7L | 0.00 (0.0) | 2.29 (319.7) | 0.57 |
| `chain_control-vs-endgame_value.toml` | pairwise | `chain_control` | `endgame_value` | +1.000 | 10W-0D-0L | 3.82 (367.5) | 15.10 (496.8) | 1.99 |
| `chain_control-vs-heuristic.toml` | pairwise | `chain_control` | `heuristic` | +0.800 | 8W-2D-0L | 9.76 (414.1) | 7.03 (408.3) | 1.98 |
| `endgame_value-vs-chain_control.toml` | pairwise | `endgame_value` | `chain_control` | +0.700 | 7W-3D-0L | 7.46 (412.7) | 11.44 (410.1) | 2.16 |
| `endgame_value-vs-heuristic.toml` | pairwise | `endgame_value` | `heuristic` | +0.900 | 9W-1D-0L | 7.44 (384.3) | 10.33 (457.2) | 2.50 |
| `heuristic-vs-chain_control.toml` | pairwise | `heuristic` | `chain_control` | +0.800 | 9W-0D-1L | 4.88 (406.5) | 14.41 (419.4) | 2.24 |
| `heuristic-vs-endgame_value.toml` | pairwise | `heuristic` | `endgame_value` | +0.800 | 8W-2D-0L | 4.37 (391.2) | 14.78 (444.6) | 2.86 |

### Extended 3×3 Randomized Openings (Alpha-Beta d=3, 15 6-ply openings/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `chain_control` | `endgame_value` | 15 | +0.600 | 12W-0D-3L | 8.88 (313.2) | 14.25 (372.4) | 4.65 |
| `chain_control` | `heuristic` | 15 | +0.733 | 13W-0D-2L | 6.44 (302.9) | 9.38 (386.4) | 3.93 |
| `endgame_value` | `chain_control` | 15 | -0.867 | 1W-0D-14L | 18.72 (419.2) | 3.98 (275.0) | 4.46 |
| `endgame_value` | `heuristic` | 15 | -0.467 | 4W-0D-11L | 16.01 (384.5) | 3.94 (299.3) | 3.61 |
| `heuristic` | `chain_control` | 15 | -1.000 | 0W-0D-15L | 10.78 (435.8) | 3.96 (272.7) | 3.55 |
| `heuristic` | `endgame_value` | 15 | -0.600 | 3W-0D-12L | 8.59 (390.7) | 7.57 (293.8) | 3.66 |

### Per-Heuristic Aggregated Results

| Heuristic | Suite | Total W-D-L | Mean Return | Median ms / Move | Mean Nodes / Move |
| --- | --- | --- | ---: | ---: | ---: |
| `chain_control` | `pilot_pairwise` | 19W-5D-16L | +0.075 | 9.86 ms | 402.8 |
| `endgame_value` | `pilot_pairwise` | 16W-6D-18L | -0.050 | 11.19 ms | 434.6 |
| `heuristic` | `pilot_pairwise` | 17W-5D-18L | -0.025 | 6.65 ms | 415.8 |
| `chain_control` | `dab_3x3_ab_d3` | 54W-0D-6L | +0.800 | 5.81 ms | 291.0 |
| `endgame_value` | `dab_3x3_ab_d3` | 20W-0D-40L | -0.333 | 14.14 ms | 367.5 |
| `heuristic` | `dab_3x3_ab_d3` | 16W-0D-44L | -0.467 | 8.17 ms | 378.1 |

## 3. Connect Four (`connect_four`)

### Pilot TOML Executions (18 configs, 10 episodes each)

| Config | Category | Player 0 | Player 1 | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `default-vs-line_score.toml` | baselines | `default` | `line_score` | -1.000 | 0W-0D-10L | 0.45 (243.8) | 45.20 (633.5) | 7.41 |
| `default-vs-positional_score.toml` | baselines | `default` | `positional_score` | -1.000 | 0W-0D-10L | 0.40 (161.0) | 30.61 (447.0) | 6.48 |
| `default-vs-tactical_threat_score.toml` | baselines | `default` | `tactical_threat_score` | -1.000 | 0W-0D-10L | 0.33 (172.0) | 23.62 (392.5) | 5.99 |
| `line_score-vs-default.toml` | baselines | `line_score` | `default` | +1.000 | 10W-0D-0L | 68.28 (693.0) | 0.47 (238.7) | 5.31 |
| `line_score-vs-random.toml` | baselines | `line_score` | `random` | +1.000 | 10W-0D-0L | 46.63 (608.9) | 0.00 (0.0) | 4.06 |
| `positional_score-vs-default.toml` | baselines | `positional_score` | `default` | +1.000 | 10W-0D-0L | 33.80 (515.2) | 0.35 (201.4) | 6.04 |
| `positional_score-vs-random.toml` | baselines | `positional_score` | `random` | +1.000 | 10W-0D-0L | 74.93 (834.9) | 0.00 (0.0) | 3.98 |
| `random-vs-line_score.toml` | baselines | `random` | `line_score` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 46.45 (624.3) | 5.12 |
| `random-vs-positional_score.toml` | baselines | `random` | `positional_score` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 62.11 (780.4) | 3.92 |
| `random-vs-tactical_threat_score.toml` | baselines | `random` | `tactical_threat_score` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 69.78 (681.7) | 5.63 |
| `tactical_threat_score-vs-default.toml` | baselines | `tactical_threat_score` | `default` | +1.000 | 10W-0D-0L | 42.99 (464.2) | 0.37 (191.9) | 5.73 |
| `tactical_threat_score-vs-random.toml` | baselines | `tactical_threat_score` | `random` | +1.000 | 10W-0D-0L | 61.20 (657.0) | 0.00 (0.0) | 3.93 |
| `line_score-vs-positional_score.toml` | pairwise | `line_score` | `positional_score` | +1.000 | 10W-0D-0L | 20.76 (423.5) | 32.44 (519.3) | 8.84 |
| `line_score-vs-tactical_threat_score.toml` | pairwise | `line_score` | `tactical_threat_score` | -1.000 | 0W-0D-10L | 21.25 (525.0) | 19.30 (449.1) | 18.10 |
| `positional_score-vs-line_score.toml` | pairwise | `positional_score` | `line_score` | +1.000 | 10W-0D-0L | 24.47 (416.4) | 21.47 (401.9) | 9.77 |
| `positional_score-vs-tactical_threat_score.toml` | pairwise | `positional_score` | `tactical_threat_score` | +1.000 | 10W-0D-0L | 16.49 (356.6) | 23.39 (363.3) | 8.95 |
| `tactical_threat_score-vs-line_score.toml` | pairwise | `tactical_threat_score` | `line_score` | -1.000 | 0W-0D-10L | 62.91 (610.8) | 31.70 (486.1) | 16.78 |
| `tactical_threat_score-vs-positional_score.toml` | pairwise | `tactical_threat_score` | `positional_score` | +1.000 | 10W-0D-0L | 17.94 (344.9) | 16.31 (352.7) | 13.13 |

### C4 (`parity_threat_score`) Pilot Empty Board & Baselines (6×7, Alpha-Beta d=4, 10 eps/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `default` | `parity_threat_score` | 10 | -1.000 | 0W-0D-10L | 0.67 (215.3) | 41.85 (689.1) | 4.33 |
| `line_score` | `parity_threat_score` | 10 | +1.000 | 10W-0D-0L | 24.18 (458.8) | 28.79 (442.2) | 13.93 |
| `parity_threat_score` | `default` | 10 | +1.000 | 10W-0D-0L | 47.96 (648.2) | 0.57 (256.4) | 7.69 |
| `parity_threat_score` | `line_score` | 10 | +1.000 | 10W-0D-0L | 27.55 (462.7) | 24.90 (456.1) | 9.60 |
| `parity_threat_score` | `positional_score` | 10 | +0.000 | 0W-10D-0L | 34.78 (410.8) | 25.94 (386.0) | 14.72 |
| `parity_threat_score` | `random` | 10 | +1.000 | 10W-0D-0L | 61.98 (752.4) | 0.00 (0.0) | 4.44 |
| `parity_threat_score` | `tactical_threat_score` | 10 | +1.000 | 10W-0D-0L | 41.94 (501.4) | 50.96 (562.1) | 16.33 |
| `positional_score` | `parity_threat_score` | 10 | +0.000 | 0W-10D-0L | 17.49 (392.5) | 20.71 (387.0) | 15.06 |
| `random` | `parity_threat_score` | 10 | -1.000 | 0W-0D-10L | 0.00 (0.0) | 57.99 (775.2) | 4.96 |
| `tactical_threat_score` | `parity_threat_score` | 10 | -1.000 | 0W-0D-10L | 24.40 (390.6) | 21.92 (384.2) | 12.66 |

### Extended 6×7 Randomized Openings (Alpha-Beta d=4, 20 2-ply openings/seat, full 4-way RR)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `line_score` | `parity_threat_score` | 20 | +0.150 | 9W-5D-6L | 20.56 (417.0) | 26.09 (424.1) | 24.19 |
| `line_score` | `positional_score` | 20 | -0.600 | 3W-2D-15L | 25.40 (444.0) | 22.19 (451.3) | 23.89 |
| `line_score` | `tactical_threat_score` | 20 | +0.650 | 15W-3D-2L | 27.97 (451.1) | 28.32 (428.8) | 22.43 |
| `parity_threat_score` | `line_score` | 20 | +0.050 | 9W-3D-8L | 26.57 (460.4) | 22.34 (428.5) | 23.60 |
| `parity_threat_score` | `positional_score` | 20 | -0.050 | 9W-1D-10L | 30.38 (509.4) | 28.14 (503.4) | 24.83 |
| `parity_threat_score` | `tactical_threat_score` | 20 | +0.650 | 16W-1D-3L | 30.25 (501.9) | 29.80 (464.5) | 25.91 |
| `positional_score` | `line_score` | 20 | +0.400 | 13W-2D-5L | 21.61 (428.2) | 19.94 (377.1) | 20.05 |
| `positional_score` | `parity_threat_score` | 20 | -0.150 | 6W-5D-9L | 25.25 (429.9) | 24.31 (401.8) | 24.12 |
| `positional_score` | `tactical_threat_score` | 20 | +0.650 | 16W-1D-3L | 24.41 (449.7) | 24.23 (399.2) | 21.25 |
| `tactical_threat_score` | `line_score` | 20 | +0.600 | 15W-2D-3L | 23.12 (396.5) | 18.64 (401.7) | 19.64 |
| `tactical_threat_score` | `parity_threat_score` | 20 | -0.400 | 5W-2D-13L | 26.61 (435.4) | 24.05 (417.4) | 24.80 |
| `tactical_threat_score` | `positional_score` | 20 | +0.150 | 9W-5D-6L | 27.87 (418.9) | 23.28 (433.6) | 21.34 |

### Alternate 5×6 `x_in_row=3` Randomized Openings (Alpha-Beta d=4, 15 2-ply openings/seat, full 4-way RR)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `line_score` | `parity_threat_score` | 15 | +1.000 | 15W-0D-0L | 4.72 (198.8) | 4.65 (177.6) | 0.92 |
| `line_score` | `positional_score` | 15 | +1.000 | 15W-0D-0L | 7.49 (196.3) | 6.04 (174.0) | 1.49 |
| `line_score` | `tactical_threat_score` | 15 | +1.000 | 15W-0D-0L | 6.16 (196.3) | 5.88 (170.9) | 1.27 |
| `parity_threat_score` | `line_score` | 15 | +1.000 | 15W-0D-0L | 4.51 (186.1) | 5.06 (175.7) | 0.94 |
| `parity_threat_score` | `positional_score` | 15 | +1.000 | 15W-0D-0L | 4.31 (186.1) | 4.73 (175.9) | 0.88 |
| `parity_threat_score` | `tactical_threat_score` | 15 | +1.000 | 15W-0D-0L | 4.33 (186.1) | 6.04 (172.5) | 0.94 |
| `positional_score` | `line_score` | 15 | +0.867 | 14W-0D-1L | 10.72 (225.5) | 8.06 (197.5) | 1.39 |
| `positional_score` | `parity_threat_score` | 15 | +0.600 | 12W-0D-3L | 9.16 (227.1) | 4.99 (193.0) | 1.06 |
| `positional_score` | `tactical_threat_score` | 15 | +0.600 | 12W-0D-3L | 8.91 (225.9) | 6.68 (184.1) | 1.42 |
| `tactical_threat_score` | `line_score` | 15 | +0.867 | 14W-0D-1L | 7.94 (189.7) | 4.18 (169.0) | 1.06 |
| `tactical_threat_score` | `parity_threat_score` | 15 | +0.867 | 14W-0D-1L | 6.47 (189.7) | 3.73 (168.8) | 1.00 |
| `tactical_threat_score` | `positional_score` | 15 | +0.867 | 14W-0D-1L | 6.28 (189.7) | 3.69 (170.3) | 0.92 |

### Per-Heuristic Aggregated Results

| Heuristic | Suite | Total W-D-L | Mean Return | Median ms / Move | Mean Nodes / Move |
| --- | --- | --- | ---: | ---: | ---: |
| `line_score` | `pilot_pairwise` | 20W-0D-20L | +0.000 | 23.79 ms | 459.1 |
| `positional_score` | `pilot_pairwise` | 20W-0D-20L | +0.000 | 22.43 ms | 411.3 |
| `tactical_threat_score` | `pilot_pairwise` | 20W-0D-20L | +0.000 | 30.89 ms | 442.0 |
| `line_score` | `c4_openings_d4` | 43W-17D-60L | -0.142 | 22.47 ms | 419.9 |
| `parity_threat_score` | `c4_openings_d4` | 62W-17D-41L | +0.175 | 26.94 ms | 452.5 |
| `positional_score` | `c4_openings_d4` | 66W-16D-38L | +0.233 | 24.15 ms | 449.4 |
| `tactical_threat_score` | `c4_openings_d4` | 37W-14D-69L | -0.267 | 26.66 ms | 423.9 |
| `line_score` | `c4_5x6_x3_d4` | 47W-0D-43L | +0.044 | 5.94 ms | 188.9 |
| `parity_threat_score` | `c4_5x6_x3_d4` | 49W-0D-41L | +0.089 | 4.42 ms | 183.0 |
| `positional_score` | `c4_5x6_x3_d4` | 39W-0D-51L | -0.133 | 7.21 ms | 199.8 |
| `tactical_threat_score` | `c4_5x6_x3_d4` | 45W-0D-45L | +0.000 | 6.55 ms | 182.8 |

## 4. Pig (`pig`)

### Pilot TOML Executions (18 configs, 10 episodes each)

| Config | Category | Player 0 | Player 1 | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `default-vs-fixed_hold.toml` | baselines | `default` | `fixed_hold` | -0.400 | 3W-0D-7L | 0.05 (28.6) | 0.35 (67.3) | 0.13 |
| `default-vs-progress.toml` | baselines | `default` | `progress` | -0.800 | 1W-0D-9L | 0.05 (29.3) | 0.32 (66.0) | 0.08 |
| `default-vs-win_probability.toml` | baselines | `default` | `win_probability` | -0.800 | 1W-0D-9L | 0.05 (29.3) | 0.31 (66.6) | 0.17 |
| `fixed_hold-vs-default.toml` | baselines | `fixed_hold` | `default` | +0.600 | 8W-0D-2L | 0.30 (66.7) | 0.05 (28.6) | 0.07 |
| `fixed_hold-vs-random.toml` | baselines | `fixed_hold` | `random` | +0.800 | 9W-0D-1L | 0.31 (65.9) | 0.00 (0.0) | 0.09 |
| `progress-vs-default.toml` | baselines | `progress` | `default` | +1.000 | 10W-0D-0L | 0.32 (65.6) | 0.05 (30.0) | 0.09 |
| `progress-vs-random.toml` | baselines | `progress` | `random` | +0.800 | 9W-0D-1L | 0.31 (65.9) | 0.00 (0.0) | 0.09 |
| `random-vs-fixed_hold.toml` | baselines | `random` | `fixed_hold` | -0.800 | 1W-0D-9L | 0.00 (0.0) | 0.31 (66.8) | 0.10 |
| `random-vs-progress.toml` | baselines | `random` | `progress` | -0.800 | 1W-0D-9L | 0.00 (0.0) | 0.31 (64.8) | 0.05 |
| `random-vs-win_probability.toml` | baselines | `random` | `win_probability` | -0.800 | 1W-0D-9L | 0.00 (0.0) | 0.32 (67.0) | 0.16 |
| `win_probability-vs-default.toml` | baselines | `win_probability` | `default` | +0.800 | 9W-0D-1L | 0.30 (63.7) | 0.05 (28.8) | 0.04 |
| `win_probability-vs-random.toml` | baselines | `win_probability` | `random` | +0.800 | 9W-0D-1L | 0.31 (66.6) | 0.00 (0.0) | 0.09 |
| `fixed_hold-vs-progress.toml` | pairwise | `fixed_hold` | `progress` | +0.200 | 6W-0D-4L | 0.31 (64.9) | 0.31 (65.6) | 0.08 |
| `fixed_hold-vs-win_probability.toml` | pairwise | `fixed_hold` | `win_probability` | +0.200 | 6W-0D-4L | 0.30 (65.0) | 0.30 (64.1) | 0.05 |
| `progress-vs-fixed_hold.toml` | pairwise | `progress` | `fixed_hold` | +0.000 | 5W-0D-5L | 0.33 (67.7) | 0.31 (67.6) | 0.13 |
| `progress-vs-win_probability.toml` | pairwise | `progress` | `win_probability` | +0.000 | 5W-0D-5L | 0.32 (67.2) | 0.38 (66.9) | 0.14 |
| `win_probability-vs-fixed_hold.toml` | pairwise | `win_probability` | `fixed_hold` | +0.200 | 6W-0D-4L | 0.32 (67.2) | 0.33 (66.5) | 0.17 |
| `win_probability-vs-progress.toml` | pairwise | `win_probability` | `progress` | -0.200 | 4W-0D-6L | 0.39 (66.4) | 0.51 (64.0) | 0.14 |

### P4 (`expected_turns`) Pilot Baselines (`winscore=30`, Expectiminimax d=3, 10 eps/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `default` | `expected_turns` | 10 | -0.800 | 1W-0D-9L | 0.05 (29.6) | 0.34 (66.4) | 0.08 |
| `expected_turns` | `default` | 10 | +0.800 | 9W-0D-1L | 0.35 (66.4) | 0.06 (29.2) | 0.10 |
| `expected_turns` | `random` | 10 | +1.000 | 10W-0D-0L | 0.34 (66.0) | 0.00 (0.0) | 0.10 |
| `random` | `expected_turns` | 10 | -0.600 | 2W-0D-8L | 0.00 (0.0) | 0.34 (65.9) | 0.05 |

### Extended `winscore=30` (Expectiminimax d=3, 100 eps/seat, full 4-way RR)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `expected_turns` | `fixed_hold` | 100 | -0.020 | 49W-0D-51L | 0.34 (66.8) | 0.35 (65.8) | 1.03 |
| `expected_turns` | `progress` | 100 | +0.060 | 53W-0D-47L | 0.34 (66.1) | 0.36 (66.2) | 1.12 |
| `expected_turns` | `win_probability` | 100 | +0.000 | 50W-0D-50L | 0.34 (67.1) | 0.35 (66.4) | 1.25 |
| `fixed_hold` | `expected_turns` | 100 | +0.180 | 59W-0D-41L | 0.35 (66.7) | 0.34 (66.5) | 1.34 |
| `fixed_hold` | `progress` | 100 | +0.080 | 54W-0D-46L | 0.30 (66.6) | 0.31 (66.1) | 0.97 |
| `fixed_hold` | `win_probability` | 100 | +0.080 | 54W-0D-46L | 0.31 (65.9) | 0.30 (65.4) | 1.09 |
| `progress` | `expected_turns` | 100 | +0.140 | 57W-0D-43L | 0.35 (66.0) | 0.34 (66.2) | 1.04 |
| `progress` | `fixed_hold` | 100 | +0.160 | 58W-0D-42L | 0.31 (66.2) | 0.31 (66.3) | 0.93 |
| `progress` | `win_probability` | 100 | +0.080 | 54W-0D-46L | 0.31 (66.6) | 0.30 (66.3) | 0.89 |
| `win_probability` | `expected_turns` | 100 | +0.180 | 59W-0D-41L | 0.35 (66.4) | 0.34 (66.5) | 1.07 |
| `win_probability` | `fixed_hold` | 100 | +0.080 | 54W-0D-46L | 0.30 (66.9) | 0.30 (66.5) | 1.07 |
| `win_probability` | `progress` | 100 | +0.160 | 58W-0D-42L | 0.30 (66.6) | 0.31 (66.8) | 1.06 |

### Extended `winscore=100` (Expectiminimax d=3, 50 eps/seat, full 4-way RR)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `expected_turns` | `fixed_hold` | 50 | +0.040 | 26W-0D-24L | 0.59 (70.6) | 0.60 (70.9) | 4.47 |
| `expected_turns` | `progress` | 50 | +0.200 | 30W-0D-20L | 0.59 (70.5) | 0.61 (71.0) | 4.25 |
| `expected_turns` | `win_probability` | 50 | +0.280 | 32W-0D-18L | 0.62 (70.4) | 0.63 (70.9) | 6.15 |
| `fixed_hold` | `expected_turns` | 50 | +0.040 | 26W-0D-24L | 0.59 (70.8) | 0.58 (70.6) | 3.93 |
| `fixed_hold` | `progress` | 50 | +0.120 | 28W-0D-22L | 0.53 (70.6) | 0.54 (70.8) | 3.99 |
| `fixed_hold` | `win_probability` | 50 | +0.000 | 25W-0D-25L | 0.58 (70.8) | 0.58 (70.7) | 6.41 |
| `progress` | `expected_turns` | 50 | -0.200 | 20W-0D-30L | 0.61 (71.0) | 0.59 (70.4) | 4.08 |
| `progress` | `fixed_hold` | 50 | -0.120 | 22W-0D-28L | 0.55 (70.9) | 0.54 (70.6) | 4.33 |
| `progress` | `win_probability` | 50 | -0.200 | 20W-0D-30L | 0.60 (70.9) | 0.59 (70.4) | 4.71 |
| `win_probability` | `expected_turns` | 50 | +0.160 | 29W-0D-21L | 0.60 (70.6) | 0.60 (70.9) | 5.67 |
| `win_probability` | `fixed_hold` | 50 | +0.200 | 30W-0D-20L | 0.58 (70.4) | 0.58 (71.0) | 6.22 |
| `win_probability` | `progress` | 50 | +0.480 | 37W-0D-13L | 0.59 (70.2) | 0.59 (71.3) | 4.38 |

### Variant `winscore=30, piglet=True` (Expectiminimax d=3, 50 eps/seat, full 4-way RR)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `expected_turns` | `fixed_hold` | 50 | +0.120 | 28W-0D-22L | 0.09 (19.8) | 0.09 (19.8) | 0.95 |
| `expected_turns` | `progress` | 50 | +0.000 | 25W-0D-25L | 0.09 (19.8) | 0.09 (19.8) | 0.77 |
| `expected_turns` | `win_probability` | 50 | +0.120 | 28W-0D-22L | 0.09 (19.8) | 0.09 (19.8) | 0.67 |
| `fixed_hold` | `expected_turns` | 50 | +0.080 | 27W-0D-23L | 0.09 (19.8) | 0.09 (19.8) | 0.79 |
| `fixed_hold` | `progress` | 50 | +0.040 | 26W-0D-24L | 0.09 (19.8) | 0.09 (19.8) | 0.75 |
| `fixed_hold` | `win_probability` | 50 | -0.240 | 19W-0D-31L | 0.09 (19.8) | 0.09 (19.7) | 0.86 |
| `progress` | `expected_turns` | 50 | +0.000 | 25W-0D-25L | 0.09 (19.8) | 0.09 (19.8) | 0.87 |
| `progress` | `fixed_hold` | 50 | -0.040 | 24W-0D-26L | 0.09 (19.8) | 0.09 (19.8) | 0.70 |
| `progress` | `win_probability` | 50 | +0.080 | 27W-0D-23L | 0.09 (19.7) | 0.09 (19.8) | 1.02 |
| `win_probability` | `expected_turns` | 50 | -0.200 | 20W-0D-30L | 0.09 (19.8) | 0.09 (19.7) | 0.74 |
| `win_probability` | `fixed_hold` | 50 | +0.440 | 36W-0D-14L | 0.09 (19.7) | 0.09 (19.9) | 1.03 |
| `win_probability` | `progress` | 50 | -0.040 | 24W-0D-26L | 0.09 (19.8) | 0.09 (19.8) | 0.91 |

### Per-Heuristic Aggregated Results

| Heuristic | Suite | Total W-D-L | Mean Return | Median ms / Move | Mean Nodes / Move |
| --- | --- | --- | ---: | ---: | ---: |
| `fixed_hold` | `pilot_pairwise` | 21W-0D-19L | +0.050 | 0.31 ms | 66.0 |
| `progress` | `pilot_pairwise` | 20W-0D-20L | +0.000 | 0.37 ms | 66.1 |
| `win_probability` | `pilot_pairwise` | 19W-0D-21L | -0.050 | 0.35 ms | 66.2 |
| `expected_turns` | `pig_w30_200` | 277W-0D-323L | -0.077 | 0.34 ms | 66.5 |
| `fixed_hold` | `pig_w30_200` | 306W-0D-294L | +0.020 | 0.32 ms | 66.3 |
| `progress` | `pig_w30_200` | 304W-0D-296L | +0.013 | 0.32 ms | 66.3 |
| `win_probability` | `pig_w30_200` | 313W-0D-287L | +0.043 | 0.32 ms | 66.3 |
| `expected_turns` | `pig_w100_100` | 163W-0D-137L | +0.087 | 0.60 ms | 70.6 |
| `fixed_hold` | `pig_w100_100` | 151W-0D-149L | +0.007 | 0.57 ms | 70.8 |
| `progress` | `pig_w100_100` | 117W-0D-183L | -0.220 | 0.58 ms | 71.0 |
| `win_probability` | `pig_w100_100` | 169W-0D-131L | +0.127 | 0.59 ms | 70.5 |
| `expected_turns` | `pig_w30_piglet` | 159W-0D-141L | +0.060 | 0.09 ms | 19.8 |
| `fixed_hold` | `pig_w30_piglet` | 134W-0D-166L | -0.107 | 0.09 ms | 19.8 |
| `progress` | `pig_w30_piglet` | 151W-0D-149L | +0.007 | 0.09 ms | 19.8 |
| `win_probability` | `pig_w30_piglet` | 156W-0D-144L | +0.040 | 0.09 ms | 19.8 |

## 5. Capture the Flag (`capture_the_flag`)

### Pilot TOML Executions (18 configs, 10 episodes each)

| Config | Category | Player 0 | Player 1 | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `carrier_interception-vs-default.toml` | baselines | `carrier_interception` | `default` | +0.400 | 4W-6D-0L | 1.51 (75.0) | 0.08 (25.0) | 1.14 |
| `carrier_interception-vs-random.toml` | baselines | `carrier_interception` | `random` | +0.400 | 4W-6D-0L | 1.63 (75.0) | 0.00 (0.0) | 1.41 |
| `default-vs-carrier_interception.toml` | baselines | `default` | `carrier_interception` | -0.400 | 0W-6D-4L | 0.08 (25.0) | 1.60 (75.0) | 1.47 |
| `default-vs-flag_possession.toml` | baselines | `default` | `flag_possession` | -1.000 | 0W-0D-10L | 0.08 (25.0) | 1.38 (75.0) | 0.66 |
| `default-vs-route_progress.toml` | baselines | `default` | `route_progress` | -1.000 | 0W-0D-10L | 0.08 (25.0) | 1.38 (75.0) | 0.93 |
| `flag_possession-vs-default.toml` | baselines | `flag_possession` | `default` | +1.000 | 10W-0D-0L | 1.40 (75.0) | 0.08 (25.0) | 0.75 |
| `flag_possession-vs-random.toml` | baselines | `flag_possession` | `random` | +0.800 | 8W-2D-0L | 1.37 (75.0) | 0.00 (0.0) | 0.82 |
| `random-vs-carrier_interception.toml` | baselines | `random` | `carrier_interception` | -0.500 | 0W-5D-5L | 0.00 (0.0) | 1.57 (75.0) | 1.21 |
| `random-vs-flag_possession.toml` | baselines | `random` | `flag_possession` | -1.000 | 0W-0D-10L | 0.00 (0.0) | 1.38 (75.0) | 0.68 |
| `random-vs-route_progress.toml` | baselines | `random` | `route_progress` | -0.900 | 0W-1D-9L | 0.00 (0.0) | 1.40 (75.0) | 0.78 |
| `route_progress-vs-default.toml` | baselines | `route_progress` | `default` | +1.000 | 10W-0D-0L | 1.37 (75.0) | 0.08 (25.0) | 0.65 |
| `route_progress-vs-random.toml` | baselines | `route_progress` | `random` | +0.900 | 9W-1D-0L | 1.38 (75.0) | 0.00 (0.0) | 0.82 |
| `carrier_interception-vs-flag_possession.toml` | pairwise | `carrier_interception` | `flag_possession` | +0.000 | 0W-10D-0L | 2.15 (75.0) | 2.09 (75.0) | 4.27 |
| `carrier_interception-vs-route_progress.toml` | pairwise | `carrier_interception` | `route_progress` | +0.000 | 0W-10D-0L | 2.16 (75.0) | 2.09 (75.0) | 4.29 |
| `flag_possession-vs-carrier_interception.toml` | pairwise | `flag_possession` | `carrier_interception` | +0.000 | 0W-10D-0L | 3.17 (75.0) | 2.91 (75.0) | 5.34 |
| `flag_possession-vs-route_progress.toml` | pairwise | `flag_possession` | `route_progress` | +0.000 | 0W-10D-0L | 2.26 (75.0) | 2.27 (75.0) | 4.75 |
| `route_progress-vs-carrier_interception.toml` | pairwise | `route_progress` | `carrier_interception` | +0.000 | 0W-10D-0L | 2.05 (75.0) | 2.47 (75.0) | 4.66 |
| `route_progress-vs-flag_possession.toml` | pairwise | `route_progress` | `flag_possession` | +0.000 | 0W-10D-0L | 2.73 (75.0) | 2.75 (75.0) | 4.88 |

### Extended 3×5 Obstacle Grid (Expectiminimax d=1, horizon=60, 20 eps/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `carrier_interception` | `flag_possession` | 20 | +0.000 | 0W-20D-0L | 1.69 (75.0) | 1.67 (75.0) | 6.16 |
| `carrier_interception` | `route_progress` | 20 | +0.000 | 0W-20D-0L | 1.73 (75.0) | 1.70 (75.0) | 6.70 |
| `flag_possession` | `carrier_interception` | 20 | +0.000 | 0W-20D-0L | 1.67 (75.0) | 1.71 (75.0) | 6.16 |
| `flag_possession` | `route_progress` | 20 | +0.000 | 0W-20D-0L | 1.72 (75.0) | 1.71 (75.0) | 6.64 |
| `route_progress` | `carrier_interception` | 20 | +0.000 | 0W-20D-0L | 1.72 (75.0) | 1.74 (75.0) | 6.86 |
| `route_progress` | `flag_possession` | 20 | +0.000 | 0W-20D-0L | 1.71 (75.0) | 1.70 (75.0) | 6.42 |

### Extended 3×5 Grid (Alpha-Beta d=2, horizon=50, 10 eps/seat)

| Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | P0 Med ms (Nodes) | P1 Med ms (Nodes) | Wall (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `carrier_interception` | `flag_possession` | 10 | +0.000 | 0W-10D-0L | 1.29 (44.7) | 0.73 (30.3) | 1.24 |
| `carrier_interception` | `route_progress` | 10 | +0.000 | 0W-10D-0L | 1.29 (44.7) | 0.73 (30.3) | 1.60 |
| `flag_possession` | `carrier_interception` | 10 | +0.000 | 0W-10D-0L | 1.29 (44.7) | 0.75 (30.3) | 1.60 |
| `flag_possession` | `route_progress` | 10 | +0.000 | 0W-10D-0L | 1.28 (44.7) | 0.75 (30.3) | 1.42 |
| `route_progress` | `carrier_interception` | 10 | +0.000 | 0W-10D-0L | 1.27 (44.7) | 0.74 (30.3) | 1.34 |
| `route_progress` | `flag_possession` | 10 | +0.000 | 0W-10D-0L | 1.27 (44.7) | 0.73 (30.3) | 1.32 |

### F4 (`path_defense`) Evaluation Suite (36 jobs, 620 games)

| Suite | Player 0 | Player 1 | Episodes | P0 Mean Return | P0 W-D-L | Mean Steps | P0 Med ms | P1 Med ms |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `1_pilot_3x5_baselines` | `default` | `path_defense` | 10 | -0.700 | 0W-3D-7L | 68.6 | 0.08 | 1.43 |
| `1_pilot_3x5_baselines` | `path_defense` | `default` | 10 | +0.800 | 8W-2D-0L | 65.8 | 1.46 | 0.08 |
| `1_pilot_3x5_baselines` | `path_defense` | `random` | 10 | +0.800 | 8W-2D-0L | 75.2 | 1.42 | 0.00 |
| `1_pilot_3x5_baselines` | `random` | `path_defense` | 10 | -0.700 | 0W-3D-7L | 67.6 | 0.00 | 1.44 |
| `1_pilot_3x5_sl2_em1` | `carrier_interception` | `path_defense` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.42 | 1.40 |
| `1_pilot_3x5_sl2_em1` | `flag_possession` | `path_defense` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.41 | 1.42 |
| `1_pilot_3x5_sl2_em1` | `path_defense` | `carrier_interception` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.42 | 1.43 |
| `1_pilot_3x5_sl2_em1` | `path_defense` | `flag_possession` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.41 | 1.39 |
| `1_pilot_3x5_sl2_em1` | `path_defense` | `route_progress` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.40 | 1.39 |
| `1_pilot_3x5_sl2_em1` | `route_progress` | `path_defense` | 10 | +0.000 | 0W-10D-0L | 100.0 | 1.40 | 1.41 |
| `2_5x7_open_sl1_em1` | `carrier_interception` | `path_defense` | 20 | -0.100 | 0W-18D-2L | 144.0 | 1.63 | 1.62 |
| `2_5x7_open_sl1_em1` | `flag_possession` | `path_defense` | 20 | +0.050 | 1W-19D-0L | 150.4 | 1.61 | 1.62 |
| `2_5x7_open_sl1_em1` | `path_defense` | `carrier_interception` | 20 | +0.200 | 4W-16D-0L | 131.5 | 1.62 | 1.63 |
| `2_5x7_open_sl1_em1` | `path_defense` | `flag_possession` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.62 | 1.60 |
| `2_5x7_open_sl1_em1` | `path_defense` | `route_progress` | 20 | -0.050 | 0W-19D-1L | 151.4 | 1.64 | 1.62 |
| `2_5x7_open_sl1_em1` | `route_progress` | `path_defense` | 20 | +0.100 | 2W-18D-0L | 143.8 | 1.61 | 1.62 |
| `3_5x7_obs_baselines` | `default` | `path_defense` | 10 | -1.000 | 0W-0D-10L | 66.6 | 0.08 | 1.66 |
| `3_5x7_obs_baselines` | `path_defense` | `default` | 10 | +1.000 | 10W-0D-0L | 79.6 | 1.65 | 0.08 |
| `3_5x7_obs_baselines` | `path_defense` | `random` | 10 | +1.000 | 10W-0D-0L | 76.8 | 1.67 | 0.00 |
| `3_5x7_obs_baselines` | `random` | `path_defense` | 10 | -1.000 | 0W-0D-10L | 74.4 | 0.00 | 1.66 |
| `3_5x7_obs_sl1_em1` | `carrier_interception` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.64 | 1.62 |
| `3_5x7_obs_sl1_em1` | `flag_possession` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.62 | 1.63 |
| `3_5x7_obs_sl1_em1` | `path_defense` | `carrier_interception` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.65 | 1.65 |
| `3_5x7_obs_sl1_em1` | `path_defense` | `flag_possession` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.63 | 1.61 |
| `3_5x7_obs_sl1_em1` | `path_defense` | `route_progress` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.63 | 1.61 |
| `3_5x7_obs_sl1_em1` | `route_progress` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 157.0 | 1.62 | 1.62 |
| `4_3x5_sl1_ab2` | `carrier_interception` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.11 | 0.63 |
| `4_3x5_sl1_ab2` | `flag_possession` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.09 | 0.63 |
| `4_3x5_sl1_ab2` | `path_defense` | `carrier_interception` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.09 | 0.63 |
| `4_3x5_sl1_ab2` | `path_defense` | `flag_possession` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.10 | 0.62 |
| `4_3x5_sl1_ab2` | `path_defense` | `route_progress` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.09 | 0.62 |
| `4_3x5_sl1_ab2` | `route_progress` | `path_defense` | 20 | +0.000 | 0W-20D-0L | 117.0 | 1.08 | 0.62 |
| `5_3x5_mcts_chance` | `flag_possession` | `path_defense` | 10 | +0.100 | 1W-9D-0L | 98.4 | 4.87 | 4.92 |
| `5_3x5_mcts_chance` | `path_defense` | `flag_possession` | 10 | -0.200 | 0W-8D-2L | 98.4 | 4.93 | 4.87 |
| `5_3x5_mcts_chance` | `path_defense` | `route_progress` | 10 | +0.000 | 1W-8D-1L | 91.6 | 4.99 | 4.91 |
| `5_3x5_mcts_chance` | `route_progress` | `path_defense` | 10 | -0.200 | 0W-8D-2L | 97.2 | 4.90 | 4.94 |

### Per-Heuristic Aggregated Results

| Heuristic | Suite | Total W-D-L | Mean Return | Median ms / Move | Mean Nodes / Move |
| --- | --- | --- | ---: | ---: | ---: |
| `carrier_interception` | `pilot_pairwise` | 0W-40D-0L | +0.000 | 2.42 ms | 75.0 |
| `flag_possession` | `pilot_pairwise` | 0W-40D-0L | +0.000 | 2.57 ms | 75.0 |
| `route_progress` | `pilot_pairwise` | 0W-40D-0L | +0.000 | 2.29 ms | 75.0 |
| `carrier_interception` | `ctf_obstacles_em_d1` | 0W-80D-0L | +0.000 | 1.72 ms | 75.0 |
| `flag_possession` | `ctf_obstacles_em_d1` | 0W-80D-0L | +0.000 | 1.69 ms | 75.0 |
| `route_progress` | `ctf_obstacles_em_d1` | 0W-80D-0L | +0.000 | 1.71 ms | 75.0 |
| `carrier_interception` | `ctf_3x5_ab_d2` | 0W-40D-0L | +0.000 | 1.02 ms | 37.5 |
| `flag_possession` | `ctf_3x5_ab_d2` | 0W-40D-0L | +0.000 | 1.01 ms | 37.5 |
| `route_progress` | `ctf_3x5_ab_d2` | 0W-40D-0L | +0.000 | 1.00 ms | 37.5 |

