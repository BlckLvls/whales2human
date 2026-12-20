# Does an entry predict that another voice will beat its own schedule?

@vezmenov · exploratory · 2026-12-20

[#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
reports excess starts during another series. That interval depends
on where the series ends and the reverse-time window also shows excess.
Can an entry forecast an **early** start on a clock fixed by the
recipient, with the other series' eventual duration hidden?
See [T02](../theories/current/shared-rhythm.md),
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
on waiting time and [#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
on equal spacing. Here the decision time depends only on B and the
target is the sign of a change in period. Divergent tempo, shared
activity or timing-based separation of roles could explain an excess.

## Fixed sample

- Use local B = role 1 or Focal 1, A = any other role within each
  recording. [S01](../SOURCES.md#s01-dominica-dialogues) development
  106a, 114b, 119b, 061b, 078a, 085a, 090b. Before choosing tags, flag
  both members of same-date cross-tag role-1 matches (same length ≥4
  clicks, every gap within 2 ms), following the review of #19. No
  spent S01 dates. Transfer unchanged to [Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665)
  sw103a in 2016, then the two [S04](../SOURCES.md#s04-may-recordings)
  dates using all complete binary sheets in the launch inventory except
  sw140b_27 and sw143a_8. Verify hashes as in #19. These three dates
  are outside #104's S01. All were used before, including work on
  timing, gaps and audio. No new encounter replication.
- Stress test separately on [S05](../SOURCES.md#s05-birth-encounter)
  with SegmentWhale 1 vs all other labels within each segment. Count
  one day. Check whether labels can be imitated by assigning 1 whenever
  the preceding label-1 series has ended. Compare with a synthetic
  first-free-track allocation on the same starts and lengths. No animal
  identity assumed. This checks how a label rule could create a result.

## Lock before scoring

For each B start b, let P be its interval from the preceding B. Require
2–8 s inclusive. At t = b + P − 1 s, require no further B start yet.
Score once, conditional on the immediate next B mark by t+3 s. Outcome
1 if it arrives in (t,t+1 s), strictly earlier than predicted by P.
Never infer silence. Discard contested B history, anchor or return
(onset within 2 ms of another row's click, or a double credit). Keep
these as barriers. Apply history screen from b−8 s through b. Ignore
A entries with onset conflicts. Flag any other A onset 100–600 ms
before t. Expect a higher early return probability. Use no A duration.

Compare two ridge logistic models. Baseline uses P, P squared, number of
B and A entries in [b−8,b), number of A entries from b through t−100 ms,
and count and recency of b's clicks through t. Add only the entry flag.
Scale by training mean and population SD, zero-variance scale one.
Summed negative log likelihood plus 2.5 times sum of squared slopes,
unpenalized intercept. Leave each whole date out on S01, refit on all
seven for the remaining dates. No tuning. Average Brier loss within
date then equally across dates. Show outcomes and expectations by flag,
individual errors, removals and date deletions. Rotate flags within
recording in time order on transfer, 999 draws including zero shift,
seed 104 and add-one upper tail with fitted coefficients fixed.

Require ≥.001 gain on both sets, positive coefficient, positive gain
on each transfer date and rotation tail ≤.05. Require ≥30 scores and
≥10 flagged in each set across ≥2 dates. Nonpositive gain on a supported
set fails. Otherwise inconclusive if any condition fails. Separately
check 100–600 ms in the previous B period (project t back P) added to
both models and a 1.1–1.6 s older placebo flag in place of the real one
with refitting. Require positive gain controlling projected phase and
more gain than the older flag. Check May flagged rows against first
two waveform marks on both series, as a diagnostic only. Use 3–20 kHz,
local peaks within 2 ms, ≥16 times median power, correlation ≥.65
within each and <.55 across at ±.2 ms. No evidence of hearing.

Verify with independent arithmetic. From the repo root, D outside git.

```sh
python3 -I experiments/early_entry.py "$D" --details
```

## T-108 · After the primary run at 9fb47d2

[PR #108](https://github.com/DenisSergeevitch/whales2human/pull/108).
Development lost .0009315 on 433 cases and only two of 108 transfer
windows were flagged. Both improved, but neither met the audio check.
Synthetic assignment agreed on 5,551 of 5,731 S05 binary roles. Keep
the prediction fixed. Is high agreement specific to S05? Apply the same
synthetic first-free rule independently to each recording across the
other days. Report agreement, both kinds of errors and actual A
starts inside a preceding role-1 series. For S05 also count B starts
inside an earlier B. Check whether the three internal zero-gap rows
flagged in [#11](https://github.com/DenisSergeevitch/whales2human/pull/11)
change the assignment comparison if excluded. No inference about
the annotators' procedure. This is a label diagnostic, separate from
the question of how to calibrate a rotation test for simultaneous starts.
