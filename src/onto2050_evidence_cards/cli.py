"""Command line: onto2050-evidence-cards demo | show FOLDER | build --source CLONE."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from onto2050_evidence_cards import __version__
from onto2050_evidence_cards.cards import PROPOSALS, all_cards, markdown, snapshot
from onto2050_evidence_cards.parse import parse_clone


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="onto2050-evidence-cards")
    parser.add_argument(
        "--version", action="version", version=f"onto2050-evidence-cards {__version__}"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="summarize the cards built from the bundled snapshot")
    show = sub.add_parser("show", help="print one card")
    show.add_argument("folder")
    sub.add_parser("proposals", help="print the proposed cards (not CMAP indicators)")
    b = sub.add_parser("build", help="rebuild from a local clone of CMAP's repository")
    b.add_argument("--source", type=Path, required=True)
    b.add_argument("--out", type=Path, default=Path("CARDS.md"))
    args = parser.parse_args(argv)

    if args.command == "build":
        records = parse_clone(args.source)
        cards = all_cards(records)
        body = "\n\n".join(markdown(c) for c in cards)
        args.out.write_text(
            "# Evidence cards for the ON TO 2050 indicators\n\n"
            "Indicator facts: CMAP, CC BY 4.0. Card text: rules in `cards.py`.\n\n" + body + "\n"
        )
        Path("snapshot.json").write_text(json.dumps({"indicators": records}, indent=1))
        print(f"Wrote {len(cards)} cards to {args.out}")
        return 0
    if args.command == "proposals":
        print("\n\n".join(markdown(c) for c in PROPOSALS))
        return 0
    cards = all_cards()
    if args.command == "show":
        match = [c for c in cards if c.folder == args.folder]
        if not match:
            raise SystemExit(f"no indicator folder {args.folder!r}")
        print(markdown(match[0]))
        return 0
    snap = snapshot()
    kinds = Counter(c.kind for c in cards)
    print(f"{len(cards)} ON TO 2050 indicators from {snap['source_repository']}")
    print(f"(snapshot {snap['source_commit_date']}, {snap['license']})")
    print("Kinds: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())))
    print(f"With a target: {sum(c.has_target for c in cards)}")
    print(f"Showing groups (race, quintile or area type): {sum(c.shows_groups for c in cards)}")
    print(f"Sample-survey based, no margins of error in the CSV: {sum(c.survey for c in cards)}")
    print(f"Proposed by this repository, not CMAP indicators: {len(PROPOSALS)}")
    print()
    print(markdown(next(c for c in cards if c.folder == "terminal-carload-transit")))
    print()
    print(markdown(PROPOSALS[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
