# T02 | Will the second gap widen?

Exploratory S01 test by @TeaOwl with Codex. Saw launch results, PR titles,
header, role frequencies and first row before scoring. Unlike #34 on tempo,
predict signed change in milliseconds (second gap minus first).

Use only single-deployment development dates March 2 and 26, 2015 (sw061b,
sw085a). No fitting. Within exact REC sort by TsTo. Take consecutive role
1, other positive role, role 1 triples. At the other role's third click
predict gap change on the next annotated start conditional on it being
role 1 within five seconds. Require previous wearer start within five
seconds before cue onset and completed before it. All three need two
positive gaps. Reject tied starts and a wearer already starting by cue
click three. Also check a 200 ms buffer after that click.

Compare repeating the wearer's last change with moving halfway toward
the cue. Shared rhythm or averaging could mimic copying. Cycle cues
by one eligible case within REC and cue role (wrap, singletons fixed).
Also halve the prior change toward zero. Report rows, exclusions and
absolute errors via python -I experiments/gap_change.py ../tea-dialogues.csv
(S01 ledger hash). Require equal-date MAE at least 1 ms below persistence,
positive gain on each date and lower error than both controls overall
and with buffer. Report leave-one-date-out range. Failure retires this
rule here. Missing date or no movable cues leaves comparison inconclusive.

## Follow-up before scoring the other five development dates

Keep the two original scores separate. After seeing them and the related
PRs #65 (between-call tempo) and #66 (credit audit), test the same frozen
rule on sw106, sw114, sw119, sw078 and sw090. No later dates. These are
previously studied recordings, so this is exploratory. Use the tag with
most annotated rows per day (alphabetical tie break). Other tags serve
only to check assignments. Match equal click counts with every gap less
than 2 ms apart across tags that day, regardless of role or start time.
Keep the original adjacency even when excluding ambiguous calls.

Strict check: each of A, B and C has exactly one match, reciprocal and
on the same second tag, in the same order and REC there. Require one
non-wearer role for A and C there and wearer for B. Check that elapsed
times from A to B and A to C agree within 50 ms between tags to reduce
accidental matches. This retrospective check conditions on C and cannot
serve as a live detector. Broader sensitivity: exclude any triple with
any cross-tag match, even when labels agree. This avoids disputed
credits but can select less audible calls. Report all intermediate losses.

Use the original errors, buffer and controls separately in each subset.
Require at least two scorable dates with movable cues on each for a
verdict, otherwise report a coverage gap. Apply original gain criteria
across scorable dates. No changing thresholds or substituting tags.
Run the same command with --multi. Verify row triples independently.
