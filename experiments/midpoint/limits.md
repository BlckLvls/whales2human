# Could another adjustment size work on these very same returns?

[Forecast](../../theories/failed/sonar-midpoint.md) · [Replay](README.md) · [Decisions and changes](../sonar-midpoint-plan.md)

These are post-score inequalities on fixed assignments. They address
the objection that a different strength of adjustment would have won.
They give no confidence limit for a population. They say nothing about
a nonlinear rule, a different clock or a separately chosen multiplier
for each day.

Run `python3 -I experiments/midpoint/bounds.py`. It uses the standard
library and [our residuals](scores.csv). The four sets are H for
[S08](../../SOURCES.md#s08-hawaiian-array), B, C (companion including
Rec-A on December 1) and X (extra exposure) for
[S09](../../SOURCES.md#s09-whalesonic). Their scales are 500 and 100
samples per ms respectively. The two offsets are in samples. The last
column is 20 times the adjustment in samples. Empty returns are
unresolved. The table includes the 15 processing misses separately,
omits pre-cut returns and requires a full issue clock. Rows are sorted
within set and date with no recorder timestamps. Pass the path to a
full replay as an argument to check every row. Add `--emit` to
regenerate the CSV on standard output.

## Scored returns only

Let P be the median of B's three previous intervals, L the latest,
a the time of the A cue from B's anchor, and Y the first accepted
return from the same anchor. Set e = Y − P and d = (2a − P)/20.
Angle brackets mean average within each scored day and then across
days. A positive gain is a reduction in absolute error.

    G(t) = ⟨ |e| − |e − td| ⟩

The proposal fixes t = 1. G is concave. Call its right derivative at
zero h and its left derivative at one k. They average d sign(e) and
d sign(e−d), taking −|d| and +|d| respectively at ties. Therefore

    G(t) ≤ min{ ht, G(1) + k(t−1) }     for t ≥ 0.

If h ≤ 0, no positive t can improve on P. If h > 0 > k, the
intersection gives an upper bound h[G(1)−k]/(h−k). In ms, with
positive upper bounds rounded **up** to the nearest 0.001 ms,

| Set | G(1) | h | k | Gain at any nonnegative t, at most |
| --- | ---: | ---: | ---: | ---: |
| H | −1.746212 | −1.746212 | −1.746212 | 0 |
| B | −2.464787 | −1.914365 | −3.000670 | 0 |
| C | +0.366399 | +0.614164 | −0.607602 | 0.490 |
| X | −0.295726 | +0.571984 | −1.042800 | 0.265 |

The narrow miss on C is a statement about these rows. Forcing t to
vary by recording, changing the origin from P to L or reversing the
sign changes the question. The script prints the last two controls
separately. For the preplanned last-gap control replace e with
Y − L but keep d unchanged. At the specified size the gains over
L on H, B, C and X are −4.903671, −2.842274, −0.554193 and
−0.416512 ms. For any shared nonnegative multiplier on that
same correction the corresponding upper bounds, rounded up, are
0, 0, 0.186 and 0.171 ms. No claim here covers missing or wrongly
assigned returns.

## Grant the missing outcomes every advantage

Now compare P + td with **L**. Weight each decision by
1/(number of days with decisions × decisions on its day). Include
all on-time, full-issue opportunities. Keep missing, uncorroborated,
disputed and truncated follow-up. An arbitrary hypothetical value of Y
on any such row can save at most |L−P−td| by the triangle inequality.
This does not assert that a return occurred. The generous upper bound is

    U(t) = Σ scored w (|Y−L| − |Y−P−td|) + Σ unresolved w |L−P−td|.

Negating the second sum gives the lower bound at a fixed t. To find
the maximum upper bound, each summand has the form
w (c + s |x−td|), s = ±1. Start at zero. Cross every positive
knot t = x/d in order, adding 2ws|d| to the slope there. Combine
coincident knots, treat d = 0 as constant and check the final slope.
The entire calculation uses integers and rational weights up to
printing. It gives the exact supremum for unrestricted replacements.
The physical horizon, joint feasibility of the replacements and a
requirement to predict before each arrival can only tighten the upper
bound. No coefficient is selected for reuse.

| Set | Scored / issued | Range at t = 1, ms | Supremum t ≥ 0 | Supremum t ≤ 0 |
| --- | ---: | ---: | ---: | ---: |
| H | 17/41 | [−13.391, +2.107] | unbounded | unbounded |
| B | 424/523 | [−9.527, −1.259] | −0.087891 | +0.328124 |
| C | 563/687 | [−18.595, −6.707] | −6.216583 | −7.186990 |
| X | 445/552 | [−12.989, −3.934] | −3.757398 | −4.144846 |

Rounded to nearest for display. Hawaii's unbounded result requires
both arbitrary missing values and unlimited scale. Even t = 1 has a
positive upper endpoint. Reversing the shift on B is a real limit
of the argument. At t = −1 alone the upper endpoint is +0.048596 ms.

## How the conclusion can break

The next table shows the **largest possible gain over L**. Each
stress is separate. Leave-one-day-out takes the least favorable
omission for L. Late includes every case already returned during
processing as unresolved. Equal decisions gives dense days more weight.

| Set | Drop a day, fixed | Drop a day, t ≥ 0 | Late included, fixed | Late included, t ≥ 0 | Equal decisions, fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | −0.141 | +1.358 | −0.964 | +0.230 | −6.459 |
| C | −4.271 | −4.252 | −6.539 | −6.042 | −5.995 |
| X | −2.153 | −1.954 | −3.417 | −3.219 | −4.573 |

At t = 1 the worst one-day omission on X leaves −2.153 ms. The
across-size column includes t = 0. A positive upper limit permits an
exception under these assumptions. It does not establish a gain.

Finally allow wrong **scored targets** while keeping all eligibility,
priors and weights fixed. On a scored row subtract its actual gain
over L from |L−P−d|. Sort these weighted increases largest first.
The minimum number needed to bring the favorable t = 1 upper bound
to zero or higher is **1, 2, 2** on B, C, X. With equal weight per
decision it is **22, 29, 16**. This is a breakdown calculation,
not an estimate of how often the detector is wrong.

An independent calculation using the original case files agreed on
the extrema. The offline artificial checks compare the sweep and
target count with enumeration on 125 small examples including ties,
missing outcomes, unequal days and slopes of both signs.
