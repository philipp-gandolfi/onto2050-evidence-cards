from onto2050_evidence_cards.cards import all_cards, build, classify, snapshot


def cards_by_folder() -> dict[str, object]:
    return {c.folder: c for c in all_cards()}


def test_every_indicator_has_a_card_with_text() -> None:
    cards = all_cards()
    assert len(cards) == len(snapshot()["indicators"]) == 38
    for c in cards:
        assert c.title and c.url.startswith("https://") and c.cannot_show


def test_known_classifications() -> None:
    assert classify("Number of Intersections with Transit Priority or Queue Jumping") == "activity"
    assert classify("Percentage of Roadway Bridge Area in “Poor” Condition") == "condition"
    assert classify("Chicago Terminal Carload Transit Time") == "time"
    assert classify("Manufacturing Exports") == "value"
    assert classify("Number of Traffic Fatalities") == "outcome"


def test_exports_card_carries_the_address_caveat() -> None:
    c = cards_by_folder()["manufacturing-exports"]
    assert any("exporter's address" in s for s in c.cannot_show)  # type: ignore[attr-defined]


def test_group_columns_are_detected() -> None:
    by = cards_by_folder()
    assert by["household-income-race-ethnicity"].shows_groups  # type: ignore[attr-defined]
    assert not by["terminal-carload-transit"].shows_groups  # type: ignore[attr-defined]


def test_survey_without_moe_is_flagged() -> None:
    record = {
        "folder": "x",
        "title": "Some Rate",
        "url": "https://example.org",
        "source": "U.S. Census Bureau's American Community Survey",
        "columns": ["YEAR", "RATE"],
    }
    card = build(record)
    assert card.survey and any("margins of error" in s for s in card.cannot_show)
    record["columns"] = ["YEAR", "RATE", "RATE_MOE"]
    assert not any("margins of error" in s for s in build(record).cannot_show)


def test_proposal_card_is_labeled_and_kept_apart() -> None:
    from onto2050_evidence_cards.cards import PROPOSALS, all_cards, markdown

    assert len(all_cards()) == 38
    assert all(not c.proposal for c in all_cards())
    (p,) = PROPOSALS
    text = markdown(p)
    assert p.proposal and text.startswith("### PROPOSAL, not a CMAP indicator:")
    assert "95th to the 50th percentile" in text and "490.611" in text
