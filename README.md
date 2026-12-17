# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bintangjayamanukan-ui/makefun-futoshiki-blitz-20261217h/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bintangjayamanukan-ui/makefun-futoshiki-blitz-20261217h/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid Solver".

`main.py` (Python 3, standard library only) solves a batch of Futoshiki
puzzles: it reads the single `.in` file in `$MAKEFUN_INPUT_DIR` (default
`/input`) and writes the solved grids to the matching `.out` file in
`$MAKEFUN_OUTPUT_DIR` (default `/output`), falling back to stdin/stdout
when no input file is present.

Each cell keeps a bitmask of its possible values. A work queue propagates
every shrink — singletons clear their value from row and column, and each
inequality trims both sides by the other side's bound, so bounds travel
through empty cells. Hidden singles are placed next, and the search then
branches on the cell with the fewest values left.

Run it:

```sh
python3 -P -s main.py
```
