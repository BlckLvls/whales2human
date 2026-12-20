# How much overlap remains without role labels?

@vezmenov · exploratory methods check · 2026-12-20.
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
reports 663 cross-role starts inside another coda against 374.6 under
circular shifts on seven S01 development dates. Does that 1.77 ratio
require coordinated callers? [#35](https://github.com/DenisSergeevitch/whales2human/pull/35)
and [#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
motivate a control. If simultaneous events are put on different
tracks, rotating one track can manufacture a large ratio even if
the starts were independent. #104 itself warns against S05 labels.
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
uses a different null. This check is about the specific overlap count
in #104. It is not a forecast made before B begins.

## Before scoring

Read #104's report and code. I have seen earlier opening, overlap and
source-assignment analyses including #11, #62, #97, #108 and #126.
No new decomposition or simulation yet. Use [S01](../SOURCES.md#s01-dominica-dialogues)
development only, most populated tag per day (alphabetic tie).
No contact with animals or inference that a coda was heard. A and B
are ordered annotations in one REC. No claim for role 1 as a wearer.
Give counts by day, deletion range, source rows and exclusions.
Reproduce the 663 using #104's B copy screen for each ordered pair of
roles. A copy starts within 1 s of any A, same number of gaps, every
gap within .002 s. Rebuild durations from positive gaps. For the
decomposition use all roles, then screen both ends by removing **all**
marks having such a copy of any different role in the same REC,
retaining original recording spans. Report a conservative challenge
removing all starts within .1 s of any other onset irrespective of role.

- For each REC, fix its span L from first start to last click. Count
  strictly interior onsets with multiplicity (one point per ordered
  pair). Ignore self-pairs, retain ties as zero. Abstain for zero L,
  and keep single-role recordings for the label-free calculation.
  Exact circular expectation for A is its duration times the number
  of eligible B marks divided by L. Compare sum of counts to sum of
  expectations, (i) across roles, (ii) ignoring all roles. The two
  ratios differ by the observed fraction across roles divided by
  its expected fraction. Show these components and same-role counts.
- On the same starts replace all roles by integers. In time order
  assign the lowest positive track free at the onset. Compare to
  the published labels and the exact mean for random permutations of
  labels within REC. The latter preserves counts but permits a
  single role to overlap itself. No assertion that this is the
  actual annotation procedure or that a whale can do that.
- **Counterexample.** Generate each start independently uniformly on
  its REC circle with fixed duration, all marks before exclusions.
  Form artificial tracks as above at sorted starts, ignoring occupied
  tails from before the cut for assignment. Count overlaps including
  those across the cut, so the role-free expectation is exact.
  Also carry original labels with the independently moved marks.
  Run 999 draws, seed 104. Show median, central 95% and frequency
  reaching 1.77 for all three ratios. Retain the counterexample if
  generated tracks reach 1.77 in ≥5% of runs while the other two
  medians stay within .05 of one. If fewer, this particular generator
  fails. It can disprove sufficiency of the ratio alone, never the
  biological hypothesis or the published count.
- Check **anonymous** timing beyond #104 on [S05](../SOURCES.md#s05-birth-encounter)
  (one encounter, ignore SegmentWhale) and S62R (#62, all 33 Haifa
  Remote sheets, no roles, separate CETI22 and CETI23). Never combine
  these as independent days. Group within source recording. Same
  definitions for starts, durations and L. Report ratio and range
  dropping each recording, including the .1 s guard. These are
  previously inspected data and boundaries can reflect annotation.
  If unlabelled S01 ratio stays above one removing any date and under
  the .1 s screen, retain temporal clustering as a remaining rival.
  Values near or below one against this uniform reference cannot
  rule out synchrony against a refractory or activity-matched model.

No fits, no settings selected on later dates. Independently recount
with pair enumeration, check finite-sample expectations by hand and
replay with input hashes. Record any changed decisions before scoring.

```sh
python3 -I experiments/role_free.py "$D" --details
```

## T-129 · Challenge after observing the counts

[PR #129](https://github.com/DenisSergeevitch/whales2human/pull/129).
At 651bc48, 663/374.725 after the directional copy screen. All 665
unscreened interior pairs have different roles. Role-free ratio 1.017
on 103 RECs, including 39 with a single role. Allocating tracks to
uniform starts gave median 2.519. Two reasons this could be misleading
are the inclusion of single-role recordings and the strong preference
for track one in the artificial generator.

Before recomputing, limit the unfiltered data to the same multirole
RECs for both counts. Second, repeat the generator with empirical
role frequencies within each REC. Visit starts in order, keep the
mark's original role if available, else allocate the lowest available
original role and if necessary an extra track. Record how often labels
must change, and how often the resulting ratio reaches 1.77. This checks
an intermediate labeling mechanism. It cannot establish actual practice.
Run the same independent starts and preserve the original generator.

Finally hold roles and **all** their gap patterns fixed and rotate the
complete train for each role by its own random circular shift. This
retains self-overlap restrictions. Compare the total overlap count,
now ignoring labels after the rotation, with the original 665.
Include wrap at both ends in the null. Analytic expectation is the
original cross-role expectation plus the fixed circular same-role
count. Use 999 draws, seed 129. This should recover the original excess
if respecting each speaker's own clock matters. Keep all versions.
