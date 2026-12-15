# Projet pybujo — Répartition du travail

- **Équipe :** Mehdi Abderrahmane, Zakaria Dihaj, Ilyes Moudakkir (groupe 1, ING1 GIA)
- **Dépôt :** https://github.com/mehdi9513/pybujo
- **Rendu :** mardi 15 décembre 2026 avant minuit. Le lien du dépôt public est envoyé à l'enseignant.

---

## 1. Ce qu'on doit rendre

Un dépôt GitHub public contenant :

- le code source Python, découpé en packages et modules ;
- les tests unitaires pytest, avec une couverture supérieure à 90 % ;
- la documentation générée avec Sphinx, et un README qui explique l'installation et l'utilisation ;
- les fichiers de logs `debug.log` et `errors.log` ;
- le pipeline GitHub Actions, lancé à chaque push, qui vérifie PEP 8, les docstrings et les tests.

On vise le **niveau 2 complet** et le maximum du **niveau 3** : JSON, Markdown, recherche, Future Log, collections et couverture de tests.
Le sujet le rappelle : « un niveau 1 propre et complet vaut mieux qu'un niveau 3 inachevé ».

## 2. Les trois parties

Chaque partie représente environ **8 heures** de travail.

| | Mehdi | Zakaria | Ilyes |
|---|---|---|---|
| Thème | Socle, modèle des entrées, documentation | Organisation du journal et migration | Recherche, sauvegarde, affichage, ligne de commande |
| Dossiers | `bujo/models/`, `bujo/exceptions.py`, `bujo/log_config.py`, `docs/`, `.github/` | `bujo/journal/logs.py`, `bujo/journal/journal.py` | `bujo/journal/search.py`, `bujo/persistence/`, `bujo/display/`, `bujo/cli.py` |
| Tests | `test_entries.py`, `test_task_lifecycle.py`, `test_exceptions.py`, `test_logging.py` | `test_logs.py`, `test_journal.py`, `test_migration.py` | `test_search.py`, `test_storage.py`, `test_display.py`, `test_cli.py` |
| Niveaux couverts | 1 (entrées, cycle de vie) et exigences techniques | 1 (ajouter, terminer, supprimer, lister) et 2 (logs, migration) | 2 (affichage) et 3 (JSON, Markdown, recherche, bonus CLI) |

### Partie Mehdi — socle, modèle des entrées, documentation

1. Mise en place du dépôt : structure, `pyproject.toml`, `requirements.txt`, `environment.yml`, pipeline CI (flake8, pydocstyle, pytest). *Fait.*
2. `bujo/exceptions.py` : toutes les exceptions personnalisées. *Fait.*
3. `bujo/log_config.py` : `setup_logging()` écrit `debug.log` et `errors.log`. *Fait.*
4. `bujo/models/` : `Entry` (abstraite), `Task`, `Event`, `Note`, `TaskState`, `Signifier`, et le cycle de vie des tâches avec ses tests. *Fait, PR n°1 à fusionner.*
5. Documentation Sphinx dans `docs/` : pages installation, utilisation, conception, API générée depuis les docstrings. Ajouter la construction de la doc dans la CI.
6. README final : installation avec conda ou venv, exemples d'utilisation, lancement des tests et de la doc.
7. `examples/demo.py` : un scénario complet qui produit les fichiers `logs/debug.log` et `logs/errors.log`, commités dans le dépôt.
8. Relecture et fusion des PR, tag `v1.0.0`, envoi du lien à l'enseignant.

### Partie Zakaria — organisation du journal et migration

1. `bujo/journal/logs.py` :
    - `Log`, la classe de base : une liste ordonnée d'entrées ;
    - `DailyLog`, `MonthlyLog`, `FutureLog` et `Collection` ;
    - la fonction `next_month()`.
2. `bujo/journal/journal.py`, la classe `Journal` :
    - un dictionnaire `id -> entrée` pour retrouver une entrée en O(1) ;
    - les logs rangés par date ;
    - l'ajout, la recherche par identifiant, la suppression, l'action « terminer » et la liste des tâches en cours.
3. Migration et planification : d'un jour vers un autre, d'un mois vers le suivant, vers le Future Log, et du Future Log vers le Monthly Log en début de mois.
4. Collections (créer, récupérer, supprimer) et index du journal.
5. Un message `logging` pour chaque action (`logger.info`), et `logger.error` avant de lever une exception.
6. Tests approfondis, surtout la migration et ses cas d'erreur : migrer une note, migrer vers le passé, migrer une tâche terminée.

### Partie Ilyes — recherche, sauvegarde, affichage, ligne de commande

1. `bujo/journal/search.py` : la fonction `search()` qui combine les critères type, état, signifiant, période et mot-clé.
2. `bujo/persistence/json_storage.py` : sauvegarde et rechargement en JSON.
    - Pas de `pickle`.
    - Écriture dans un fichier temporaire, puis `os.replace()` pour ne jamais corrompre la sauvegarde.
    - Validation du contenu au rechargement : `StorageError`, et `logger.critical` si le fichier est corrompu.
