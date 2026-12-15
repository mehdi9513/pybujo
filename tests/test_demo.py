"""Test du script de démonstration."""

from examples.demo import main


def test_demo_remplit_les_deux_fichiers_de_logs(tmp_path):
    """La démo tourne sans planter et écrit les deux fichiers de logs."""
    journal = main(tmp_path)
    assert len(journal.entries) > 0
    errors = (tmp_path / "errors.log").read_text(encoding="utf-8")
    assert "Entrée introuvable" in errors
    assert "CRITICAL" in errors
    assert (tmp_path / "debug.log").stat().st_size > 0
