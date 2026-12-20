# A check from local time differences alone

[Failed forecast](../../theories/failed/sonar-midpoint.md) · [Plan](../sonar-midpoint-plan.md#can-the-sign-be-checked-with-no-bearing-angle-at-all) · [Phase from bearings](prior.md)

Suppose that the two series really come from moving animals. Can a
pulse that gets to the recorder early in the beat reach its intended
recipient only late in the beat? We can sometimes check this using
**neither a bearing angle nor the last pulse at the second station**.
The geometry behind this calculation uses one leg of each train's
earlier trip to that station. No response has to exist.

This is an exploratory check on the [same Norwegian views](../../SOURCES.md#s09-whalesonic).
The detector still uses directional *consistency* to form candidate
tracks. The primary selection still uses the 0.40 m assumption
despite the [calibration shortfall](audits.md#calibration). The
following bound needs no angle in degrees, relative buoy orientation
or projected ranges. Unknown constant offsets between clocks cancel
inside the formula. Finding the right pulses and searching the right
band in time still require alignment. A misidentified train or
omitted path can defeat the argument.

## What is measured

At the primary recorder P, mark A1–4 and B1–4. No B5 is used.
Choose one earlier mark Aj and one earlier Bi, i,j in {1,2,3}.
At the companion Q, match **only earlier marks**. Use three gaps.

- On P, p is the time from Aj to A4 and r from Bi to B4.
- On Q, d is the measured time from Bi to Aj **minus** 2ε.
  The actual gap y can have either sign, with y ≥ d.
- Also take P's median M of B's three previous gaps for the
  denominator, as in the original forecast.

Use the [same model](angular-limit.md#model) and allow **both**
sources speeds up to v = 15 m/s. Recorder speeds are at most
u = 10 m/s, common sound speed c between c₀ = 1440 and c₁ = 1510 m/s.
Each pick error is at most ε = 3 ms. Each path can independently
have an excess between 0 and H = 50 m. No path to the candidate
recipient is faster than direct travel at speed c.

## Why the sign can be bounded

Let α, β be the emission gaps Aj to A4 and Bi to B4, and M* the
median emitted B gap. With motion and excess as in the
[earlier derivation](prior.md#measuring-distance-before-the-fourth-pulse-arrives),

    α ≥ L(p) = [(c₀−u)(p−2ε) − H] / (c₀+v)
    β ≤ U(r) = [(c₀+u)(r+2ε) + H] / (c₀−v)
    M* ≤ U(M).

All earlier emission gaps are positive by the minimum 308 ms
primary interval. For the lower bound, the range increase from
an earlier arrival to the fourth is at most vα plus u times the
true recorder gap. Excess can increase by H. This gives L(p),
which is positive on this sample. For the upper bounds allow
the opposite changes. All three inequalities relax at c₀.

Let τ be the elapsed time from B4 emission to A4 reaching B.
At P the true B4 to A4 gap x is at least 0.25 × 0.35 − 2ε =
0.0815 s. The triangle through B at reception yields
cτ + v|τ| ≥ (c−u)x − H > 0, so τ is positive. This also justifies
clipping a negative lower bound at zero.

At Q compare the two earlier paths. The direct distance from
Aj's emission point to Q when it receives Aj is at most the sum of

1. A's movement to A4, at most vα,
2. direct distance from A4 to B when the cue reaches B, at most
   c times the travel duration,
3. B's movement back to its Bi emission point, at most v(τ+β),
4. direct distance from that point to Q on receiving Bi,
5. Q's movement between the earlier receptions, at most u|y|.

Write each direct distance to Q as speed times travel time less
the individual excess. After subtracting the common terms,

    (c+v)(τ+β) ≥ c y − u|y| + (c−v)α − H.

This uses **one** differential excess at Q. There is no A4 or B4
path to Q in that inequality. The right side increases with y.
For d ≥ 0 the smallest (cd−u|d|)/(c+v) is at c₀. For d < 0 it
is at c₁ since v ≥ u. Denote that endpoint by c′. A conservative
lower bound for the fraction of the beat is then

    bᵢⱼ = max(0, (c′d−u|d|)/(c′+v)
                  + [(c₀−v)L(p)−H]/(c₀+v) − U(r)) / U(M).

The fact that the same unknown speed applies to all legs can only
tighten this calculation.

## What counts as a match

[localpair.py](localpair.py) reads only day, file and primary
locators from the [masked lists](prior.md). The cutoff, measured
side of halfway and histories are reconstructed in integer ticks.
Use the previous [waveform matcher](blind-plan.md) independently
for each earlier three-mark train on the companion. Only full
half-second blocks through the pre-buffer cutoff enter. Require
the full search band and at least one strong route **for each
train**. Use the past upper spacing and the same 50 m travel
allowance separately for each train. Repeat with ±1 s for both
regardless of station spacing. Use the same three backward shifts
as before. A coverage failure and a search without any strong
pair are different reasons to abstain.

Keep every combination of broad A and B routes, even conflicting
ones. For each choice take the maximum of the nine bᵢⱼ. Take the
minimum over choices, requiring that one complete pair of routes
is correct. With one bad mark allowed in each, take the minimum
over all two-by-two submatrices of their largest entry instead.
With just one correct individual match per train, allow all the
separate candidate times, even outside complete paths. The smallest
gap for a given pair uses the earliest Aj and latest Bi. Apply
the same entry criterion to all three calculations.

The bound decreases as any Aj gets earlier or any Bi later on Q.
This permits discarding dominated routes for the minimization.
[localcheck.py](localcheck.py) compares all three calculations
with rational enumeration on 250 synthetic sets, including either
ordering and both excess budgets. The shifted comparisons pair a
true and a displaced search only if **both** could cover the whole
band. The same real opportunity can enter up to three comparisons.

### A sharp example and a separate check

[aligned.py](aligned.py) starts with source and receiver trajectories.
It solves backwards for previous emissions and forwards for the
arrival at a moving recipient. In 200,000 artificial scenes the
1,800,000 bounds stayed below the true phase, including 693,509
pairs with d < 0. Every hundredth scene checks both calculations.
The scenarios exercise the inequalities. They do not model a full
detector or typical field frequencies.

A one-dimensional example at 1440 m/s attains equality. The primary
B gaps are 970, 880 and 900 ms and A4 comes 400 ms after B4.
The companion gaps track both earlier histories with **zero drift**.
The true fraction is 0.4800. The largest of the nine bounds is
0.4800. Dropping the 50 m allowance just once would move it past
half, to 0.5159 if omitted at Q, 0.5152 if omitted in L(p) or
0.5167 if omitted in U(r). This example checks timing and motion.
Collinear sources need not pass the local direction tests.
