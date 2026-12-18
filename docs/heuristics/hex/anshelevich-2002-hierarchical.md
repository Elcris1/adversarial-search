# Hex — shortest paths and electrical resistance

**Reference.** Anshelevich, V. V. (2002). A hierarchical approach to computer Hex. *Artificial Intelligence*, 134, 101–120. [DOI](https://doi.org/10.1016/S0004-3702(01)00154-0) · [Author-hosted full paper](https://vanshel.com/Hexy/Publications/VAnshelevich-ARTINT.pdf).

**Evidence locator.** Section 5 (pp. 109–111) defines the resistance of each cell and the sum of endpoint resistances for a physical link. It discusses graph shortest paths as an alternative metric and specifies evaluation as the logarithm of the ratio of two boundary distances, particularly total effective electrical resistance.

## H1 — Minimum connection cost (published alternative)

The paper discusses using the graph shortest-path distance between the target edges as a measure of connection progress. The following implementation uses a cell-cost version: friendly cells cost zero, empty cells cost one, and opposing cells are excluded. This counts missing stones rather than charging for both endpoints of each link, and thus is our practical adaptation of the paper's alternative.

### Implemented pseudocode

**Registry name:** `heuristic` (current grading entry point). [Python implementation](../../../src/is_openspiel/utilityfns/hex.py).

```text
connection_graph(board, player):
    discard enemy cells; remaining vertices have cost 0 (own stone) or 1 (empty)
    add virtual source and target of cost 0, each connected to its passable goal-edge cells
    connect physical Hex neighbours within the board
    return graph

shortest(graph):
    dist[source] = 0; queue = deque(source)
    while queue has vertices:
        v = pop_left(queue)
        for u in neighbours(v):
            candidate = dist[v] + cost[u]
            if candidate improves dist[u]:
                dist[u] = candidate
                push_left(u) if cost[u] == 0 else push_right(u)
    return dist[target], or board_cells + 2 if unreachable

heuristic(state, player):
    if terminal: return state.returns()[player]
    own = shortest(connection_graph(board, player))
    enemy = shortest(connection_graph(board, opponent))
    raw = enemy - own
    return raw / (1 + abs(raw))
```

This comparison accounts for the direction of each player's actual goal edges. Geometry is cached by dimensions, and each connection graph is built independently.

## H2 — Effective electrical resistance (adaptation of direct evaluation)

Section 5 represents each player's position as an electrical network. Cells have resistance zero for own stones, one for empty cells, and infinity for opposing stones; the resistance between adjacent cells is the sum of their individual resistances. The evaluation uses a ratio of effective boundary-to-boundary resistances. The implementation uses the physical adjacency network, without the paper's extra virtual-connection links. It contracts zero-resistance components before solving Kirchhoff's linear system and preserves their parallel connections.

### Implemented pseudocode

**Registry name:** `electrical_resistance`. [Python implementation](../../../src/is_openspiel/utilityfns/hex.py).

```text
resistance(graph):
    limit = 2 * graph.target_id + 2
    contract all connected cost-zero vertices, including virtual edge vertices
    if source and target contracted together: return 1 / limit
    for each original undirected edge u-v crossing contracted components a-b:
        conductance[a,b] += 1 / (cost[u] + cost[v])
    restrict network to the source component
    if target absent: return limit
    fix source voltage = 1 and target voltage = 0
    solve sum(g[i,j] * (V[i] - V[j])) = 0 for each interior vertex i
    power = sum(g[i,j] * (V[i] - V[j])^2 for all undirected links)
    return clamp(1 / max(power, 1 / limit), 1 / limit, limit)

electrical_resistance(state, player):
    if terminal: return state.returns()[player]
    own = resistance(connection_graph(board, player))
    enemy = resistance(connection_graph(board, opponent))
    raw = log(enemy) - log(own)
    return raw / (1 + abs(raw))
```

With a unit applied voltage, dissipated power equals conductance, so this also provides a numerically convenient way to compute the reciprocal resistance. We orient the log ratio so that a lower own resistance gives a positive evaluation. The scale limits and bounded transformation are local numerical choices that preserve terminal priority.

**Mapping.** Use the parsed board, six-neighbour geometry and each player's goal edges. Alpha-Beta.

**Limitations and validation.** H1 ignores alternative routes; H2 incorporates all physical routes but omits the paper's hierarchy of virtual connections and is more expensive. Neither method proves a win unless the game state is actually terminal. Compare win rate and time at equal search depth and approximately equal compute. Test rectangular boards, single paths versus redundant paths, and blocked or won positions.

**Local validation.** All three Hex utilities passed 1,810 reachable-state checks from 105 randomly played complete games, including rectangular boards, several square sizes, swap-enabled games, both requested-player viewpoints, exact terminal returns, strict nonterminal bounds and no state or expansion-counter mutation. Analytic circuit cases confirmed one empty-cell route has resistance 2 and two or three identical routes in parallel have resistance 1 or 2/3 respectively. A zero-resistance goal connection returned the finite floor. The installed OpenSpiel 1×1 variant can produce a nonterminal position without legal moves, so complete-game tests used boards with at least two rows and columns. Competitive benchmarking remains pending.
