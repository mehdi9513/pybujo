"""Export des logs en format Markdown."""

from __future__ import annotations

import logging
from calendar import monthcalendar
from pathlib import Path

from bujo.display.renderer import french_date, french_month
from bujo.journal.journal import Journal
from bujo.journal.logs import Collection, DailyLog, FutureLog, Log, MonthlyLog
from bujo.models import Event, Note, Task

logger = logging.getLogger(__name__)

# Symboles Markdown
MARKDOWN_SYMBOLS = {
    "todo": "- [ ]",
    "done": "- [x]",
    "migrated": "- [>]",
    "scheduled": "- [<]",
    "cancelled": "- [ ]",
    "event": "- ○",
    "note": "- –",
}


def log_to_markdown(log: Log) -> str:
    """Exporte un log en Markdown.

    Args:
        log: Le log à exporter.

    Returns:
        Texte Markdown.
    """
    lines = []

    # En-tête
    if isinstance(log, DailyLog):
        title = f"# Daily Log — {french_date(log.day)}"
    elif isinstance(log, MonthlyLog):
        title = f"# Monthly Log — {french_month(log.year, log.month)}"
    elif isinstance(log, FutureLog):
        title = "# Future Log"
    elif isinstance(log, Collection):
        title = f"# {log.name}"
    else:
        title = f"# {log.title}"

    lines.append(title)
    lines.append("")

    # Entrées
    if log.entries:
        for entry in log.entries:
            if isinstance(entry, Task):
                checkbox = MARKDOWN_SYMBOLS[entry.state.value]
                text = entry.name
                if entry.state.value == "cancelled":
                    text = f"~~{text}~~"
                lines.append(f"{checkbox} {text}")
                if entry.description:
                    lines.append(f"  - {entry.description}")
            elif isinstance(entry, Event):
                lines.append(f"{MARKDOWN_SYMBOLS['event']} {entry.name}")
                if entry.event_time:
                    t = entry.event_time.isoformat()
                    lines.append(f"  - **Heure**: {t}")
                if entry.description:
                    lines.append(f"  - {entry.description}")
            elif isinstance(entry, Note):
                lines.append(f"{MARKDOWN_SYMBOLS['note']} {entry.name}")
                if entry.description:
                    lines.append(f"  {entry.description}")
        lines.append("")

    return "\n".join(lines)


def month_to_markdown(journal: Journal, year: int, month: int) -> str:
    """Exporte un mois en Markdown.

    Args:
        journal: Le journal.
        year: Année.
        month: Mois (1-12).

    Returns:
        Texte Markdown.
    """
    lines = []

    # En-tête
    title = f"# Monthly Calendar — {french_month(year, month)}"
    lines.append(title)
    lines.append("")

    # Calendrier (les semaines de monthcalendar commencent le lundi)
    lines.append("| Lu | Ma | Me | Je | Ve | Sa | Di |")
    lines.append("|:--:|:--:|:--:|:--:|:--:|:--:|:--:|")

    cal = monthcalendar(year, month)
    for week in cal:
        cells = [f"{d:2d}" if d else "   " for d in week]
        week_str = "|" + "|".join(cells) + "|"
        lines.append(week_str)

    lines.append("")

    # Tâches du mois
    lines.append("## Tâches du mois")
    lines.append("")

    month_log = journal.monthly_log(year, month)
    if month_log.tasks():
        for task in month_log.tasks():
            checkbox = MARKDOWN_SYMBOLS[task.state.value]
            text = task.name
            if task.state.value == "cancelled":
                text = f"~~{text}~~"
            lines.append(f"{checkbox} {text}")
            if task.description:
                lines.append(f"  - {task.description}")
    else:
        lines.append("*(aucune tâche)*")

    lines.append("")
    return "\n".join(lines)


def export_markdown(text: str, path: str | Path) -> None:
    """Exporte du texte Markdown dans un fichier.

    Args:
        text: Le texte Markdown.
        path: Chemin de destination.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    logger.info(f"Export Markdown : {path}")
