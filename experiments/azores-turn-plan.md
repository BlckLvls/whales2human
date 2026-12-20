# Does knowing the current coda role help predict which role begins next?

@vezmenov · exploratory · 2026-12-20

A forecast of alternation, following [T02](../theories/current/shared-rhythm.md),
[#47](https://github.com/DenisSergeevitch/whales2human/pull/47)
and [#92](https://github.com/DenisSergeevitch/whales2human/pull/92).
[#113](https://github.com/DenisSergeevitch/whales2human/pull/113)
found no specific rapid impulse warning before contact in
[Burslem et al.](https://doi.org/10.1111/mms.70153). The tag was on a
third whale. Test a different prediction on this independent recording.
Does a nonfocal coda forecast a focal entry and vice versa?

## Before scoring

Use [GUDBK](https://doi.org/10.17605/OSF.IO/GUDBK) Case 1,
12 August 2020 in the Azores, acoustic audit v1 y3htf, SHA-256
`a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604`.
The other cases lack aligned audio. Saw #113's timing, detector results,
article description, initial six acoustic rows, code counts (39 coda rows),
some visual notes and archive metadata. No succession scores seen.
Treat f as focal B, nf as other A, an interpretation to check. A can
pool animals. Do not equate any source with a particular participant
in the collision. No physical response, intent or hearing inference.

Also report the rule on all earlier tagged dates used in
[#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
with the same start conflict and double credit checks. Prior exposure
includes these starts, roles and timings. No fitted parameters, no
training or threshold search. Group by deployment date and report
the new 2020 occasion separately. No other S01 dates or 2023 synthetic
labels. A recording local probability can reflect uneven source activity.

## Fixed prediction

- At a coda onset predict the role of the very next marked coda start
  conditional on a delay of 2–30 seconds inclusive. Use timestamps as
  given, no interpolation. Keep both singular and plural CODA(S) blocks
  as one onset each. Mixed f & nf, ties or contested credits break the
  sequence, never bridge. Skip non-coda events. Require one prior clean
  coda within 60 s of the anchor and keep up to four preceding codas
  in this window. Work within one REC, sheet or clip. Never infer silence.
- Before adding the current label, forecast B by Laplace smoothing
  (1 + B count)/(2 + count) in this recent history. Shift the log odds
  by +log(1.5) on an A start and −log(1.5) on a B start. Also compare
  the opposite sign (persistence) and adding the current role simply
  to the history counts. Score Brier loss per forecast, average within
  date then equally across dates. Show A→B and B→A, all exclusions,
  misses, date deletion and non-overlapping anchor/target pairs.
- Within each recording shuffle single-role labels in place among
  eligible source marks, leaving invalid barriers, times and counts
  intact. Rebuild the recent histories and predictions after each
  permutation. 999 draws, seed 117 and add-one upper tail of savings.
  Compare with the last-label update only after this check. A fixed
  small count and conditioning on earlier roles can fake alternation.
- Require ≥.005 savings over all rivals, tail ≤.05 and positive
  non-overlapping gains in both earlier and Azores sets, plus positive
  earlier gains leaving out any date. Require at least 5 eligible
  forecasts on each of ≥3 earlier dates and 5 in the Azores. Nonpositive
  gain vs prior history on a supported set fails the rule. Smaller
  improvements or missing support are inconclusive.
- Challenge group boundaries by dropping transitions touching a plural
  block on the Azores day. Check delays ≥3 s for second quantization
  and remove windows where the preceding block is still in progress at
  the following onset. Use the first unambiguous single second from
  each singular f or nf start on the Case 1 soundtrack to check whether
  f peaks are stronger. Use max absolute level of 2–15 kHz causal
  fourth-order Butterworth output on channel 0, compare rank probability
  to .5, repeat ±1 s. Omit a sample window if it intersects another
  coda block, treating each audit second as occupied through its end.
  This is a label diagnostic only. The soundtrack cannot prove arrival
  path or the identity of every caller.

Verify by independent enumeration and arithmetic. From the root with D
external to git, archive hashes and commands in the replay notes.

```sh
python3 -I experiments/azores_turn.py "$D" --details --audio
```

## T-117 · Challenge after the table run

[PR #117](https://github.com/DenisSergeevitch/whales2human/pull/117).
At d5a5b27, 21 eligible Azores transitions gave .2082540 → .2408485,
with 11 successive focal repeats from CSV rows 14–29. This could be a
single activity phase. The four CODAS f rows include background notes
and broad blocks can combine several animals. Before looking at audio
or new scores, repeat after blocking all plural rows (including for
history), then separately block the entire longest focal run (rows
14–29 inclusive). Also keep only rows lasting ≤1 s as anchors and
targets, without removing them from history. Finally compare the
persistence rival with within-minute label permutations, where fixed
roles in single-role minutes cannot be informative. Keep the primary
run intact. All additional checks are retrospective.
