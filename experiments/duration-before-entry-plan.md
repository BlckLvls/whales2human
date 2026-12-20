# Does an earlier opening predict the length of another role's series?

@vezmenov · exploratory timing test following
[@RenatBogdanov's ridge analysis](https://github.com/DenisSergeevitch/whales2human/pull/117#issuecomment-7889797599)
and [T02](../theories/current/shared-rhythm.md). Prior work includes
[#4](https://github.com/DenisSergeevitch/whales2human/pull/4),
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34),
[#58](https://github.com/DenisSergeevitch/whales2human/pull/58)
and [#62](https://github.com/DenisSergeevitch/whales2human/pull/62).
I have seen the commenter's whole-call results, sample rows and other
timing analyses on these same dates. No fresh confirmation here.

## Freeze before scoring

At B's first marked click, given its local role, forecast elapsed seconds
to B's last click. A is the immediately preceding start in the recording.
A longer opening should precede a longer B, even given B's own tempo and
the local activity. Alternatively both may just persist in the same kind
of exchange. Measuring a completed A can also look ahead into B's series.

- [S19A](../SOURCES.md#s19a-retagged-deployment), the seven development
  views used in T-58, then 103a and both [S04](../SOURCES.md#s04-may-recordings)
  dates for transfer only. Use first sheets, excluding nonbinary or
  incomplete focal columns and sw140b_Coda_27 as in T-62. Group by REC
  or sheet, sort by onset. Use Whale locally and binary focal role in May.
  Require one wearer and one other. Reject inconsistent roles and both
  wearer credits on different tags that date for equal length ≥4 and
  every interval within 2 ms. Use other views only for that check.
- Count eligible A–B switches within 5 s. Require the previous B-role
  start P within 30 s, completed ≥400 ms before B, with ≥3 clicks.
  Reject any invalid or contested intervening row. Drop B if another
  mark at or before onset lies within 2 ms of it. Count the stages and
  how often A finishes at or after B starts or even ends. Require A's
  third click by B minus 100 ms. Treat segmentation and roles as given
  retrospectively. No use of B's remaining clicks as predictors.
- Diagnostic only, count S19A development pair links with a nonempty
  past_codas, adjacent other role in REC, both clean. Compare train mean
  to ridge on full A (duration, gaps one and two) and audit the clock.
  Different dates and groups from the comment. No attempt to duplicate
  all folds. Use sums of marked gaps for durations throughout.
- On the main cases compare train mean, full A alone (hindsight), P's
  duration, history ridge and history plus A's first two gaps. History
  inputs are P duration and first two gaps, B wearer flag, seconds since
  P and A began, starts in prior 30 s, mean duration of clean same-B
  calls in those 30 s finished ≥400 ms ago, plus the analogous mean
  across all clean roles excluding A. Train-standardize each feature
  (constant columns zero), unpenalized intercept, ridge penalty 1 on
  sum of squares. Leave one development date out. Freeze a fit on all
  seven for the three transfers. Report per-date errors and misses.
- Compare date-equal mean squared error, lower is better. Require ≥5%
  less than **both** history and P alone in each set, a positive sum of
  added raw slopes, savings over history after dropping any one scored
  date and in the wearer-target subset, and a strict win over 95% of
  999 held-out rotations (seed 151, rotate the two A gaps together by
  nonzero offsets within recording and B role, fixed fits, singleton
  unchanged). Show movable support. Require ≥20 movable cases and ≥2
  dates per set for a candidate. Failure retires this update, inadequate
  support leaves a transfer unresolved. No test of hearing or causation.
- Replay with Python, NumPy and xlrd on checked inputs via
  `python3 -I experiments/duration_before_entry.py "$D" --details`.
  Verify the scored locators and predictions with separate arithmetic.
  The decisive next test needs independent source tracks and a clock at B.

## Implementation before the first score

As in T-58 mark lengths over 41 unusable because the table stops
at ICI40. Require positive intervals and at least three clicks for
openings. Count a conflicting mark from a separate series in the
closed 2 ms up to B onset, including ties. Use the T-62 May rule
as written. Also remove sw143a_Coda_8 in a separate check given
the competing assignments flagged in [#11](https://github.com/DenisSergeevitch/whales2human/pull/11).
[#152](https://github.com/DenisSergeevitch/whales2human/pull/152)
asks about three prior openings and future click counts. Here the
target is elapsed duration and the update is a single early prefix.

## After development, before transfer

At 7bf7811 history MSE .05012739 → .04849269 on 554 targets,
3.26% short of the required 5% saving. Rotation tail .007. Removing
119b (five targets) leaves under 1% saving. Keep the failed threshold.
A rotation can move an opening that is too long to be available in
its new slot. Also, a local change in repertoire can affect both roles.

Add a stricter alignment check. Within each recording and B role in
chronological order, greedily match an unused case to the next unused
case within 30 s with the same A role for which **both** A prefixes
would fit either slot with the 100 ms margin. Use each case once.
Swap paired openings in the held-out model and compare mean squared
error on these matched cases to their actual alignment and history.
Give dates equal weight. For 999 draws (seed 151), swap all such
pairs or none within each recording with probability one half. Also
report scores dropping 119b from evaluation and fitting (37 disputed
wearer credits there), without selecting a new rule. No reclassification
as a candidate based on these checks. Run frozen transfer once.
