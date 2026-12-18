# Capture the Flag — event-based flag possession and defense

**Reference.** Jaderberg, M., et al. (2019). Human-level performance in 3D multiplayer games with population-based reinforcement learning. *Science*, 364, 859–865. [Paper](https://people.eecs.berkeley.edu/~russell/classes/cs294/f21/papers/Jaderberg-etal-2019-Science-Capture-The-Flag.pdf) · [Supplement/preprint](https://arxiv.org/abs/1807.01281).

**Evidence locator.** Figure 4 (published paper) describes the learning of internal rewards associated with pickup, tagging and an opponent's capture. The supplementary material, Sections 1.1 and 5.8, describe flag possession, tagging and shortest-path distance features.

## F2 — Possession and capture potential (transfer)

The authors learn rewards from gameplay events in Quake III Capture the Flag. Translate these events into an observable-state potential. Possession is valuable even while a capture is blocked by a missing home flag. In contrast to the route-centered F1 candidate, F2 gives larger relative weight to possession and only rewards return proximity when a score is currently possible.

**Implementation.** [`flag_possession`](../../../src/is_openspiel/utilityfns/capture_the_flag.py), registry `flag_possession`. It uses the wall-aware BFS distances and proximity function `P` defined in [F1](costa-2013-hyper-heuristic.md).

```text
for each player i:
    h = shortest path from i's position to i's base
    e = shortest path from i's position to opponent's base
    if i does not carry the enemy flag:
        feature[i] = 0.25 * P(e)
    else:
        feature[i] = 1 + (P(h) if i's own flag is home else 0)
raw = (6 * (captures[i] - captures[opponent])
       + feature[i] - feature[opponent]) / score_limit
value = raw / (1 + abs(raw))
```

Weights `6`, `1` and `0.25` are proposed experimental coefficients. This static potential transfers the paper's event-driven strategic objectives into the smaller game.

## F3 — Carrier exposure and interception (transfer)

The learned reward function also gives weight to tagging opponents, and the supplement describes the recovery of flags from tagged carriers. In OpenSpiel, only flag carriers can be tagged and only when they are inside the defending player's home territory. Penalize an existing carrier using a one-round interception opportunity for the defender. Compare the two players' exposure and route progress.

**Implementation.** [`carrier_interception`](../../../src/is_openspiel/utilityfns/capture_the_flag.py), registry `carrier_interception`. It reuses the [F1](costa-2013-hyper-heuristic.md) `feature` and grid-derived territory boundaries.

```text
exposure(carrier):
    if carrier does not hold the opponent's flag: return 0
    defender = opponent
    for each defender action d (N, E, S, W, stay):
        opportunities[d] = 0
        for each carrier action c (N, E, S, W, stay):
            for each initiative order (carrier first, defender first):
                resolve both positions in that order
                walls, edge or occupied target -> stay in place
                if carrier reaches own base with own flag home by moving:
                    continue  # capture occurs before tagging
                if carrier is in defender's territory AND
                   Manhattan distance between players = 1:
                    opportunities[d] += 1
    return max(opportunities) / 10
feature3[i] = feature_F1[i] - 1.5 * exposure(i)
raw = (4 * (captures[i] - captures[opponent])
       + feature3[i] - feature3[opponent]) / score_limit
value = raw / (1 + abs(raw))
```

Player A owns columns strictly below `cols // 2`; player B owns columns at least `(cols + 1) // 2`. The middle column is neutral on odd-width maps. All five actions are considered, including attempts blocked by walls or the other player. The denominator accounts for five carrier moves and the two equiprobable initiative orders. The defender's maximum is an estimate of pressure under an unknown uniformly distributed carrier action, prior to tag execution. When both players hold flags, the engine processes actual tag/respawn events sequentially, so this geometric exposure measure is an opportunity estimate rather than the probability of a completed tag. The empirical coefficient `1.5` allows exposure to outweigh pickup when the carrier is likely to be intercepted.

**Shared evaluation.** As in F1, terminal states use actual returns, chance nodes receive probability-weighted successor utilities clamped below terminal extremes, and general-sum static values are mapped to `(1 + value) / 2`. Score limits and grid dimensions come from the game configuration; horizon expiration is evaluated from the engine's returns.

**Limitations and validation.** The published environment has multiple agents, 3D navigation and learned rewards. These static formulas adapt its strategic signals to OpenSpiel and require comparative experiments. Test vulnerable and safe carriers, legal tagging range, simultaneous movement and conflicting flag objectives.
