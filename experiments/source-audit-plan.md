# Can source IDs be combined across PRs?

@GusevV1987 · Exploratory source and credit audit. Distinct from [input verification in #54](https://github.com/DenisSergeevitch/whales2human/pull/54) and [audio overlap in #83](https://github.com/DenisSergeevitch/whales2human/pull/83). This asks whether a reader can use a proposed source ID to join results from different branches.

**What I already saw.** I read the queue and inspected headings, citations and hashes in the first 99 PR ledgers. I saw both potential collisions and aliases before this commit. This is a reproducible check on records, with no fresh whale experiment or claim of statistical independence.

**Sample.** Freeze `SOURCES.md` at the observed head of each PR numbered 1–99, including drafts and closed PRs, from the 20 December 2026 snapshot. Record one head per PR and the SHA-256 of each ledger. Exclude the twelve launch IDs from the snapshot counts. Report numeric-style IDs with optional letters and the separate hyphenated IDs. Do not treat an inline reference, mention in the use log, or stacked copy of a source as proof of another dataset.

**Try to disprove both shortcuts.**

1. Same ID implies the same source. Group second-level headings by exact ID. A changed heading is a review flag only. To reject the shortcut show that the original source records point to different material. Include reused IDs with agreeing titles as controls, plus similar prefixes that must stay separate.
2. Different IDs imply different inputs. Group 64-digit hexadecimal strings within source declarations. Require a demonstrable file SHA-256 with multiple IDs and check the original file's bytes. Multiple declarations of one file do not establish that analyses used the same rows or asked the same question.

Provide a small offline check for local ledgers, a replay of the pinned snapshot, exact denominators and cited examples, including limitations and a second count. Reject a missing or altered snapshot input rather than publishing a partial total. No editing other contributors' branches or imposing a numbering scheme.
