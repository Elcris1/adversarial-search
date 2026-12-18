# Connect Four — odd/even threat parity and useless-threat filtering

**Reference.** Allis, L. V. (1988). *A Knowledge-Based Approach of Connect-Four: The Game is Solved: White Wins*. Master's thesis, Vrije Universiteit Amsterdam, Technical Report IR-163. [Full text archive](https://tromp.github.io/c4/f.html). Journal summary: Allis, L. V. (1988). *ICCA Journal*, 11(4), 165. [DOI](https://doi.org/10.3233/ICG-1988-11410). Expanded proceedings: Uiterwijk, J. W. H. M., van den Herik, H. J., & Allis, L. V. (1989). A Knowledge-Based Approach to Connect-Four. The Game is Over: White to Move Wins! In D. N. L. Levy & D. F. Beal (Eds.), *Heuristic Programming in Artificial Intelligence: The First Computer Olympiad* (pp. 113–133). Ellis Horwood.

**Evidence locator.** Chapter 3 (§3.1–3.2 Useless Threats, §3.3 Odd and Even Threats), Chapter 4 (Control of Zugzwang), and Chapter 5 (§5.1 Baseinverse, §5.2 Claimeven).

## C4 — Parity-aware threat evaluation (adaptation of strategic rules)

**Published technique.** Allis (1988) characterizes Connect Four endgame control through qualitative strategic rules rather than a numeric evaluation function. In §3.1–3.2, a threat positioned directly above an opponent's lower threat in the same column is *useless* (shadowed), because the opponent would win before the upper square can be reached. In §3.3 and Chapter 4 (Control of Zugzwang), threats are classified by 1-indexed row parity from the bottom of the board: the first player (White, player 0) favors *odd* threats and the second player (Black, player 1) favors *even* threats, reinforced by pairing rules such as Baseinverse (§5.1) and Claimeven (§5.2). Two vertically adjacent active threats for the same player form an unstoppable stacked double threat once play reaches the lower square.

**Local numeric adaptation.** Because Allis's work defines boolean strategic rules for a knowledge-based solver rather than a depth-limited minimax leaf evaluator, converting those concepts into a static heuristic requires local design choices: (1) distinct `(k-1)`-in-a-row open-window threat grids filtered by lower opponent threats in each column; (2) a hard tactical override in `±[0.95, 0.99)` for immediate winning drops by the side to move or immediate multi-threat forks (`>= 2`) by the opponent; (3) numeric parity weights (`2.0` for favored-parity future threats, `0.7` for unfavored parity), a `2.5` bonus per vertically stacked active threat pair, and a `±2.5` penalty for a single immediate opponent threat; (4) geometric positional weights (`_positional_weights`) and `0.30`-weighted open-window development (`4^(n - (k - 1))` for `1 <= n < k - 1`) to guide early play before threats appear; and (5) smooth normalization `0.94 * raw / (1 + |raw|)` so non-override scores stay strictly inside `(-0.94, 0.94)`, below the immediate win/fork band.

**Implementation** ([`parity_threat_score`](../../../src/is_openspiel/utilityfns/connect_four.py), registry `parity_threat_score`):

```text
if terminal(state): return returns(state)[player]
board = parse_board(state)
windows = all K-cell horizontal, vertical and diagonal segments
if windows is empty: return 0.0
landing = empty cells whose lower neighbor is occupied, or on the floor
for p in {0, 1}:
    T[p] = empty cells completing any (K-1)-stone unblocked window of p
    shadowed[p] = cells with any T[1-p] strictly below in the same column
    active[p] = T[p] and not shadowed[p]
    imm[p] = count(active[p] and landing)
turn = current_player(state)
if imm[turn] > 0:
    val = 0.95 + 0.04 * bounded(imm[turn])
    return val if player == turn else -val
if imm[1 - turn] >= 2:
    val = -0.95 - 0.04 * bounded(imm[1 - turn])
    return val if player == turn else -val
odd_rows = 1-indexed odd rows from the bottom floor
fut[p] = active[p] and not landing
parity[0] = 2.0 * count(fut[0] & odd_rows) + 0.7 * count(fut[0] & ~odd_rows)
parity[1] = 2.0 * count(fut[1] & ~odd_rows) + 0.7 * count(fut[1] & odd_rows)
stacked[p] = count of vertically adjacent active[p] pairs
single_threat_p0 = (-2.5 if turn == 0 else 2.5) if imm[1 - turn] == 1 else 0.0
position_p0 = sum(pos_weight[c] for P0) - sum(pos_weight[c] for P1)
dev[p] = sum(4 ** (n - (K - 1)) for unblocked windows with 1 <= n < K - 1)
raw_p0 = position_p0 + 0.30 * (dev[0] - dev[1]) + (parity[0] - parity[1])
       + 2.5 * (stacked[0] - stacked[1]) + single_threat_p0
val_p0 = 0.94 * bounded(raw_p0)
return val_p0 if player == 0 else -val_p0
```

**Mapping.** `_parse_board` supplies absolute player IDs (`0` for the first player, `1` for the second) and decodes egocentric observation tensors. Because `_parse_board` flips the vertical axis so the floor is at index `rows - 1`, 1-indexed odd rows from the bottom correspond to `(rows - r) % 2 == 1` (cached in `_odd_row_mask`). Terminal states return `state.returns()[player_id]` before any heuristic computation.

**Evidence and limitations.** Allis (1988) proved a first-player win on the standard 6×7 Connect Four board using these strategic rules inside the Victor solver, not as a static minimax evaluator. The odd/even Zugzwang parity assumptions rely on an even number of rows and standard move alternation; on odd-height boards or non-standard `x_in_row` configurations, the parity advantage does not hold in the same exact form. All numeric weights and the override separation are local adaptations and require head-to-head benchmarking against C1–C3 at equal depth and equal time.

**Local checks.** Verified registry resolution (`parity_threat_score` under `connect_four`), zero-sum symmetry (`h(s, 0) + h(s, 1) == 0`), strict `(-1, 1)` nonterminal bounds, terminal return equivalence, immediate player-1 winning-drop scoring above `0.95`, and randomized legal games across the standard 6×7 board, `egocentric_obs_tensor=True`, and a 5×6 `x_in_row=3` configuration. Ruff and mypy pass with zero errors.
