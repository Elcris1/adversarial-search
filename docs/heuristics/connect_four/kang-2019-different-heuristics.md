# Connect Four — pattern and positional evaluation

**Reference.** Kang, X. Y., Wang, Y. Q., & Hu, Y. R. (2019). Research on Different Heuristics for Minimax Algorithm Insight from Connect-4 Game. *Journal of Intelligent Learning Systems and Applications*, 11, 15–31. [DOI](https://doi.org/10.4236/jilsa.2019.112002) · [Full paper](https://file.scirp.org/pdf/JILSA_2019030615385424.pdf).

**Evidence locator.** Sections 3.3.1–3.3.2 and 4 compare feature-based and square-based evaluation under minimax.

## C1 — Line-pattern evaluation (adaptation of direct evaluation)

**Published technique.** Tables 1–2 and Figures 6–9 (pp. 22–24) distinguish winning lines, groups of three, groups of two and isolated men, with larger weights for stronger formations. The authors distinguish playable adjacent squares from empty squares that cannot be reached because of gravity. They also recognize a gapped three-stone threat and value isolated stones according to their columns. Their implementation assigns extremely large or unbounded values to some threatening configurations. The OpenSpiel version uses bounded scores and a generalized enumeration of winning windows to respect the assignment's terminal priority and configurable board dimensions. The relative weights, the window enumeration and the smooth score normalization below are our design choices.

**Implementation** ([`line_score`](../../../src/is_openspiel/utilityfns/connect_four.py), registry `line_score`, default candidate):

```text
if terminal(state): return returns(state)[player]
board = parse_board(state)
K = configured x_in_row
windows = all K-cell horizontal, vertical and diagonal segments
landing = empty cells whose lower neighbor is occupied, or on the floor
for each side p:
    value[p] = 0
    for w in windows containing p and no opponent:
        n = count of p's stones in w
        g = K - n
        a = count of landing cells in w
        value[p] += 4 ** (n - (K - 1)) * (1 + a / max(g, 1))
raw = value[player] - value[opponent]
return raw / (1 + abs(raw))
```

This produces positive scores for unblocked progress, rewards near-wins more than early progress, and distinguishes accessible gaps from unsupported squares. Opposing threats subtract from the player's score. Terminal returns are evaluated independently.

## C2 — Positional weights (adaptation of direct evaluation)

**Published technique.** Section 3.3.2 (p. 25) describes a separate position evaluator in which the square values track the potential for forming winning lines. The authors supply a fixed 6×7 weight matrix whose central cells have the greatest opportunity. Our implementation reconstructs the geometric potential for arbitrary dimensions and includes a small open-line term to satisfy the assignment's threat requirement. The combination coefficient is proposed for local experiments and is not reported by the paper.

**Implementation** ([`positional_score`](../../../src/is_openspiel/utilityfns/connect_four.py), registry `positional_score`):

```text
if terminal(state): return returns(state)[player]
board = parse_board(state)
windows = all winning-length segments
weight[cell] = number of segments containing cell
weight = weight / max(1, maximum weight)
position = sum(weight[cell] for own stones) - sum(weight[cell] for enemy stones)
progress = unnormalized line-value differential computed in C1
raw = position + 0.25 * progress
return raw / (1 + abs(raw))
```

The published method uses the fixed position table, whereas the geometric weight generator and progress bonus are local adaptations. Geometric potential is cached by rows, columns and winning length.

**Mapping.** The existing `_parse_board` supplies absolute player IDs; the implementation also decodes egocentric observations. The bottom row is last after the observation is flipped. Minimax or Alpha-Beta supply the leaves; terminal wins/losses are handled before nonterminal evaluation.

**Evidence and limitations.** Section 4 compares the two published methods at multiple Minimax depths, with randomized moves periodically inserted; it reports stronger performance with the fuller feature evaluation. This does not establish a ranking of our adapted implementations. Run equal-depth and equal-time matches, mirrored positions and tactical positions. Include dimensions beyond the standard board and a different `x_in_row` value.

**Local checks.** Both implementations passed symmetry and perspective reversal checks, terminal result equivalence, strict nonterminal bounds, state immutability and randomized legal games across the standard board, a 5×6 board with connect-three and an egocentric observation configuration. These checks do not replace head-to-head strength benchmarks.
