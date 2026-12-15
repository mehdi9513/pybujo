"""Conteneurs d'entrées du Bullet Journal (logs et collections)."""

from __future__ import annotations

from datetime import date
import logging

from bujo.exceptions import CollectionError, InvalidDateError
from bujo.models import Entry, Event, Note, Task

logger = logging.getLogger(__name__)


def next_month(year: int, month: int) -> tuple[int, int]:
    """Calcule le couple (année, mois) suivant.

    Args:
        year: Année de départ.
        month: Mois de départ (entre 1 et 12).

    Returns:
        Un tuple (année, mois) correspondant au mois suivant.

    Raises:
        InvalidDateError: Si le mois ou l'année est invalide.
    """
    if year < 1 or not 1 <= month <= 12:
        logger.error("Date invalide pour next_month : %s-%s", year, month)
        raise InvalidDateError(
            f"Mois ou année invalide : {year:04d}-{month:02d}."
        )
    if month == 12:
        return (year + 1, 1)
    return (year, month + 1)


class Log:
    """Classe de base représentant une liste ordonnée d'entrées.

    Attributes:
        title: Titre du log.
    """

    def __init__(self, title: str) -> None:
        """Initialise un log vide avec un titre.

        Args:
            title: Titre affiché du log.
        """
        self.title: str = title
        self._entries: list[Entry] = []

    @property
    def entries(self) -> list[Entry]:
        """Retourne une copie de la liste des entrées du log."""
        return list(self._entries)

    def add(self, entry: Entry) -> None:
        """Ajoute une entrée à la fin du log.

        Args:
            entry: Entrée à ajouter.
        """
        self._entries.append(entry)

    def remove(self, entry: Entry) -> None:
        """Retire une entrée du log si elle est présente.

        Args:
            entry: Entrée à supprimer.
        """
        if entry in self._entries:
            self._entries.remove(entry)

    def tasks(self) -> list[Task]:
        """Retourne toutes les tâches présentes dans le log."""
        return [e for e in self._entries if isinstance(e, Task)]

    def pending_tasks(self) -> list[Task]:
        """Retourne les tâches encore à faire (état TODO) du log."""
        return [t for t in self.tasks() if t.is_pending]

    def events(self) -> list[Event]:
        """Retourne tous les événements présents dans le log."""
        return [e for e in self._entries if isinstance(e, Event)]

    def notes(self) -> list[Note]:
        """Retourne toutes les notes présentes dans le log."""
        return [e for e in self._entries if isinstance(e, Note)]

    def __len__(self) -> int:
        """Retourne le nombre d'entrées dans le log."""
        return len(self._entries)

    def __contains__(self, entry: object) -> bool:
        """Indique si l'entrée appartient au log."""
        return entry in self._entries


class DailyLog(Log):
    """Journal quotidien associé à une date précise.

    Attributes:
        day: Date du journal quotidien.
    """

    def __init__(self, day: date) -> None:
        """Initialise un DailyLog pour une journée donnée.

        Args:
            day: Date du log quotidien.
        """
        super().__init__(title=day.isoformat())
        self.day: date = day


class MonthlyLog(Log):
    """Journal mensuel associé à une année et un mois.

    Attributes:
        year: Année du journal mensuel.
        month: Mois du journal mensuel (1 à 12).
    """

    def __init__(self, year: int, month: int) -> None:
        """Initialise un MonthlyLog après validation du mois.

        Args:
            year: Année du log mensuel.
            month: Mois du log mensuel (1 à 12).

        Raises:
            InvalidDateError: Si le mois n'est pas compris entre 1 et 12.
        """
        if year < 1 or not 1 <= month <= 12:
            logger.error("Mois invalide pour MonthlyLog : %s-%s", year, month)
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        super().__init__(title=f"{year:04d}-{month:02d}")
        self.year: int = year
        self.month: int = month

    @property
    def first_day(self) -> date:
        """Retourne le premier jour du mois sous forme d'objet date."""
        return date(self.year, self.month, 1)


class FutureLog(Log):
    """Journal des tâches planifiées pour les mois à venir."""

    def __init__(self, title: str = "Future Log") -> None:
        """Initialise un FutureLog.

        Args:
            title: Titre du Future Log.
        """
        super().__init__(title=title)

    def entries_for(self, year: int, month: int) -> list[Entry]:
        """Retourne les entrées planifiées pour un mois donné.

        Args:
            year: Année recherchée.
            month: Mois recherché (1 à 12).

        Returns:
            Liste des entrées dont log_date correspond à (year, month).

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        if year < 1 or not 1 <= month <= 12:
            logger.error(
                "Date invalide dans FutureLog.entries_for : %s-%s",
                year,
                month,
            )
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        return [
            entry
            for entry in self._entries
            if entry.log_date.year == year and entry.log_date.month == month
        ]

    def months(self) -> list[tuple[int, int]]:
        """Retourne la liste triée des couples (année, mois) présents."""
        unique_months = {
            (entry.log_date.year, entry.log_date.month)
            for entry in self._entries
        }
        return sorted(unique_months)


class Collection(Log):
    """Page thématique libre regroupant des entrées par sujet.

    Attributes:
        name: Nom unique de la collection.
    """

    def __init__(self, name: str) -> None:
        """Initialise une collection avec un nom non vide.

        Args:
            name: Nom de la collection.

        Raises:
            CollectionError: Si le nom est vide ou composé d'espaces.
        """
        cleaned = name.strip()
        if not cleaned:
            logger.error("Tentative de création d'une collection sans nom.")
            raise CollectionError(
                "Le nom d'une collection ne peut pas être vide."
            )
        self.name: str = cleaned
        super().__init__(title=cleaned)
