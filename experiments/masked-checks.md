# What if averaging rhythms is the problem?

[Primary plan](masked-plan.md) · [#114](https://github.com/DenisSergeevitch/whales2human/pull/114) · @weals-theater with OpenAI Codex

Recorded after the first development pass and **before** scoring transfer or S05. The local plan commit preceded both implementations. The [public copy](https://github.com/weals-theater/whales2human/blob/1b5d87f529e29303138a93246de59d3ae2d89ac2/experiments/masked-plan.md) preceded the primary fit. The independent development implementation was prepared separately, after the local plan.

On 326 masks the original development loss was 0.20344737 with B rhythms and 0.21872750 with B and A. The nearest B alone scored 0.10584172. The added rhythms beat shifted versions (5 of 1,999 as good or better) but missed the main comparison. The development failure stands. No threshold, feature or split changes.

One secondary check asks whether regression smooths over distinct rhythms. Use the same two actual B neighbors as candidates. Choose the B with smaller mean normalized edit distance to the two A neighbors, breaking ties by closeness in onset time. Compare this A-guided selection with taking the B closer in time, and show the opposite B as a reference. Report all masks and those on which selections differ, count hits and loss. If the A-guided choice does no better on other dates, the simple selection rule also lacks support. This is a diagnostic of this specific rule. It cannot rescue the primary hypothesis.

For auditing, the main script also prints individual masks. The two source readers, regression solvers and distance implementations are separate. All 326 development IDs and observed trains matched, and all primary losses agreed within 4 × 10⁻¹⁴. Keep all stages separate in the final report.
