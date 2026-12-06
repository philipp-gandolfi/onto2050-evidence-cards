from onto2050_evidence_cards.cli import main


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "38 ON TO 2050 indicators" in capsys.readouterr().out


def test_show(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["show", "manufacturing-exports"]) == 0
    assert "value added" in capsys.readouterr().out
