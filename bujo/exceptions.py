"""Exceptions personnalisées de la bibliothèque bujo.

Toutes héritent de :class:`BujoError`, ce qui permet à une application
d'attraper d'un seul coup toutes les erreurs venant de la bibliothèque.
"""


class BujoError(Exception):
    """Classe mère de toutes les erreurs de la bibliothèque."""


class EntryNotFoundError(BujoError):
    """Aucune entrée ne correspond à l'identifiant demandé."""

    def __init__(self, entry_id: str) -> None:
        """Construit l'erreur à partir de l'identifiant cherché."""
        super().__init__(f"Entrée introuvable : {entry_id}")
        self.entry_id = entry_id


class AmbiguousIdError(BujoError):
    """Un début d'identifiant correspond à plusieurs entrées."""

    def __init__(self, prefix: str) -> None:
        """Construit l'erreur à partir du préfixe ambigu."""
        super().__init__(
            f"Identifiant ambigu : {prefix} (donnez plus de caractères)"
        )
        self.prefix = prefix


class EmptyNameError(BujoError):
    """Le nom d'une entrée ou d'une collection est vide."""

    def __init__(self) -> None:
        """Construit l'erreur avec un message fixe."""
        super().__init__("Le nom ne peut pas être vide.")


class InvalidDateError(BujoError):
    """Date invalide ou incohérente (par exemple migrer vers le passé)."""


class InvalidTransitionError(BujoError):
    """Changement d'état interdit pour une tâche."""

    def __init__(self, current: str, target: str) -> None:
        """Construit l'erreur à partir des deux états concernés."""
        super().__init__(f"Transition interdite : {current} -> {target}")
        self.current = current
        self.target = target


class InvalidOperationError(BujoError):
    """Opération impossible sur ce type d'entrée (ex. migrer une note)."""


class CollectionError(BujoError):
    """Collection introuvable ou déjà existante."""


class StorageError(BujoError):
    """Erreur de lecture ou d'écriture du fichier de sauvegarde."""
