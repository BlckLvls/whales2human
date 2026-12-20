# Checking the lone fast opening on 19 March

Exploratory follow-up to the [frozen plan](convergence-plan.md), 2026-12-20.
Observed 127 forecasts, 35 fast, gain +0.023753 m over recent history
but −0.026870 m without 19 March. Linear extrapolation from the wearers'
own last movements did better, 0.445361 m error against 0.647206 m.
The only fast opening on the day carrying the gain (1350/1501) had
1.368 m of subsequent closure and a prior increase in separation. It
was also a [#14](https://github.com/DenisSergeevitch/whales2human/pull/14)
false alarm for a different outcome. The original decision is inconclusive.

Keep every event and model fixed. Two diagnostics to explain the contrast
before examining the individual depths or scoring the new comparison.

1. Does the same +0.5 m fast-only correction improve the stronger linear
   extrapolation, still capped at the current gap? Show all-date and
   leave-one-date-out gains, and the result for single-focal events.
   Show the primary gain within those events by date, too. No rescue
   of the original rule from these additional comparisons.
2. Where does closure come from in 1350/1501 and the other single-focal
   fast cases? Take the same depth medians 5 s before onset, at onset,
   at t and at t+5. Project each change from t to t+5 toward the other
   tag's starting depth. Count crossings separately, since these
   directed changes need not sum to net closure after a crossing.
   Was the absolute gap already shrinking from first click to decision?
   In particular, a closing pair need not involve the putative listener
   moving toward the other tag. These are labels on the same recordings,
   with unknown sound paths. They cannot establish who spoke or heard.
