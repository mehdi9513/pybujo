"""Tests unitaires pour les conteneurs de logs et collections."""

from datetime import date, time

import pytest

from bujo.exceptions import CollectionError, InvalidDateError
from bujo.journal.logs import (
    Collection,
    DailyLog,
    FutureLog,
    Log,
    MonthlyLog,
    next_month,
)
from bujo.models import Event, Note, Task


def test_next_month_nominal_et_decembre() -> None:
    """Vérifie le passage au mois suivant et le changement d'année."""
    assert next_month(2026, 5) == (2026, 6)
    assert next_month(2026, 12) == (2027, 1)


def test_next_month_invalide() -> None:
    """Vérifie qu'un mois ou une année invalide lève InvalidDateError."""
    with pytest.raises(InvalidDateError):
        next_month(2026, 0)
    with pytest.raises(InvalidDateError):
        next_month(2026, 13)
    with pytest.raises(InvalidDateError):
        next_month(0, 6)


def test_log_operations_de_base() -> None:
    """Vérifie l'ajout, la suppression et le filtrage dans un Log."""
    log = Log("Mon log")
    d = date(2026, 12, 14)
    t1 = Task("Tâche 1", log_date=d)
    t2 = Task("Tâche 2", log_date=d)
    t2.complete()
    ev = Event("Réunion", event_date=d, event_time=time(10, 0), log_date=d)
    note = Note("Idée", log_date=d)

    log.add(t1)
    log.add(t2)
    log.add(ev)
    log.add(note)

    assert len(log) == 4
    assert t1 in log
    assert log.tasks() == [t1, t2]
    assert log.pending_tasks() == [t1]
    assert log.events() == [ev]
    assert log.notes() == [note]

    copie = log.entries
    copie.clear()
    assert len(log) == 4

    log.remove(note)
    assert note not in log
    log.remove(note)
    assert len(log) == 3


def test_daily_et_monthly_log() -> None:
    """Vérifie l'initialisation de DailyLog et MonthlyLog."""
    d_log = DailyLog(date(2026, 12, 14))
    assert d_log.title == "2026-12-14"
    assert d_log.day == date(2026, 12, 14)

    m_log = MonthlyLog(2026, 12)
    assert m_log.title == "2026-12"
    assert m_log.first_day == date(2026, 12, 1)

    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, 15)


def test_future_log() -> None:
    """Vérifie le filtrage par mois et la liste des mois du FutureLog."""
    f_log = FutureLog()
    t_jan = Task("Janvier", log_date=date(2027, 1, 1))
    t_mar = Task("Mars", log_date=date(2027, 3, 1))
    f_log.add(t_mar)
    f_log.add(t_jan)

    assert f_log.months() == [(2027, 1), (2027, 3)]
    assert f_log.entries_for(2027, 1) == [t_jan]
    assert f_log.entries_for(2027, 2) == []

    with pytest.raises(InvalidDateError):
        f_log.entries_for(2027, 0)


def test_collection_nom_valide_et_vide() -> None:
    """Vérifie la création d'une collection et le rejet d'un nom vide."""
    col = Collection("  Lecture  ")
    assert col.name == "Lecture"
    assert col.title == "Lecture"

    with pytest.raises(CollectionError):
        Collection("   ")
