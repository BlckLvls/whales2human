"""Compare SOURCES.md headings and declared hashes. Read local text only."""
import argparse
import csv
import hashlib
import re
from collections import defaultdict
from pathlib import Path

MANIFEST = Path(__file__).with_name("source-heads.tsv")
LAUNCH = {f"S{i:02d}" for i in range(1, 13)}
SOURCE = re.compile(r"(S(?:[0-9]+[A-Z]*|-[A-Za-z0-9-]+))(?:[ \t]+(.*))?")
HASH = re.compile(r"\b[0-9a-fA-F]{64}\b")


def declarations(text):
    """Only level-two source headings own identifiers. Skip fenced examples."""
    current = None
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening[1]
            continue
        if re.match(r"^#{1,2}(?:[ \t]|$)", line):
            if current:
                yield current
            match = SOURCE.fullmatch(line[2:].strip()) if line.startswith("##") else None
            current = (match[1], match[2] or "", number, set()) if match else None
        elif current:
            current[3].update(h.lower() for h in HASH.findall(line))
    if current:
        yield current


def snapshot(directory, manifest=MANIFEST):
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if [row["pr"] for row in rows] != [str(i) for i in range(1, 100)]:
        raise ValueError("Expected PRs 1–99 once each in order")
    for row in rows:
        path = directory / (row["pr"] + ".md")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["ledger_sha256"]:
            raise ValueError(f"Checksum mismatch for {path.name}")
        yield "#" + row["pr"], raw


def report(sources, exclude_launch=False):
    titles = defaultdict(lambda: defaultdict(list))
    hashes = defaultdict(lambda: defaultdict(list))
    counts = {"numeric": 0, "hyphenated": 0}
    ledgers, contributing = set(), set()
    total = 0
    for label, raw in sources:
        ledgers.add(hashlib.sha256(raw).digest())
        total += 1
        for key, title, line, digests in declarations(raw.decode("utf-8-sig")):
            if exclude_launch and key in LAUNCH:
                continue
            counts["hyphenated" if key.startswith("S-") else "numeric"] += 1
            contributing.add(label)
            locator = f"{label}:{line}"
            titles[key][title].append(locator)
            for digest in digests:
                hashes[digest][key].append(locator)

    # Never print a partial snapshot if an input is missing or altered.
    print(f"{total} ledgers ({len(ledgers)} distinct byte sequences)")
    print(f"{len(contributing)} ledgers with selected headings, {len(titles)} IDs")
    print(f"{counts['numeric']} numeric-style and {counts['hyphenated']} hyphenated headings")
    repeated = [key for key, groups in titles.items() if sum(map(len, groups.values())) > 1]
    print(f"Repeated IDs: {len(repeated)}. With different titles: {sum(len(v) > 1 for v in titles.values())}")
    print("Same ID, different titles (inspect sources):")
    for key, variants in sorted(titles.items()):
        if len(variants) > 1:
            for title, locators in sorted(variants.items()):
                print(f"  {key} {title!r}: {', '.join(locators)}")
    print(f"Distinct 64-hex strings: {len(hashes)}. Under multiple IDs: {sum(len(v) > 1 for v in hashes.values())}")
    print("Same 64-hex string, different IDs (check file and use):")
    for digest, keys in sorted(hashes.items()):
        if len(keys) > 1:
            print(f"  {digest} ({len(keys)} IDs, {sum(map(len, keys.values()))} headings)")
            for key, locators in sorted(keys.items()):
                print(f"    {key}: {', '.join(locators)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledgers", nargs="*", type=Path, help="local files in argument order")
    parser.add_argument("--snapshot", type=Path, help="folder with pinned 1.md to 99.md")
    args = parser.parse_args()
    if bool(args.ledgers) == bool(args.snapshot):
        parser.error("choose local files or --snapshot DIR")
    try:
        if args.snapshot:
            report(snapshot(args.snapshot), exclude_launch=True)
        else:
            report((f"file{i}", p.read_bytes()) for i, p in enumerate(args.ledgers, 1))
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
