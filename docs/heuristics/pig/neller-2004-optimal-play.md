# Pig — state winning probability

**Reference.** Neller, T. W., & Presser, C. G. M. (2004). Optimal Play of the Dice Game Pig. *The UMAP Journal*, 25(1), 25–47. [Publication record](https://cupola.gettysburg.edu/csfac/4/) · [Paper](https://cs.gettysburg.edu/~tneller/papers/pig.pdf#page=3).

**Evidence locator.** pp. 27–31, the optimal-play equations and value iteration. [2010 follow-up](https://cs.gettysburg.edu/~tneller/papers/umap10.pdf#page=2) restates the equations and reports the optimal first-player probability.

## P1 — Dynamic-programming win probability (published value function)

The paper computes the probability of eventual victory conditional on the acting player's banked score, the opponent's banked score and the acting player's unbanked turn total. The optimal value is the higher probability of winning by rolling or holding. A bust or hold switches turns, so its continuation uses the opponent's complementary probability.

Let \(V(i,j,k)\) be the current player's probability of winning, with banked scores \(i,j\), turn total \(k\) and winning score \(W\). For a standard six-sided die the Bellman equations are

\[
\begin{aligned}
 V(i,j,k) &= 1 && \text{if } i+k\ge W,\\
 V_{hold}(i,j,k) &= 1-V(j,i+k,0),\\
 V_{roll}(i,j,k) &= \frac{1-V(j,i,0)+\sum_{d=2}^{6}V(i,j,k+d)}6,\\
 V(i,j,k)&=\max(V_{hold},V_{roll}) && \text{otherwise.}
\end{aligned}
\]

The score-target condition represents the opportunity to bank a guaranteed win, even before the game itself becomes terminal. OpenSpiel therefore reserves utility ±1 for actual terminal wins and losses and scales nonterminal probabilities by 0.99.

### Implemented pseudocode

**Registry name:** `win_probability`. [Python implementation](../../../src/is_openspiel/utilityfns/pig.py).

```text
build_table(W, sides, piglet):
    initialize values V[i,j,k] = 0.5
    set V[i,j,W] = 1 for every banked-score pair
    repeat up to 1000 sweeps:
        copy turn-start values V[:,:,0] as previous
        for k = W-1 down to 0:
            for each pair of banked scores i,j (vectorized):
                if i+k >= W:
                    V[i,j,k] = 1
                else:
                    bust = 1 - previous[j,i]
                    roll = (bust + sum(V[i,j,min(W,k+d)]
                                      for each positive die outcome d)) / sides
                    hold = 1 - previous[j,i+k]
                    V[i,j,k] = max(roll,hold)
        stop if maximum change in turn-start values < 1e-10
    cache and return read-only V

win_probability(state, player_id):
    if terminal: return state.returns()[player_id]
    if pending roll: return bounded weighted mean of successor utilities
    parse turn total, both scores and current player
    p = V[acting_score, opponent_score, turn_total]
    score = 0.99 * (2*p - 1)
    return score if acting player == player_id else -score
```

The implementation uses a NumPy table and generalized die outcomes. In Piglet mode each non-bust die outcome contributes one point. The table cache is keyed by goal, die sides and Piglet mode. Computing the pending-roll expectation expands the outcome children through the immutable state wrapper, so the node statistics include those expansions. All nonterminal expected values are bounded inside ±1.

**Algorithm mapping.** Expectiminimax with this utility evaluates the state's winning probability from the requested player's perspective. Since the evaluator itself approximates an optimal unbounded continuation, deep search is not necessary in the idealized case.

**Limitations.** The dynamic program models the paper's unlimited-turn game. It does not include OpenSpiel's finite horizon, except when the supplied state or its immediate chance successors are terminal. Setup time and memory are cubic in the configured score target. The configured sweeps are capped at 1000, and a cached table avoids repeating setup for every leaf.

**Local validation.** For the standard 100-point game, the cached table gives a first-player win probability of 0.5305927253, matching the paper's rounded 53.06%. Building the table took roughly 1.1 seconds locally. Cross-checked symmetry, terminal score handling and chance weighting on random reachable states for goals 10, 30 and 100, a four-sided die, Piglet and a shortened horizon. Full tournament validation is pending.
