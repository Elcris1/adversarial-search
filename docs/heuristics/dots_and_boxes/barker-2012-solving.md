# Dots and Boxes — capture opportunities and control of chains

**Reference.** Barker, J. K., & Korf, R. E. (2012). Solving Dots-And-Boxes. *Proceedings of the AAAI Conference on Artificial Intelligence*. [Publication record](https://mlanthology.org/aaai/2012/barker2012aaai-solving-a/) · [Paper](https://content.jbarker.net/papers/Barker_Korf_Dots_And_Boxes.pdf).

**Evidence locator.** “Techniques Applied — Chains,” Figure 2 and its discussion, PDF pages 2–3.

## D1 — Capturable boxes (adaptation)

The authors identify chains of accessible boxes with three sides already drawn and exploit the extra move granted by capturing them. D1 converts this information into a lightweight static position value. Count every immediately accessible unclaimed box, including two boxes that can be captured with the same edge. Give each accessible box half the weight of an already owned box. The coefficient is proposed for local benchmarking and was not measured by the authors.

**Implementation:** [`heuristic`](../../../src/is_openspiel/utilityfns/dots_and_boxes.py), registry `heuristic` (the grading entry point).

```text
if terminal: return state.returns()[player_id]
board = parse_board(state, player_id)
margin = count(owned by player_id) - count(owned by opponent)
turn_sign = +1 if player_id is to move else -1
capture_count = number of boxes with exactly three drawn edges
raw = margin + 0.5 * turn_sign * capture_count
return raw / (1 + abs(raw))
```

This evaluates both players from an absolute perspective and explicitly uses the actual turn, even when a capture granted an additional move.

## D2 — Chain control and handouts (adaptation)

The authors show that in the relevant opened chains, capture options can be reduced to taking everything and surrendering initiative or leaving a small group of boxes to keep initiative. The required handout is two boxes for a path opened at one end and four for a path opened at both ends. D2 adapts this rule into a look-ahead-free projection of future score. It uses a fixed shortest-first opening order for unopened paths and loops, so it remains an approximate evaluator.

**Implementation:** [`chain_control`](../../../src/is_openspiel/utilityfns/dots_and_boxes.py), registry `chain_control`.

```text
if terminal: return state.returns()[player_id]
board = parse_board(state, player_id)
margin = owned-box difference
sign = +1 if player_id is to move else -1
if any unclaimed box has fewer than two drawn edges:
    return D1(state, player_id)

components = connected groups of unclaimed boxes
             linked by undrawn shared edges
for each component:
    count boxes, capturable boxes (three drawn edges),
        and undrawn exterior edges
    if number of capturable boxes + exterior openings is not 0 or 2:
        return D1(state, player_id)
    zero ends = unopened loop; two ends = path

opened = components with capturable boxes
unopened = remaining components
future = 0
for component in reverse shortest-first order of (size, is_loop):
    h = 4 for loops, 2 for paths
    surrender = size - future
    keep = size - 2*h + future
    future = max(surrender, keep) for loops or paths longer than h
             else surrender
captured = total size of opened components
take_all = captured - future
handouts = [4 for paths with two capturable ends, 2 with one,
            if size >= respective handout]
if a handout is available:
    keep_control = captured - 2*min(handouts) + future
    projected = max(take_all, keep_control)
else:
    projected = take_all
raw = margin + sign * projected
return raw / (1 + abs(raw))
```

The fixed ordering and projected margin are adaptations. In particular, the controller's option to take the whole opened component is retained. The value of unopened chains is only an estimate because their optimal opening order and short-chain interactions are not solved. More complex board positions fall back to D1. A graph traversal takes linear time in the size of the board; sorting the components adds a logarithmic factor in their number.

**Mapping and validation.** The three candidates use the supplied parser's ownership and missing-edge information. Run Expectiminimax as the correctness comparator until Alpha-Beta correctly handles the extra turns granted by captures. Compare against exhaustive search on small boards, including double captures, half-open chains and loops. Local checks covered 3,800 reachable states from 240 randomized full games across six board dimensions and both utility-margin settings. They verified finite scores, perspective symmetry, terminal returns, and registry resolution. Competitive performance remains to be measured with the benchmark plan.
