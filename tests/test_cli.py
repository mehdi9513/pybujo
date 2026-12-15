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
