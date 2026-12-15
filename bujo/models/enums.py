"""États des tâches et signifiants du rapid logging."""

from __future__ import annotations
from enum import Enum


class TaskState(Enum):
    """Les cinq états possibles d'une tâche."""

    TODO = "todo"
    DONE = "done"
    MIGRATED = "migrated"
    SCHEDULED = "scheduled"
    CANCELLED = "cancelled"

    @property
    def symbol(self) -> str:
        """Symbole du rapid logging associé à l'état."""
        return _TASK_SYMBOLS[self]

    @property
    def label(self) -> str:
        """Nom de l'état en français."""
        return _TASK_LABELS[self]


# Une tâche abandonnée garde la puce "•" : c'est son texte qui est barré
# au moment de l'affichage.
_TASK_SYMBOLS = {
    TaskState.TODO: "•",
    TaskState.DONE: "×",
    TaskState.MIGRATED: ">",
    TaskState.SCHEDULED: "<",
    TaskState.CANCELLED: "•",
}

_TASK_LABELS = {
    TaskState.TODO: "à faire",
    TaskState.DONE: "terminée",
    TaskState.MIGRATED: "migrée",
    TaskState.SCHEDULED: "planifiée",
    TaskState.CANCELLED: "abandonnée",
}


class Signifier(Enum):
    """Signifiants placés devant une entrée. La valeur est le symbole."""

    PRIORITY = "*"
    INSPIRATION = "!"

    @property
    def label(self) -> str:
        """Nom du signifiant en français."""
        return "priorité" if self is Signifier.PRIORITY else "idée"
