# Codex heuristic literature research workflow

## Objective

Research three materially different evaluation candidates for each of the five games defined in [the assignment report](../informe-heuristicas.md) and [the assignment statement](../assignment-statement.pdf). Deliver English Markdown, organized by OpenSpiel game key, with one report per distinct published paper. A paper may support multiple candidates when they are meaningfully different. Aim for independent sources and avoid counting minor weight changes as new heuristics.

## Agent procedure

1. Read the assignment and the corresponding parser in `src/is_openspiel/utilityfns/<game>.py`. Identify game rules, state variables, search algorithm and constraints.
2. Locate primary literature through Google Scholar, Semantic Scholar, DBLP, Crossref, publisher sites and university repositories. Use web search, citation chaining and author copies. Search for static evaluation, value functions, game-specific strategies and domain features.
3. Verify publication metadata (authors, title, year, venue, DOI when available) and inspect the relevant paper section. An abstract or a secondary citation alone is insufficient to establish an exact formula. Keep a direct link to the publication and the supporting text. Prefer peer-reviewed papers over preprints, blogs and coursework.
4. Extract the actual method, assumptions, features, formula or procedure, reported evidence and limitations. Classify each candidate as a direct evaluation, policy-derived evaluation, exact restricted-domain value, or transfer/adaptation. Explicitly identify every proposed modification.
5. Map the method onto the local parser and `h(state, player_id)`. Include terminal handling, normalization, dynamic dimensions and turn ownership. Recommend a search algorithm (see below).
6. Save a report named `<first_author>-<year>-<short_title>.md` in the relevant game directory. Each report must contain reference, source locator, published technique, candidate IDs, implementation sketch, limitations and validation plan.
7. Update the index with three distinct candidate IDs per game. Verify all referenced files and URLs, deduplicate papers and check that each candidate has a cited published method. If evidence is insufficient, continue searching. Record unresolved gaps honestly.

| Directory | Search terms | Default comparison algorithm |
| --- | --- | --- |
| connect_four | Connect Four minimax evaluation threats positional weights | Alpha-Beta |
| pig | Pig dice optimal play hold policy winning probability | Expectiminimax |
| dots_and_boxes | Dots and Boxes chains handouts controlled value | Alpha-Beta |
| hex | Hex electrical resistance shortest path two-distance Queenbee | Alpha-Beta |
| capture_the_flag | Capture the Flag game flag distance reward shaping pursuit evasion | Expectiminimax |

## Acceptance and follow-up

- Five game directories, three distinct research-backed candidates per game, one Markdown report per paper.
- Every candidate has a source and an evidence locator. Distinguish paper claims from proposed formulas, especially for different game variants.
- All nonterminal scores must stay strictly between terminal defeat and victory. One common scale is terminal +/-1 and nonterminal `x/(1+abs(x))` for finite raw scores.
- The later implementation phase should compare simple baselines and all candidates using the same search algorithm and depth, paired seeds, swapped player seats, multiple board configurations, and a fixed time budget as a second experiment.
- Record win/draw/loss, nodes searched, evaluation latency and overall move time. Avoid training or tuning on the final evaluation positions. Keep research, implementation and experiments as separately reviewable steps.

## Reusable Codex instruction

> Execute this workflow for the five game directories. Browse academic sources and verify the actual papers; create or update one report per published paper and an index of three distinct candidates per game. Do not invent references, results or equations. Mark adaptations, source-access limits, and incomplete coverage. Use the existing game parsers and assignment constraints. Research only; leave implementation for a subsequent task.
