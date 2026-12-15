"""Configuration de la journalisation (module ``logging``).

Deux fichiers sont produits dans le dossier choisi :

* ``debug.log`` : toutes les actions (niveau DEBUG et plus) ;
* ``errors.log`` : uniquement les niveaux ERROR et CRITICAL.
"""

from __future__ import annotations

import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(log_dir: str | Path = "logs") -> Path:
    """Active l'écriture des logs de la bibliothèque dans deux fichiers.

    La fonction peut être appelée plusieurs fois : les anciens fichiers
    ouverts sont d'abord fermés pour ne pas dupliquer les lignes.

    Args:
        log_dir: Dossier où écrire ``debug.log`` et ``errors.log``.

    Returns:
        Le chemin du dossier de logs.
    """
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("bujo")
    logger.setLevel(logging.DEBUG)
    for handler in list(logger.handlers):
        if isinstance(handler, logging.FileHandler):
            logger.removeHandler(handler)
            handler.close()

    formatter = logging.Formatter(LOG_FORMAT)

    debug_handler = logging.FileHandler(log_dir / "debug.log",
                                        encoding="utf-8")
    debug_handler.setLevel(logging.DEBUG)
    debug_handler.setFormatter(formatter)

    error_handler = logging.FileHandler(log_dir / "errors.log",
                                        encoding="utf-8")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    logger.addHandler(debug_handler)
    logger.addHandler(error_handler)
    return log_dir
