# NEW · Will two tag wearers draw level?

Exploratory plan, @weals-theater with OpenAI Codex, 2026-12-20.
[W02](../discoveries/dive.md) tests the caller's trip.
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) checks
for a new descent in a possible recipient. Test a different prediction on
the same material. **If both tags record a fast opening, reduce the predicted
vertical gap five seconds later by half a metre.** Either animal could
close it, and the whales could still be moving apart horizontally.
[Prior motion](../theories/failed/descent-command.md) and shared activity
may explain both the tempo and any change in depth.

I saw launch and related results including [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#30](https://github.com/DenisSergeevitch/whales2human/pull/30),
source schemas, role counts, approximate opening matches, offsets and
local tempo counts. Three dates look usable, fast calls cluster and
one day may have only one fast case. No separation outcomes computed yet.
No new encounters. Use only the [seven development dates](README.md#which-recordings-count)
in [S01](../SOURCES.md#s01-dominica-dialogues) and the twelve W02
[S06 v2](../SOURCES.md#s06-depth-and-posture) tags, launch hashes.
Cross-check focal labels on the same recordings with [Assayag et al.](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as in #30. No spent dates or outcome fitting.

## One decision per linked opening

- Compare every pair of same-day tags. Require four gaps each ≥15 ms,
  sum ≤2 s, each between-view difference ≤1 ms. Require a unique modal
  nearest-second bin of right minus left onset supported by ≥5 pairs.
  Keep that bin, reject links sharing a row, compare counts at ±1…10 s.
  This retrospective alignment uses no movement, role or later clicks.
  Report the offset range and change with time. Do not assume a fixed
  delay. Each tag uses **its own first arrival plus two seconds** as t.
  Require agreement on fast (first through fifth <500 ms).
- Reject a competing annotated click within 2 ms of any of the five or
  a same-tag copy starting within 1 s with each gap within 2 ms, observed
  through t. Keep the first eligible event then require ≥6 s spacing
  on both clocks. Report losses, temporal overlap with other marks
  and all row pairs. Missing marks cannot establish silence.
- Neither role defines the primary pair. One or both wearers might be
  recipients of a third whale. Separately check unique tag, time and
  four-gap matches to exactly one focal and one non-focal annotation
  consistent with S01 (role 1 and >1 respectively). Only there consider
  the former a possible sender and the latter a possible listener. Never
  assign disputed credits. Copies, echoes, propagation and hearing remain
  unresolved.
- At 10 Hz use indices floor(10t), one-second trailing pressure and
  pitch medians, W02 release trims and first pressure replacement.
  Require finite coverage on both tags from −200 through +6 s for
  history and clock checks. Compare current absolute depth difference
  with that at +5 s, positive change meaning closure (current minus
  future). Negative estimated depths count as zero.

## Compare forecasts

For each pair take comparable earlier windows on those same two tags
ending at t−10, −15, …, −180 s as forecast origins. Use the median
observed closure over the next five seconds among the five closest
origins. Break ties toward the most recent. Match by summed absolute
differences on **each** wearer's depth, five-second speed, previous
five-second speed, pitch in degrees and count of annotated starts in
the 10 s ending two seconds before origin (divide by 5 m, 0.3 m/s,
0.3 m/s, 10°, 3 respectively), plus absolute gap divided by 2 m.
The control can use other calls. It knows only the recent past,
including motion already underway. Cap closure at the present gap.
Add 0.5 m closure only on fast openings, with the same cap. Also show
no change, extrapolating each wearer's last 5 s movement separately
and applying the same correction regardless of tempo.

Primary score is the reduction in mean absolute error in metres on
**all** decisions, averaging dates equally. Give each date's counts,
misses (increased error), fast and slow results, deletion range and
all whole-date sign flips. Require three dates, ≥10 opportunities at
each tempo and both tempos on ≥2 dates. Below that, inconclusive.
With support, retire the fixed forecast here for nonpositive saving.
A candidate requires ≥0.05 m gain, positive after each deletion,
beating all three other comparisons and a tail ≤.05 against circular
shifts of tempo in fixed 300 s left-tag blocks within each date.
Enumerate if ≤100,000 configurations, else draw 9,999 independent
sets including possible zero shifts (NumPy default_rng seed 20261220,
plus-one tail). Require ≥10 events in mixed blocks. Sparse or fragile
positive results are inconclusive. These are practical margins and
descriptive checks on clustered observations.

Check the same forecasts after removing other marked clicks during the
first two seconds, restricting to the single-focal subset and restricting
to pairs whose gap did not shrink over the five seconds before click
one. Shift the right sensor by ±0.2 s separately and recompute. For a
pre-call control move both forecast origins and histories 10 s earlier,
retaining the original cue. Nonpositive subset or clock gains or a past
gain as large block promotion. Independently reconstruct the primary
selection and scores. A new test needs new paired observations with
verified time bases and caller locations.

Replay from the root with Python, NumPy and SciPy, external inputs
under D including Assayag/roles.csv.

```sh
python3 -I experiments/convergence.py "$D" --details
```
