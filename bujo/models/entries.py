"""Classes des entrées du journal.

:class:`Entry` est la classe abstraite commune. Les trois types concrets
sont :class:`Task`, :class:`Event` et :class:`Note`.
"""

from __future__ import annotations
import uuid
from abc import ABC, abstractmethod
from datetime import date, datetime, time

from bujo.exceptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidTransitionError,
)
from bujo.models.enums import Signifier, TaskState


def check_date(value: date) -> date:
    """Vérifie qu'une valeur est bien une date (et pas un datetime).

    Args:
        value: La valeur à vérifier.

    Returns:
        La date, inchangée.

    Raises:
        InvalidDateError: Si la valeur n'est pas une date.
    """
    # datetime hérite de date : on le refuse pour ne pas mélanger les deux.
    if isinstance(value, datetime) or not isinstance(value, date):
        raise InvalidDateError(f"Date invalide : {value!r}")
    return value


class Entry(ABC):
    """Base commune des entrées du journal.

    Args:
        name: Nom court de l'entrée (obligatoire).
        description: Texte libre facultatif.
        log_date: Date du log auquel l'entrée appartient (aujourd'hui
            par défaut).
        signifier: Signifiant facultatif (priorité ou idée).
        entry_id: Identifiant unique ; généré s'il n'est pas fourni.
        created_at: Date de création ; maintenant si non fournie.
    """

    kind = "entry"

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
        signifier: Signifier | None = None,
        entry_id: str | None = None,
        created_at: datetime | None = None,
    ) -> None:
        """Initialise les attributs communs à toutes les entrées."""
        # Deux entrées peuvent avoir le même nom : seul l'id les distingue.
        self._id = entry_id or uuid.uuid4().hex
        self.name = name
        self.description = description
        self.log_date = log_date or date.today()
        self.signifier = signifier
        self._created_at = created_at or datetime.now()

    @property
    def id(self) -> str:
        """Identifiant unique de l'entrée (lecture seule)."""
        return self._id

    @property
    def created_at(self) -> datetime:
        """Date et heure de création (lecture seule)."""
        return self._created_at

    @property
    def name(self) -> str:
        """Nom de l'entrée, jamais vide."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise EmptyNameError()
        self._name = value.strip()

    @property
    def log_date(self) -> date:
        """Date du log auquel l'entrée appartient."""
        return self._log_date

    @log_date.setter
    def log_date(self, value: date) -> None:
        self._log_date = check_date(value)

    @property
    @abstractmethod
    def symbol(self) -> str:
        """Symbole du rapid logging de l'entrée."""

    def matches(self, keyword: str) -> bool:
        """Indique si le mot-clé apparaît dans le nom ou la description.

        Args:
            keyword: Texte cherché, sans tenir compte des majuscules.

        Returns:
            True si le mot-clé est trouvé.
        """
        keyword = keyword.lower()
        return (keyword in self.name.lower()
                or keyword in self.description.lower())

    def __repr__(self) -> str:
        """Représentation courte, utile pour le débogage."""
        return (f"{type(self).__name__}(id={self.id[:8]!r}, "
                f"name={self.name!r}, log_date={self.log_date})")


# Transitions autorisées : seule une tâche "à faire" peut changer d'état.
# Une tâche terminée, migrée, planifiée ou abandonnée est figée.
ALLOWED_TRANSITIONS = {
    TaskState.TODO: {
        TaskState.DONE,
        TaskState.MIGRATED,
        TaskState.SCHEDULED,
        TaskState.CANCELLED,
    },
}


class Task(Entry):
    """Tâche du journal, avec son cycle de vie.

    Args:
        name: Nom de la tâche.
        description: Description facultative.
        log_date: Date du log de la tâche.
        signifier: Signifiant facultatif.
        state: État initial (à faire par défaut).
        origin_id: Identifiant de la tâche d'origine si celle-ci vient
            d'une migration ou d'une planification.
        entry_id: Identifiant unique.
        created_at: Date de création.
    """

    kind = "task"

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
        signifier: Signifier | None = None,
        state: TaskState = TaskState.TODO,
        origin_id: str | None = None,
        entry_id: str | None = None,
        created_at: datetime | None = None,
    ) -> None:
        """Initialise la tâche."""
        super().__init__(name, description, log_date, signifier,
                         entry_id, created_at)
        self._state = state
        self.origin_id = origin_id

    @property
    def state(self) -> TaskState:
        """État courant de la tâche (modifiable via les méthodes)."""
        return self._state

    @property
    def symbol(self) -> str:
        """Symbole qui dépend de l'état de la tâche."""
        return self._state.symbol

    @property
    def is_pending(self) -> bool:
        """Vrai si la tâche est encore à faire."""
        return self._state is TaskState.TODO

    def complete(self) -> None:
        """Marque la tâche comme terminée."""
        self._change_state(TaskState.DONE)

    def cancel(self) -> None:
        """Abandonne la tâche, devenue sans objet."""
        self._change_state(TaskState.CANCELLED)

    def mark_migrated(self) -> None:
        """Marque la tâche comme migrée vers un autre jour ou mois."""
        self._change_state(TaskState.MIGRATED)

    def mark_scheduled(self) -> None:
        """Marque la tâche comme planifiée dans le Future Log."""
        self._change_state(TaskState.SCHEDULED)

    def _change_state(self, new_state: TaskState) -> None:
        """Applique un changement d'état s'il est autorisé.

        Raises:
            InvalidTransitionError: Si la transition est interdite.
        """
        if new_state not in ALLOWED_TRANSITIONS.get(self._state, set()):
            raise InvalidTransitionError(self._state.label, new_state.label)
        self._state = new_state


class Event(Entry):
    """Événement, avec une date et éventuellement une heure.

    Args:
        name: Nom de l'événement.
        event_date: Date de l'événement.
        event_time: Heure facultative.
        description: Description facultative.
        log_date: Date du log ; par défaut la date de l'événement.
        signifier: Signifiant facultatif.
        entry_id: Identifiant unique.
        created_at: Date de création.
    """

    kind = "event"

    def __init__(
        self,
        name: str,
        event_date: date,
        event_time: time | None = None,
        description: str = "",
        log_date: date | None = None,
        signifier: Signifier | None = None,
        entry_id: str | None = None,
        created_at: datetime | None = None,
    ) -> None:
        """Initialise l'événement."""
        self.event_date = check_date(event_date)
        if event_time is not None and not isinstance(event_time, time):
            raise InvalidDateError(f"Heure invalide : {event_time!r}")
        self.event_time = event_time
        super().__init__(name, description, log_date or event_date,
                         signifier, entry_id, created_at)

    @property
    def symbol(self) -> str:
        """Symbole d'un événement."""
        return "○"


class Note(Entry):
    """Note : information, idée ou observation à garder."""

    kind = "note"

    @property
    def symbol(self) -> str:
        """Symbole d'une note."""
        return "–"
