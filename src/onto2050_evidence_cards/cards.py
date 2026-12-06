"""Rules that turn an indicator's published facts into an evidence card.

Every statement on a card comes from a rule below, applied to the title, source and
column names in CMAP's readme. Nothing is judged by hand.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from importlib import resources
from typing import Any

GROUP_WORDS = ("ASIAN", "BLACK", "HISPANIC", "WHITE", "QUINT", "_EDA")
ACTIVITY_WORDS = (
    "Number of Intersections",
    "Miles of Roadway",
    "Plan Completed",
    "Train Appointed",
    "Acres of Conserved",
)
CONDITION_WORDS = ("Condition", "State of Good Repair")
TIME_WORDS = ("Transit Time", "Delay", "Congested Hours", "Reliable Travel", "Journey to Work")
VALUE_WORDS = ("Exports", "Market Value", "Patenting", "Venture Capital")


@dataclass(frozen=True)
class Card:
    folder: str
    title: str
    url: str
    summary: str
    source: str
    kind: str
    has_target: bool
    shows_groups: bool
    survey: bool
    cannot_show: list[str] = field(default_factory=list)
    to_make_checkable: list[str] = field(default_factory=list)
    proposal: bool = False  # True: suggested by this repository, not a CMAP indicator


def _has(title: str, words: tuple[str, ...]) -> bool:
    low = title.lower()
    return any(w.lower() in low for w in words)


def classify(title: str) -> str:
    if _has(title, ACTIVITY_WORDS):
        return "activity"
    if _has(title, CONDITION_WORDS):
        return "condition"
    if _has(title, TIME_WORDS):
        return "time"
    if _has(title, VALUE_WORDS):
        return "value"
    return "outcome"


def build(record: dict[str, Any]) -> Card:
    title: str = record["title"]
    columns: list[str] = record["columns"]
    source: str = record.get("source", "")
    kind = classify(title)
    has_target = bool(record.get("has_target", False))
    shows_groups = any(w in c for c in columns for w in GROUP_WORDS)
    survey = "American Community Survey" in source or "microdata" in source
    has_moe = any("MOE" in c for c in columns)
    cannot: list[str] = []
    todo: list[str] = []

    if survey and not has_moe:
        cannot.append(
            "The CSV carries survey estimates without margins of error, so a change between "
            "two years may be sampling noise."
        )
        todo.append("Publish the margin of error next to each estimate.")
    if not shows_groups and kind in {"outcome", "time"}:
        cannot.append("It is one regional figure: it cannot show who gained and who lost.")
        todo.append("Add the same measure across income groups or places.")
    if kind == "activity":
        cannot.append("It counts what was done or built, not the service people receive from it.")
        todo.append("Pair it with a result measure for the people it is meant to serve.")
    if kind == "condition":
        cannot.append("It shows the state of assets, not service reliability or lifecycle cost.")
        todo.append("Report the maintenance spending and service outcome alongside it.")
    if kind == "time":
        cannot.append("An annual average hides the worst days and the people who wait longest.")
        todo.append("Add a high percentile (for example the 95th) next to the average.")
    if kind == "value":
        cannot.append("A gross value is not value added, profit or wages.")
        todo.append("Show what part of the value stays in the region as earnings.")
    if _has(title, ("exports",)):
        cannot.append(
            "ITA metro export data are goods only and are assigned by the exporter's address, "
            "which need not be where the goods were made."
        )
    if has_target:
        todo.append("State the review date and what happens if the series misses the target.")
    cannot.append("A change in the series does not show which policy or investment caused it.")
    return Card(
        folder=record["folder"],
        title=title,
        url=record.get("url", ""),
        summary=record.get("summary", ""),
        source=source,
        kind=kind,
        has_target=has_target,
        shows_groups=shows_groups,
        survey=survey,
        cannot_show=cannot,
        to_make_checkable=todo,
    )


PROPOSALS: list[Card] = [
    Card(
        folder="proposal-truck-travel-time-reliability",
        title="Truck travel time reliability on the region's Interstates",
        url="https://www.law.cornell.edu/cfr/text/23/490.611",
        summary=(
            "Shippers plan around a bad day, not an average one. For each Interstate segment "
            "and time period, the ratio of the 95th to the 50th percentile truck travel time "
            "(TTTR), as defined in 23 CFR 490.607 and 490.611, reported by corridor next to "
            "the existing Chicago Terminal carload transit time."
        ),
        source=(
            "Proposed: FHWA National Performance Management Research Data Set (NPMRDS) "
            "truck travel times, the data set CMAP already uses for two highway indicators"
        ),
        kind="time",
        has_target=False,
        shows_groups=False,
        survey=False,
        cannot_show=[
            "It measures trucks on Interstates only, not local roads, rail or the last mile.",
            "It shows how unreliable travel is, not what the delay costs shippers or why it "
            "happened.",
            "A regional index hides the corridors where most freight moves.",
        ],
        to_make_checkable=[
            "Report it by corridor and time period, not only as one regional index.",
            "Publish the segment-level data and the review date with any target.",
        ],
        proposal=True,
    )
]


def snapshot() -> dict[str, Any]:
    text = resources.files("onto2050_evidence_cards").joinpath("data/cmap_snapshot.json")
    data: dict[str, Any] = json.loads(text.read_text(encoding="utf-8"))
    return data


def all_cards(records: list[dict[str, Any]] | None = None) -> list[Card]:
    recs = records if records is not None else snapshot()["indicators"]
    return [build(r) for r in recs]


def markdown(card: Card) -> str:
    head = f"### [{card.title}]({card.url})"
    if card.proposal:
        head = f"### PROPOSAL, not a CMAP indicator: [{card.title}]({card.url})"
    lines = [
        head,
        "",
        f"{card.summary}",
        "",
        f"*Kind:* {card.kind} · *Target:* {'yes' if card.has_target else 'no'} · "
        f"*Groups shown:* {'yes' if card.shows_groups else 'no'} · *Source:* {card.source}",
        "",
        "**What it cannot show**",
        "",
    ]
    lines += [f"- {c}" for c in card.cannot_show]
    if card.to_make_checkable:
        lines += ["", "**What would make it checkable**", ""]
        lines += [f"- {t}" for t in card.to_make_checkable]
    return "\n".join(lines)
