# makefun-set-cover-blitz

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/CWH6666/makefun-set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/CWH6666/makefun-set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Set Cover Blitz asks for the fewest subsets whose union covers every element. This deterministic Python solver returns the exact minimum for each instance, or `-1` if any element is missing.

The solver stores subsets as integer bitmasks. It removes duplicates and empty sets, takes mandatory sets, and checks for covers of size one or two. If the sizes of the largest `k` subsets add up to less than the number of uncovered elements, any cover needs more than `k` additional sets. A greedy cover gives an upper bound.

If the bounds differ, iterative deepening tries each smaller budget in order. Every cover must include a set containing the rarest uncovered element, so the search branches on those sets. It breaks ties using their combined sizes. On larger searches it also splits disconnected components and skips choices dominated on the remaining elements.

The search prunes a branch when too many elements require separate sets. It remembers failed budgets for each uncovered mask and checks the last two choices directly. The first feasible budget is optimal.

## Run it

Use Python 3.13 with the standard library. The grader runs `python3 -P -s main.py` with one file at `/input/<id>.in`. The solver writes `/output/<id>.out` with the same ID.

For a local run, put one `.in` file in `./input` and run

```sh
mkdir -p output
MAKEFUN_INPUT_DIR=./input MAKEFUN_OUTPUT_DIR=./output python3 -P -s main.py
```

The first line gives the batch size `T` (1–64). Each instance starts with `U M` for 1–40 elements and 1–64 subsets. Each of the next `M` lines gives the subset size followed by its element IDs from `0` through `U-1`. A line containing only `0` represents an empty subset.

For example, save the following as `input/sample.in`.

```text
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
```

The first and third subsets cover the first universe. In the second instance, element `3` never appears. The resulting `output/sample.out` contains

```text
2
-1
```

---
<sub>Entered on [make.fun](https://make.fun/?ref=mt21yeqc&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
