# T-108 · A recent entry did not reliably predict an early return

**Two apparent successes, both acoustically uncertain.** On the
seven development dates the forecast got worse. On three other dates
only two recent entries qualified. Both were followed by an early
return. The first two clicks of the purportedly different series were
too similar to pass the planned waveform check in either case.

[#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
counts starts during someone else's coda, using its measured length.
This asks a different question about prediction. One second before B
is due to repeat its last period, does a recent A start help predict
that B will beat that schedule? No length or ending of A is needed.
The result leaves the descriptive overlap count open.

## One decision on B's clock

Let P be the interval between B's last two starts, from 2 to 8 s.
Decide P − 1 s after the later start, provided B has not already
returned. Conditional on the immediate next B mark within three seconds,
predict that it falls **strictly before one second**. Flag A if it
started 100–600 ms before the decision. A includes all other labels
on that recording. We cannot measure silence, direct arrival, hearing
or the time when B prepared to start.

A ridge logistic forecast uses B's previous period, its square, recent
counts of both roles, A entries so far with 100 ms delay and the count
and recency of B's current clicks. The update adds just the flag.
Lower Brier score means better probabilities. Hold out each whole
development date, then train on all seven to score the remaining days.
Average equally across dates. All recordings were used previously,
including for [#19](https://github.com/DenisSergeevitch/whales2human/pull/19).
The [plan](../../experiments/early-entry-plan.md) preceded this contrast.

| Date | Early with flag | Early otherwise | History | Update |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1/1 | 8/16 | .22765 | .22719 |
| 2014-04-24 | 0/0 | 8/17 | .21568 | .21697 |
| 2014-04-29 | 0/0 | 6/14 | .22690 | .22729 |
| 2015-03-02 | 9/18 | 101/209 | .25168 | .25514 |
| 2015-03-19 | 0/1 | 15/31 | .23217 | .23278 |
| 2015-03-26 | 2/2 | 45/107 | .23239 | .23353 |
| 2015-03-31 | 0/0 | 9/17 | .22773 | .22782 |
| **[Development](../../SOURCES.md#s01-dominica-dialogues)** | **12/22** | **192/411** | **.23060** | **.23153** |
| [2016-04-12](../../SOURCES.md#s19a-retagged-deployment) | 0/0 | 9/15 | .21487 | .21461 |
| [2018-05-20](../../SOURCES.md#s04-may-recordings) | 1/1 | 30/58 | .27788 | .27671 |
| [2018-05-23](../../SOURCES.md#s04-may-recordings) | 1/1 | 11/33 | .26669 | .26666 |
| **Transfer** | **2/2** | **50/106** | **.25315** | **.25266** |

The pooled flag slope was +.190 log odds. The expected number of
early returns among the 22 development flags changed from 10.15 to
14.45 for 12 observed. On March 2, sw061b003 rows 1184 → 1188 with
entrant 1185, the chance rose from .509 to .759 and B did not beat
its period. Per-date refitting can change probabilities even on
unflagged rows.

- Deleting one date from the mean leaves a development loss of
  .00051–.00116. Transfer savings .00014–.00072 fall below the required
  .001. The plan required ≥10 flags per set. Only one transfer recording
  allowed any flag rotation (10 decisions, 999 draws, tail .167).
  Adjacent periods can share calls. Development fails, transfer lacks
  support.
- Project the flag back by P and give this phase cue to both models.
  Fresh information still costs .00115 on development and saves just
  .00073 on transfer. An older flag 1.1–1.6 s before decision instead
  gives .22892 and .24988, better than the chosen update. Prior activity
  and common rhythm remain plausible. These are controls on used data.

## Two close examples in May

Read the [original sheets and mono audio](../../SOURCES.md#s04-may-recordings)
in time order. Row order is different. In each series check the first
two marks against nearby pressure peaks. Require normalized absolute
correlation ≥.65 within each series and <.55 across series after
3–20 kHz filtering. These are challenges to a label, never inputs.

| File | B anchor → next | A | Early probability | Minimum within | Maximum across |
| --- | --- | ---: | ---: | ---: | ---: |
| sw140b_Coda_11 | 26 → 27 | 28 | .448 → .492 | .819 | .964 |
| sw143a_Coda_4 | 4 → 6 | 7 | .884 → .901 | .917 | .594 |

Both exceed the across-series ceiling. In the first file A and B
also share the tabulated 3.31 ms inter-pulse interval. This cannot
identify a common source or rule out two similar animals.

## Why the birth labels need separate treatment

On the [2023 birth recording](../../SOURCES.md#s05-birth-encounter)
use SegmentWhale 1 as B. Compare a timing-only label. Sort each
segment by onset and row. Assign a series to B whenever the previous
synthetic B series has ended, otherwise A. This retrospective rule
uses no information about who called.

It reproduces all 3,969 B assignments and 1,582 of 1,762 A assignments,
**5,551/5,731** in total. Of the original A starts, 1,526 fell inside
an earlier B series. No B started within an earlier B. This is compatible
with track allocation and cannot establish how the original labels were
made. Label 1 alone is weak evidence of a stable animal here.

In contrast, the same control applied after scoring matches only
1,062/2,453 development roles (206 B called A, 1,185 A called B)
and 268/533 transfer roles (56 and 209). Dropping three birth series
with internal zero intervals gives 5,548/5,728. The timing rule is
especially effective on this one encounter.

| One encounter, 17 segments | Early with flag | Early otherwise | History | Update |
| --- | ---: | ---: | ---: | ---: |
| Published labels | 13/43 | 551/968 | .31647 | .31671 |
| Timing-only labels | 11/24 | 535/937 | .32342 | .32338 |

Small differences in allocation change the opportunities and the sign
of a tiny gain. These scores cannot replicate a behavioral effect.

## Coverage

| Sample | Records | Series / marks | B | No P | History conflict | Missing or late | Already started | Target conflict | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 101 | 2,453 / 13,891 | 860 | 180 | 69 | 123 | 46 | 9 | 433 |
| Transfer | 31 | 533 / 2,902 | 275 | 78 | 0 | 65 | 24 | 0 | 108 |
| Birth | 17 | 5,731 / 31,367 | 3,969 | 1,932 | 158 | 209 | 632 | 27 | 1,011 |
| Synthetic | 17 | same | 4,149 | 2,184 | 157 | 200 | 623 | 24 | 961 |

Use one tag per development date. Flag 90 disputed role-1 rows before
selection and block all affected eight-second histories, anchors and
returns. Check each start against all other rows' marks within 2 ms,
removing 26, 3, 291 and 270 A starts respectively. Exclude eight
May sheets without complete roles and two disputed sheets. The birth
CSV includes a single onset with no positive gap (row 1625) and
three internal zeros. The count includes those three repeat marks,
as in [T-11](overlap.md). No track spans recording gaps.

Next test on simultaneous tags with independent voice assignment
and enough flagged opportunities on each day. Retain the timing-only
track control. [Replay](../../experiments/README.md#early-entry) ·
[PR #108](https://github.com/DenisSergeevitch/whales2human/pull/108)
