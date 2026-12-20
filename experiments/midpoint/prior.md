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
