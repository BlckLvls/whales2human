# T02 | Following the other opening increased error

When one voice widened or shortened its second click interval, did the
returning voice do likewise? Moving halfway toward the other voice's
change raised mean absolute error by **3.615 ms** on two Dominica dates.
This exploratory test retires that rule here. [Shared rhythm](../current/shared-rhythm.md)
remains open. Unlike [#34 on tempo](https://github.com/DenisSergeevitch/whales2human/pull/34),
the target is the second gap minus the first within a call.

@TeaOwl used Codex for the [plan](../../experiments/gap-change.md)
(ff6e234), analysis and independent arithmetic check. No fitting or rule
changes after scoring. Use [Sharma et al. S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
from Project CETI and the Dominica Sperm Whale Project.

## Forecast

Take consecutive annotated starts A, B, C within REC. A and C have
local role 1 (putative wearer), B another role. Use supplied labels
without matching rhythms. A must start within five seconds before B
and finish before B. At B's third click forecast C's gap change,
conditional on the next annotated start being role 1 within five seconds
after that click. C's role and timing select outcomes only. This cannot
predict whether a whale replies. Missing marks cannot establish silence.

Repeat uses A's change. Halfway averages A and B. Rotation substitutes
the preceding eligible B within REC and B role, wrapping at the start.
It preserves local activity approximately and can use later calls, so
it is only a control. It moves 51/56 and 13/15 cues (37/42 and 10/13
with buffer). Half of A checks whether averaging helps simply by
pulling extreme changes toward even spacing.

## Mean absolute error in milliseconds

| 2015 date | Triples | Repeat | Halfway | Rotation | Half of A |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 2 | 56 | 27.616 | 28.138 | 26.757 | 24.244 |
| March 26 | 15 | 12.798 | 19.506 | 21.702 | 9.514 |
| Equal dates | 71 | 20.207 | 23.822 | 24.229 | 16.879 |
| March 2, delay over 200 ms | 42 | 31.732 | 31.052 | 29.180 | 25.905 |
| March 26, delay over 200 ms | 13 | 13.458 | 21.466 | 24.323 | 10.048 |
| Equal dates with buffer | 55 | 22.595 | 26.259 | 26.752 | 17.976 |

Halfway helped on 27/56 and 9/15 triples but missed the required 1 ms
gain. Leaving either date out gives **0.522 to 6.707 ms more error**.
Even the buffered March 2 improvement loses to rotation. As a post hoc
check, omit the largest contributing REC on each day. Without sw061b003
(18 triples), March 2 gives 35.16 vs 32.94 ms. Without sw085a002_9376
(5), March 26 gives 23.25 vs 13.00 ms.

In CSV rows 1713–1715 (header is row 1), A widened by 5.2249 ms,
B by 181.6833 and C by 5.2750. Halfway missed by 88.1791 ms against
0.0501 for repeat. In rows 128–130 B shortened by 136.1667 ms while
C widened by 24.5. C started during B, so later clicks could still matter.

## Audit and limits

[Replay](../../experiments/README.md#opening-gap-change) prints every
triple, decoy and error. Only single-tag development dates enter. Other
development dates have multiple views and the six later dates are spent.
March 2 and 26 respectively have 1,284 and 436 calls across 23 and 27 REC
labels. Of 871 and 233 other-role starts, sequential exclusions were
584/119 without preceding role 1, 130/74 old or overlapping priors,
1/0 without follow-up, 50/10 different next roles, 0/0 tied or incomplete,
48/15 already started and 2/0 late. The buffer removes another 14/2.
The 71 triples use 154 and 40 distinct rows across 12 and 6 REC labels.
Triples share calls. REC labels need not represent independent encounters.

A separate decimal calculation sorted all rows by REC and onset and
scanned adjacent triples, reproducing both counts and primary errors.
No identical onset, duration and first two gaps recurred within either
date. This checks arithmetic on the same observations. Two dates cannot
establish population uncertainty. The tag clock does not give arrival
at the animal. Rounded times, echoes, attribution errors, unmarked starts,
prior movement and shared dive state remain unresolved. The buffer tests
timing sensitivity only. On new dates, localize both whales independently,
verify direct arrivals and coverage, and compare against prior movement
and the half-of-A control.

## Can two tags corroborate the pair?

**No triple met the two-wearer check.** This is a coverage gap. In a
[separate plan](../../experiments/gap-change.md#follow-up-before-scoring-the-other-five-development-dates)
(9e6d86d), we kept the same forecast and used only the other five S01
development dates. These recordings have been studied before. Compare
[#65](https://github.com/DenisSergeevitch/whales2human/pull/65) on changes
between calls and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66)
on reassigned credits. Here we use the original annotations only.

Choose the tag with most rows per date. Use other tags only for checking
the same click count and all gaps within 2 ms (strict inequality). A
match uses the complete sequence, so this is a retrospective audit.
The five selected tags contain 771 calls and 421 other-role starts.
The replay lists exclusions before the 30 eligible triples and prints
the row and role of each cross-tag candidate.

- Four triples matched only in part. In rows 3419–3421, for example,
  only B matched a call on the other tag (3515).
- Row 2262 matched both 2481 and 2615. Both flanking calls had wearer
  credit on both tags. We cannot assign that exchange uniquely.
- Rows 2229–2231 matched 2517–2519 one to one, but the second tag
  labels them 3, 2, 3. B lacks wearer credit there. A third animal
  could be involved. The labels do not identify a pair of tagged whales.

### Sensitivity excluding all cross-tag matches

The remaining 24 triples may favor less audible calls. Without a match,
the source assignments remain provisional. Errors are in ms.

| Date and tag | Before screen | Scored | Movable | Repeat | Halfway | Rotation | Half of A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 sw106a | 5 | 5 | 5 | 6.580 | 7.889 | 7.684 | 6.527 |
| 2014-04-24 sw114b | 4 | 4 | 4 | 18.727 | 20.862 | 17.467 | 25.533 |
| 2014-04-29 sw119a | 3 | 1 | 0 | 2.917 | 21.121 | 21.121 | 3.975 |
| 2015-03-19 sw078a | 9 | 8 | 7 | 17.693 | 15.414 | 9.977 | 15.350 |
| 2015-03-31 sw090a | 9 | 6 | 5 | 22.807 | 26.433 | 28.682 | 20.318 |
| Equal dates | 30 | 24 | 21 | 13.745 | 18.344 | 16.986 | 14.341 |

Halfway added 4.599 ms. Leaving out one date at a time gave 1.198 to
6.318 ms more error, including a loss without the single April 29 case.
With the 200 ms buffer the counts fell to 5, 4, 0, 7 and 4. Across the
four remaining dates halfway improved slightly (13.949 vs 14.160 ms),
below the planned 1 ms gain. Rotation did better (12.339 ms), half of A
gave 14.649 ms and leaving one date out changed the sign of the gain.
Thus the improvement cannot distinguish the actual cue from local rhythm.
A separate decimal scan reproduced the row selections and all four mean
errors with and without the buffer. Neither check establishes a response.
