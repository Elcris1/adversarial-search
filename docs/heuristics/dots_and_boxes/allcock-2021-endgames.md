# Dots and Boxes — controlled value in endgames

**Reference.** Allcock, D. (2021). Best play in Dots and Boxes endgames. *International Journal of Game Theory*, 50. [DOI](https://doi.org/10.1007/s00182-020-00730-4) · [Author's copy](https://web.ma.utexas.edu/users/allcock/research/dots.pdf).

**Evidence locator.** Equations (1)–(2), equations (3)–(4) and Theorem 4.1 (PDF pages 3, 8 and 20).

## D3 — Closed-form endgame value (restricted-domain value)

Allcock derives an exact margin under optimal play for positions consisting exclusively of unopened chains of length at least three and unopened loops. The controlled value accounts for the number of unclaimed boxes, costs of maintaining control in each component and a bonus determined by the component composition. Theorem 4.1 evaluates all eligible positions, including ones whose controlled value is below two. The abstract value gives the controller's projected future margin over the opener, regardless of earlier captures.

**Implementation:** [`endgame_value`](../../../src/is_openspiel/utilityfns/dots_and_boxes.py), registry `endgame_value`. The branch order follows Theorem 4.1.

```text
if terminal: return state.returns()[player_id]
board = parse_board(state, player_id)
components = detect paths and cycles of missing shared edges as in D2
if components cannot be classified, any path is already opened,
   any chain is shorter than 3 boxes, or any loop is shorter than 4:
    return D1(state, player_id)

chains = sizes of unopened paths
loops = sizes of unopened cycles
n = sum(chains) + sum(loops)
theta = count of 3-box chains
f = count of 4-box loops
bonus = 8 if only loops
        else 6 if loops and chains are all length 3
        else 4
c = n - 4*len(chains) - 8*len(loops) + bonus

if no components:
    v = 0
else if c >= 2:
    v = c
else if c == 0 and f > 0 and position is not [3, 3] + [4-loop]:
    v = 0
else if theta == 0 or (theta == 1 and n % 4 == 3):
    if c + 4*f >= 2:
        r = c % 8
        v = min(r, 8-r)
    else if n is odd:
        v = 1 if f is odd else 3
    else if n % 4 == 2:
        v = 2
    else:
        v = 0 if f is odd else 4
else:
    v = 1 if n is odd else 2

margin = owned boxes of player_id minus owned boxes of opponent
sign = +1 if player_id is to move, otherwise -1
raw = margin - sign*v
return raw / (1 + abs(raw))
```

The turn sign is subtracted because the player who must open a component gives the other player control. The graph traversal detects the theorem's domain using real board geometry and actual ownership. The Python implementation returns zero as the abstract value of an empty component collection.

**Limitations and validation.** The exact component value does not account for arbitrary early or middle-game structures; D1 is the fallback there. The final bounded score measures projected box margin rather than the game's win/draw/loss outcome. Terminal values still follow OpenSpiel directly. To verify the theorem implementation, compare with the recursive component expression implied by equations (3)–(4): for each possible opening, remove the component, compute the remaining value, and compare the two controller decisions. The opener minimizes this resulting margin. The local check matched all 6,187 abstract multisets tested (one to five components, chain lengths 3–9 and even loop lengths 4–12). Random legal play also covered four classified endgames, and each eligible endgame with at most six legal actions was checked against exhaustive board search with utility-margin scoring. This verifies the structural calculation; competitive performance outside the theorem domain requires benchmarking.
