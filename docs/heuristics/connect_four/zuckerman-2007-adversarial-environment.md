# Connect Four — threat-aware opponent evaluation

**Reference.** Zuckerman, I., Kraus, S., Rosenschein, J. S., & Kaminka, G. A. (2007). An Adversarial Environment Model for Bounded Rational Agents in Zero-Sum Interactions. In *Proceedings of the Sixth International Joint Conference on Autonomous Agents and Multiagent Systems (AAMAS)*. [Publication record](https://u.cs.biu.ac.il/~kaminkg/publications/b2hd-aamas07inon.html) · [Paper](https://u.cs.biu.ac.il/~kaminkg/publications/papers/aamas07inon.pdf).

**Evidence locator.** Section 3.2, Definition 8, p. 6 of the author's PDF. [Alternative author-hosted paper](https://u.cs.biu.ac.il/~krauss/data/articles/zukermanetalaamas07.pdf#page=6) · [DOI](https://doi.org/10.1145/1329125.1329226).

## C3 — Threat availability and defense (adaptation)

**Published technique.** The paper's evaluation counts unblocked groups of four containing one, two or three discs of a single color. The experiment uses increasing weights of 1, 4 and 8, respectively, and reserves an extreme value for completed lines. It also describes a detector for threats realizable on the next move, used alongside Minimax in the analysis of human-play logs. The authors' focus is bounded rationality and opponent modeling. Our static adaptation combines their group evaluator with a distinct landing-cell count, because multiple windows can be won by one drop and thus defended by one blocking move. The tactical priority bands below are newly proposed.

**Implementation** ([`tactical_threat_score`](../../../src/is_openspiel/utilityfns/connect_four.py), registry `tactical_threat_score`):

```text
if terminal(state): return returns(state)[player]
board = parse_board(state)
K = configured winning length
turn = current player
other = turn's opponent
windows = all winning-length segments
for each side p:
    group[p] = sum(weights[n] for unblocked windows with n > 0 of p's stones)
    # weights[1] = 1; weights[n] = 2 ** n for n >= 2
    winning_drop[p] = distinct playable gaps of windows with K - 1 of p's stones
progress = bounded(group[turn] - group[other])
if winning_drop[turn] is not empty:
    value = 0.95 + 0.04 * bounded(count(winning_drop[turn]))
else if count(winning_drop[other]) >= 2:
    value = -0.95 - 0.04 * bounded(count(winning_drop[other]))
else:
    value = 0.4 * progress - 0.4 * count(winning_drop[other])
return value if player == turn else -value
```

Here `bounded(x) = x / (1 + abs(x))`. The turn player can immediately win when it has a finishing drop, so that case takes precedence even if the other side has simultaneous threats. If the turn player cannot win and the opponent has two distinct finishing drops, one blocking move cannot eliminate both. A single enemy finishing drop receives a softer penalty because it could be blocked. All nonterminal values remain inside (−1, 1).

**Mapping.** Enumerate arbitrary winning-length windows using `_parse_board`; compute the lowest empty row in each column. Use Alpha-Beta with terminal override. The published group weights are generalized beyond four cells by growing exponentially for groups larger than three.

**Limitations and validation.** The published study analyzes 123 logged games, rather than assessing this tactical extension as an OpenSpiel evaluator. Compare C3 with C1/C2 at identical depths; evaluate forced blocks, two-threat positions, repeated windows sharing one landing cell and accessibility on differing boards. Local checks passed for an immediate win, a forced-block position, mirrored boards and randomized legal states, with strict bounds, perspective reversal, no mutation and exact terminal returns verified.
