"""Tests unitaires pour la migration et la planification des tâches."""

from datetime import date

import pytest

from bujo.exceptions import (
    InvalidDateError,
    InvalidOperationError,
    InvalidTransitionError,
)
from bujo.journal import Journal
from bujo.models import Signifier, TaskState


def test_migrate_task_jour_suivant() -> None:
    """Vérifie la migration d'une tâche vers un jour ultérieur."""
    journal = Journal()
    j1 = date(2026, 12, 14)
    j2 = date(2026, 12, 15)

    originale = journal.add_task(
        "Coder",
        description="Module logs",
        day=j1,
        signifier=Signifier.PRIORITY,
    )
    copie = journal.migrate_task(originale.id, j2)

    assert originale.state == TaskState.MIGRATED
    assert copie.id != originale.id
    assert copie.origin_id == originale.id
    assert copie.name == "Coder"
    assert copie.description == "Module logs"
    assert copie.signifier == Signifier.PRIORITY
    assert copie.log_date == j2
    assert copie.state == TaskState.TODO
    assert journal.log_of(copie.id) == journal.daily_log(j2)


def test_migrate_task_cas_erreur() -> None:
    """Vérifie les exceptions lors d'une migration invalide."""
    journal = Journal()
    j1 = date(2026, 12, 14)
    j0 = date(2026, 12, 13)

    tache = journal.add_task("Tâche", day=j1)
    note = journal.add_note("Une note", day=j1)
    event = journal.add_event("Un événement", event_date=j1)

    with pytest.raises(InvalidDateError):
        journal.migrate_task(tache.id, j1)

    with pytest.raises(InvalidDateError):
        journal.migrate_task(tache.id, j0)

    with pytest.raises(InvalidOperationError):
        journal.migrate_task(note.id, date(2026, 12, 15))

    with pytest.raises(InvalidOperationError):
        journal.migrate_task(event.id, date(2026, 12, 15))

    journal.complete_task(tache.id)
    with pytest.raises(InvalidTransitionError):
        journal.migrate_task(tache.id, date(2026, 12, 15))


def test_migrate_day_lot() -> None:
    """Vérifie la migration groupée des tâches en cours d'une journée."""
    journal = Journal()
    j1 = date(2026, 12, 14)
    j2 = date(2026, 12, 15)

    t1 = journal.add_task("À migrer", day=j1)
    t2 = journal.add_task("Déjà faite", day=j1)
    journal.complete_task(t2.id)

    migrees = journal.migrate_day(j1, j2)
    assert len(migrees) == 1
    assert migrees[0].origin_id == t1.id
    assert journal.migrate_day(date(2026, 12, 20), date(2026, 12, 21)) == []

    with pytest.raises(InvalidDateError):
        journal.migrate_day(j2, j1)


def test_migrate_month_et_decembre() -> None:
    """Vérifie la migration mensuelle y compris de décembre à janvier."""
    journal = Journal()
    t1 = journal.add_monthly_task("Clôturer l'année", 2026, 12)
    t2 = journal.add_monthly_task("Fait", 2026, 12)
    journal.complete_task(t2.id)

    migrees = journal.migrate_month(2026, 12)
    assert len(migrees) == 1
    assert migrees[0].origin_id == t1.id
    assert migrees[0].log_date == date(2027, 1, 1)
    assert journal.migrate_month(2027, 5) == []

    with pytest.raises(InvalidDateError):
        journal.migrate_task_to_month(migrees[0].id, 2027, 1)

    with pytest.raises(InvalidDateError):
        journal.migrate_task_to_month(migrees[0].id, 2027, 13)


def test_schedule_et_import_future_log() -> None:
    """Vérifie la planification dans le FutureLog puis l'importation."""
    journal = Journal()
    tache = journal.add_task("Préparer examens", day=date(2026, 12, 14))

    planifiee = journal.schedule_task(tache.id, 2027, 2)
    assert tache.state == TaskState.SCHEDULED
    assert planifiee.origin_id == tache.id
    assert planifiee in journal.future_log

    with pytest.raises(InvalidDateError):
        journal.schedule_task(planifiee.id, 2027, 2)

    with pytest.raises(InvalidDateError):
        journal.schedule_task(planifiee.id, 2027, 14)

    importees = journal.import_future_log(2027, 2)
    assert len(importees) == 1
    assert importees[0].origin_id == planifiee.id
    assert planifiee.state == TaskState.MIGRATED
    assert importees[0] in journal.monthly_log(2027, 2)


def test_migrate_month_inclut_les_journees() -> None:
    """Les tâches en cours des DailyLogs du mois sont aussi migrées."""
    journal = Journal()
    task = journal.add_task("Réviser", day=date(2026, 12, 2))
    migrees = journal.migrate_month(2026, 12)
    assert len(migrees) == 1
    assert migrees[0].origin_id == task.id
    assert migrees[0].log_date == date(2027, 1, 1)
    assert task.state is TaskState.MIGRATED
