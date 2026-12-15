"""Tests du module de recherche."""

from datetime import date

import pytest

from bujo.journal.journal import Journal
from bujo.journal.search import search
from bujo.models.enums import Signifier, TaskState


def test_search_by_kind():
    """Teste la recherche par type d'entrée."""
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_event("Événement 1", date.today())
    journal.add_note("Note 1")

    tasks = search(journal, kind="task")
    assert len(tasks) == 1
    assert tasks[0].kind == "task"

    events = search(journal, kind="event")
    assert len(events) == 1
    assert events[0].kind == "event"

    notes = search(journal, kind="note")
    assert len(notes) == 1
    assert notes[0].kind == "note"


def test_search_by_state():
    """Teste la recherche par état de tâche."""
    journal = Journal()
    t1 = journal.add_task("Tâche 1")
    t2 = journal.add_task("Tâche 2")
    journal.complete_task(t2.id)

    pending = search(journal, state=TaskState.TODO)
    assert len(pending) == 1
    assert pending[0].id == t1.id

    done = search(journal, state=TaskState.DONE)
    assert len(done) == 1
    assert done[0].id == t2.id


def test_search_by_signifier():
    """Teste la recherche par signifiant."""
    journal = Journal()
    journal.add_task("Prioritaire", signifier=Signifier.PRIORITY)
    journal.add_task("Normal")

    results = search(journal, signifier=Signifier.PRIORITY)
    assert len(results) == 1
    assert results[0].signifier == Signifier.PRIORITY


def test_search_by_date_range():
    """Teste la recherche par plage de dates."""
    journal = Journal()
    d1 = date(2026, 12, 13)
    d2 = date(2026, 12, 14)
    d3 = date(2026, 12, 15)

    journal.add_task("Tâche 1", log_date=d1)
    journal.add_task("Tâche 2", log_date=d2)
    journal.add_task("Tâche 3", log_date=d3)

    results = search(journal, start=d2, end=d2)
    assert len(results) == 1
    assert results[0].log_date == d2


def test_search_by_keyword():
    """Teste la recherche par mot-clé."""
    journal = Journal()
    journal.add_task("Acheter du pain")
    journal.add_task("Faire les courses", description="Lait, oeufs, pain")
    journal.add_task("Appeler maman")

    results = search(journal, keyword="pain")
    assert len(results) == 2


def test_search_combined_filters():
    """Teste la combinaison de plusieurs filtres."""
    journal = Journal()
    d1 = date(2026, 12, 14)
    t1 = journal.add_task("Prioritaire", log_date=d1, signifier=Signifier.PRIORITY)
    t2 = journal.add_task("Normal", log_date=d1)
    journal.complete_task(t2.id)

    results = search(
        journal,
        kind="task",
        state=TaskState.TODO,
        signifier=Signifier.PRIORITY,
        start=d1
    )
    assert len(results) == 1
    assert results[0].id == t1.id


def test_search_no_results():
    """Teste une recherche sans résultats."""
    journal = Journal()
    journal.add_task("Tâche 1")

    results = search(journal, kind="note")
    assert results == []
