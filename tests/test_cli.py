"""Tests de l'interface en ligne de commande."""

from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest

from bujo.cli import main
from bujo.journal.journal import Journal
from bujo.persistence.json_storage import load_journal


def test_cli_add_task(tmp_path, capsys):
    """Teste l'ajout d'une tâche via CLI."""
    journal_path = tmp_path / "journal.json"

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "add", "Tâche test"]):
        main()

    captured = capsys.readouterr()
    assert "✓" in captured.out or "Tâche test" in captured.out

    journal = load_journal(journal_path)
    assert len(journal.entries) == 1
    assert journal.entries[0].name == "Tâche test"


def test_cli_add_with_description(tmp_path):
    """Teste l'ajout d'une tâche avec description."""
    journal_path = tmp_path / "journal.json"

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "add", "Tâche", "-d", "Description"]):
        main()

    journal = load_journal(journal_path)
    assert journal.entries[0].description == "Description"


def test_cli_add_event(tmp_path):
    """Teste l'ajout d'un événement via CLI."""
    journal_path = tmp_path / "journal.json"
    today = date.today().isoformat()

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "add", "Réunion", "--kind", "event"]):
        main()

    journal = load_journal(journal_path)
    assert journal.entries[0].kind == "event"


def test_cli_add_note(tmp_path):
    """Teste l'ajout d'une note via CLI."""
    journal_path = tmp_path / "journal.json"

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "add", "Idée", "--kind", "note"]):
        main()

    journal = load_journal(journal_path)
    assert journal.entries[0].kind == "note"


def test_cli_view_daily(tmp_path, capsys):
    """Teste l'affichage du Daily Log."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    today = date.today().isoformat()
    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "view", "daily", today]):
        main()

    captured = capsys.readouterr()
    assert "Daily Log" in captured.out or "Tâche 1" in captured.out


def test_cli_view_monthly(tmp_path, capsys):
    """Teste l'affichage du Monthly Log."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_monthly_task("Révision", 2026, 12)
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "view", "monthly", "2026-12"]):
        main()

    captured = capsys.readouterr()
    assert "Monthly" in captured.out or "Révision" in captured.out


def test_cli_today(tmp_path, capsys):
    """Teste l'affichage du Daily Log d'aujourd'hui."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "today"]):
        main()

    captured = capsys.readouterr()
    assert "Daily Log" in captured.out
    assert "Tâche 1" in captured.out


def test_cli_done(tmp_path):
    """Teste le marquage d'une tâche comme complétée."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "done", task.id]):
        main()

    loaded = load_journal(journal_path)
    task = loaded.entries[0]
    from bujo.models.enums import TaskState
    assert task.state == TaskState.DONE


def test_cli_pending(tmp_path, capsys):
    """Teste l'affichage des tâches en cours."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    t1 = journal.add_task("Tâche 1")
    t2 = journal.add_task("Tâche 2")
    journal.complete_task(t2.id)
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "pending"]):
        main()

    captured = capsys.readouterr()
    assert "Tâche 1" in captured.out
    assert "Tâche 2" not in captured.out


def test_cli_search(tmp_path, capsys):
    """Teste la recherche via CLI."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Acheter du pain")
    journal.add_task("Faire les courses")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "search", "pain"]):
        main()

    captured = capsys.readouterr()
    assert "1 entrée" in captured.out or "pain" in captured.out


def test_cli_export(tmp_path):
    """Teste l'export en Markdown."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    export_path = tmp_path / "export.md"
    today = date.today().isoformat()

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "export", "daily", today, "-o", str(export_path)]):
        main()

    assert export_path.exists()
    content = export_path.read_text()
    assert "Daily Log" in content or "Tâche 1" in content


def test_cli_no_command(capsys):
    """Teste l'absence de commande."""
    with patch("sys.argv", ["bujo"]):
        main()
    captured = capsys.readouterr()
    assert "usage" in captured.out or "Bullet Journal" in captured.out


def test_cli_cancel(tmp_path):
    """Teste l'abandon d'une tâche."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "cancel", task.id]):
        main()

    loaded = load_journal(journal_path)
    task = loaded.entries[0]
    from bujo.models.enums import TaskState
    assert task.state == TaskState.CANCELLED


def test_cli_delete(tmp_path):
    """Teste la suppression d'une entrée."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    task = journal.add_task("Tâche")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "delete", task.id]):
        main()

    loaded = load_journal(journal_path)
    assert len(loaded.entries) == 0


def test_cli_view_index(tmp_path, capsys):
    """Teste la visualisation de l'index."""
    journal_path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    from bujo.persistence.json_storage import save_journal
    save_journal(journal, journal_path)

    with patch("sys.argv", ["bujo", "--journal", str(journal_path), "view", "index"]):
        main()

    captured = capsys.readouterr()
    assert "Index" in captured.out
