from gnu_comic_translator.cli import main


def test_version(capsys) -> None:
    try:
        main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    assert "GNU Comic Translator 0.1.0" in capsys.readouterr().out
