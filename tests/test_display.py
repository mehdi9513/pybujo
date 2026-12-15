"""Tests du module d'affichage."""

from datetime import date, time


from bujo.display.markdown import log_to_markdown, month_to_markdown
from bujo.display.renderer import (
    format_entry,
    render_index,
    render_log,
    render_month,
)
from bujo.journal.journal import Journal
from bujo.models.enums import Signifier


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
    assert formatted.split()[0] == "•"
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

    assert ("December" in rendered or "décembre" in rendered or
            "2026" in rendered)
    assert "Réviser" in rendered


def test_render_index():
    """Teste le rendu de l'index."""
    journal = Journal()
    journal.add_task("Tâche 1")
    journal.add_task("Tâche 2", day=date(2026, 12, 15))
    journal.create_collection("Lecture")

    rendered = render_index(journal)

    assert "Index" in rendered
    assert "Daily" in rendered or "Collection" in rendered


def test_log_to_markdown():
    """Teste l'export d'un log en Markdown."""
    journal = Journal()
    journal.add_task("Tâche 1")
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


def test_render_empty_index():
    """Teste l'index vide."""
    journal = Journal()
    rendered = render_index(journal)
    assert "Index" in rendered
    assert "(vide)" in rendered


def test_format_entry_with_description():
    """Teste le formatage avec description."""
    journal = Journal()
    task = journal.add_task("Test", description="Une description")
    formatted = format_entry(task)
    assert "Une description" in formatted


def test_render_month_no_tasks():
    """Teste le rendu d'un mois sans tâches."""
    journal = Journal()
    rendered = render_month(journal, 2026, 12)
    assert "(aucune tâche)" in rendered


def test_export_markdown_to_file(tmp_path):
    """Teste l'export de Markdown."""
    from bujo.display.markdown import export_markdown
    path = tmp_path / "test.md"
    export_markdown("# Test", path)
    assert path.exists()
    assert path.read_text() == "# Test"


def test_render_future_log():
    """Teste le rendu du Future Log."""
    journal = Journal()
    journal.add_future_task("Projet", 2027, 6)
    rendered = render_log(journal.future_log)
    assert "Future Log" in rendered


def test_format_entry_event_without_time():
    """Teste le formatage d'un événement sans heure."""
    journal = Journal()
    evt = journal.add_event("Anniversaire", date.today())
    formatted = format_entry(evt)
    assert "○" in formatted
    assert "Anniversaire" in formatted


def test_render_collection():
    """Teste le rendu d'une collection."""
    journal = Journal()
    coll = journal.create_collection("Shopping")
    task = journal.add_note("Lait")
    coll.add(task)
    rendered = render_log(coll)
    assert "Shopping" in rendered
    assert "Lait" in rendered


def test_affichage_en_francais_et_signifiant_devant():
    """Dates en français et signifiant placé avant le symbole."""
    journal = Journal()
    journal.add_task("Projet", day=date(2026, 12, 14),
                     signifier=Signifier.PRIORITY)
    rendered = render_log(journal.daily_log(date(2026, 12, 14)))
    assert "lundi 14 décembre 2026" in rendered
    assert "* • Projet" in rendered
