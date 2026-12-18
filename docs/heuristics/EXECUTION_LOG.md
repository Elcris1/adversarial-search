# Heuristic Benchmark Execution Log (Hex & Dots and Boxes)

- **Branch:** `feature/heuristics` (base commit `8b2b43f`, search fixes from `0eb6a24`)
- **Environment:** Python 3.14.6, OpenSpiel (`pyspiel`), macOS arm64
- **Selected Heuristics:**
  - **Hex (`hex:heuristic`):** `two_distance` (H3; H1 retained as `shortest_path`, H2 as `electrical_resistance`)
  - **Dots and Boxes (`dots_and_boxes:heuristic`):** `chain_control` (D2; D1 retained as `capturable_boxes`, D3 as `endgame_value`)

*(Note: In the execution tables below, `heuristic` refers to the original provisional entry point before selection — H1 `shortest_path` for Hex and D1 `capturable_boxes` for Dots and Boxes.)*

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

