# Pig — minimum expected turns to target

**Reference.** Haigh, J., & Roters, M. (2000). Optimal strategy in a dice game. *Journal of Applied Probability*, 37(4), 1110–1116. [Publication record](https://doi.org/10.1239/jap/1014843089). Predecessor: Roters, M. (1998). Optimal stopping in a dice game. *Journal of Applied Probability*, 35(1), 229–235.

**Evidence locator & source access.** The Cambridge Core full PDF is paywalled. Bibliographic metadata, the solitaire Markov decision process (MDP) formulation, and benchmark figures (\(T(100,0) \approx 12.545\) optimal turns versus \(\approx 12.637\) for hold-at-20) were verified via the publisher record, secondary literature (*Asia Pacific Mathematics Newsletter*), and direct numerical computation (\(T(100,0) = 12.545232352\)).

## P4 — Solitaire minimum expected turns (published MDP + local race adaptation)

Haigh and Roters (2000) formulate solitaire Pig as a finite-state MDP that minimizes the expected number of turns needed to reach a target score \(W\). Let \(T(r, k)\) denote the minimum expected number of turns (including the current turn) to reach the target when \(r = W - i\) points remain and \(k\) unbanked points are held on the current turn. For a standard six-sided die, the Bellman optimality equations are

\[
\begin{aligned}
 T(0, 0) &= 0, \\
 T(r, k) &= 1 && \text{if } k \ge r, \\
 T_{\text{hold}}(r, k) &= 1 + T(r - k, 0) && \text{for } 0 < k < r, \\
 T_{\text{roll}}(r, k) &= \frac{1 + T(r, 0) + \sum_{d=2}^{6} T(r, \min(r, k + d))}{6} && \text{for } 0 \le k < r, \\
 T(r, 0) &= T_{\text{roll}}(r, 0), \\
 T(r, k) &= \min(T_{\text{hold}}(r, k), T_{\text{roll}}(r, k)) && \text{for } 0 < k < r.
\end{aligned}
\]

Because \(T(r, 0)\) depends only on \(T(r', 0)\) for strictly smaller \(r' < r\), each remaining-score level \(r = 1, \dots, W\) can be solved independently by exact policy iteration: for any fixed roll/hold policy at level \(r\), every \(T(r, k)\) is affine in \(x = T(r, 0)\), written \(T(r, k) = a_k + b_k x\), giving \(x = a_0 / (1 - b_0)\) in closed form.

**Local two-player race adaptation.** The paper studies solitaire Pig (one player minimizing turns to \(W\)). To score two-player states in \((-1, 1)\), this implementation applies two local adaptations:
1. A \(-0.5\) turn-start tempo offset for the acting player (\(t_{\text{own}} = T(r_{\text{own}}, k) - 0.5\)) against the waiting opponent's turn-start expectation (\(t_{\text{opp}} = T(r_{\text{opp}}, 0)\)), capturing the first-mover advantage of already being on turn.
2. A normalized race comparison \(0.99 \cdot (t_{\text{opp}} - t_{\text{own}}) / (t_{\text{opp}} + t_{\text{own}})\), reserving \(\pm 1\) for true terminal states and assigning \(0.99\) whenever \(k \ge r_{\text{own}}\) (an immediately bankable win).

### Implemented pseudocode

**Registry name:** `expected_turns`. [Python implementation](../../../src/is_openspiel/utilityfns/pig.py).

```text
build_table(W, sides, piglet):
    require sides >= 2
    outcomes = [1]*(sides - 1) if piglet else [2..sides]
    t0 = [0.0] * (W + 1)
    table = [(0.0,)]
    for r = 1 to W:
        roll_policy = [True] + [False] * (r - 1)   # roll at k=0, hold for k>=1
        repeat up to 100 iterations:
            set a[r] = 1.0, b[r] = 0.0
            for k = r - 1 down to 0:
                if roll_policy[k]:
                    a[k] = (1 + sum(a[min(r, k + d)] for d in outcomes)) / sides
                    b[k] = (1 + sum(b[min(r, k + d)] for d in outcomes)) / sides
                else:
                    a[k] = 1 + t0[r - k]
                    b[k] = 0.0
            x = a[0] / (1 - b[0])
            vals[k] = a[k] + b[k] * x  for k = 0..r
            for k = 1 to r - 1:
                roll_val = (1 + x + sum(vals[min(r, k + d)] for d in outcomes)) / sides
                hold_val = 1 + t0[r - k]
                roll_policy[k] = (roll_val < hold_val - 1e-12)
            stop if roll_policy did not change
        t0[r] = x
        table.append(tuple(vals))
    cache and return table

expected_turns(state, player_id):
    if terminal: return state.returns()[player_id]
    if pending roll: return bounded weighted mean of successor utilities
    parse turn total k, both banked scores, and acting player
    r_own = W - acting_score, r_opp = W - opponent_score
    if k >= r_own:
        score = 0.99
    else:
        t_own = table[r_own][k] - 0.5
        t_opp = table[r_opp][0]
        score = 0.99 * (t_opp - t_own) / (t_opp + t_own)
    return score if acting player == player_id else -score
```

Initializing `roll_policy` to roll only at \(k = 0\) and hold for \(k \ge 1\) guarantees \(1 - b_0 \ge 1 / \text{sides}\) on the first sweep and avoids IEEE 754 float64 underflow of \(1 - b_0\) on long-horizon Piglet configurations (e.g., `sides=2, goal=100`). The \(10^{-12}\) tie-breaking tolerance prevents 2-cycle policy oscillation on tied Piglet states. Table construction is \(O(W^2 \cdot \text{sides})\) in time and \(O(W^2)\) in memory—an order of magnitude lighter than P1's \(O(W^3)\) two-player table—and is cached via `lru_cache(maxsize=4)`.

**Algorithm mapping.** Expectiminimax with `expected_turns` evaluates leaves by comparing each player's optimal solitaire completion time, rewarding actions that reduce expected remaining turns while penalizing busts. Pending rolls are resolved by exact probability-weighted expectation over chance successors.

**Limitations.** Because \(T(r, k)\) models an uncontested solitaire race, it ignores opponent-dependent endgame risk taking (such as rolling aggressively when far behind near \(W\), which P1 and P3 capture). Like P1, it solves the unlimited-turn MDP and does not account for OpenSpiel's finite turn horizon except at terminal states and their immediate chance predecessors.

**Local validation.** For standard 100-point Pig (`diceoutcomes=6, piglet=False`), `_expected_turns_table(100, 6, False)[100][0]` equals `12.545232352`, matching the published \(12.545\) benchmark, and builds in ~15 ms locally. Verified convergence and \(T(r, k) \ge 1.0\) across `piglet=True` with `sides` in `{2, 4, 6, 8}` (`T(100,0) = 200.0`, `79.012346`, `49.766400`, `36.378567`), registry lookup (`expected_turns`), antisymmetry, strict \((-1, 1)\) bounds, chance nodes, overshoot (`turn_total >= winscore`), and terminal returns across 150 random games. Full tournament validation is pending.
