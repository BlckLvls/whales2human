# T-117 · Did the other voice come in next?

**The alternation rule lost.** Only four of 21 eligible transitions on
the Azores tag switched roles. Betting on a switch made the probability
forecast worse on this recording and on nine of ten earlier dates in
Dominica. Simply adding the current label to the counts did better in
the Azores than either a fixed push to alternate or one to repeat.

@vezmenov · [#117](https://github.com/DenisSergeevitch/whales2human/pull/117)
· [plan and challenge](../../experiments/azores-turn-plan.md)
· [replay](../../experiments/README.md#azores-turns).
Codex chose the question, wrote the analysis and independently checked
the cases. This is exploratory. The Azores encounter is separate from
the Caribbean data. [#113](https://github.com/DenisSergeevitch/whales2human/pull/113)
already looked at the same film for impulses before contact.

## Which role starts next?

[Burslem and colleagues](../../SOURCES.md#s117a-azores-audit) recorded
three whales on 12 August 2020. Whale 3 wore the tag. Whales 1 and 2
made head contact. Use the authors' acoustic audit, treating f as
focal B and nf as nonfocal A. That reading is tentative. A could pool
two animals. Even an A→A transition could involve two different whales.
The filmed contact itself is outside the prediction target.

At a coda block start, condition on the **very next marked coda block**
starting 2–30 seconds later. Predict B, updating from the last one to
four earlier clean roles within 60 seconds by adding one pseudo-count
per role. Multiply the resulting odds of B by 1.5 after A and divide
by 1.5 after B. Compare to ignoring the anchor, reversing the multiplier
and adding the anchor as just one more observation. The start and role
must be supplied by an annotator. Classification can use later audio.
This is a conditional sequence test, without an online source detector.

The audit has 59 rows including 39 coda blocks (17 f, 19 nf, 3 mixed).
Mixed labels and both starts at 09:37 break history. Of the 34 remaining
anchors, six lacked history, three faced an ambiguous next block and
four fell outside the time range. We never skip over a contested coda.
One annotated block can include several codas. Skipping non-coda
events assumes no information from nearby buzzes.

For comparison use the seven [S01](../../SOURCES.md#s01-dominica-dialogues)
development views from [T-37](../current/entry-motion.md),
[S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a and
[S04](../../SOURCES.md#s04-may-recordings) May 2018 sheets. As in
[#108](https://github.com/DenisSergeevitch/whales2human/pull/108),
exclude the two disputed sheets and eight with incomplete
role fields. B denotes role 1 or focal. Break at onsets within 2 ms of
a different row's click. Also block both S01 role-1 copies on different
tags of the same day with equal count ≥4 and every gap within 2 ms.
This conservative screen can discard real matches. The 132 recordings
have 2,986 marks, 95 blocked, 185 without history, 116 without a next
mark, 43 followed by a blocked mark and 965 outside the lag window.
Earlier studies already examined these dates. No model was fitted.

## Results

Lower Brier loss is better. Rates count switches within each starting
role. Scores average cases per day and weight days equally.

| Date | A→B | B→A | History | Alternate | Repeat | Add anchor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12/35 | 4/23 | 0.2172270 | 0.2488383 | 0.1982423 | 0.1947452 |
| 2014-04-24 | 13/19 | 1/9 | 0.1717262 | 0.1679709 | 0.1952178 | 0.1947048 |
| 2014-04-29 | 2/30 | 1/12 | 0.0803241 | 0.1157477 | 0.0595208 | 0.0649775 |
| 2015-03-02 | 95/447 | 122/223 | 0.1654851 | 0.1814288 | 0.1643875 | 0.1645518 |
| 2015-03-19 | 18/53 | 22/39 | 0.2025121 | 0.2120222 | 0.2089062 | 0.2058298 |
| 2015-03-26 | 64/133 | 31/90 | 0.1879646 | 0.2040534 | 0.1888031 | 0.1915262 |
| 2015-03-31 | 4/144 | 8/22 | 0.0773327 | 0.1103327 | 0.0590944 | 0.0640422 |
| 2016-04-12 | 11/58 | 6/17 | 0.2067778 | 0.2412834 | 0.1848793 | 0.1820987 |
| 2018-05-20 | 29/60 | 38/80 | 0.2485833 | 0.2552767 | 0.2574717 | 0.2527442 |
| 2018-05-23 | 12/20 | 26/68 | 0.1691698 | 0.1739150 | 0.1821016 | 0.1834626 |
| Dominica (1,582) | 260/999 | 259/583 | 0.1727103 | 0.1910869 | 0.1698625 | 0.1698683 |
| 2020-08-12 | 3/8 | 1/13 | 0.2082540 | 0.2408485 | 0.1856684 | 0.1820405 |

The planned minimum saving was .005 against every rival, with positive
disjoint and date-deletion checks and upper tail ≤.05. Support was
adequate by the plan. Loss rose by .01838 in Dominica and .03259 on
the new occasion. Even deleting one Dominica date, savings range from
−.02084 to −.01648. The one Azores occasion cannot give a between-day
interval. Shuffling clean labels within each recording 999 times,
rebuilding histories on the fixed time grid, gave average savings
−.01645 and −.00391 and upper tails .794 and .952. Whole-recording
shifts in activity and local bouts need not be exchangeable.

At audit row 12, A was followed by B six seconds later. Raising the
chance of B from .333 to .429 helped. At row 14, lowering it from .250
to .182 hurt when B started again seven seconds later. At row 5 the
odds shift raised B from .500 to .600, but A returned after 24 seconds.

| Challenge | Dominica n | Saving | Azores n | Saving |
| --- | ---: | ---: | ---: | ---: |
| Disjoint anchors and targets | 1,102 | −.01078 | 11 | −.04369 |
| Delay ≥3 s | 1,353 | −.02235 | 17 | −.03708 |
| Anchor ends before next start | 1,582 | −.01838 | 21 | −.03259 |
| Both blocks singular | — | — | 16 | −.03482 |

**After scoring**, we challenged eleven successive B repeats in a
single run. Blocking that entire run, rows 14–29, leaves nine forecasts
and saving −.02392. Four plural f rows have background notes. Treating
all plural blocks as barriers leaves 15 and −.03858. Requiring both
durations ≤1 s leaves 13 and −.03906. The repeat rival saved .02259
against history in the full clip but lost to counting. Shuffling within
clock minutes gives mean repeat saving −.00155 and upper tail .072.
A one-role minute cannot change in this check. Shared activity remains
a plausible source of repeated labels.

## Do the labels sound different?

On channel 0 of the published film, use the absolute 2–15 kHz peak
in each singular block's start second, omitting mixed, tied and
overlapping coda windows. The probability of a higher f peak, splitting
ties, was .656 (12 f, 15 nf). One second earlier it was .607 (9, 13)
and one later .828 (12, 16). The compared rows can change with the
offset. This weak diagnostic is sensitive to rounding, other noises
and the soundtrack mix. A single hydrophone cannot separate direct
paths, echoes and individual listeners here.

Retire the fixed odds change. For an actual recipient forecast seek
independently localized series on several days with continuous coverage
and individual pre-call activity. Predict the next identified source
without needing the future delay. These results establish neither
silence nor a behavioral response.
