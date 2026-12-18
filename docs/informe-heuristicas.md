# Heuristics and Search Algorithms Report

Source: [Assignment statement](assignment-statement.pdf), sections 1.1 and 1.2 and the appendix.

## Objective

Implement one static evaluation function per game so that a depth-limited search can evaluate positions when it reaches the cutoff before the game ends. Each function must have the signature:

```python
def h(state: StateNode, player_id: int) -> float: ...
```

A higher value must represent a better position for `player_id`. The assignment describes the factors to consider but does not prescribe a specific formula or weights.

## Required heuristics

| Game | Registry name | Points | What to evaluate |
| --- | --- | ---: | --- |
| Connect Four | `line_score` | 0.25 | Reward open threats along lines and penalize the opponent's threats. |
| Pig | `progress` | 0.25 | Consider banked scores, distance to `winscore`, and the turn total at stake. |
| Dots and Boxes | `heuristic` | 0.25 | Consider boxes with three edges drawn: the next player to move can complete and claim the box. Completing a box grants another turn. |
| Hex (PlayHex) | `heuristic` | 0.75 | Reward connected stones and connections toward both target edges; penalize the opponent's progress toward theirs. |
| Capture the Flag | `heuristic` | 0.5 | Reward progress toward the opponent's flag and, while carrying it, progress toward home. Also account for the threat posed by the opposing carrier and the risk to your own flag. |

**Total: 2 points.** Grading combines the quality of each function against a reference heuristic within the same search and at the same depth with matches between complete agents.

## Which algorithms use them?

Heuristics are **specific to the game**, not to an algorithm: pass them as the `utility` constructor argument to the search agent. Their purpose is to evaluate leaves where a depth-limited search stops.

| Algorithm | Use of the heuristic and relevant behavior |
| --- | --- |
| Minimax (`minimax`) | Uses leaf evaluations. In Capture the Flag, it treats the chance layer as an opponent layer and chooses cautiously. |
| Alpha-Beta pruning (`alpha-beta`) | Uses the same kind of leaf evaluation; at equal depth, it must return the same action and backed-up value as your own Minimax. In Capture the Flag, it also treats the chance layer as an opponent layer. |
| Expectiminimax (`expectiminimax`) | Uses leaf evaluations and computes the probability-weighted expectation at chance nodes. It is relevant to games with chance such as Pig and Capture the Flag. |
| MCTS (`mcts`) | The assignment requires UCB1 selection, expansion, simulation, and backpropagation. It may assume every node is a decision node; the statement does not specify a particular static heuristic for this algorithm. |
| Chance-aware MCTS (`mcts-chance`) | Extends MCTS and samples chance successors according to `chance_outcomes()`. The statement says to use it for Capture the Flag; it does not assign a particular static heuristic to it. |

The default heuristic returns `returns()`, which is `0.0` in non-terminal positions in these games. Without a custom heuristic, the search cannot distinguish those positions from one another.

## Common implementation requirements

- Evaluate terminal states too: the search calls the heuristic for every leaf and does not read `returns()` itself.
- A win must score higher than every non-terminal position, and a loss lower than every non-terminal position. For example, terminal values can be ±1 with non-terminal values strictly between -1 and 1.
- Do not hardcode board dimensions: the games are evaluated with different configurations. The stub parsers already read the parameters.
- Do not assume turns always alternate. In Dots and Boxes, completing a box grants another move.
- Games beyond those listed in the assignment will also be evaluated. Search algorithms must be generic and must not hardcode board shapes or action meanings.

The assignment does not request a specific heuristic for `tic_tac_toe`: it presents the game as a simple sanity check for full-depth search.
