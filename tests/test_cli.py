"""Tests de l'interface en ligne de commande."""

from datetime import date
from unittest.mock import patch

import pytest

from bujo.cli import main
from bujo.journal.journal import Journal
from bujo.persistence.json_storage import load_journal, save_journal
from bujo.models.enums import TaskState


def run_cli(*args):
    """Exécute la CLI avec les arguments donnés."""
    with patch("sys.argv", list(args)):
        main()


def test_cli_add_task(tmp_path, capsys):
    """Teste l'ajout d'une tâche via CLI."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path), "add", "Tâche test")

    captured = capsys.readouterr()
    assert "✓" in captured.out or "Tâche test" in captured.out

    journal = load_journal(journal_path)
    assert len(journal.entries) == 1
    assert journal.entries[0].name == "Tâche test"


def test_cli_add_with_description(tmp_path):
    """Teste l'ajout d'une tâche avec description."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path),
            "add", "Tâche", "-d", "Description")

    journal = load_journal(journal_path)
    assert journal.entries[0].description == "Description"


def test_cli_add_event(tmp_path):
    """Teste l'ajout d'un événement via CLI."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path),
            "add", "Réunion", "--kind", "event")

    journal = load_journal(journal_path)
    assert journal.entries[0].kind == "event"


def test_cli_add_note(tmp_path):
    """Teste l'ajout d'une note via CLI."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path),
            "add", "Idée", "--kind", "note")

    journal = load_journal(journal_path)
    assert journal.entries[0].kind == "note"


def test_cli_view_daily(tmp_path, capsys):
    """Teste l'affichage du Daily Log."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    save_journal(journal, journal_path)

    today = date.today().isoformat()
    run_cli("bujo", "--journal", str(journal_path),
            "view", "daily", today)

    captured = capsys.readouterr()
    assert "Daily Log" in captured.out or "Tâche 1" in captured.out


def test_cli_view_monthly(tmp_path, capsys):
    """Teste l'affichage du Monthly Log."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_monthly_task("Révision", 2026, 12)
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path),
            "view", "monthly", "2026-12")

    captured = capsys.readouterr()
    assert "Monthly" in captured.out or "Révision" in captured.out


def test_cli_today(tmp_path, capsys):
    """Teste l'affichage du Daily Log d'aujourd'hui."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "today")

    captured = capsys.readouterr()
    assert "Daily Log" in captured.out
    assert "Tâche 1" in captured.out


def test_cli_done(tmp_path):
    """Teste le marquage d'une tâche comme complétée."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "done", task.id)

    loaded = load_journal(journal_path)
    task = loaded.entries[0]
    assert task.state == TaskState.DONE


def test_cli_pending(tmp_path, capsys):
    """Teste l'affichage des tâches en cours."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    t2 = journal.add_task("Tâche 2")
    journal.complete_task(t2.id)
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "pending")

    captured = capsys.readouterr()
    assert "Tâche 1" in captured.out
    assert "Tâche 2" not in captured.out


def test_cli_search(tmp_path, capsys):
    """Teste la recherche via CLI."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Acheter du pain")
    journal.add_task("Faire les courses")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "search", "pain")

    captured = capsys.readouterr()
    assert "1 entrée" in captured.out or "pain" in captured.out


def test_cli_export(tmp_path):
    """Teste l'export en Markdown."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    save_journal(journal, journal_path)

    export_path = tmp_path / "export.md"
    today = date.today().isoformat()

    run_cli("bujo", "--journal", str(journal_path),
            "export", "daily", today, "-o", str(export_path))

    assert export_path.exists()
    content = export_path.read_text()
    assert "Daily Log" in content or "Tâche 1" in content


def test_cli_no_command(capsys):
    """Teste l'absence de commande."""
    run_cli("bujo")
    captured = capsys.readouterr()
    assert "usage" in captured.out or "Bullet Journal" in captured.out


def test_cli_cancel(tmp_path):
    """Teste l'abandon d'une tâche."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "cancel", task.id)

    loaded = load_journal(journal_path)
    task = loaded.entries[0]
    assert task.state == TaskState.CANCELLED


def test_cli_delete(tmp_path):
    """Teste la suppression d'une entrée."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "delete", task.id)

    loaded = load_journal(journal_path)
    assert len(loaded.entries) == 0


def test_cli_view_index(tmp_path, capsys):
    """Teste la visualisation de l'index."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    save_journal(journal, journal_path)

    run_cli("bujo", "--journal", str(journal_path), "view", "index")

    captured = capsys.readouterr()
    assert "Index" in captured.out


def test_cli_id_affiche_utilisable(tmp_path, capsys):
    """L'identifiant affiché par pending fonctionne avec done."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path), "add", "Lire")
    capsys.readouterr()
    run_cli("bujo", "--journal", str(journal_path), "pending")
    entry_id = capsys.readouterr().out.split("[")[1].split("]")[0]
    run_cli("bujo", "--journal", str(journal_path), "done", entry_id)
    assert load_journal(journal_path).entries[0].state is TaskState.DONE


def test_cli_ecrit_les_logs(tmp_path):
    """Les actions faites avec la CLI sont écrites dans debug.log."""
    journal_path = tmp_path / "journal.json"
    run_cli("bujo", "--journal", str(journal_path), "add", "Lire")
    debug = (tmp_path / "logs" / "debug.log").read_text(encoding="utf-8")
    assert "Lire" in debug


def test_cli_journal_illisible_non_ecrase(tmp_path, capsys):
    """Un journal illisible n'est jamais remplacé par un journal vide."""
    journal_path = tmp_path / "journal.json"
    journal_path.write_text('{"version": 2}', encoding="utf-8")
    with pytest.raises(SystemExit):
        run_cli("bujo", "--journal", str(journal_path), "add", "Lire")
    assert journal_path.read_text(encoding="utf-8") == '{"version": 2}'
    assert "Erreur" in capsys.readouterr().err


def test_cli_date_mal_ecrite(tmp_path, capsys):
    """Une date invalide donne un message d'erreur, pas une trace Python."""
    journal_path = tmp_path / "journal.json"
    with pytest.raises(SystemExit):
        run_cli("bujo", "--journal", str(journal_path),
                "view", "monthly", "2026-xx")
    assert "Erreur" in capsys.readouterr().err
