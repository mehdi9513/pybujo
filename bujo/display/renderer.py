"""Rendu texte des logs et du journal."""

import logging
from calendar import monthcalendar, monthrange
from datetime import date
from typing import Optional

from bujo.journal.journal import IndexItem, Journal
from bujo.journal.logs import Collection, DailyLog, FutureLog, Log, MonthlyLog
from bujo.models import Entry, Event, Note, Task

logger = logging.getLogger(__name__)

# Symboles du rapid logging
SYMBOLS = {
    "todo": "•",
    "done": "×",
    "migrated": ">",
    "scheduled": "<",
    "cancelled": "⌛",
    "event": "○",
    "note": "–",
    "priority": "*",
    "inspiration": "!",
}


def format_entry(entry, show_id: bool = False) -> str:
    """Formate une entrée pour l'affichage.

    Args:
        entry: L'entrée à formater.
        show_id: Si True, affiche l'identifiant.

    Returns:
        Chaîne formatée : symbole(s) + nom + description.
    """
    parts = []

    # Symboles
    if isinstance(entry, Task):
        sym = SYMBOLS[entry.state.value]
        parts.append(sym)
        if entry.signifier:
            parts.append(SYMBOLS[entry.signifier.value])
    elif isinstance(entry, Event):
        parts.append(SYMBOLS["event"])
        if entry.signifier:
            parts.append(SYMBOLS[entry.signifier.value])
        if entry.event_time:
            parts.append(f"@{entry.event_time.strftime('%H:%M')}")
    elif isinstance(entry, Note):
        parts.append(SYMBOLS["note"])
        if entry.signifier:
            parts.append(SYMBOLS[entry.signifier.value])

    # Nom
    text = entry.name
    if isinstance(entry, Task) and entry.state.value == "cancelled":
        text = f"~~{text}~~"
    parts.append(text)

    # Description
    if entry.description:
        parts.append(f"({entry.description})")

    # ID
    if show_id:
        parts.append(f"[{entry.id[:8]}]")

    return " ".join(parts)


def render_log(log: Log, show_id: bool = False) -> str:
    """Rend un log (Daily, Monthly, Future, ou Collection).

    Args:
        log: Le log à rendre.
        show_id: Si True, affiche les identifiants.

    Returns:
        Représentation texte du log.
    """
    lines = []

    # En-tête
    if isinstance(log, DailyLog):
        title = f"Daily Log — {log.day.strftime('%A %d %B %Y')}"
    elif isinstance(log, MonthlyLog):
        title = f"Monthly Log — {log.first_day.strftime('%B %Y')}"
    elif isinstance(log, FutureLog):
        title = "Future Log"
    elif isinstance(log, Collection):
        title = f"Collection — {log.name}"
    else:
        title = log.title

    lines.append(f"\n{title}")
    lines.append("=" * len(title))

    # Entrées
    if not log.entries:
        lines.append("(vide)")
    else:
        for entry in log.entries:
            lines.append(f"  {format_entry(entry, show_id)}")

    return "\n".join(lines)


def render_month(journal: Journal, year: int, month: int) -> str:
    """Rend un mois : calendrier + liste des tâches du mois.

    Args:
        journal: Le journal.
        year: Année.
        month: Mois (1-12).

    Returns:
        Représentation texte du mois.
    """
    lines = []

    # En-tête
    first = date(year, month, 1)
    title = f"Monthly Calendar — {first.strftime('%B %Y')}"
    lines.append(f"\n{title}")
    lines.append("=" * len(title))

    # Calendrier
    cal = monthcalendar(year, month)
    lines.append("\nSu  Mo  Tu  We  Th  Fr  Sa")
    for week in cal:
        week_str = "  ".join(f"{d:2d}" if d else "  " for d in week)
        lines.append(week_str)

    # Tâches du mois
    lines.append("\nTasks:")
    month_log = journal.monthly_log(year, month)
    if not month_log.tasks():
        lines.append("  (aucune tâche)")
    else:
        for task in month_log.tasks():
            lines.append(f"  {format_entry(task)}")

    return "\n".join(lines)


def render_index(journal: Journal) -> str:
    """Rend l'index du journal.

    Args:
        journal: Le journal.

    Returns:
        Représentation texte de l'index.
    """
    lines = []
    lines.append("\nIndex")
    lines.append("=" * 50)

    index = journal.index()
    if not index:
        lines.append("(vide)")
        return "\n".join(lines)

    # Grouper par type
    by_kind = {}
    for item in index:
        if item.kind not in by_kind:
            by_kind[item.kind] = []
        by_kind[item.kind].append(item)

    # Future Log
    if "future" in by_kind:
        lines.append("\nFuture Log:")
        for item in by_kind["future"]:
            lines.append(f"  {item.title:<30} ({item.count} entries)")

    # Monthly Logs
    if "monthly" in by_kind:
        lines.append("\nMonthly Logs:")
        for item in by_kind["monthly"]:
            lines.append(f"  {item.title:<30} ({item.count} entries)")

    # Daily Logs
    if "daily" in by_kind:
        lines.append("\nDaily Logs:")
        for item in by_kind["daily"]:
            lines.append(f"  {item.title:<30} ({item.count} entries)")

    # Collections
    if "collection" in by_kind:
        lines.append("\nCollections:")
        for item in by_kind["collection"]:
            lines.append(f"  {item.title:<30} ({item.count} entries)")

    return "\n".join(lines)
