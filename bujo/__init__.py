"""bujo : bibliothèque Python pour tenir un Bullet Journal."""

import logging

from bujo.exceptions import (
    AmbiguousIdError,
    BujoError,
    CollectionError,
    EmptyNameError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidOperationError,
    InvalidTransitionError,
    StorageError,
)
from bujo.log_config import setup_logging

__version__ = "0.1.0"

# Une bibliothèque ne doit rien afficher tant que l'application
# n'a pas configuré les logs (voir setup_logging).
logging.getLogger("bujo").addHandler(logging.NullHandler())

__all__ = [
    "AmbiguousIdError",
    "BujoError",
    "CollectionError",
    "EmptyNameError",
    "EntryNotFoundError",
    "InvalidDateError",
    "InvalidOperationError",
    "InvalidTransitionError",
    "StorageError",
    "setup_logging",
]
