# T-126 · A file name did not put two click tables on the same clock

**Inconclusive for the whale, useful for the next join.** In CETI23-225
the strongest peak check points to subtracting **20 s** from the
first-click timestamps to put them on the published coda excerpt.
Of 180 first-click marks then in the excerpt, **56 coincide with
coda clicks at the same peak sample**, spanning 31 coda series.
The two tables cannot serve as separate whales on that basis.

@vezmenov · [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)
· [frozen plan and additions](../../experiments/coda-sonar-plan.md)
· [replay](../../experiments/README.md#coda-and-first-click-clocks).
Codex chose the question, joined the annotations and checked them
independently. Exploratory, one recovered excerpt. The original
forecast failed its clock and support checks.

## How a small apparent win arose

Start with [Mevorach et al.](../../SOURCES.md#s120-dominica-pulse-intervals),
who measured the interval between pulses **inside** a click (IPI).
Their first-click recordings targeted a diving whale. Also use the
[Haifa coda annotations and WAVs](../../SOURCES.md#s62r-remote-codas)
from [#62](https://github.com/DenisSergeevitch/whales2human/pull/62).
Twelve trimmed recording names coincide, all in March 2023.
[#120](https://github.com/DenisSergeevitch/whales2human/pull/120)
used systematic recordings for its main result and first clicks as
a separate check. This join concerns only the latter. It changes no
score in that work. The coda recordings were already used in #62.

At a first-click table mark B, predict whether the next mark is
within 300 ms, conditional on both adjacent gaps being 20 ms to 2 s
and all three marks being in the WAV. Double the odds if an annotated
coda A began 40–300 ms earlier. History uses up to five consecutive
eligible earlier gaps with one pseudo-count per outcome. This tests
a labeled sequence. Knowing a coda at onset may itself require later
audio. Missing marks do not imply silence.

- Development, March 1–4. Five WAVs with 56 codas and 302 clicks.
  All 466 B marks were beyond their respective clips at face value.
  Zero forecasts.
- Reserve, March 7–15. Seven WAVs with 118 codas and 616 clicks.
  Of 1,628 B marks, 1,447 were outside, eight failed prior spacing and
  eight failed next spacing. All 165 forecasts came from March 13 in
  CETI23-225. No other day remains if we delete this one.
- Rapid returns occurred in 7/18 flagged and 27/147 unflagged cases.
  Brier loss fell from .1410505 to .1396294. Half odds gave .1454674,
  a one-second older cue .1446596 and nonzero rotations .1456628.
  Only 3/164 rotations did at least as well as the rule (simulated
  add-one tail .022). Example miss in sheet R at row 21789, coda row
  47. The probability rose from .143 to .250 but the next gap was
  667 ms. At row 21833 it rose from .429 to .600 before a 141 ms gap.
- Removing triples near coda clicks on that same assumed clock leaves
  153 cases, 4/13 vs 25/140, .1451771 to .1439982. No case survived
  the full check requiring verified clocks and stable IPI. The target
  was .002 savings and ten exposures on at least two dates per split
  before and after the checks. The rotating labels can look persuasive
  even on an unsupported alignment.

## Check the time origin before interpreting a score

The absolute peak within 2 ms of a mark beat the equivalent window
50 ms earlier for **915/918** marked coda clicks but only **83/181**
in-range B marks. No file cleared >60% for both tables with at least
ten tests each. Even with any separate constant shift per recording,
at least 1,108 of 2,094 B timestamps cannot fit into the named clips.
For example CETI23-221 has a 44 s WAV and a B span of 203 s.

After the forecast we tested a possible cause. All durations were
within .1 ms of whole seconds. Try integer-second crop starts on the
WAV, without using coda times or response labels. For each B mark
with room, ask whether the peak beats all ten comparison windows at
±50 through ±250 ms in 50 ms steps. Select the start by excess hits
on even source seconds. Check odd seconds separately. A pass requires
≥10 marks and ≥50% wins in each half, and more odd wins at center
than at any comparison location. The halves can share local noise.
This is a diagnostic on used data, without a new behavior score.

| March | File suffix | WAV s | B marks | At least outside | Chosen start s | Even wins | Odd wins | Best odd rival |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 070 | 75 | 101 | 35 | 140 | 7/25 | 6/30 | 6 |
| 2 | 086 | 27 | 32 | 5 | 167 | 3/13 | 1/13 | 4 |
| 3 | 104 | 45 | 137 | 43 | 124 | 11/49 | 6/44 | 7 |
| 4 | 109 | 99 | 146 | 0 | 208 | 6/32 | 2/32 | 5 |
| 4 | 116 | 33 | 50 | 6 | 302 | 5/22 | 2/21 | 5 |
| 7 | 157 | 82 | 55 | 0 | 102 | 7/28 | 3/27 | 3 |
| 10 | 184 | 40 | 29 | 0 | 61 | 4/12 | 1/11 | 3 |
| 10 | 192 | 31 | 66 | 9 | 101 | 6/27 | 3/27 | 4 |
| 13 | 205 | 45 | 103 | 50 | 140 | 6/25 | 1/23 | 4 |
| 13 | 221 | 44 | 200 | 143 | 214 | 7/25 | 1/23 | 6 |
| 13 | 225 | 130 | 1006 | 723 | 20 | 80/87 | 86/92 | 2 |
| 15 | 232 | 46 | 169 | 94 | 211 | 5/19 | 4/20 | 4 |

Only 225 passed. At zero its center won **7/87 even and 5/94 odd**.
The 20 s choice out of 589 eligible offsets won 80/87 and 86/92.
Removing odd marks near any coda click still gives **63/68**.
Do not reuse 20 s for any other recording.

## Same pulse, two descriptions

Four uncorrected B marks lay within 2 ms of coda clicks and picked
the same filtered peak. Seven of 129 nonzero circular shifts of the
181 marks in 130 s produced at least four, one produced 53. This
suggests why a few shared peaks alone cannot validate a clock.

Now use **all** B marks within the excerpt after subtracting 20 s,
without wrapping. Of 180, 56 are within 2 ms, versus one each when
moved another ±50 ms. All 56 choose identical peak samples in both
the filtered and raw comparisons. There are 56 distinct filtered
peaks from 10.343 to 116.100 s. Tightening to 1 ms leaves all 56
and .5 ms leaves 55. For example, XLS row 41 clicks 1, 2, 3 and 6
pick the same filtered samples as sheet R rows 21819, 21825, 21820
and 21826 respectively. The raw comparison also agrees between
tables. Row order is not necessarily time order.

This is strong evidence for shared detections. It does not show
which source produced them, whether all entries are echolocation,
or whether any whale heard a cue. File names alone give no guarantee
of shared duration, time origin or distinct roles. For the other files
there could be a fractional offset, disjoint excerpts or another
unmeasured difference. An extraction log and original audio would
allow a direct check. On fresh paired tags, exclude shared pulses
before testing the same rapid-return rule with earlier recipient
activity and independent arrival times.
