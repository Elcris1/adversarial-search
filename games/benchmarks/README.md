# Heuristic benchmark configurations

These TOML files run directly with the existing OpenSpiel CLI. They implement the first equal-depth pilot described in the [benchmark plan](../../docs/heuristics/IMPLEMENTATION_AND_BENCHMARK_PLAN.md).

Each game has six head-to-head configurations (three heuristic pairings with both player assignments) and twelve baseline configurations (each heuristic versus the default utility and the Random agent, with both assignments). Each configuration runs ten episodes.

| Game | Search algorithm | Depth | Pilot game parameters |
| --- | --- | ---: | --- |
| Connect Four | Alpha-Beta | 4 | 6 rows, 7 columns |
| Pig | Expectiminimax | 3 | winscore 30 |
| Dots and Boxes | Expectiminimax | 3 | 2 by 2 |
| Hex | Alpha-Beta | 2 | 5 by 5 |
| Capture the Flag | Expectiminimax | 1 | 3 by 5, score limit 2, horizon 50 |

Dots and Boxes uses Expectiminimax because the game allows consecutive moves by the same player.

## Run one match

From the repository root (`is-openspiel`):

```bash
uv run is-openspiel games/benchmarks/connect_four/pairwise/line_score-vs-positional_score.toml
```

Override the episode count for a quick smoke test or a larger run:

```bash
uv run is-openspiel games/benchmarks/connect_four/pairwise/line_score-vs-positional_score.toml --episodes 1
```

## Run one game's pairwise tournament

```bash
for config in games/benchmarks/hex/pairwise/*.toml; do
  uv run is-openspiel "$config"
done
```

## Run the deterministic games

```bash
for game in connect_four dots_and_boxes hex; do
  for config in games/benchmarks/"$game"/pairwise/*.toml; do
    uv run is-openspiel "$config" || exit 1
  done
done
```

## Run all pairwise matches

After resolving the chance-node issue in Expectiminimax, run:

```bash
for config in games/benchmarks/*/pairwise/*.toml; do
  uv run is-openspiel "$config" || exit 1
done
```

Run baseline configurations by replacing `pairwise` with `baselines` in the same commands.

## Interpreting the pilot

Each candidate keeps its fixed agent seed when its seat changes. Search depth and game parameters match within each comparison. The default utility is selected by omitting the `utility` argument, while the Random opponent uses its own explicit seed.

The CLI reports mean returns separately for each player. Compare the selected heuristic's average across its two seat assignments. The environment samples chance independently of the agent seeds, so the configurations alone do not provide paired environmental randomness. The full benchmark plan covers recording seeds, individual games, timings, opening positions, multiple configurations and uncertainty.

Pig and Capture the Flag configurations require the existing Expectiminimax chance-node argument mismatch to be fixed in the search implementation. They are included so their benchmarks can run once that correction is made.
