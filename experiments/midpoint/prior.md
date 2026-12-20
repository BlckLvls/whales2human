# Can we diagnose a late cue without knowing what happened next?

[Result](../../theories/failed/sonar-midpoint.md) · [Original four examples](angular-limit.md#which-half-of-the-beat) · [Audit plan](../sonar-midpoint-plan.md#audit-the-outcome-conditioning-of-the-four-examples)

The first phase check recovered 73 histories from truncated signals.
We started with 424 **scored** returns. Choosing those 424 already
used a future observation. In addition, the practical travel gate in
the earlier route search need not capture all paths allowed 50 m of
excess length. Both issues matter even if every calculation inside
the selected sample is correct.

This further check on the same [S09](../../SOURCES.md#s09-whalesonic)
recordings starts from the original single-cue detector. It does not
read the outcome tables. It makes no change to a forecast. The
measurements remain exploratory under the
[failed calibration](audits.md#calibration). This audit was designed
after seeing the first four examples.

## What is available

Keep a cue when the primary record reaches issue time and no
compatible B pulse has appeared by the preceding cutoff. This includes
a return in the last 50 ms, since the method does not yet know about
it. Reread the primary pressure through issue, strip the buffered
marks and verify the two histories and features. Never ask for B5.
Use only completed half-second blocks through **cutoff** in both
waveform windows for the matching step. The final 50 ms of the
primary waveform can inform the original detector before cutoff.
The independent waveform comparison does not get this segment.

B and C reverse primary and companion roles, except for missing
Rec-B Top on December 3. C means Rec-C except Rec-A on December 1.
There is no independent-encounter comparison between these views.
Each candidate uses two histories, each with four clicks. Even when
checking three earlier B marks at the companion, B4 is needed on the
primary to issue a prediction and measure the angle.

## Travel and coverage

Use the [same physical model](angular-limit.md#model). For a primary
B mark use the most recent nominal whole-second separation of the two
stations in three dimensions. [The band file](prior-spacing.txt)
stores changes as second = floor(metres/10) within each slice. The
code uses only the most recent band, never its duration. If the
lower bin edge is d metres and the observation is r seconds into
that second, set

    D_min = d − 2ur,    D_max = d + 10 + 2ur.

Position and pick errors are added separately. At the two physical
arrival times the separation is at most
D_max + 2ρ + 2uε + u|h₀|, with h₀ the actual arrival difference.
The difference in direct ranges is bounded by that separation. The
two nonnegative path excesses can differ by at most H. So the
absolute **measured** delay must be at most

    (D_max + 2ρ + 2uε + H)/(c₀ − u) + 2ε.

Take the largest bound over the marks being sought at H = 50 m,
round up to milliseconds and use that band for both tests. Keep
28 extra samples for peak alignment and 400 for waveform extraction.
Abstain on incomplete coverage or a missing primary waveform window.
The very same cutoffs apply to the three time-displaced comparisons.
A shift moves only the center of the companion search. The band width
stays the same. Some displaced comparisons fit when the actual one
would run off an edge. Report common support separately.

This use of the latest past track point removes a dependence on
the future *minimum* or *maximum* separation over a slice. The
[conversion code](../../SOURCES.md#s09p-whalesonic-processing)
specifies a nominal instrument depth and includes smoothing of GPS
positions. Only prefix availability in the released products has
been checked. Motion error bars are assumed, not calibrated here.

## Measuring distance before the fourth pulse arrives

**Four-mark search.** Apply the [independent matching rules](blind-plan.md)
to B1–B4 alone. Require a strong route. Include all broad endpoints
and any additional four-mark endpoints from [the original detector](paired.py)
on the same companion prefix. No match to A on the companion is
needed. Use the largest delay, with the raw primary locator as origin,
in the [range inequality](angular-limit.md#range-from-one-extra-timestamp).
That gives a lower bound L₄ on the primary range plus half the excess
of the B4 path.

**Three-mark search.** Separately use the same waveform, drift,
correlation, direction and strength rules only on B1–B3. This can work
before the fourth pulse could have crossed the baseline. For each
candidate path, from each matched pulse i get Lᵢ by the same inequality
with D_min at that pulse. Let Δ equal the measured primary gap i to 4
plus 2ε, and sᵢ the direct range at i. Then

    sᵢ ≥ Lᵢ − H/2
    G ≤ ((c₀ + u) Δ + H)/(c₀ − v)
    s₄ ≥ Lᵢ − H/2 − uΔ − vG_max.

Here G is the elapsed time between emissions. Arrival order implies
emission order in this calculation. The smallest allowed true arrival
gap is 0.35 × 0.88 − 0.006 = 0.302 s, longer than H/(c₀ − u).
If emission order were reversed the measured separation before pick
error could be at most H/(c₀ − u). For positive G, the primary's
advance and source movement can shrink the distance by at most
uΔ + vG, and the extra path can shrink by H. Hence cΔ ≥
(c−v)G − uΔ − H. Taking the lowest c gives the stated upper bound.
The derived lower bound on s₄ also bounds s₄ plus half its excess.

Take the greatest of the three bounds for each route, then the least
of those results over **all** broad routes. This requires one route
with three correct secondary matches. As two challenges, take the
second largest per route (two correct on some route suffice) or the
minimum over every single candidate at every mark, including candidates
that failed to form a route (only one correct match anywhere needed).
The last calculation still requires strong-route support to enter the
comparison. It relaxes the assignment assumption on that fixed sample.

**Phase.** Keep the smaller primary angle estimate and reduce it by
30°, down to zero. Use H = 50 m. As a sensitivity take H = 0 and
no angle reduction with the same searches. In each case the
[phase lower bound](angular-limit.md#which-half-of-the-beat)
uses the resulting nonnegative lower range at B4. Compare strictly
with ½ among cues earlier than ½ at the primary, and with ¾ among
all cues. None of these bounds requires B to respond. They require
a true geometric angle at least as large as assumed, a correctly
identified primary train, and the specified companion support.

## Direct checks of the limits

[An independent simulation](motion.py) follows the station and
source positions to the actual moving points of reception. The
same 100,000 random motion scenarios run at H = 0 and H = 50 m,
with velocities at the limits, extra paths at the endpoints of
the interval, pick and position errors, and angles overestimated by
up to 30°. The calculated phase floors stayed below the actual
phases in both runs. Every hundredth case also checks the scalar
implementation against the independent one. A collinear construction
leaves just 0.030 m slack in the B4 range bound. Ignoring the time
allowed by H in G_max would overstate the range by 0.496 m. Omitting H
from the two-sided gate can miss by 34.965 ms on either side. These
examples check mathematics and code. None verifies field assignments.

### Packet 78 at two deadlines

In the [selected example](angular-limit.md#a-test-on-the-selected-example),
the other station is **Rec-A**, unlike the scheduled companion Rec-C.
Using [band.py](band.py) with the wider gate gives the following
counts. The B4 search used a waveform prefix. The remaining searches
are alignment checks on the complete clips.

| Station | History | Original → widened radius, ms | Broad before → after | Strong after |
| --- | --- | ---: | ---: | ---: |
| Rec-A | B1–B4 | 412 → 453 | 25 → 25 | 2 |
| Rec-A | A1–A4 | 412 → 454 | 13 → 13 | 2 |
| Rec-A | B1–B5 | 412 → 453 | 40 → 40 | 2 |
| Rec-C | A1–A4 | 494 → 531 | 21 → 21 | 4 |
| Rec-C | B1–B5 | 494 → 530 | 129 → 129 | 2 |
| Rec-D | A1–A4 | 395 → 433 | 20 → 20 | 5 |
| Rec-D | B1–B5 | 395 → 432 | 0 → 0 | 0 |

No new broad route. The span still includes both signs at Rec-A
and runs from −603.02 to −564.90 ms at Rec-C. No B5 route
emerged at Rec-D. These are all the paths under the **specified
screen**. Widening a travel band does not remove the other filters
or resolve the two-omission [counterexample](opposite-order.md).

- By issue at 81.0460725 s the block ending at 81 s is complete.
  The latest B4 delay remains +43.17 ms, including the original
  detector's one alternative. Use the lower spacing 539.397 m
  from the preceding whole second and the smaller 110.71065°
  estimate, in place of 550.9165 m and 110.7173°. The earliest
  measured gap bound decreases from 182.655 to 177.615 ms at H = 0,
  and from 127.953 to **122.915 ms** at H = 50. Values rounded
  to nearest. Both still exceed 105.43 ms conditional on that angle.
- The stricter cutoff was 80.9960725 s. The last block above is
  **3.9275 ms too late**. At the last usable block ending at 80.5 s
  the full B4 band is unavailable. Searching only B1–B3 at Rec-A
  gives 14 broad routes and **zero strong**. Abstain. This specific
  argument cannot be made under that earlier deadline with these
  detectors.
