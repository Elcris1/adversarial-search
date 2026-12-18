# Pig — practical policy-derived evaluations

**Reference.** Neller, T. W., & Presser, C. G. M. (2010). Practical Play of the Dice Game Pig. *The UMAP Journal*, 31(1), 5–19. [Author-hosted full paper](https://cs.gettysburg.edu/~tneller/papers/umap10.pdf).

**Evidence locator.** Hold-at-n policy comparison and Conclusions (pp. 10–11, 16–17), Keep Pace and End Race (pp. 14–15), Table 2 (p. 16).

## P2 — Fixed hold threshold (policy-derived)

A classic policy banks a turn when its total reaches 20 points, or sooner if banking secures the win. Neller and Presser examine the policy and report its performance against an optimal player. They find it maximizes expected turn yield, but a more informed policy wins more often.

Our evaluator adapts this policy by estimating the expected *capped eventual banked value* of the current turn. This is a leaf heuristic derived from the paper's policy, rather than a value function published in that paper.

### Implemented pseudocode

**Registry name:** `fixed_hold`. [Python implementation](../../../src/is_openspiel/utilityfns/pig.py).

```text
expected_bank(remaining, threshold, sides, piglet):
    initialize E[k] = k for k = 0 .. remaining
    for k = threshold-1 down to 0:
        E[k] = sum(E[min(remaining,k+d)] for each positive roll d) / sides
    return E

fixed_hold(state, player_id):
    if terminal: return state.returns()[player_id]
    if pending roll: return bounded weighted mean of successor utilities
    identify acting player
    i,j = acting player's and opponent's banked scores
    remaining = W-i
    threshold = clamp(20, 1, remaining)
    E = expected_bank(remaining, threshold, sides, piglet)
    v = 0.99 * (i + E[min(turn_total,remaining)] - j) / W
    return v if acting player == player_id else -v
```

The recurrence represents the positive outcomes while the omitted bust outcome contributes zero banked points. The expected-value table for each combination of remaining score, threshold and dice parameters is cached. Clipping the eventual bank at the score still needed prevents an overshooting roll from receiving an advantage beyond the goal.

## P3 — Adaptive score-gap threshold (policy-derived)

The more sophisticated policy adjusts the hold threshold in response to both players' banked scores. This uses the deficit relative to the opponent and whether either player approaches the winning score. The authors' best rounded variant uses parameters \(c=21\), \(d=8\) and \(e=29\) for a 100-point goal. They report the optimal policy's average winning probability against this policy as 0.504610 compared with 0.54 against hold-at-20. These are policy-comparison results, and do not establish this adapted evaluator's win rate.

The evaluator uses the same banking recurrence as P2 but derives its threshold from the paper's policy. For other goal scores the end-race boundary is scaled to 71% of the target; the base and score-gap factor are kept in dice-score units, with the threshold clipped to the remaining target.

### Implemented pseudocode

**Registry name:** `progress` (current grading entry point). [Python implementation](../../../src/is_openspiel/utilityfns/pig.py).

```text
progress(state, player_id):
    if terminal: return state.returns()[player_id]
    if pending roll: return bounded weighted mean of successor utilities
    identify acting player
    i,j = acting player's and opponent's banked scores
    remaining = W-i
    threshold = 21 + floor((j-i+4)/8)
    if max(i,j)*100 >= 71*W:
        threshold = remaining
    threshold = clamp(threshold, 1, remaining)
    E = expected_bank(remaining, threshold, sides, piglet)
    v = 0.99 * (i + E[min(turn_total,remaining)] - j) / W
    return v if acting player == player_id else -v
```

The rounding rule resolves halfway cases toward the greater integer, including for negative score deficits. Both P2 and P3 preserve the score perspective when a bust or hold changes the turn. For pending rolls the evaluator uses a weighted outcome expectation, clamped within ±1 even if all outcomes are terminal wins/losses. The chance-child evaluations increment the search wrapper's expansion counter.

**Algorithm mapping.** Expectiminimax is the natural comparison algorithm for the stochastic game. The grading entry point selects the inexpensive adaptive evaluator provisionally, pending the benchmark.

**Limitations.** Expected banked points are a proxy for winning probability and do not model future turns or remaining game horizon. The scaled end-race boundary and the use of expected banked progress are local adaptations. The 2010 policy's reported win rates are not validation of these static functions.

**Local validation.** All three Pig utilities were checked at 2,291 reachable states across 30 randomized full games (goals 10/30/100, four-sided die, Piglet and shortened horizon). Both viewpoints, chance expectation, immutability and terminal ordering passed. The P2 bank recurrence was checked at and immediately below hold-at-20. Tournament comparison remains pending.
