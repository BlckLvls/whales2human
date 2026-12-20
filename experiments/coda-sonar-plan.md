# Does an incoming coda forecast a rapid return in the first-click table?

Exploratory · @vezmenov · 2026-12-20. Follow
[#62](https://github.com/DenisSergeevitch/whales2human/pull/62),
[#120](https://github.com/DenisSergeevitch/whales2human/pull/120) and
[T02](../theories/current/shared-rhythm.md). Join two annotations on
the actual sound. #120 uses spacing inside a click. Here the cue is
a coda beginning on the same recording. The strongest rival is that
the two annotations pick up **the same pulses**.

## Scope before joining times

Use all 12 shared trimmed basenames in S62R Remote (Gubnitsky et al.,
Haifa tables and mono WAVs from #62) and
[Mevorach et al.](https://doi.org/10.1038/s41598-025-23733-1)
[IPI_dataset.xlsx](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx),
SHA-256 `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e`.
Each has one date, sheet and kind, all first clicks. Inspected names,
counts (2,094 IPI rows), dates, WAV lengths and headers, one coda row
and unrelated example IPI rows. Earlier work used these coda starts and
some waveforms. No cross-table timing or scores seen. Split by day
in March 2023, 1–4 development, 7–15 reserve (four days each).
Treat as two subsets of a shared archive. Do not select rules on either.

## Locked test

1. A is an annotated coda opening. B is a mark in a recording targeted
   at an individual beginning a dive. Neither table proves an individual
   source. Use elapsed seconds as published. Work inside the WAV extent,
   flag outside rows. Validate the common clock by checking whether the
   2–20 kHz absolute peak within 2 ms of a mark exceeds that 50 ms
   earlier (same causal order-four bandpass). Require >60% wins for
   each table in a file with ≥10 testable marks each, else flag that
   file as unverified. Report all, restrict the guarded analysis to
   verified files. No lag search.
2. At B predict that the next B mark will arrive within 300 ms.
   Condition on consecutive marks 20 ms to 2 s apart with one earlier
   gap also in that range. No bridging and no missing-as-silence.
   Use every IPI row regardless of the interval estimate. A coda
   starting 40–300 ms before B doubles the odds of a quick return.
   Use latest qualifying start. This is a retrospective forecast
   assuming the label is supplied at onset, even though manual
   classification could require information from later in the series.
3. History probability = (1 + rapid count)/(2 + gap count) among the
   latest five consecutive eligible gaps up to B. Compare unchanged
   history, half odds, double odds after a coda 1.04–1.30 s earlier,
   and all circular shifts of the cue indicator over scored anchors
   within recording, retaining activity and outcome runs. Enumerate
   exact mean shifted loss and simulate 999 independent nonzero file
   offsets (seed 125) for the upper tail of savings, keeping singletons
   fixed. Compare Brier loss per day then average days. Report all
   date deletions, counts, errors, exclusions and example conflicts.
4. **Assignment challenge.** Remove triples where previous B, anchor B
   or next B is within 2 ms of any annotated coda click. Also remove
   any B triple with a missing phase IPI or a phase IPI range >0.20 ms.
   Require verified clock. Show time screening separately, count shared
   marks versus ±50 ms offsets and check if shared marks pick exactly
   the same peak sample within their two 2 ms windows. Exact peak
   reuse rules out treating those two measurements as independent
   evidence for different whales. Later information only screens
   attribution. A consistent IPI can still pool animals.
5. Seek ≥.002 gain in each split, better than every rival, rotation
   tail ≤.05, positive after each date deletion and after guards.
   Require ≥10 exposed forecasts across ≥2 dates per split before
   and after guards. Nonpositive raw gain with support retires the
   rule in that split. Insufficient support or ambiguous clocks are
   inconclusive. An apparent gain lost to shared clicks fails as a
   listener claim. Never infer hearing, silence or a response from
   a single microphone or a detector mark. A verified recipient
   forecast requires independent tags and measured propagation.

Commit code before scoring reserve. Independently recount timestamp
joins and predictions. Use an external D containing Remote and the IPI
workbook. No audio or source tables in git.

```sh
python3 -I experiments/coda_sonar.py "$D" --split dev --details
python3 -I experiments/coda_sonar.py "$D" --split reserve --details
```

## T-126 · Before opening reserve

[PR #126](https://github.com/DenisSergeevitch/whales2human/pull/126).
The five development WAVs ended before all 466 IPI timestamps.
The clock check favored coda times in 300/302 tests. The forecast
had zero eligible cases. Keep that failure, the 40–300 ms rule and
the no-lag-search restriction. Matching names might link different
windows of a source file. To distinguish an offset of the entire
table from missing coverage, additionally print first and last B time,
WAV duration and the number of B rows that **must** be outside even
if the WAV starts anywhere. Bound this by counting the largest group
of B timestamps spanning less than one WAV duration. This uses no
audio alignment and gives no offset to the forecast. Report the same
bound for all seven reserve files, without reference to cue outcomes.
Attribution remains unresolved, even for an in-range timestamp. Do
not retune the rule if clocks fail. Seek the original extraction log.

## After both splits · Can a simple crop explain the failed clock?

At cf1e669 the reserve has 165 raw forecasts in CETI23-225. The rule
saved .0014210 but just 83/181 IPI times won the level test, against
270/270 coda clicks. All four close pairs pick the same peak. None of
this establishes that the IPI table belongs on this clock.

The forecast and the no-lag-search check above are finished. Do not
change any forecast or claim a new independent test. A separate forensic
diagnostic might help the next analyst locate the original audio.
All twelve WAV lengths are within .1 ms of whole seconds. If these
are simple integer-second crops of a longer recording with the same
sample rate, can a single start offset predict the strongest local
peaks on other seconds in the same file? No use of coda times or
response labels in picking offsets.

For each candidate whole-second crop start from zero to the last IPI
timestamp, center each available IPI mark on the local waveform. Require
.252 s either side. Give a hit if the absolute filtered peak in ±2 ms
strictly exceeds all ten equivalent peaks at ±50, 100, 150, 200 and
250 ms. Select by (hits − n/11)/sqrt(n) in **even** source seconds,
minimum ten tests in each parity, earliest maximum. Require at least
half hits in each parity and more odd hits than each of ten comparison
positions evaluated as the center. Show odd results at zero too.
Odd seconds are a check within the same recording and can share local
audio near boundaries. Do not infer identity or recompute any
behavior score at a selected offset.

Also count how often an arbitrary integer-second displacement of all
181 in-range IPI annotations on a circle of 130 seconds gives at least
four identical peak picks near coda marks in CETI23-225. Compare zero
to all 129 nonzero rotations. This challenges incidental peak reuse
in dense coda regions. It cannot certify the clock or a signal path.

## After the crop diagnostic · What does the clock recover?

At 50d0bb3 only CETI23-225 passed. The best even-second choice was
20 s with 80/87 peaks strongest, and odd seconds gave 86/92 vs
5/94 at zero. One of the 129 circular shifts produced 53 shared peaks.
Check **without wrapping** how many B rows in [20, 20 + duration)
land within 2 ms of coda annotations and how many pick the same peak.
Show ±50 ms offsets, half-millisecond and one-millisecond tolerances,
distinct series and a multi-click example. Check odd-second winners
separately for B marks farther than 2 ms from every coda. If association
with annotated codas drove the match, there may be no independent
clock check left. Also compare the raw PCM absolute peak and give
the range of times across matched clicks. This is a reuse audit
on observed data. No revised behavioral forecast.
