# Heuristic implementation and benchmark plan

This plan applies to the OpenSpiel assignment and the [research candidates](README.md). Work through game-specific implementations sequentially. The deliverable is five grading-compatible entry points plus independently selectable research alternatives.

## Implementation contract

- Keep each game's Python implementation in its existing module under `src/is_openspiel/utilityfns/`. Keep its formula or pseudocode immediately beside the candidate in the relevant paper report. Link the report to the function and registry name.
- All candidate functions must accept `(state: StateNode, player_id: int) -> float`. Register each alternative under a descriptive name with the existing decorator. Keep the required grading entry as the initial baseline or a thin wrapper around the selected candidate.
- Evaluate real terminal states first using `state.returns()[player_id]`. Return a finite score strictly between -1 and 1 for nonterminal states; for unbounded raw features, use a monotonic transform such as `raw / (1 + abs(raw))`. Exact probability estimates must also reserve the extremes.
- Reuse the game's existing parsing helpers. Derive dimensions, target scores and grid layout from state parameters. Never mutate the state or cached data. Use the actual turn owner when the feature depends on tempo; evaluate chance outcomes according to their probabilities where needed. Keep feature weights documented.
- Implement separately testable candidate functions and avoid copying shared calculations inside one game. No changes to the grading-replaced framework files (`base/`, engine, registries, CLI).
- Check locally that each function handles both perspectives, changed parameters, terminal win and loss, finite scores, and the tactical situations described in its report.

## Benchmark architecture

Create a separate benchmark driver under `benchmarks/` in this repository in the later benchmarking phase. Use the existing game loading, `StateNode` wrappers, agent classes and utility registry. Pass each candidate as the agent constructor's `utility`; instantiate fresh agents for each game, with explicit seeds. Use `wrap_state(state, player)` for simultaneous positions and collect every player's action before applying a joint action. Sample explicit chance by a seeded RNG. Keep benchmark code outside the grading-replaced modules.

Collect statistics in a wrapper or driver, using `NodeStats.total` on each root after an agent decision and a timed callable around the utility for evaluation count and duration. Record per-player decisions, rather than combined simultaneous timing. Measure wall and CPU time, and record game length and final returns. Separate setup/table construction costs from per-leaf measurements. Some utilities (such as the Pig chance-state evaluators) may expand successors internally. Count the resulting utility expansions separately if possible by recording the change in root statistics during each utility call, alongside the total expansions.

### Search correctness gates

The supplied/current Alpha-Beta implementation alternates max/min recursively; Dots and Boxes can grant consecutive turns. Before using it for that benchmark, verify the search against Expectiminimax or exhaustive small-board search and correct turn handling in an independent search-agent task if necessary. Use Expectiminimax as the correctness comparator for Pig and Capture the Flag after fixing a verified existing defect in `agents/expectiminimax.py`: the chance dispatcher passes `(state, is_max)` to `__handle_chance_state`, whose signature accepts only `state`. This raises a TypeError when search reaches a chance node. Add a chance-node smoke check before starting the tournaments. Check legal actions, terminal evaluations, root preservation, and consistency of Minimax and Alpha-Beta on deterministic states. A failing search gate invalidates heuristic strength measurements.

| Game | Registry entry | Candidate IDs | Primary comparison | Configurations (proposed) |
| --- | --- | --- | --- | --- |
| Connect Four | line_score | C1, C2, C3 | Alpha-Beta | 4x4 and default board; depths 3, 4, 5 |
| Pig | progress | P1, P2, P3 | Expectiminimax | winscore 30, 50, 100; depths 2, 3, 4 |
| Dots and Boxes | heuristic | D1, D2, D3 | Expectiminimax until Alpha-Beta turn handling is verified | 2x2 and 3x3; depths 3, 4, 5 |
| Hex | heuristic | H1, H2, H3 | Alpha-Beta | 4x4, 5x5, 7x7; depths 2, 3, 4 |
| Capture the Flag | heuristic | F1, F2, F3 | Expectiminimax | multiple valid grids, score limits and horizons; depths 1, 2, 3 |

The installed OpenSpiel game definitions accept `rows`/`columns` for Connect Four, `num_rows`/`num_cols` for Dots and Boxes and Hex, and `winscore` for Pig. Capture the Flag accepts `grid`, `score_limit` and `horizon`; a validated small test configuration is grid `a...b\n.....\n.....`, score limit 2 and horizon 50. The default CTF grid is larger. Include a wall-containing map after checking that both bases are accessible. Larger configurations may need reduced depth to remain practical.

## Experiment stages

1. **Smoke test.** Evaluate initial, random reachable and terminal positions of each variant. Run one match per pairing and record failures. Include a random baseline and the framework default utility.
2. **Equal depth.** Compare all three candidates pairwise using the same search settings, plus each against the default and random baselines. Swap seats for every seed, ensuring that the same candidate plays both sides. For deterministic games with repeated opening sequences, use reproducible legal opening positions sampled before the match, as well as initial-state games.
3. **Equal compute.** Compare candidates near the same wall-time budget using a preselected depth per candidate from a calibration run. Keep calibration separate from evaluation. If adding a hard time limit, implement it consistently without changing decision behavior mid-search.
4. **Robustness.** Repeat on held-out board configurations and starting positions. Include game-specific cases (open threats, risky turn totals, capture chains, alternate Hex paths, obstructed return routes and threatened carriers).
5. **Selection.** Choose the highest-performing feasible candidate for the required grading entry point. Consider uncertainty and cost when results are close. Use holdout results once for final reporting; tune on calibration cases.

Start with 2 paired seeds per pairing for smoke checks, then 10 paired seeds per configuration/depth for a pilot and expand only close or noisy matchups to 50 paired seeds. Run jobs sequentially by default. Give each run an explicit wall-time budget and preserve completed results.

## Results layout

Keep the future raw output in `benchmarks/results/<run-id>/games.csv` with run metadata in `config.json`. Suggested per-game fields:

```text
game,game_args,algorithm,depth,seed,opening_seed,seat0_utility,seat1_utility,
return0,return1,decision_count0,decision_count1,nodes0,nodes1,
eval_calls0,eval_calls1,eval_ms0,eval_ms1,wall_ms0,wall_ms1,cpu_ms0,cpu_ms1
```

Generate a summary table per game in `docs/heuristics/<game>/BENCHMARK.md` including wins, draws, losses, mean game return, paired uncertainty, median/p95 decision latency, mean evaluation time, expanded nodes and any timeout/invalid action counts. Record repository revision and environment versions. Rank only valid runs and link raw results.

## Completion gates

- Every research candidate has runnable Python, a registry name and matching pseudocode/formula in its paper report.
- Each required assignment entry resolves from the registry.
- All selected utilities satisfy terminal ordering, variable configuration and player-perspective requirements.
- No heuristic selection is called experimentally validated until the paired results and timing data are available.
