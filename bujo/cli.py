"""Interface en ligne de commande pour Bullet Journal."""

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from bujo.journal.journal import Journal
from bujo.journal.search import search
from bujo.display.renderer import (
    format_entry,
    render_index,
    render_log,
    render_month,
)
from bujo.display.markdown import (
    export_markdown,
    log_to_markdown,
    month_to_markdown,
)
from bujo.persistence.json_storage import load_journal, save_journal
from bujo.models.enums import Signifier
from bujo.exceptions import BujoError
from bujo.log_config import setup_logging

logger = logging.getLogger(__name__)


def get_journal(journal_path: Path) -> Journal:
    """Charge le journal, ou en crée un vide si le fichier n'existe pas.

    Args:
        journal_path: Chemin du fichier JSON.

    Returns:
        Le journal.

    Raises:
        StorageError: Si le fichier existe mais est illisible.
    """
    # Un fichier illisible n'est jamais remplacé par un journal vide :
    # la sauvegarde suivante l'écraserait.
    if journal_path.exists():
        return load_journal(journal_path)
    return Journal()


def save_and_exit(
    journal: Journal,
    journal_path: Path,
    message: str = ""
) -> None:
    """Sauvegarde le journal et affiche un message.

    Args:
        journal: Le journal à sauvegarder.
        journal_path: Chemin du fichier.
        message: Message à afficher.
    """
    save_journal(journal, journal_path)
    if message:
        print(message)


def cmd_add(args, journal: Journal, journal_path: Path) -> None:
    """Ajoute une entrée au journal."""
    kind = args.kind or "task"
    name = args.name
    description = args.description or ""
    day = args.day or date.today()
    signifier = None

    if args.priority:
        signifier = Signifier.PRIORITY
    elif args.inspiration:
        signifier = Signifier.INSPIRATION

    try:
        if kind == "task":
            task = journal.add_task(name, description, day, signifier)
            msg = f"✓ Tâche ajoutée : {format_entry(task)}"
        elif kind == "event":
            event = journal.add_event(
                name, day, description=description, signifier=signifier
            )
            msg = f"✓ Événement ajouté : {format_entry(event)}"
        elif kind == "note":
            note = journal.add_note(name, description, day, signifier)
            msg = f"✓ Note ajoutée : {format_entry(note)}"
        else:
            msg = f"Type inconnu : {kind}"

        save_and_exit(journal, journal_path, msg)
    except BujoError as e:
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


def cmd_today(args, journal: Journal, journal_path: Path) -> None:
    """Affiche le Daily Log d'aujourd'hui."""
    day = date.today()
    log = journal.daily_log(day)
    print(render_log(log, args.show_id))


def cmd_done(args, journal: Journal, journal_path: Path) -> None:
    """Marque une tâche comme terminée."""
    try:
        task = journal.complete_task(args.entry_id)
        msg = f"✓ Tâche complétée : {format_entry(task)}"
        save_and_exit(journal, journal_path, msg)
    except BujoError as e:
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


def cmd_cancel(args, journal: Journal, journal_path: Path) -> None:
    """Marque une tâche comme abandonnée."""
    try:
        task = journal.cancel_task(args.entry_id)
        msg = f"✓ Tâche abandonnée : {format_entry(task)}"
        save_and_exit(journal, journal_path, msg)
    except BujoError as e:
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


def cmd_delete(args, journal: Journal, journal_path: Path) -> None:
    """Supprime une entrée."""
    try:
        entry = journal.delete_entry(args.entry_id)
        msg = f"✓ Entrée supprimée : {format_entry(entry)}"
        save_and_exit(journal, journal_path, msg)
    except BujoError as e:
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


def cmd_migrate(args, journal: Journal, journal_path: Path) -> None:
    """Migre une tâche vers un autre jour."""
    try:
        to_day = date.fromisoformat(args.to_day)
        journal.migrate_task(args.entry_id, to_day)
        msg = f"✓ Tâche migrée vers {to_day}"
        save_and_exit(journal, journal_path, msg)
    except BujoError as e:
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


def cmd_pending(args, journal: Journal, journal_path: Path) -> None:
    """Liste les tâches en cours."""
    day = args.day or date.today()
    tasks = journal.pending_tasks(day)
    print(f"\nTâches en cours pour {day}:")
    if not tasks:
        print("  (aucune)")
    else:
        for task in tasks:
            print(f"  {format_entry(task, show_id=True)}")


def cmd_search(args, journal: Journal, journal_path: Path) -> None:
    """Recherche des entrées."""
    kind = args.kind
    keyword = args.keyword
    start = date.fromisoformat(args.start) if args.start else None
    end = date.fromisoformat(args.end) if args.end else None

    results = search(
        journal, kind=kind, keyword=keyword, start=start, end=end
    )
    print(f"\nRésultats ({len(results)} entrée(s)):")
    if not results:
        print("  (aucun résultat)")
    else:
        for entry in results:
            print(f"  {format_entry(entry, show_id=True)}")


