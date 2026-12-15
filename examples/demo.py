"""Démonstration complète de la bibliothèque bujo.

Lancer depuis la racine du projet :

    python examples/demo.py

Le script remplit un journal, migre des tâches, provoque quelques erreurs
volontaires, puis écrit les fichiers ``logs/debug.log`` et
``logs/errors.log``.
"""

from datetime import date, time
from pathlib import Path
from tempfile import TemporaryDirectory

from bujo import BujoError, setup_logging
from bujo.display.markdown import month_to_markdown
from bujo.display.renderer import render_index, render_log
from bujo.journal import Journal
from bujo.journal.search import search
from bujo.models import Signifier
from bujo.persistence.json_storage import load_journal, save_journal

ROOT = Path(__file__).resolve().parent.parent
LUNDI = date(2026, 12, 14)
MARDI = date(2026, 12, 15)


def fill_journal(journal: Journal) -> None:
    """Ajoute des entrées et fait vivre les tâches."""
    courses = journal.add_task("Faire les courses", "pain, lait", LUNDI)
    journal.add_task("Rendre le projet Python", day=LUNDI,
                     signifier=Signifier.PRIORITY)
    sport = journal.add_task("Aller courir", day=LUNDI)
    journal.add_event("Dentiste", LUNDI, time(14, 30))
    journal.add_note("Idée d'appli de révision", day=LUNDI,
                     signifier=Signifier.INSPIRATION)

    journal.complete_task(courses.id)
    journal.cancel_task(sport.id)
    journal.migrate_day(LUNDI, MARDI)

    vacances = journal.add_task("Réserver les vacances", day=MARDI)
    journal.schedule_task(vacances.id, 2027, 2)
    journal.add_monthly_task("Payer le loyer", 2026, 12)

    journal.create_collection("Lecture")
    journal.add_task("Lire Clean Code", collection="Lecture")


def trigger_errors(journal: Journal) -> None:
    """Provoque des erreurs pour remplir errors.log."""
    note = journal.add_note("Une note", day=MARDI)
    done = journal.add_task("Déjà faite", day=MARDI)
    journal.complete_task(done.id)

    attempts = [
        lambda: journal.get("identifiant-inconnu"),
        lambda: journal.complete_task(done.id),
        lambda: journal.migrate_task(note.id, date(2026, 12, 16)),
        lambda: journal.migrate_task(done.id, LUNDI),
        lambda: journal.collection("Inexistante"),
    ]
    for attempt in attempts:
        try:
            attempt()
        except BujoError as error:
            print(f"Erreur attendue : {error}")


def main(log_dir: Path = ROOT / "logs") -> Journal:
    """Lance la démonstration et renvoie le journal rechargé."""
    setup_logging(log_dir)
    journal = Journal()
    fill_journal(journal)
    trigger_errors(journal)

    for log in journal.daily_logs:
        print(render_log(log))
    print(render_index(journal))
    print(month_to_markdown(journal, 2026, 12))

    priorities = search(journal, signifier=Signifier.PRIORITY)
    print(f"{len(priorities)} entrée(s) prioritaire(s)")

    with TemporaryDirectory() as folder:
        path = Path(folder) / "journal.json"
        save_journal(journal, path)

        # Un fichier abîmé produit une ligne CRITICAL dans errors.log.
        broken = Path(folder) / "corrompu.json"
        broken.write_text("{pas du json", encoding="utf-8")
        try:
            load_journal(broken)
        except BujoError as error:
            print(f"Erreur attendue : {error}")

        return load_journal(path)


if __name__ == "__main__":
    main()