3. `bujo/display/renderer.py` : affichage texte d'un log avec les symboles du rapid logging (`• × > < ○ –`, `*`, `!`, texte barré pour une tâche abandonnée), vue d'un mois (calendrier et tâches), index.
4. `bujo/display/markdown.py` : export d'un log ou d'un mois au format Markdown.
5. Bonus : `bujo/cli.py`, ligne de commande avec `argparse` (`bujo add`, `bujo today`, `bujo done`, `bujo migrate`, `bujo search`, `bujo export`…). Elle est déjà déclarée dans `pyproject.toml` sous le nom `bujo`.
6. Tests de chaque module, avec `tmp_path` pour les fichiers.

## 3. Ordre de travail et dépendances

Les parties dépendent les unes des autres : **modèles → journal → sauvegarde et affichage**.
Pour travailler en parallèle, chacun code en suivant l'API de la section 4, même si la partie dont il dépend n'est pas encore fusionnée.

| Jour | Mehdi | Zakaria | Ilyes |
|---|---|---|---|
| Dimanche 13 | Socle et modèles (fait), fusion de la PR n°1 | Lire le sujet et ce document, cloner, installer l'environnement | Idem |
| Lundi 14 | Sphinx et README, relecture des PR | `logs.py` et `journal.py` : **PR avant lundi 18 h** | Conversion des entrées en dictionnaires, affichage d'une entrée, recherche |
| Mardi 15 | Démo et logs, intégration, tag `v1.0.0`, envoi du lien avant 23 h | Tests de migration, couverture > 90 %, relecture | Sauvegarde du journal, Markdown, ligne de commande : **PR avant mardi 18 h** |

## 4. API commune (à respecter pour que les parties s'emboîtent)

Les noms des classes et des méthodes sont en anglais. Les docstrings, les messages et les commentaires sont en français.

### 4.1 Fourni par Mehdi — `bujo.models` et `bujo.exceptions`

```python
class Entry(ABC):           # classe abstraite
    kind: str               # "task", "event" ou "note"
    id: str                 # uuid4 hexadécimal, lecture seule
    name: str               # jamais vide (sinon EmptyNameError)
    description: str
    log_date: date          # date du log de l'entrée
    signifier: Signifier | None
    created_at: datetime
    symbol: str             # propriété abstraite
    def matches(self, keyword: str) -> bool

class Task(Entry):
    def __init__(self, name, description="", log_date=None, signifier=None,
                 state=TaskState.TODO, origin_id=None, entry_id=None,
                 created_at=None)
    state: TaskState        # lecture seule
    origin_id: str | None   # id de la tâche d'origine après une migration
    is_pending: bool        # True si l'état est TODO
    def complete(self) -> None
    def cancel(self) -> None
    def mark_migrated(self) -> None
    def mark_scheduled(self) -> None

class Event(Entry):
    def __init__(self, name, event_date, event_time=None, description="",
                 log_date=None, signifier=None, entry_id=None,
                 created_at=None)

class Note(Entry): ...

class TaskState(Enum):      # TODO, DONE, MIGRATED, SCHEDULED, CANCELLED
    symbol: str             # • × > < •
    label: str              # « à faire », « terminée »…

class Signifier(Enum):      # PRIORITY = "*", INSPIRATION = "!"
```

Seule une tâche **à faire** peut changer d'état. Les autres transitions lèvent `InvalidTransitionError`.

Exceptions disponibles dans `bujo.exceptions` (toutes héritent de `BujoError`) :
`EntryNotFoundError`, `EmptyNameError`, `InvalidDateError`, `InvalidTransitionError`, `InvalidOperationError`, `CollectionError`, `StorageError`.

### 4.2 Fourni par Zakaria — `bujo.journal`