def cmd_view(args, journal: Journal, journal_path: Path) -> None:
    """Affiche un log ou un mois."""
    if args.type == "daily":
        day = date.fromisoformat(args.date)
        log = journal.daily_log(day)
        print(render_log(log, args.show_id))
    elif args.type == "monthly":
        year, month = map(int, args.date.split("-"))
        log = journal.monthly_log(year, month)
        print(render_log(log, args.show_id))
        print("\n" + render_month(journal, year, month))
    elif args.type == "index":
        print(render_index(journal))


def cmd_export(args, journal: Journal, journal_path: Path) -> None:
    """Exporte un log en Markdown."""
    if args.type == "daily":
        day = date.fromisoformat(args.date)
        log = journal.daily_log(day)
        text = log_to_markdown(log)
    elif args.type == "monthly":
        year, month = map(int, args.date.split("-"))
        text = month_to_markdown(journal, year, month)

    output = Path(args.output or f"export_{args.date}.md")
    export_markdown(text, output)
    print(f"✓ Exporté vers {output}")


def main() -> None:
    """Point d'entrée CLI."""
    parser = argparse.ArgumentParser(
        prog="bujo",
        description="Bullet Journal en ligne de commande"
    )

    # Journal par défaut
    journal_path = Path.home() / ".bujo" / "journal.json"
    parser.add_argument(
        "--journal", type=Path, default=journal_path,
        help="Fichier du journal"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commande")

    # add
    p_add = subparsers.add_parser("add", help="Ajouter une entrée")
    p_add.add_argument("name", help="Nom de l'entrée")
    p_add.add_argument(
        "--kind", choices=["task", "event", "note"],
        help="Type"
    )
    p_add.add_argument("--description", "-d", help="Description")
    p_add.add_argument(
        "--day", type=lambda x: date.fromisoformat(x),
        help="Date (YYYY-MM-DD)"
    )
    p_add.add_argument(
        "--priority", "-p", action="store_true",
        help="Marquer prioritaire"
    )
    p_add.add_argument(
        "--inspiration", "-i", action="store_true",
        help="Marquer comme idée"
    )
    p_add.set_defaults(func=cmd_add)

    # today
    p_today = subparsers.add_parser(
        "today", help="Afficher le Daily Log d'aujourd'hui"
    )
    p_today.add_argument(
        "--show-id", action="store_true",
        help="Afficher les IDs"
    )
    p_today.set_defaults(func=cmd_today)

    # done
    p_done = subparsers.add_parser(
        "done", help="Marquer une tâche complétée"
    )
    p_done.add_argument("entry_id", help="ID de la tâche")
    p_done.set_defaults(func=cmd_done)

    # cancel
    p_cancel = subparsers.add_parser(
        "cancel", help="Abandonner une tâche"
    )
    p_cancel.add_argument("entry_id", help="ID de la tâche")
    p_cancel.set_defaults(func=cmd_cancel)

    # delete
    p_delete = subparsers.add_parser("delete", help="Supprimer une entrée")
    p_delete.add_argument("entry_id", help="ID de l'entrée")
    p_delete.set_defaults(func=cmd_delete)

    # migrate
    p_migrate = subparsers.add_parser("migrate", help="Migrer une tâche")
    p_migrate.add_argument("entry_id", help="ID de la tâche")
    p_migrate.add_argument(
        "to_day", help="Date cible (YYYY-MM-DD)"
    )
    p_migrate.set_defaults(func=cmd_migrate)

    # pending
    p_pending = subparsers.add_parser(
        "pending", help="Lister les tâches en cours"
    )
    p_pending.add_argument(
        "--day", type=lambda x: date.fromisoformat(x),
        help="Date (YYYY-MM-DD)"
    )
    p_pending.set_defaults(func=cmd_pending)

    # search
    p_search = subparsers.add_parser(
        "search", help="Rechercher des entrées"
    )
    p_search.add_argument("keyword", nargs="?", help="Mot-clé")
    p_search.add_argument(
        "--kind", choices=["task", "event", "note"],
        help="Type"
    )
    p_search.add_argument("--start", help="Date min (YYYY-MM-DD)")
    p_search.add_argument("--end", help="Date max (YYYY-MM-DD)")
    p_search.set_defaults(func=cmd_search)

    # view
    p_view = subparsers.add_parser("view", help="Afficher un log")
    p_view.add_argument(
        "type", choices=["daily", "monthly", "index"],
        help="Type de vue"
    )
    p_view.add_argument(
        "date", nargs="?", default=str(date.today()),
        help="Date ou YY-MM"
    )
    p_view.add_argument(
        "--show-id", action="store_true",
        help="Afficher les IDs"
    )
    p_view.set_defaults(func=cmd_view)

    # export
    p_export = subparsers.add_parser("export", help="Exporter en Markdown")
    p_export.add_argument("type", choices=["daily", "monthly"], help="Type")
    p_export.add_argument("date", help="Date (YYYY-MM-DD ou YYYY-MM)")
    p_export.add_argument(
        "--output", "-o", help="Fichier de sortie"
    )
    p_export.set_defaults(func=cmd_export)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    setup_logging(args.journal.parent / "logs")
    try:
        journal = get_journal(args.journal)
        args.func(args, journal, args.journal)
    except (BujoError, ValueError) as e:
        # ValueError : date mal écrite, par exemple 2026-13-01.
        print(f"✗ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
