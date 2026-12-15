"""Tests de sauvegarde et chargement JSON."""

from datetime import date

import pytest

from bujo.exceptions import StorageError
from bujo.journal.journal import Journal
from bujo.models.enums import Signifier, TaskState
from bujo.persistence.json_storage import (
    entry_from_dict,
    entry_to_dict,
    journal_from_dict,
    journal_to_dict,
    load_journal,
    save_journal,
)


def test_entry_to_dict_task():
    """Teste la conversion d'une tâche en dict."""
    journal = Journal()
    task = journal.add_task(
        "Test", description="Desc", signifier=Signifier.PRIORITY
    )

    data = entry_to_dict(task)
    assert data["type"] == "task"
    assert data["name"] == "Test"
    assert data["description"] == "Desc"
    assert data["signifier"] == "*"
    assert data["state"] == "todo"


def test_entry_from_dict_task():
    """Teste la reconstruction d'une tâche."""
    data = {
        "type": "task",
        "id": "abc123",
        "name": "Test",
        "description": "Desc",
        "log_date": "2026-12-14",
        "created_at": "2026-12-14T10:00:00",
        "signifier": "*",
        "state": "done",
        "origin_id": None,
    }
    task = entry_from_dict(data)
    assert task.name == "Test"
    assert task.state == TaskState.DONE


def test_entry_from_dict_invalid():
    """Teste la gestion d'erreur lors de la désérialisation."""
    data = {"type": "unknown", "id": "x"}
    with pytest.raises(StorageError):
        entry_from_dict(data)


def test_journal_to_dict():
    """Teste la sérialisation d'un journal."""
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_task("Tâche 2", day=date(2026, 12, 15))
    journal.add_note("Note 1")

    data = journal_to_dict(journal)
    assert data["version"] == 1
    assert len(data["daily"]) > 0
    assert len(data["future"]) == 0


def test_journal_from_dict():
    """Teste la désérialisation d'un journal."""
    data = {
        "version": 1,
        "daily": {
            "2026-12-14": [
                {
                    "type": "task",
                    "id": "t1",
                    "name": "Tâche",
                    "description": "",
                    "log_date": "2026-12-14",
                    "created_at": "2026-12-14T10:00:00",
                    "signifier": None,
                    "state": "todo",
                    "origin_id": None,
                }
            ]
        },
        "monthly": {},
        "future": [],
        "collections": {},
    }
    journal = journal_from_dict(data)
    assert len(journal.daily_logs) == 1
    assert len(journal.daily_logs[0].entries) == 1


def test_save_and_load_journal(tmp_path):
    """Teste la sauvegarde et chargement d'un journal."""
    path = tmp_path / "journal.json"
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_task("Tâche 2", signifier=Signifier.PRIORITY)
    t3 = journal.add_task("Tâche 3")
    journal.complete_task(t3.id)

    # Sauvegarder
    save_journal(journal, path)
    assert path.exists()

    # Charger
    loaded = load_journal(path)
    assert len(loaded.entries) == 3
    assert len(loaded.daily_logs) == 1

    # Vérifier les tâches
    tasks = loaded.daily_logs[0].tasks()
    assert len(tasks) == 3
    assert any(t.state == TaskState.DONE for t in tasks)


def test_load_nonexistent_file(tmp_path):
    """Teste le chargement d'un fichier inexistant."""
    path = tmp_path / "nonexistent.json"
    with pytest.raises(StorageError):
        load_journal(path)


def test_atomic_save(tmp_path):
    """Teste que la sauvegarde est atomique."""
    path = tmp_path / "journal.json"

    # Première sauvegarde
    journal1 = Journal()
    journal1.add_task("Tâche 1")
    save_journal(journal1, path)

    # Deuxième sauvegarde
    journal2 = Journal()
    journal2.add_task("Tâche A")
    journal2.add_task("Tâche B")
    save_journal(journal2, path)

    # Vérifier qu'il n'y a pas de fichier temporaire
    assert not list(tmp_path.glob("*.tmp"))

    # Charger et vérifier
    loaded = load_journal(path)
    assert len(loaded.entries) == 2


def test_entry_from_dict_missing_fields(tmp_path):
    """Teste les données invalides."""
    with pytest.raises(StorageError):
        entry_from_dict({"type": "task"})


def test_journal_from_dict_invalid_version():
    """Teste une version JSON invalide."""
    with pytest.raises(StorageError):
        journal_from_dict({"version": 2})


def test_save_to_nonexistent_directory(tmp_path):
    """Teste la création de répertoire parent."""
    path = tmp_path / "nested" / "dir" / "journal.json"
    journal = Journal()
    journal.add_task("Test")
    save_journal(journal, path)
    assert path.exists()


def test_entry_from_dict_event():
    """Teste la reconstruction d'un événement."""
    from datetime import time
    data = {
        "type": "event",
        "id": "evt1",
        "name": "Réunion",
        "description": "Avec l'équipe",
        "log_date": "2026-12-14",
        "created_at": "2026-12-14T10:00:00",
        "signifier": None,
        "event_date": "2026-12-14",
        "event_time": "14:30",
    }
    evt = entry_from_dict(data)
    assert evt.name == "Réunion"
    assert evt.event_time == time(14, 30)


def test_entry_from_dict_note():
    """Teste la reconstruction d'une note."""
    data = {
        "type": "note",
        "id": "n1",
        "name": "Idée",
        "description": "Un concept intéressant",
        "log_date": "2026-12-14",
        "created_at": "2026-12-14T10:00:00",
        "signifier": None,
    }
    note = entry_from_dict(data)
    assert note.name == "Idée"
    assert note.kind == "note"


def test_journal_save_and_reload_with_collections(tmp_path):
    """Teste la sauvegarde avec collections."""
    path = tmp_path / "journal.json"
    journal = Journal()
    coll = journal.create_collection("Lecture")
    coll.add(journal.add_note("1984"))
    save_journal(journal, path)

    loaded = load_journal(path)
    assert len(loaded.collections) == 1
    assert loaded.collections[0].name == "Lecture"
    assert len(loaded.collections[0].entries) == 1


@pytest.mark.parametrize("data", [[], {"version": 1, "daily": []},
                                  {"version": 1, "daily": {"x": "y"}}])
def test_journal_from_dict_forme_invalide(data):
    """Un JSON valide mais mal formé lève StorageError."""
    with pytest.raises(StorageError):
        journal_from_dict(data)


def test_rechargement_passe_par_insert(tmp_path):
    """Après rechargement, chaque entrée est retrouvée avec son log."""
    journal = Journal()
    task = journal.add_task("Lire", day=date(2026, 12, 14))
    save_journal(journal, tmp_path / "j.json")
    loaded = load_journal(tmp_path / "j.json")
    assert loaded.get(task.id).name == "Lire"
    assert loaded.log_of(task.id) is loaded.daily_log(date(2026, 12, 14))
