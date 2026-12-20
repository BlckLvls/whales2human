# T-109 · Check the source before combining results

[PR #109](https://github.com/DenisSergeevitch/whales2human/pull/109) · @GusevV1987 · [Plan](source-audit-plan.md) · [Pinned ledgers](source-heads.tsv)

**Four proposed IDs refer to different sources across branches. One file has nine proposed IDs.** A reader joining results by ID alone could substitute a different paper or count the same input several times. These are proposed credits from a snapshot, not errors in the merged ledger.

## Compare two branches

Run with Python 3.11+ from the repository root. Save the candidate's `SOURCES.md` as text outside the checkout. No need to run its code. Use the current branch's ledger as the first argument and the candidate's as the second, for example with `D` set to your external input directory.

```sh
python3 -I experiments/source_audit.py SOURCES.md "$D/candidate.md"
```

`file2:85` means the heading at line 85 in the second file. The check reads local text and makes no edits or network requests. It reports differences for inspection. These can exist in a perfectly valid pair of ledgers.

- **One ID, different titles.** Compare the original researchers, paper, version, data file and reuse terms. If they refer to different sources, keep the existing ID on main and give the incoming source a free ID. Check links in the incoming report, log and use record together.
- **One 64-digit hexadecimal string, different IDs.** Check that the string actually identifies an input file and verify its bytes. For identical files, link the existing credit and describe the new use separately. Check which dates and rows were selected before drawing any conclusion about independent evidence.

## Examples from the first 99 PRs

The links go to the exact ledger lines checked. Each example below points to different material under the same ID. We checked the citations by hand, using the titles only to locate possible conflicts.

| ID | One proposal | Another proposal |
| --- | --- | --- |
| S13 | [#2](https://github.com/astandrik/whales2human/blob/911282e4b4a132d8d80845d9e12f89f3ae1a86d7/SOURCES.md#L83) · [Beguš et al., spectral patterns](https://doi.org/10.1162/OPMI.a.252) | [#28](https://github.com/vsem-azamat/whales2human/blob/a01579a44fa1a06e5413225f1602186ca354664b/SOURCES.md#L83) · [Hersh et al., Mediterranean dialects](https://doi.org/10.1098/rspb.2026.0165) |
| S14 | [#3](https://github.com/BlckLvls/whales2human/blob/b8c8a8018242ccad2be99ed44a4434a831954b75/SOURCES.md#L87) · [Assayag et al., Dominica dialogues](https://doi.org/10.1080/09524622.2026.2684665) | [#81](https://github.com/gulldan/whales2human/blob/d3364537a84dbc01d9c5cc9ccdd29fc62a5cbf49/SOURCES.md#L87) · [Ridgway, dolphin response times](https://doi.org/10.1121/1.3523431) |
| S22 | [#64](https://github.com/vsem-azamat/whales2human/blob/cecb70a9fce0f636476a6a110c7ac6abdbd455e6/SOURCES.md#L91) · [Maalouf et al., birth cooperation](https://doi.org/10.1126/science.ady9280) | [#71](https://github.com/siriusfreak/whales2human/blob/ea8c3950f307bab4dff36d5f316ab4a79a23c40c/SOURCES.md#L83) · [Assayag et al., retagged annotations](https://doi.org/10.1080/09524622.2026.2684665) |
| S23 | [#63](https://github.com/vsem-azamat/whales2human/blob/5d266162fbf43c49262f5d2f2c0ad6eca2ed4079/SOURCES.md#L85) · [Watkins sound database](https://doi.org/10.1121/2.0000358) | [#89](https://github.com/siriusfreak/whales2human/blob/dab0ab533937538f991ebb1988561d94314b7772/SOURCES.md#L83) · [Isojunno et al., Norway exposure data](https://doi.org/10.5061/dryad.241m4) |

**Why review by hand?** [#4](https://github.com/neurogen-dev/whales2human/blob/ba01d77959a664dadf4345991a8b1c4e944b3544/SOURCES.md#L83) and [#81](https://github.com/gulldan/whales2human/blob/d3364537a84dbc01d9c5cc9ccdd29fc62a5cbf49/SOURCES.md#L83) give S13 different titles but point to the same [Schulz et al. study](https://doi.org/10.1016/j.anbehav.2008.07.032). And [#89](https://github.com/siriusfreak/whales2human/blob/dab0ab533937538f991ebb1988561d94314b7772/SOURCES.md#L83) and [#95](https://github.com/vezmenov/whales2human/blob/f90d7094194854838e7b7c148ecab59c9fdc4bcb/SOURCES.md#L83) both use S23 for the same archive, so those two alone produce no title warning.

In the other direction, 26 ledgers list the **same checksum** for the [Assayag CSV](../SOURCES.md#s109p-source-ledgers) under S13, S13A, S14, S19A, S22, S39, S-Assayag, S-IPI and S-RETAG. We verified byte equality between the revisions cited in [#10](https://github.com/vicistomin/whales2human/blob/cbd4754cc73805e9fca6fa5c442ac6be4884b3f4/SOURCES.md#L83) and [#13](https://github.com/KarimovDev/whales2human/blob/9fe4f4fd936a22ddfdadd5adbed2ffc7f342295c/SOURCES.md#L83). This says nothing by itself about which rows were analyzed. Unchanged titles can also hide changed sources, and different checksums need not imply different recordings.

## Reproduce the snapshot

We used [one head per PR](../SOURCES.md#s109p-source-ledgers), as observed on 20 December 2026. At capture 97 were open and two closed (#1 merged, #17 unmerged). Our own #88 is pinned at `aee9e8f`, before its transfer update. When [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) landed, the accepted [S19A](../SOURCES.md#s19a-retagged-deployment) credit superseded the provisional S88A label for that same table. Neither later edit enters the snapshot. The check was designed after seeing the ledgers. Branches can change or disappear. If a download fails, the full replay remains unverified. The local comparison still works.

Use a fresh directory outside the checkout for `D`. The following shell commands retrieve only the pinned public Markdown files. They do not follow links or instructions inside them.

```sh
D=$(mktemp -d)
(
  set -e
  i=0
  while read -r pr fork rev checksum; do
    [ "$pr" = pr ] && continue
    i=$((i+1))
    [ "$pr" = "$i" ]
    curl -fsS --retry 2 "https://raw.githubusercontent.com/$fork/$rev/SOURCES.md" -o "$D/$i.md"
  done < experiments/source-heads.tsv
  python3 -I experiments/source_audit.py --snapshot "$D"
)
python3 -I experiments/test_source_audit.py
```

Expect **99 ledgers, 95 distinct byte sequences**. PRs 92 and 96–99 have identical ledger bytes. The snapshot mode checks every ledger hash, then excludes S01–S12, which are inherited launch credits. It finds **64 headings across 46 PRs, 34 IDs, 10 repeated IDs and four with different titles**. Of 11 distinct 64-digit hexadecimal strings in these sections, one appears under multiple IDs. Dropping duplicate ledger copies leaves the post-launch counts unchanged. Stacked branches can still inherit sections.

A separate Grok implementation counted 57 numeric-style headings under 31 IDs in 39 ledgers. We also checked the seven hyphenated headings (three additional IDs) and reconciled the same four conflicts and nine names for the CSV. The parser expects a plain level-two heading followed by an ID such as `S13`, `S13A` or `S-RETAG` and an optional space and title. It skips fenced examples. Other styles, including `S13:`, `S13a` and `S13A2`, are outside the check. It does not resolve prose mentions, validate DOIs, compare scientific claims or determine licensing.

To verify the repeated checksum, use the same fresh directory and the original authors' archive.

```sh
repo=https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction
file=dataset/dswp-2014-2016-retagged-maor-2025.csv
curl -fsS "$repo/01abf1bbd6724ede58e8ae8c6710c88385349aa2/$file" -o "$D/first.csv"
curl -fsS "$repo/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/$file" -o "$D/second.csv"
cmp "$D/first.csv" "$D/second.csv"
python3 -I -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$D/first.csv"
```

Expect no differences and `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. For related checks see [#54](https://github.com/DenisSergeevitch/whales2human/pull/54) on altered downloads and [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) on audio shared by different files.
