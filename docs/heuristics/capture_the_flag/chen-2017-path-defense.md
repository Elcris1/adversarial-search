# Capture the Flag — reach-avoid path defense and pursuit

**Reference.** Chen, M., Zhou, Z., & Tomlin, C. J. (2017). Multiplayer Reach-Avoid Games via Pairwise Outcomes. *IEEE Transactions on Automatic Control*, 62(3), 1451–1457. [DOI](https://doi.org/10.1109/TAC.2016.2577619) · [Author's copy](https://arxiv.org/abs/1611.00450).

**Companion reference.** Huang, H., Ding, J., Zhang, W., & Tomlin, C. J. (2015). Automation-Assisted Capture-the-Flag: A Differential Game Approach. *IEEE Transactions on Control Systems Technology*, 23(3), 1014–1028. [DOI](https://doi.org/10.1109/TCST.2014.2360502).

**Evidence locator.** Section IV ("The Path Defense Game" and "The Path Defense Solution to the Reach-Avoid Game"), Definitions 3–4 and Lemmas 1–2 (equal-speed obstacle-aware time-to-reach comparison along a defending boundary path).

## F4 — Reach-avoid path defense and pursuit (transfer / adaptation)

**Published technique.** Chen, Zhou, and Tomlin approximate high-dimensional Hamilton–Jacobi–Isaacs reach-avoid games (motivated by Capture the Flag on 2D domains with obstacles) via *Path Defense*: enclosing the target or escape boundary with a defending path $\bar{\mathcal{P}}$ and comparing the defender's and attacker's obstacle-aware minimum travel times to the critical point on $\bar{\mathcal{P}}$ (Lemmas 1–2).

**Local adaptation.** On OpenSpiel's discrete grid, 2D Eikonal travel times become wall-aware BFS distances (`_distances`), and the natural defending path $\mathcal{B}_d$ is the set of walkable cells inside defender $d$'s home territory adjacent to non-home cells (where a carrier escapes tagging). Because OpenSpiel tags occur at Manhattan distance 1 inside home territory, the defender's time margin at exit cell $b \in \mathcal{B}_d$ is $d_{\text{BFS}}(x_c, b) - (d_{\text{BFS}}(x_d, b) - 1)$, and the worst-case exit margin mirrors the minimax critical-point test. Combining this smooth border-control score with direct wall-aware pursuit proximity `1 / (1 + d_BFS(x_d, x_c))`—scaled by `0.45` so it never outweighs picking up an unguarded flag—gives both a multi-step pursuit gradient to intercept opposing carriers and a smooth evasion gradient for our own carrier.

**Implementation.** [`path_defense`](../../../src/is_openspiel/utilityfns/capture_the_flag.py), registry `path_defense`.

```text
border(defender) = walkable cells in defender's territory adjacent to a non-home cell
defense(defender):
    if opponent does not carry defender's flag or is outside defender's territory:
        return 0
    pursuit = 1 / (1 + bfs_dist(defender_pos, carrier_pos))
    worst_margin = min(bfs_dist(carrier_pos, b) - (bfs_dist(defender_pos, b) - 1)
                       for b in border(defender) reachable by carrier)
    border_control = 0.5 * (1 + worst_margin / (1 + abs(worst_margin)))
    return 0.45 * (0.6 * pursuit + 0.4 * border_control)

feature4[i] = feature_F1[i] + defense(i)
raw = (4 * (captures[i] - captures[opponent])
       + feature4[i] - feature4[opponent]) / score_limit
value = raw / (1 + abs(raw))
```

**Shared evaluation.** Uses the same terminal handling, probability-weighted chance-node recursion, and optional `zero_sum=False` mapping as F1–F3. Both `_border_cells` and `_distances` are cached per static grid layout.

**Limitations.** The continuous differential game assumes simultaneous continuous motion without discrete random movement-order ties, and the scaling weights (`0.45`, `0.6`, `0.4`) are local experimental choices. Validate head-to-head against F1, F2, F3, Default, and Random across open and obstacle maps.
