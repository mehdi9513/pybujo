"""Rendu texte des logs et du journal."""

import logging
from calendar import monthcalendar
from datetime import date

from bujo.journal.journal import Journal
from bujo.journal.logs import Collection, DailyLog, FutureLog, Log, MonthlyLog
from bujo.models import Event, Task, TaskState

logger = logging.getLogger(__name__)

DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi",
        "dimanche"]
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
          "août", "septembre", "octobre", "novembre", "décembre"]


def french_date(day: date) -> str:
    """Date en toutes lettres, par exemple « lundi 14 décembre 2026 »."""
    return (f"{DAYS[day.weekday()]} {day.day} "
            f"{MONTHS[day.month - 1]} {day.year}")


def french_month(year: int, month: int) -> str:
    """Mois en toutes lettres, par exemple « décembre 2026 »."""
    return f"{MONTHS[month - 1]} {year}"


def format_entry(entry, show_id: bool = False) -> str:
    """Formate une entrée pour l'affichage.

    Args:
        entry: L'entrée à formater.
        show_id: Si True, affiche l'identifiant.

    Returns:
        Chaîne formatée : signifiant, symbole, nom, description.
    """
    # Le signifiant se place devant le symbole, comme dans un carnet.
    signifier = entry.signifier.value if entry.signifier else " "
    parts = [signifier, entry.symbol]

    if isinstance(entry, Event) and entry.event_time:
        parts.append(entry.event_time.strftime("%H:%M"))

    # Une tâche abandonnée garde sa puce, son texte est barré.
    text = entry.name
    if isinstance(entry, Task) and entry.state is TaskState.CANCELLED:
        text = f"~~{text}~~"
    parts.append(text)

    # Description
    if entry.description:
        parts.append(f"({entry.description})")

    # ID
    if show_id:
        parts.append(f"[{entry.id}]")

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
        title = f"Daily Log — {french_date(log.day)}"
    elif isinstance(log, MonthlyLog):
        title = f"Monthly Log — {french_month(log.year, log.month)}"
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
    title = f"Monthly Calendar — {french_month(year, month)}"
    lines.append(f"\n{title}")
    lines.append("=" * len(title))

    # Calendrier (les semaines de monthcalendar commencent le lundi)
    cal = monthcalendar(year, month)
    lines.append("\nLu  Ma  Me  Je  Ve  Sa  Di")
    for week in cal:
        week_str = "  ".join(f"{d:2d}" if d else "  " for d in week)
        lines.append(week_str)

    # Tâches du mois
    lines.append("\nTâches du mois :")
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
            lines.append(f"  {item.title:<30} ({item.count} entrées)")

    # Monthly Logs
    if "monthly" in by_kind:
        lines.append("\nMonthly Logs:")
        for item in by_kind["monthly"]:
            lines.append(f"  {item.title:<30} ({item.count} entrées)")

    # Daily Logs
    if "daily" in by_kind:
        lines.append("\nDaily Logs:")
        for item in by_kind["daily"]:
            lines.append(f"  {item.title:<30} ({item.count} entrées)")

    # Collections
    if "collection" in by_kind:
        lines.append("\nCollections:")
        for item in by_kind["collection"]:
            lines.append(f"  {item.title:<30} ({item.count} entrées)")

    return "\n".join(lines)
