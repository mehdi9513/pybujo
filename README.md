# pybujo — bibliothèque Python de Bullet Journal

Bibliothèque Python pour tenir un Bullet Journal : tâches, événements,
notes, Daily Logs, Monthly Logs, migration des tâches, Future Log et
collections.

Projet réalisé par Mehdi Abderrahmane, Zakaria Dihaj et Ilyes
Moudakkir (groupe 1, ING1 GIA). La répartition du travail
est décrite dans [REPARTITION.md](REPARTITION.md).

## Installation

```bash
git clone https://github.com/mehdi9513/pybujo.git
cd pybujo
```

Avec Anaconda :

```bash
conda env create -f environment.yml
conda activate bujo
```

Ou avec venv :

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS
pip install -r requirements.txt
pip install -e .
```

La bibliothèque n'utilise que la bibliothèque standard de Python.
Les paquets de `requirements.txt` servent aux tests, aux vérifications
et à la documentation.

## Utilisation

### Dans un script Python

```python
from datetime import date, time

from bujo import setup_logging
from bujo.display.renderer import render_log
from bujo.journal import Journal
from bujo.models import Signifier
from bujo.persistence.json_storage import load_journal, save_journal

setup_logging("logs")   # écrit logs/debug.log et logs/errors.log
journal = Journal()

lundi = date(2026, 12, 14)
mardi = date(2026, 12, 15)

courses = journal.add_task("Faire les courses", day=lundi)
journal.add_task("Rendre le projet", day=lundi, signifier=Signifier.PRIORITY)
journal.add_event("Dentiste", lundi, time(14, 30))

journal.complete_task(courses.id)
journal.migrate_day(lundi, mardi)   # reporte les tâches non faites

print(render_log(journal.daily_log(mardi)))

save_journal(journal, "journal.json")
journal = load_journal("journal.json")
```

### En ligne de commande

Après `pip install -e .`, la commande `bujo` est disponible. Le journal
est enregistré dans `~/.bujo/journal.json` (option `--journal` pour en
choisir un autre) et les logs dans `~/.bujo/logs/`.

```bash
bujo add "Faire les courses"
bujo add "Rendre le projet" --priority
bujo today
bujo pending                          # affiche les identifiants
bujo done <identifiant>
bujo migrate <identifiant> 2026-12-16
bujo search projet
bujo export monthly 2026-12 -o decembre.md
bujo --help
```

Sous Windows, si les symboles s'affichent mal, lancer d'abord
`set PYTHONUTF8=1`.

### Démonstration

```bash
python examples/demo.py
```

Le script utilise toutes les fonctionnalités, provoque quelques erreurs
volontaires et écrit les fichiers `logs/debug.log` et `logs/errors.log`
fournis dans le dépôt.

Symboles du rapid logging :

| Symbole | Signification |
|---|---|
| `•` | tâche à faire |
| `×` | tâche terminée |
| `>` | tâche migrée |
| `<` | tâche planifiée dans le Future Log |
| ~~tâche~~ | tâche abandonnée |
| `○` | événement |
| `–` | note |
| `*` | priorité |
| `!` | idée |

## Structure du projet

```text
bujo/
├── exceptions.py      exceptions personnalisées
├── log_config.py      configuration des fichiers de logs
├── models/            les entrées : Task, Event, Note
├── journal/           les logs, le journal, la migration, la recherche
├── persistence/       sauvegarde et rechargement en JSON
├── display/           affichage et export Markdown
└── cli.py             commande bujo dans le terminal
examples/demo.py       démonstration complète
tests/                 tests unitaires (pytest)
docs/                  documentation (Sphinx)
logs/                  fichiers de logs debug.log et errors.log
```

## Tests et qualité

```bash
flake8 bujo tests examples                          # PEP 8
pydocstyle --convention=google bujo tests examples  # docstrings
pytest --cov=bujo                                   # tests et couverture
```

Ces trois vérifications sont lancées par GitHub Actions à chaque push,
avec la génération de la documentation.

## Documentation

```bash
sphinx-build -b html docs docs/_build/html
```

Puis ouvrir `docs/_build/html/index.html`.
