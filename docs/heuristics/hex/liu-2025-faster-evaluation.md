# Hex — Queenbee two-distance

**Reference.** Liu, Z., Wang, Y., Wang, B., Du, P., & Zhu, Y. (2025). A faster algorithm for calculating evaluation function in Hex game. *International Journal of Computing Science and Mathematics*, 22(2), 129–139. [DOI and abstract](https://doi.org/10.1504/IJCSM.2025.149908).

**Supporting references.** Van Rijswijck, J. (2000). *Computer Hex: Are Bees better than Fruitflies?* Master's thesis, University of Alberta. [Chapter 5](https://sites.ualberta.ca/~hayward/theses/jackmsc.pdf#page=47). Van Rijswijck, J. (2002). *Search and evaluation in Hex*. [Sections 3.2 and Appendix A](https://www.cs.cornell.edu/~adith/docs/y_hex.pdf).

**Evidence locator.** The 2025 publisher abstract identifies the Queenbee two-distance metric and the contour-line optimization. Thesis Section 5.1 gives equation 5.1, including the direct-neighbour exception; the later report explains the minimum sum of distances from opposite boundaries, the count of cells attaining that minimum and the graph reduction operation.

## H3 — Two-distance (adaptation of direct evaluation)

The original Queenbee metric estimates the cost of a connection when the opponent can remove the best local option. For a fixed goal, the goal itself is at distance zero, its neighbours at distance one, and other vertices get one more than the second-lowest distance among their neighbours. A reduced graph encodes the asymmetric connectivity of each player: delete opposing cells and remove own cells while joining their neighbourhoods. The combined potential of a free cell reflects its two-distance to both goals; the minimum potential and the number of cells realizing it guide the evaluation.

### Implemented pseudocode

**Registry name:** `two_distance`. [Python implementation](../../../src/is_openspiel/utilityfns/hex.py).

```text
reduce_graph(graph):
    copy adjacency sets
    for each friendly cell (exclude virtual goal vertices):
        remove the cell and join every distinct pair of its former neighbours
    return reduced graph

two_distances(reduced, goal):
    dist[goal] = 0
    dist[each direct neighbour of goal] = 1
    queue = [goal, all direct neighbours]
    counts = 0 for all vertices
    while queue not empty:
        v = pop_left(queue)
        for each neighbour u without an assigned distance:
            counts[u] += 1
            if counts[u] == 2:
                dist[u] = dist[v] + 1
                append(u)
    return finite distances

potential_cost(graph):
    reduced = reduce_graph(graph)
    a = two_distances(reduced, graph.source)
    b = two_distances(reduced, graph.target)
    sums = [a[c] + b[c] for remaining empty cells c with both finite]
    scale = board_cells + 2
    if sums empty:
        return 2 * scale + 1 + shortest(graph) / (scale + 1)
    best = min(sums)
    return best - count(sums == best) / scale

two_distance(state, player):
    if terminal: return state.returns()[player]
    own = potential_cost(connection_graph(board, player))
    enemy = potential_cost(connection_graph(board, opponent))
    raw = enemy - own
    return raw / (1 + abs(raw))
```

The two-distance propagation uses a queue in nondecreasing distance order. Settled vertices are counted once and adjacency sets prevent duplicates. Distances remaining unassigned are infinite in the published metric. The finite sentinel, fractional shortest-path fallback and tie-break weighting are local adaptations. The fallback keeps positions with no two-route potential distinguishable without asserting a forced loss.

**Mapping.** Use existing Hex adjacency and target edges. Alpha-Beta.

**Limitations and validation.** The 2025 full contour-line algorithm was not accessible, so this implementation uses the original published recurrence and graph reduction. The original metric can mischaracterize a tactically winning board as lacking robust connections. Test a fragile single route against redundant routes, and compare H3 with H1 and H2 at the same time and depth.

**Local validation.** A synthetic graph confirms that direct goal neighbours get distance one, a vertex with two settled routes gets distance two and a leaf with only one route remains unassigned. The utility passed the same 1,810 reachable-state checks as H1 and H2, including both player perspectives, finite bounds, game variants and state immutability. Tournament results are still pending.
