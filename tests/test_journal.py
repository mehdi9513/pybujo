"""Tests unitaires pour la classe Journal et l'index."""

from datetime import date, time

import pytest

from bujo.exceptions import (
    CollectionError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidOperationError,
    InvalidTransitionError,
)
from bujo.journal import IndexItem, Journal
from bujo.models import Signifier, TaskState


def test_ajout_et_acces_entrees() -> None:
    """Vérifie l'ajout de tâches, notes et événements dans le journal."""
    journal = Journal()
    jour = date(2026, 12, 14)

    tache = journal.add_task(
        "Réviser",
        description="Chapitre 3",
        day=jour,
        signifier=Signifier.PRIORITY,
    )
    note = journal.add_note("Penser au rapport", day=jour)
    event = journal.add_event(
        "Soutenance", event_date=jour, event_time=time(14, 0)
    )

    assert journal.get(tache.id) == tache
    assert journal.get_task(tache.id) == tache
    assert journal.log_of(tache.id) == journal.daily_log(jour)
    assert len(journal.entries) == 3
    assert journal.find_by_name("Réviser") == [tache]
    assert journal.events_in_month(2026, 12) == [event]
    assert len(journal.daily_logs) == 1

    with pytest.raises(InvalidOperationError):
        journal.get_task(note.id)

    with pytest.raises(EntryNotFoundError):
        journal.get("id-inexistant")

    with pytest.raises(EntryNotFoundError):
        journal.log_of("id-inexistant")


def test_cycle_de_vie_et_suppression() -> None:
    """Vérifie la complétion, l'abandon et la suppression d'entrées."""
    journal = Journal()
    jour = date(2026, 12, 14)
    t1 = journal.add_task("Tâche A", day=jour)
    t2 = journal.add_task("Tâche B", day=jour)

    assert journal.pending_tasks(jour) == [t1, t2]
    assert journal.pending_tasks() == [t1, t2]
    assert journal.pending_tasks(date(2026, 12, 20)) == []

    journal.complete_task(t1.id)
    assert t1.state == TaskState.DONE
    assert journal.pending_tasks(jour) == [t2]

    journal.cancel_task(t2.id)
    assert t2.state == TaskState.CANCELLED
    assert journal.pending_tasks() == []

    supprimee = journal.delete_entry(t1.id)
    assert supprimee == t1
    with pytest.raises(EntryNotFoundError):
        journal.get(t1.id)


def test_monthly_et_future_tasks() -> None:
    """Vérifie l'ajout direct dans MonthlyLog et FutureLog."""
    journal = Journal()
    t_mois = journal.add_monthly_task("Bilan", 2026, 12)
    t_futur = journal.add_future_task("Vacances", 2027, 7)

    assert len(journal.monthly_logs) == 1
    assert t_mois in journal.monthly_log(2026, 12)
    assert t_futur in journal.future_log

    with pytest.raises(InvalidDateError):
        journal.add_future_task("Erreur", 2027, 13)

    with pytest.raises(InvalidDateError):
        journal.events_in_month(2026, 0)


def test_collections_et_index() -> None:
    """Vérifie la gestion des collections et la construction de l'index."""
    journal = Journal()
    jour = date(2026, 12, 14)

    col = journal.create_collection("Courses")
    assert journal.collection("Courses") == col
    assert journal.collections == [col]

    with pytest.raises(CollectionError):
        journal.create_collection("Courses")

    t1 = journal.add_task("Lait", day=jour, collection="Courses")
    journal.add_note("Pain", day=jour, collection="Courses")
    journal.add_task("Sport", day=jour)
    journal.add_monthly_task("Loyer", 2026, 12)
    journal.add_future_task("Voyage", 2027, 5)

    assert len(col) == 2
    assert t1 in col

    idx = journal.index()
    assert IndexItem("Future Log", "future", 1) in idx
    assert IndexItem("2026-12", "monthly", 1) in idx
    assert IndexItem("2026-12-14", "daily", 1) in idx
    assert IndexItem("Courses", "collection", 2) in idx

    journal.delete_collection("Courses")
    with pytest.raises(CollectionError):
        journal.collection("Courses")
    with pytest.raises(EntryNotFoundError):
        journal.get(t1.id)


def test_message_entree_introuvable() -> None:
    """Le message d'erreur contient l'identifiant une seule fois."""
    with pytest.raises(EntryNotFoundError) as error:
        Journal().get("abc")
    assert str(error.value) == "Entrée introuvable : abc"


def test_transition_interdite_journalisee(caplog) -> None:
    """Une transition interdite est écrite au niveau ERROR."""
    journal = Journal()
    task = journal.add_task("Lire")
    journal.complete_task(task.id)
    with pytest.raises(InvalidTransitionError):
        journal.cancel_task(task.id)
    assert any(record.levelname == "ERROR" for record in caplog.records)


def test_dates_mal_typees_refusees() -> None:
    """Une date passée en texte lève InvalidDateError."""
    journal = Journal()
    task = journal.add_task("Lire", day=date(2026, 12, 14))
    with pytest.raises(InvalidDateError):
        journal.daily_log("2026-12-14")
    with pytest.raises(InvalidDateError):
        journal.migrate_task(task.id, "2026-12-15")
