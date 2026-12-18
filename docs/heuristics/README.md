# Heuristic literature research index

This index contains 15 distinct candidate methods grouped into paper reports. The research workflow is in [WORKFLOW.md](WORKFLOW.md). Papers were identified through web searches and checked against publisher or author-hosted records. Some candidates adapt published policies, solver rules or reward signals into static evaluation functions. The reports label those adaptations.

| Game | Candidate | Registry name | Paper report |
| --- | --- | --- | --- |
| Connect Four | C1 Line-pattern | `line_score` | [Kang et al. 2019](connect_four/kang-2019-different-heuristics.md) |
| Connect Four | C2 Positional weights | `positional_score` | [Kang et al. 2019](connect_four/kang-2019-different-heuristics.md) |
| Connect Four | C3 Threat availability | `tactical_threat_score` | [Zuckerman et al. 2007](connect_four/zuckerman-2007-adversarial-environment.md) |
| Connect Four | C4 Odd/even threat parity | `parity_threat_score` | [Allis 1988](connect_four/allis-1988-knowledge-based-connect-four.md) |
| Pig | P1 Win probability | `win_probability` | [Neller & Presser 2004](pig/neller-2004-optimal-play.md) |
| Pig | P2 Fixed hold proxy | `fixed_hold` | [Neller & Presser 2010](pig/neller-2010-practical-play.md) |
| Pig | P3 Adaptive hold proxy | `progress` | [Neller & Presser 2010](pig/neller-2010-practical-play.md) |
| Pig | P4 Solitaire expected turns | `expected_turns` | [Haigh & Roters 2000](pig/haigh-2000-optimal-strategy.md) |
| Dots and Boxes | D1 Immediate captures | `heuristic` | [Barker & Korf 2012](dots_and_boxes/barker-2012-solving.md) |
| Dots and Boxes | D2 Chain control | `chain_control` | [Barker & Korf 2012](dots_and_boxes/barker-2012-solving.md) |
| Dots and Boxes | D3 Endgame value | `endgame_value` | [Allcock 2021](dots_and_boxes/allcock-2021-endgames.md) |
| Hex | H1 Shortest path | `heuristic` | [Anshelevich 2002](hex/anshelevich-2002-hierarchical.md) |
| Hex | H2 Effective resistance | `electrical_resistance` | [Anshelevich 2002](hex/anshelevich-2002-hierarchical.md) |
| Hex | H3 Two-distance | `two_distance` | [Liu et al. 2025](hex/liu-2025-faster-evaluation.md) |
| Capture the Flag | F1 Route progress | `route_progress` | [Costa et al. 2013](capture_the_flag/costa-2013-hyper-heuristic.md) |
| Capture the Flag | F2 Possession potential | `flag_possession` | [Jaderberg et al. 2019](capture_the_flag/jaderberg-2019-human-level.md) |
| Capture the Flag | F3 Carrier exposure | `carrier_interception` | [Jaderberg et al. 2019](capture_the_flag/jaderberg-2019-human-level.md) |
| Capture the Flag | F4 Reach-avoid path defense | `path_defense` | [Chen et al. 2017](capture_the_flag/chen-2017-path-defense.md) |

## Implementation and benchmarking

See [implementation and benchmark plan](IMPLEMENTATION_AND_BENCHMARK_PLAN.md).

## Suggested next step

All 15 candidates have been implemented and registered. The assignment grading entry points provisionally select C1, P3, D1, H1 and F1. See the individual paper reports for local correctness checks. Resolve the search correctness gates in the implementation and benchmark plan, then run paired tournaments at equal search depth. Prioritize Hex and Capture the Flag for further tuning, as they have the largest heuristic marks. No experimental ranking is established yet.
