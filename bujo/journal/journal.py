"""Classe principale Journal : organisation, cycle de vie et migrations."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, time
import logging
from typing import NamedTuple

from bujo.exceptions import (
    CollectionError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidOperationError,
    InvalidTransitionError,
)
from bujo.journal.logs import (
    Collection,
    DailyLog,
    FutureLog,
    Log,
    MonthlyLog,
    next_month,
)
from bujo.models import Entry, Event, Note, Signifier, Task
from bujo.models.entries import check_date

logger = logging.getLogger(__name__)


class IndexItem(NamedTuple):
    """Représente une ligne de l'index du Bullet Journal.

    Attributes:
        title: Titre du log ou de la collection.
        kind: Catégorie ('future', 'monthly', 'daily' ou 'collection').
        count: Nombre d'entrées contenues dans l'élément.
    """

    title: str
    kind: str
    count: int


class Journal:
    """Gestionnaire central d'un Bullet Journal."""

    def __init__(self) -> None:
        """Initialise un Bullet Journal vide."""
        self._future_log: FutureLog = FutureLog()
        self._daily_logs: dict[date, DailyLog] = {}
        self._monthly_logs: dict[tuple[int, int], MonthlyLog] = {}
        self._collections: dict[str, Collection] = {}
        self._entries: dict[str, Entry] = {}
        self._entry_logs: dict[str, Log] = {}

    @property
    def future_log(self) -> FutureLog:
        """Retourne le Future Log du journal."""
        return self._future_log

    @property
    def daily_logs(self) -> list[DailyLog]:
        """Retourne la liste des DailyLogs triés par date."""
        return [
            self._daily_logs[day] for day in sorted(self._daily_logs.keys())
        ]

    @property
    def monthly_logs(self) -> list[MonthlyLog]:
        """Retourne la liste des MonthlyLogs triés chronologiquement."""
        return [
            self._monthly_logs[ym]
            for ym in sorted(self._monthly_logs.keys())
        ]

    @property
    def collections(self) -> list[Collection]:
        """Retourne la liste des collections triées par nom."""
        return [
            self._collections[name]
            for name in sorted(self._collections.keys())
        ]

    @property
    def entries(self) -> list[Entry]:
        """Retourne toutes les entrées triées par date de log."""
        return sorted(
            self._entries.values(),
            key=lambda entry: (entry.log_date, entry.created_at),
        )

    def daily_log(self, day: date | None = None) -> DailyLog:
        """Retourne le DailyLog d'une date (le crée s'il n'existe pas).

        Args:
            day: Date cible (date du jour par défaut).

        Returns:
            Le DailyLog correspondant à la date.
        """
        target_day = check_date(day) if day is not None else date.today()
        if target_day not in self._daily_logs:
            self._daily_logs[target_day] = DailyLog(target_day)
            logger.info("Création du DailyLog pour le %s.", target_day)
        return self._daily_logs[target_day]

    def monthly_log(self, year: int, month: int) -> MonthlyLog:
        """Retourne le MonthlyLog d'un mois (le crée s'il n'existe pas).

        Args:
            year: Année cible.
            month: Mois cible (1 à 12).

        Returns:
            Le MonthlyLog correspondant.

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        key = (year, month)
        if key not in self._monthly_logs:
            self._monthly_logs[key] = MonthlyLog(year, month)
            logger.info(
                "Création du MonthlyLog pour %04d-%02d.", year, month
            )
        return self._monthly_logs[key]

    def _resolve_target_log(
        self, day: date, collection: str | None
    ) -> Log:
        """Détermine le log cible selon la présence d'une collection."""
        if collection is None:
            return self.daily_log(day)
        cleaned = collection.strip()
        if cleaned in self._collections:
            return self._collections[cleaned]
        return self.create_collection(collection)

    def insert(self, entry: Entry, log: Log) -> None:
        """Insère une entrée existante dans un log et met à jour l'index.

        Args:
            entry: Entrée à enregistrer dans le journal.
            log: Log cible (DailyLog, MonthlyLog, FutureLog ou Collection).
        """
        target_log = self._register_log(log)
        if entry not in target_log:
            target_log.add(entry)
        self._entries[entry.id] = entry
        self._entry_logs[entry.id] = target_log
        logger.info("Entrée '%s' (%s) insérée.", entry.name, entry.id)

    def _register_log(self, log: Log) -> Log:
        """Enregistre un log dans le journal s'il ne l'est pas encore."""
        if isinstance(log, DailyLog):
            if log.day not in self._daily_logs:
                self._daily_logs[log.day] = log
            return self._daily_logs[log.day]
        if isinstance(log, MonthlyLog):
            key = (log.year, log.month)
            if key not in self._monthly_logs:
                self._monthly_logs[key] = log
            return self._monthly_logs[key]
        if isinstance(log, Collection):
            if log.name not in self._collections:
                self._collections[log.name] = log
            return self._collections[log.name]
        if isinstance(log, FutureLog):
            self._future_log = log
            return self._future_log
        return log

    def add_task(
        self,
        name: str,
        description: str = "",
        day: date | None = None,
        signifier: Signifier | None = None,
        collection: str | None = None,
    ) -> Task:
        """Crée et ajoute une tâche au journal du jour ou à une collection.

        Args:
            name: Intitulé de la tâche.
            description: Détails complémentaires.
            day: Date du log (aujourd'hui par défaut).
            signifier: Signifiant éventuel (priorité ou inspiration).
            collection: Nom d'une collection cible éventuelle.

        Returns:
            La tâche nouvellement créée.
        """
        target_day = day if day is not None else date.today()
        target_log = self._resolve_target_log(target_day, collection)
        task = Task(
            name=name,
            description=description,
            log_date=target_day,
            signifier=signifier,
        )
        self.insert(task, target_log)
        return task

    def add_note(
        self,
        name: str,
        description: str = "",
        day: date | None = None,
        signifier: Signifier | None = None,
        collection: str | None = None,
    ) -> Note:
        """Crée et ajoute une note au journal du jour ou à une collection.

        Args:
            name: Intitulé de la note.
            description: Contenu de la note.
            day: Date du log (aujourd'hui par défaut).
            signifier: Signifiant éventuel.
            collection: Nom d'une collection cible éventuelle.

        Returns:
            La note nouvellement créée.
        """
        target_day = day if day is not None else date.today()
        target_log = self._resolve_target_log(target_day, collection)
        note = Note(
            name=name,
            description=description,
            log_date=target_day,
            signifier=signifier,
        )
        self.insert(note, target_log)
        return note

    def add_event(
        self,
        name: str,
        event_date: date,
        event_time: time | None = None,
        description: str = "",
        signifier: Signifier | None = None,
    ) -> Event:
        """Crée et ajoute un événement dans le DailyLog de sa date.

        Args:
            name: Intitulé de l'événement.
            event_date: Date de l'événement.
            event_time: Heure optionnelle de l'événement.
            description: Description de l'événement.
            signifier: Signifiant éventuel.

        Returns:
            L'événement nouvellement créé.
        """
        event = Event(
            name=name,
            event_date=event_date,
            event_time=event_time,
            description=description,
            log_date=event_date,
            signifier=signifier,
        )
        self.insert(event, self.daily_log(event_date))
        return event

    def add_monthly_task(
        self,
        name: str,
        year: int,
        month: int,
        description: str = "",
        signifier: Signifier | None = None,
    ) -> Task:
        """Ajoute une tâche directement dans un MonthlyLog.

        Args:
            name: Intitulé de la tâche.
            year: Année du mois cible.
            month: Mois cible (1 à 12).
            description: Description optionnelle.
            signifier: Signifiant éventuel.

        Returns:
            La tâche nouvellement créée.
        """
        m_log = self.monthly_log(year, month)
        task = Task(
            name=name,
            description=description,
            log_date=m_log.first_day,
            signifier=signifier,
        )
        self.insert(task, m_log)
        return task

    def add_future_task(
        self,
        name: str,
        year: int,
        month: int,
        description: str = "",
        signifier: Signifier | None = None,
    ) -> Task:
        """Ajoute une tâche planifiée dans le Future Log.

        Args:
            name: Intitulé de la tâche.
            year: Année de planification.
            month: Mois de planification (1 à 12).
            description: Description optionnelle.
            signifier: Signifiant éventuel.

        Returns:
            La tâche ajoutée au Future Log.

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        if year < 1 or not 1 <= month <= 12:
            logger.error(
                "Date invalide pour add_future_task : %s-%s", year, month
            )
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        task = Task(
            name=name,
            description=description,
            log_date=date(year, month, 1),
            signifier=signifier,
        )
        self.insert(task, self._future_log)
        return task

    def get(self, entry_id: str) -> Entry:
        """Retourne une entrée à partir de son identifiant unique.

        Args:
            entry_id: Identifiant unique de l'entrée.

        Returns:
            L'entrée correspondante.

        Raises:
            EntryNotFoundError: Si aucune entrée ne porte cet identifiant.
        """
        if entry_id not in self._entries:
            logger.error("Entrée introuvable : %s", entry_id)
            raise EntryNotFoundError(entry_id)
        return self._entries[entry_id]

    def get_task(self, entry_id: str) -> Task:
        """Retourne une tâche à partir de son identifiant unique.

        Args:
            entry_id: Identifiant unique de la tâche.

        Returns:
            La tâche correspondante.

        Raises:
            EntryNotFoundError: Si l'identifiant est inconnu.
            InvalidOperationError: Si l'entrée n'est pas une tâche.
        """
        entry = self.get(entry_id)
        if not isinstance(entry, Task):
            logger.error(
                "L'entrée %s (%s) n'est pas une tâche.",
                entry_id,
                entry.kind,
            )
            raise InvalidOperationError(
                f"L'entrée '{entry_id}' n'est pas une tâche."
            )
        return entry

    def find_by_name(self, name: str) -> list[Entry]:
        """Recherche toutes les entrées portant exactement le nom donné.

        Args:
            name: Nom recherché.

        Returns:
            Liste des entrées correspondantes.
        """
        return [
            entry for entry in self.entries if entry.name == name
        ]

    def log_of(self, entry_id: str) -> Log:
        """Retourne le log auquel appartient une entrée.

        Args:
            entry_id: Identifiant unique de l'entrée.

        Returns:
            Le log contenant l'entrée.

        Raises:
            EntryNotFoundError: Si l'entrée est introuvable.
        """
        if entry_id not in self._entry_logs:
            logger.error("Log introuvable pour l'entrée : %s", entry_id)
            raise EntryNotFoundError(entry_id)
        return self._entry_logs[entry_id]

    def events_in_month(self, year: int, month: int) -> list[Event]:
        """Retourne tous les événements d'un mois donné, triés.

        Args:
            year: Année cible.
            month: Mois cible (1 à 12).

        Returns:
            Liste des événements du mois triés par date et heure.

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        if year < 1 or not 1 <= month <= 12:
            logger.error(
                "Date invalide pour events_in_month : %s-%s", year, month
            )
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        events = [
            entry
            for entry in self._entries.values()
            if isinstance(entry, Event)
            and entry.event_date.year == year
            and entry.event_date.month == month
        ]
        return sorted(
            events,
            key=lambda ev: (ev.event_date, ev.event_time or time.min),
        )

    def complete_task(self, entry_id: str) -> Task:
        """Marque une tâche comme terminée.

        Args:
            entry_id: Identifiant unique de la tâche.

        Returns:
            La tâche mise à jour.
        """
        task = self.get_task(entry_id)
        self._change_state(task, task.complete)
        logger.info("Tâche '%s' (%s) terminée.", task.name, task.id)
        return task

    def cancel_task(self, entry_id: str) -> Task:
        """Marque une tâche comme abandonnée.

        Args:
            entry_id: Identifiant unique de la tâche.

        Returns:
            La tâche mise à jour.
        """
        task = self.get_task(entry_id)
        self._change_state(task, task.cancel)
        logger.info("Tâche '%s' (%s) abandonnée.", task.name, task.id)
        return task

    def _change_state(self, task: Task, action: Callable[[], None]) -> None:
        """Change l'état d'une tâche et journalise un éventuel refus."""
        try:
            action()
        except InvalidTransitionError as error:
            logger.error("%s (tâche %s)", error, task.id)
            raise

    def delete_entry(self, entry_id: str) -> Entry:
        """Supprime définitivement une entrée du journal.

        Args:
            entry_id: Identifiant unique de l'entrée à supprimer.

        Returns:
            L'entrée supprimée.

        Raises:
            EntryNotFoundError: Si l'entrée n'existe pas.
        """
        entry = self.get(entry_id)
        log = self._entry_logs.pop(entry_id)
        log.remove(entry)
        del self._entries[entry_id]
        logger.info("Entrée '%s' (%s) supprimée.", entry.name, entry_id)
        return entry

    def pending_tasks(self, day: date | None = None) -> list[Task]:
        """Retourne les tâches en cours d'un jour ou de tout le journal.

        Args:
            day: Date ciblée, ou None pour toutes les tâches en cours.

        Returns:
            Liste des tâches à faire.
        """
        if day is not None:
            if day not in self._daily_logs:
                return []
            return self._daily_logs[day].pending_tasks()
        return [
            entry
            for entry in self.entries
            if isinstance(entry, Task) and entry.is_pending
        ]

    def migrate_task(self, entry_id: str, to_day: date) -> Task:
        """Migre une tâche vers un DailyLog ultérieur.

        Args:
            entry_id: Identifiant de la tâche à migrer.
            to_day: Date cible strictement postérieure à log_date.

        Returns:
            La nouvelle tâche créée dans le DailyLog cible.

        Raises:
            EntryNotFoundError: Si l'identifiant est inconnu.
            InvalidOperationError: Si l'entrée n'est pas une tâche.
            InvalidDateError: Si to_day n'est pas postérieure à log_date.
            InvalidTransitionError: Si la tâche n'est pas à faire.
        """
        task = self.get_task(entry_id)
        if check_date(to_day) <= task.log_date:
            logger.error(
                "Migration impossible de %s vers %s (date non postérieure).",
                task.log_date,
                to_day,
            )
            raise InvalidDateError(
                "La date cible doit être postérieure à la date d'origine."
            )
        self._change_state(task, task.mark_migrated)
        migrated_copy = Task(
            name=task.name,
            description=task.description,
            log_date=to_day,
            signifier=task.signifier,
            origin_id=task.id,
        )
        self.insert(migrated_copy, self.daily_log(to_day))
        logger.info(
            "Tâche '%s' (%s) migrée vers %s (nouvel id : %s).",
            task.name,
            task.id,
            to_day,
            migrated_copy.id,
        )
        return migrated_copy

    def migrate_task_to_month(
        self, entry_id: str, year: int, month: int
    ) -> Task:
        """Migre une tâche vers un MonthlyLog ultérieur.

        Args:
            entry_id: Identifiant de la tâche à migrer.
            year: Année cible.
            month: Mois cible (1 à 12).

        Returns:
            La nouvelle tâche créée dans le MonthlyLog cible.

        Raises:
            EntryNotFoundError: Si l'identifiant est inconnu.
            InvalidOperationError: Si l'entrée n'est pas une tâche.
            InvalidDateError: Si le mois cible n'est pas postérieur.
            InvalidTransitionError: Si la tâche n'est pas à faire.
        """
        task = self.get_task(entry_id)
        if year < 1 or not 1 <= month <= 12:
            logger.error("Mois cible invalide : %s-%s", year, month)
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        if (year, month) <= (task.log_date.year, task.log_date.month):
            logger.error(
                "Migration mensuelle invalide depuis %s vers %04d-%02d.",
                task.log_date,
                year,
                month,
            )
            raise InvalidDateError(
                "Le mois cible doit être postérieur au mois d'origine."
            )
        self._change_state(task, task.mark_migrated)
        target_log = self.monthly_log(year, month)
        migrated_copy = Task(
            name=task.name,
            description=task.description,
            log_date=target_log.first_day,
            signifier=task.signifier,
            origin_id=task.id,
        )
        self.insert(migrated_copy, target_log)
        logger.info(
            "Tâche '%s' (%s) migrée vers %04d-%02d (id : %s).",
            task.name,
            task.id,
            year,
            month,
            migrated_copy.id,
        )
        return migrated_copy

    def migrate_day(self, from_day: date, to_day: date) -> list[Task]:
        """Migre toutes les tâches en cours d'une journée vers une autre.

        Args:
            from_day: Journée source.
            to_day: Journée cible (strictement postérieure).

        Returns:
            Liste des nouvelles tâches créées dans le DailyLog cible.

        Raises:
            InvalidDateError: Si to_day n'est pas postérieure à from_day.
        """
        if to_day <= from_day:
            logger.error(
                "migrate_day invalide : %s vers %s.", from_day, to_day
            )
            raise InvalidDateError(
                "La date cible doit être postérieure à la date source."
            )
        if from_day not in self._daily_logs:
            return []
        tasks_to_migrate = list(self._daily_logs[from_day].pending_tasks())
        return [
            self.migrate_task(task.id, to_day) for task in tasks_to_migrate
        ]

    def migrate_month(self, year: int, month: int) -> list[Task]:
        """Migre les tâches en cours d'un mois vers le mois suivant.

        Sont migrées les tâches du MonthlyLog et celles des DailyLogs
        du mois.

        Args:
            year: Année du mois source.
            month: Mois source (1 à 12).

        Returns:
            Liste des nouvelles tâches créées dans le mois suivant.

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        target_year, target_month = next_month(year, month)
        key = (year, month)
        tasks_to_migrate: list[Task] = []
        if key in self._monthly_logs:
            tasks_to_migrate += self._monthly_logs[key].pending_tasks()
        for d_log in self.daily_logs:
            if (d_log.day.year, d_log.day.month) == key:
                tasks_to_migrate += d_log.pending_tasks()
        return [
            self.migrate_task_to_month(task.id, target_year, target_month)
            for task in tasks_to_migrate
        ]

    def schedule_task(
        self, entry_id: str, year: int, month: int
    ) -> Task:
        """Planifie une tâche dans le Future Log pour un mois ultérieur.

        Args:
            entry_id: Identifiant de la tâche à planifier.
            year: Année de planification.
            month: Mois de planification (1 à 12).

        Returns:
            La nouvelle tâche créée dans le Future Log.

        Raises:
            EntryNotFoundError: Si l'identifiant est inconnu.
            InvalidOperationError: Si l'entrée n'est pas une tâche.
            InvalidDateError: Si le mois cible n'est pas postérieur.
            InvalidTransitionError: Si la tâche n'est pas à faire.
        """
        task = self.get_task(entry_id)
        if year < 1 or not 1 <= month <= 12:
            logger.error(
                "Mois de planification invalide : %s-%s", year, month
            )
            raise InvalidDateError(
                f"Mois invalide : {year:04d}-{month:02d}."
            )
        if (year, month) <= (task.log_date.year, task.log_date.month):
            logger.error(
                "Planification invalide depuis %s vers %04d-%02d.",
                task.log_date,
                year,
                month,
            )
            raise InvalidDateError(
                "Le mois planifié doit être postérieur au mois d'origine."
            )
        self._change_state(task, task.mark_scheduled)
        scheduled_copy = Task(
            name=task.name,
            description=task.description,
            log_date=date(year, month, 1),
            signifier=task.signifier,
            origin_id=task.id,
        )
        self.insert(scheduled_copy, self._future_log)
        logger.info(
            "Tâche '%s' (%s) planifiée pour %04d-%02d (id : %s).",
            task.name,
            task.id,
            year,
            month,
            scheduled_copy.id,
        )
        return scheduled_copy

    def import_future_log(self, year: int, month: int) -> list[Task]:
        """Importe les tâches planifiées d'un mois vers son MonthlyLog.

        Args:
            year: Année concernée.
            month: Mois concerné (1 à 12).

        Returns:
            Liste des nouvelles tâches importées dans le MonthlyLog.

        Raises:
            InvalidDateError: Si le mois ou l'année est invalide.
        """
        entries = self._future_log.entries_for(year, month)
        imported: list[Task] = []
        target_log = self.monthly_log(year, month)
        for entry in entries:
            if isinstance(entry, Task) and entry.is_pending:
                entry.mark_migrated()
                new_task = Task(
                    name=entry.name,
                    description=entry.description,
                    log_date=target_log.first_day,
                    signifier=entry.signifier,
                    origin_id=entry.id,
                )
                self.insert(new_task, target_log)
                imported.append(new_task)
        logger.info(
            "%d tâche(s) importée(s) depuis le Future Log vers %04d-%02d.",
            len(imported),
            year,
            month,
        )
        return imported

    def create_collection(self, name: str) -> Collection:
        """Crée une nouvelle collection thématique.

        Args:
            name: Nom de la collection à créer.

        Returns:
            La collection créée.

        Raises:
            CollectionError: Si le nom est vide ou existe déjà.
        """
        col = Collection(name)
        if col.name in self._collections:
            logger.error("La collection '%s' existe déjà.", col.name)
            raise CollectionError(
                f"La collection '{col.name}' existe déjà."
            )
        self._collections[col.name] = col
        logger.info("Collection '%s' créée.", col.name)
        return col

    def collection(self, name: str) -> Collection:
        """Récupère une collection existante par son nom.

        Args:
            name: Nom de la collection.

        Returns:
            La collection correspondante.

        Raises:
            CollectionError: Si la collection est introuvable.
        """
        cleaned = name.strip()
        if cleaned not in self._collections:
            logger.error("Collection introuvable : '%s'.", name)
            raise CollectionError(f"Collection introuvable : '{name}'.")
        return self._collections[cleaned]

    def delete_collection(self, name: str) -> None:
        """Supprime une collection et retire ses entrées du journal.

        Args:
            name: Nom de la collection à supprimer.

        Raises:
            CollectionError: Si la collection n'existe pas.
        """
        col = self.collection(name)
        for entry in col.entries:
            self._entries.pop(entry.id, None)
            self._entry_logs.pop(entry.id, None)
        del self._collections[col.name]
        logger.info("Collection '%s' supprimée.", col.name)

    def index(self) -> list[IndexItem]:
        """Construit l'index complet du Bullet Journal.

        Returns:
            Liste ordonnée des éléments de l'index du journal.
        """
        items: list[IndexItem] = []
        if len(self._future_log) > 0:
            items.append(
                IndexItem(
                    self._future_log.title,
                    "future",
                    len(self._future_log),
                )
            )
        for m_log in self.monthly_logs:
            items.append(IndexItem(m_log.title, "monthly", len(m_log)))
        for d_log in self.daily_logs:
            items.append(IndexItem(d_log.title, "daily", len(d_log)))
        for col in self.collections:
            items.append(IndexItem(col.title, "collection", len(col)))
        return items
