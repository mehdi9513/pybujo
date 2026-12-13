"""Tests de la configuration des logs."""

import logging

from bujo.log_config import setup_logging


def test_setup_logging_cree_les_deux_fichiers(tmp_path):
    """Les fichiers debug.log et errors.log sont créés."""
    log_dir = setup_logging(tmp_path / "logs")
    logger = logging.getLogger("bujo.test")
    logger.info("action normale")
    logger.error("une erreur")

    debug = (log_dir / "debug.log").read_text(encoding="utf-8")
    errors = (log_dir / "errors.log").read_text(encoding="utf-8")
    assert "action normale" in debug
    assert "une erreur" in debug
    assert "une erreur" in errors
    assert "action normale" not in errors


def test_setup_logging_appel_multiple_ne_duplique_pas(tmp_path):
    """Appeler deux fois setup_logging ne double pas les lignes."""
    setup_logging(tmp_path)
    log_dir = setup_logging(tmp_path)
    logging.getLogger("bujo.test").warning("une seule fois")
    content = (log_dir / "debug.log").read_text(encoding="utf-8")
    assert content.count("une seule fois") == 1
