"""Tests du module d'affichage."""

from datetime import date, time

import pytest

from bujo.display.markdown import log_to_markdown, month_to_markdown
from bujo.display.renderer import (
    format_entry,
    render_index,
    render_log,
    render_month,
)
from bujo.journal.journal import Journal
from bujo.models.enums import Signifier, TaskState


def test_format_entry_task():
    """Teste le formatage d'une tâche."""
    journal = Journal()
    task = journal.add_task("Acheter du pain")

    formatted = format_entry(task)
    assert "•" in formatted
    assert "Acheter du pain" in formatted


def test_format_entry_task_with_signifier():
    """Teste le formatage d'une tâche avec signifiant."""
    journal = Journal()
    task = journal.add_task("Prioritaire", signifier=Signifier.PRIORITY)

    formatted = format_entry(task)
    assert "*" in formatted


def test_format_entry_event():
    """Teste le formatage d'un événement."""
    journal = Journal()
    event = journal.add_event("Réunion", date.today(), time(14, 30))

    formatted = format_entry(event)
    assert "○" in formatted
    assert "14:30" in formatted


def test_format_entry_note():
    """Teste le formatage d'une note."""
    journal = Journal()
    note = journal.add_note("Idée", description="Faire un truc")

    formatted = format_entry(note)
    assert "–" in formatted
    assert "Idée" in formatted
    assert "Faire un truc" in formatted


def test_format_entry_cancelled_task():
    """Teste le formatage d'une tâche abandonnée."""
    journal = Journal()
    task = journal.add_task("Abandonné")
    journal.cancel_task(task.id)

    formatted = format_entry(task)
    assert "⌛" in formatted
    assert "~~Abandonné~~" in formatted


def test_render_log():
    """Teste le rendu d'un log."""
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_task("Tâche 2")

    log = journal.daily_log(date.today())
    rendered = render_log(log)

    assert "Daily Log" in rendered
    assert "Tâche 1" in rendered
    assert "Tâche 2" in rendered


def test_render_month():
    """Teste le rendu d'un mois."""
    journal = Journal()
    journal.add_monthly_task("Réviser", 2026, 12)

    rendered = render_month(journal, 2026, 12)

    assert "December" in rendered or "décembre" in rendered or "2026" in rendered
    assert "Réviser" in rendered


def test_render_index():
    """Teste le rendu de l'index."""
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_task("Tâche 2", log_date=date(2026, 12, 15))
    journal.create_collection("Lecture")

    rendered = render_index(journal)

    assert "Index" in rendered
    assert "Daily" in rendered or "Collection" in rendered


def test_log_to_markdown():
    """Teste l'export d'un log en Markdown."""
    journal = Journal()
    t1 = journal.add_task("Tâche 1")
    t2 = journal.add_task("Tâche 2")
    journal.complete_task(t2.id)

    log = journal.daily_log(date.today())
    markdown = log_to_markdown(log)

    assert "# Daily Log" in markdown
    assert "- [ ]" in markdown
    assert "- [x]" in markdown
    assert "Tâche 1" in markdown
    assert "Tâche 2" in markdown


def test_month_to_markdown():
    """Teste l'export d'un mois en Markdown."""
    journal = Journal()
    journal.add_monthly_task("Revue", 2026, 12)

    markdown = month_to_markdown(journal, 2026, 12)

    assert "# Monthly Calendar" in markdown
    assert "2026" in markdown
    assert "Revue" in markdown
