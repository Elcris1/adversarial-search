# Capture the Flag — objective-distance progression

**Reference.** Costa, V. de C., Seilert, A. T., Sotto, L. F. dal P., & Melo, V. V. de (2013). A Hyper-Heuristic Genetic Algorithm To Evolve a Commander For a Capture The Flag Game. *Proceedings of XII SBGames*, Computing Track, 65 ff. [Full paper](https://www.sbgames.org/sbgames2013/proceedings/comp/08-full-paper.pdf).

**Evidence locator.** Section III describes the flag-return objective. The map characteristics in Table I distinguish distance to the flag from distance to the scoring location.

## F1 — Phase-dependent route progress (transfer)

The paper considers travel distances involved in obtaining a flag and bringing it to the scoring area. It applies evolved decision rules to a multi-bot variant. Adapt these two strategic distances to a static utility using shortest paths through the OpenSpiel grid. Before pickup, the remaining route includes both travel to the enemy flag and travel back home. Once carrying, it includes only travel home. An additional possession term rewards picking up a flag, while a missing home flag reduces scoring readiness.

**Implementation.** [`route_progress`](../../../src/is_openspiel/utilityfns/capture_the_flag.py), registry `route_progress`. The initial grading entry `heuristic` delegates to this candidate pending comparative benchmarks.

```text
D = shortest path between the bases (BFS over the walkable grid)
P(d) = 1 / (1 + d / max(1, D)) if D is finite, else 0
for each player i:
    h = distance from i's position to i's base
    e = distance from i's position to the opponent's base
    if i carries the opponent's flag:
        ready = 1 if i's own flag is home else 0.5
        feature[i] = 0.25 + ready * P(h)
    else:
        feature[i] = P(e + D)
raw = (4 * (captures[i] - captures[opponent])
       + feature[i] - feature[opponent]) / score_limit
value = raw / (1 + abs(raw))
```

Distances are measured in moves, with infinity for an unreachable cell. The wall masks and bases are derived from the configured grid; BFS distances are cached per static layout. The score and carrier labels are read from OpenSpiel's public state representation, since the observation tensor excludes completed captures and does not disambiguate carriers at their flag's original position. Weight 4 prioritizes completed scores and the possession term distinguishes pickup. These coefficients are initial experimental choices.

The shared evaluation wrapper returns actual terminal returns before computing features. For each chance node, including pending joint actions and the actual random movement-order resolution, it recursively returns the probability-weighted value of successors, bounded to `[-1 + 1e-12, 1 - 1e-12]`. For the optional general-sum configuration, nonterminal static values use `(1 + value) / 2` since both loss and draw return zero. Horizon termination follows the engine's actual returns.

**Limitations and validation.** The published map distances and commander policy motivate this adaptation. The formula ignores instantaneous interception risk and does not guarantee a legal capture route when an opponent blocks the way. Compare obstacle detours, pickup, both flags being carried and return routes with the home flag absent.
