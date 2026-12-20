# T01 | Does a feeding buzz forecast movement toward that depth?

@TeaOwl with Codex. Exploratory, one day. Unlike #95 (another buzz),
forecast a different whale's depth two minutes ahead. Unlike #74,
use separate instruments on three whales. Saw launch results, #89
and #95 summaries or plans, archive metadata, header, first 196a row,
Teloni et al. table and dive figure description. No aligned outcomes
examined. No fitting or held-out day.

Use Isojunno et al. Dryad 10.5061/dryad.241m4, Zenodo 5014421 CSV
SHA-256 a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797.
Use Teloni et al. Table 1 (10.1016/j.jembe.2007.10.010) UTC starts
13:05:47, 14:43:15 and 16:57:12 on 18 July 2005 plus rounded seconds
since attachment for sw05_199a/b/c, preserving midnight continuity.

At each B minute t at least 50 m deep require B depths at t-120,
t-60 and t, then t+60 and t+120 for scoring. Use each other tag's
latest full minute ending at or before t-60 and after t-120.
Require binary buzz and depths at both edges. Use their mean as a
proxy for the layer. Require exactly one positive tag. No missing
row denotes absence. Assume wearer assignments as released.

B alone extrapolates half the previous two-minute change for two
minutes (floor zero). For each donor move this forecast up to 10 m
toward its layer. Shared baseline averages those predictions.
Cue selects the positive donor. Swap selects the other. Primary score
is shared minus cue mean absolute error in metres across informative
minutes (two predictions differ by >=10 m). Show all one-positive
minutes too. Shared prey, dive phase and regression to the mean are
rivals. Compare B alone and swap. Rotate positive donor labels
cyclically within B in time order by every offset including zero
(donors sorted by ID), hold depths fixed, average null errors weighted
by case count. Repeat after removing cases where B already moved
toward the positive layer (two-minute prior displacement times
layer minus current depth positive), and separately shifting both
donor clocks by +60 and -60 s. No time adjustment based on scores.

Require >=30 informative cases and >=5 per B. Candidate only if
gain >=1 m, beats B alone, swap and mean rotation, positive for all B,
after dropping each UTC hour, each clock shift and movement guard.
Nonpositive overall gain with coverage fails the update. Other misses
are inconclusive. Report hour deletion range, exclusions, tag counts,
row-level errors and worst miss. Independent recount required.
Replay with python -I experiments/buzz_depth.py FILE.
