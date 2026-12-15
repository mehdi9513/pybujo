"""Sauvegarde et chargement du journal en JSON."""

import json
import logging
import os
from datetime import date, datetime, time
from pathlib import Path
from typing import Dict, Optional, Union

from bujo.exceptions import StorageError
from bujo.journal.journal import Journal
from bujo.journal.logs import Collection, DailyLog, FutureLog, MonthlyLog
from bujo.models import Entry, Event, Note, Signifier, Task, TaskState

logger = logging.getLogger(__name__)


def entry_to_dict(entry: Entry) -> Dict:
    """Convertit une entrée en dictionnaire JSON.

    Args:
        entry: L'entrée à convertir.

    Returns:
        Dictionnaire représentant l'entrée.
    """
    data = {
        "type": entry.kind,
        "id": entry.id,
        "name": entry.name,
        "description": entry.description,
        "log_date": entry.log_date.isoformat(),
        "created_at": entry.created_at.isoformat(),
        "signifier": entry.signifier.value if entry.signifier else None,
    }

    if isinstance(entry, Task):
        data["state"] = entry.state.value
        data["origin_id"] = entry.origin_id
    elif isinstance(entry, Event):
        data["event_date"] = entry.event_date.isoformat()
        data["event_time"] = (
            entry.event_time.isoformat() if entry.event_time else None
        )

    return data


def entry_from_dict(data: Dict) -> Entry:
    """Reconstruit une entrée depuis un dictionnaire JSON.

    Args:
        data: Dictionnaire contenant les données de l'entrée.

    Returns:
        L'entrée reconstruite.

    Raises:
        StorageError: Si les données sont invalides.
    """
    try:
        entry_type = data["type"]
        entry_id = data["id"]
        name = data["name"]
        description = data.get("description", "")
        log_date = date.fromisoformat(data["log_date"])
        created_at = datetime.fromisoformat(data["created_at"])

        signifier_val = data.get("signifier")
        signifier = Signifier(signifier_val) if signifier_val else None

        if entry_type == "task":
            state_val = data.get("state", "todo")
            state = TaskState(state_val)
            origin_id = data.get("origin_id")
            return Task(
                name=name,
                description=description,
                log_date=log_date,
                signifier=signifier,
                state=state,
                origin_id=origin_id,
                entry_id=entry_id,
                created_at=created_at,
            )
        elif entry_type == "event":
            event_date = date.fromisoformat(data["event_date"])
            event_time_str = data.get("event_time")
            event_time = (
                time.fromisoformat(event_time_str) if event_time_str else None
            )
            return Event(
                name=name,
                event_date=event_date,
                event_time=event_time,
                description=description,
                log_date=log_date,
                signifier=signifier,
                entry_id=entry_id,
                created_at=created_at,
            )
        elif entry_type == "note":
            return Note(
                name=name,
                description=description,
                log_date=log_date,
                signifier=signifier,
                entry_id=entry_id,
                created_at=created_at,
            )
        else:
            raise StorageError(f"Type d'entrée inconnu : {entry_type}")
    except (KeyError, ValueError) as e:
        raise StorageError(f"Erreur de désérialisation : {e}")


def journal_to_dict(journal: Journal) -> Dict:
    """Convertit un journal en dictionnaire JSON.

    Args:
        journal: Le journal à convertir.

    Returns:
        Dictionnaire représentant le journal.
    """
    # Grouper les entrées par log
    daily_dict = {}
    for log in journal.daily_logs:
        key = log.day.isoformat()
        daily_dict[key] = [entry_to_dict(e) for e in log.entries]

    monthly_dict = {}
    for log in journal.monthly_logs:
        key = f"{log.year:04d}-{log.month:02d}"
        monthly_dict[key] = [entry_to_dict(e) for e in log.entries]

    future_entries = [entry_to_dict(e) for e in journal.future_log.entries]

    collections_dict = {}
    for coll in journal.collections:
        collections_dict[coll.name] = [entry_to_dict(e) for e in coll.entries]

    return {
        "version": 1,
        "daily": daily_dict,
        "monthly": monthly_dict,
        "future": future_entries,
        "collections": collections_dict,
    }


def journal_from_dict(data: Dict) -> Journal:
    """Reconstruit un journal depuis un dictionnaire JSON.

    Args:
        data: Dictionnaire contenant les données du journal.

    Returns:
        Le journal reconstruit.

    Raises:
        StorageError: Si les données sont invalides.
    """
    try:
        if data.get("version") != 1:
            raise StorageError("Version du fichier JSON non supportée")

        journal = Journal()

        # Charger les daily logs
        for day_str, entries_data in data.get("daily", {}).items():
            day = date.fromisoformat(day_str)
            log = journal.daily_log(day)
            for entry_data in entries_data:
                entry = entry_from_dict(entry_data)
                log.add(entry)
                journal._entries[entry.id] = entry
                journal._entry_logs[entry.id] = log

        # Charger les monthly logs
        for month_str, entries_data in data.get("monthly", {}).items():
            year, month = map(int, month_str.split("-"))
            log = journal.monthly_log(year, month)
            for entry_data in entries_data:
                entry = entry_from_dict(entry_data)
                log.add(entry)
                journal._entries[entry.id] = entry
                journal._entry_logs[entry.id] = log

        # Charger le future log
        for entry_data in data.get("future", []):
            entry = entry_from_dict(entry_data)
            journal.future_log.add(entry)
            journal._entries[entry.id] = entry
            journal._entry_logs[entry.id] = journal.future_log

        # Charger les collections
        for coll_name, entries_data in data.get("collections", {}).items():
            coll = journal.create_collection(coll_name)
            for entry_data in entries_data:
                entry = entry_from_dict(entry_data)
                coll.add(entry)
                journal._entries[entry.id] = entry
                journal._entry_logs[entry.id] = coll

        logger.info("Journal chargé depuis JSON")
        return journal
    except (KeyError, ValueError, StorageError) as e:
        logger.critical(f"Corruption du fichier JSON : {e}")
        raise StorageError(f"Impossible de charger le journal : {e}")


def save_journal(journal: Journal, path: Union[str, Path]) -> None:
    """Sauvegarde le journal en JSON.

    Utilise une sauvegarde atomique : écrit dans un fichier temporaire,
    puis remplace le fichier original. Évite la corruption en cas
    d'interruption.

    Args:
        journal: Le journal à sauvegarder.
        path: Chemin du fichier JSON.

    Raises:
        StorageError: Si la sauvegarde échoue.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = path.with_suffix(".tmp")
    try:
        data = journal_to_dict(journal)
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, path)
        logger.info(f"Journal sauvegardé : {path}")
    except (OSError, json.JSONDecodeError) as e:
        if temp_path.exists():
            temp_path.unlink()
        logger.error(f"Erreur de sauvegarde : {e}")
        raise StorageError(f"Impossible de sauvegarder le journal : {e}")


def load_journal(path: Union[str, Path]) -> Journal:
    """Charge un journal depuis un fichier JSON.

    Args:
        path: Chemin du fichier JSON.

    Returns:
        Le journal chargé.

    Raises:
        StorageError: Si le fichier n'existe pas ou est corrompu.
    """
    path = Path(path)
    if not path.exists():
        raise StorageError(f"Fichier non trouvé : {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return journal_from_dict(data)
    except (OSError, json.JSONDecodeError, StorageError) as e:
        logger.critical(f"Erreur de chargement : {e}")
        raise StorageError(f"Impossible de charger le journal : {e}")