```python
class Log:                  # base : liste ordonnée d'entrées
    title: str
    entries: list[Entry]    # copie
    def add(self, entry) / remove(self, entry)
    def tasks() / pending_tasks() / events() / notes()
    __len__, __contains__

class DailyLog(Log):    day: date
class MonthlyLog(Log):  year: int; month: int; first_day: date
class FutureLog(Log):   def entries_for(year, month) -> list[Entry]
                        def months() -> list[tuple[int, int]]
class Collection(Log):  name: str

def next_month(year: int, month: int) -> tuple[int, int]

class IndexItem(NamedTuple):  title: str; kind: str; count: int

class Journal:
    future_log: FutureLog
    daily_logs: list[DailyLog]        # triés par date
    monthly_logs: list[MonthlyLog]    # triés par mois
    collections: list[Collection]     # triées par nom
    entries: list[Entry]              # toutes, triées par date de log
    def daily_log(day=None) -> DailyLog          # créé s'il n'existe pas
    def monthly_log(year, month) -> MonthlyLog   # créé s'il n'existe pas
    # ajout
    def add_task(name, description="", day=None, signifier=None,
                 collection=None) -> Task
    def add_note(name, description="", day=None, signifier=None,
                 collection=None) -> Note
    def add_event(name, event_date, event_time=None, description="",
                  signifier=None) -> Event
    def add_monthly_task(name, year, month, description="",
                         signifier=None) -> Task
    def add_future_task(name, year, month, description="",
                        signifier=None) -> Task
    def insert(entry, log) -> None    # utilisé par le rechargement JSON
    # accès
    def get(entry_id) -> Entry        # EntryNotFoundError si absent
    def get_task(entry_id) -> Task
    def find_by_name(name) -> list[Entry]
    def log_of(entry_id) -> Log
    def events_in_month(year, month) -> list[Event]
    # cycle de vie
    def complete_task(entry_id) -> Task
    def cancel_task(entry_id) -> Task
    def delete_entry(entry_id) -> Entry
    def pending_tasks(day=None) -> list[Task]
    # migration
    def migrate_task(entry_id, to_day) -> Task
    def migrate_task_to_month(entry_id, year, month) -> Task
    def migrate_day(from_day, to_day) -> list[Task]
    def migrate_month(year, month) -> list[Task]
    def schedule_task(entry_id, year, month) -> Task
    def import_future_log(year, month) -> list[Task]
    # collections et index
    def create_collection(name) -> Collection
    def collection(name) -> Collection
    def delete_collection(name) -> None
    def index() -> list[IndexItem]
```

**Règle de migration.** La tâche d'origine passe à l'état « migrée » (`>`) ou « planifiée » (`<`).
Une **copie avec un nouvel identifiant** est créée dans le log cible, et son `origin_id` pointe vers l'originale.
Migrer vers une date qui n'est pas postérieure lève `InvalidDateError`. Migrer une note ou un événement lève `InvalidOperationError`.

### 4.3 Fourni par Ilyes

```python
# bujo/journal/search.py
def search(journal, kind=None, state=None, signifier=None,
           start=None, end=None, keyword=None) -> list[Entry]

# bujo/persistence/json_storage.py
def entry_to_dict(entry) -> dict
def entry_from_dict(data) -> Entry
def journal_to_dict(journal) -> dict
def journal_from_dict(data) -> Journal
def save_journal(journal, path) -> None
def load_journal(path) -> Journal

# bujo/display/renderer.py
def format_entry(entry, show_id=False) -> str   # ex. "* • Acheter du pain"
def render_log(log, show_id=False) -> str
def render_month(journal, year, month) -> str
def render_index(journal) -> str

# bujo/display/markdown.py
def log_to_markdown(log) -> str
def month_to_markdown(journal, year, month) -> str
def export_markdown(text, path) -> None
```

Format JSON proposé :

```json
{
  "version": 1,
  "daily":   {"2026-12-14": [ {entrée}, ... ]},
  "monthly": {"2026-12":    [ {entrée}, ... ]},
  "future":  [ {entrée}, ... ],
  "collections": {"Lecture": [ {entrée}, ... ]}
}
```

Une entrée en JSON :

```json
{"type": "task", "id": "...", "name": "...", "description": "...",
 "log_date": "2026-12-14", "created_at": "2026-12-14T09:30:00",
 "signifier": "*", "state": "todo", "origin_id": null}
```

Un événement ajoute `event_date` et `event_time` (format `"14:30"` ou `null`).

## 5. Règles communes

**Installation, une seule fois :**

```bash
git clone https://github.com/mehdi9513/pybujo.git
cd pybujo
conda env create -f environment.yml    # ou : python -m venv .venv puis
conda activate bujo                    # pip install -r requirements.txt -e .
```

**Pour chaque tâche :**

```bash
git switch main && git pull
git switch -c feature/<nom-court>      # ex. feature/migration
# ... coder, puis vérifier AVANT de pousser :
flake8 bujo tests examples
pydocstyle --convention=google bujo tests examples
pytest --cov=bujo
git add <fichiers>
git commit -m "Ajout de la migration d'un jour vers un autre"
git push -u origin feature/<nom-court>
```

Ensuite, ouvrir une **Pull Request** sur GitHub. Un autre membre la relit, puis la fusionne une fois la CI verte.

**Qualité attendue sur chaque fichier :**

- annotations de type sur toutes les fonctions, méthodes et attributs ;
- une docstring sur chaque module, classe, fonction et méthode, au format Google, en français ;
- PEP 8 : lignes de 79 caractères maximum ;
- des exceptions de `bujo.exceptions`, jamais `Exception` directement ;
- `logger = logging.getLogger(__name__)` en haut du module, `logger.info` pour les actions, `logger.error` pour les erreurs ;
- des commentaires seulement sur la logique difficile ou un choix de conception ;
- des commits petits et fréquents, avec un message en français qui dit ce qui change.

**Chacun doit pouvoir expliquer son code** : l'enseignant peut poser des questions sur n'importe quelle partie.

## 6. Critères d'évaluation (rappel du sujet)

Qualité du code, bonnes pratiques, couverture de tests, documentation, bon fonctionnement, niveau atteint.
