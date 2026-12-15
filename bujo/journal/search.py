"""Recherche et filtrage des entrées dans un journal."""

import logging
from datetime import date
from typing import List, Optional

from bujo.journal.journal import Journal
from bujo.models import Entry, Task
from bujo.models.enums import Signifier, TaskState

logger = logging.getLogger(__name__)


def search(
    journal: Journal,
    kind: Optional[str] = None,
    state: Optional[TaskState] = None,
    signifier: Optional[Signifier] = None,
    start: Optional[date] = None,
    end: Optional[date] = None,
    keyword: Optional[str] = None,
) -> List[Entry]:
    """Recherche des entrées selon plusieurs critères.

    Combine les filtres avec une logique ET : seules les entrées
    correspondant à TOUS les critères fournis sont retournées.

    Args:
        journal: Le journal à consulter.
        kind: Type d'entrée ('task', 'event', ou 'note'). None = tous.
        state: État des tâches (TaskState). Ignoré pour les non-tâches.
        signifier: Signifiant (PRIORITY ou INSPIRATION). None = tous.
        start: Date minimale (incluse). None = pas de limite min.
        end: Date maximale (incluse). None = pas de limite max.
        keyword: Mot-clé à chercher dans nom ou description.
            None = ignorer. Insensible à la casse.

    Returns:
        Liste des entrées correspondant aux critères, triées par date.
    """
    results = []

    for entry in journal.entries:
        # Filtre : kind
        if kind is not None and entry.kind != kind:
            continue

        # Filtre : state (tâches uniquement)
        if state is not None:
            if not isinstance(entry, Task) or entry.state != state:
                continue

        # Filtre : signifier
        if signifier is not None and entry.signifier != signifier:
            continue

        # Filtre : date min
        if start is not None and entry.log_date < start:
            continue

        # Filtre : date max
        if end is not None and entry.log_date > end:
            continue

        # Filtre : mot-clé
        if keyword is not None:
            if not entry.matches(keyword):
                continue

        results.append(entry)

    logger.info(f"Recherche : {len(results)} résultat(s)")
    return results
