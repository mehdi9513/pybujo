# pybujo — bibliothèque Python de Bullet Journal

Bibliothèque Python pour tenir un Bullet Journal : tâches, événements,
notes, Daily Logs, Monthly Logs, migration des tâches, Future Log et
collections.

Projet réalisé par Mehdi, Zakaria et Ilyes. La répartition du travail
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

```python
from datetime import date, time

from bujo import setup_logging
from bujo.models import Event, Note, Signifier, Task

setup_logging("logs")   # écrit logs/debug.log et logs/errors.log

task = Task("Faire les courses", "pain, lait")
event = Event("Dentiste", date(2026, 12, 14), time(14, 30))
note = Note("Idée de cadeau", signifier=Signifier.INSPIRATION)

task.complete()
print(task.symbol, task.name, task.state.label)   # × Faire les courses terminée
```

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
