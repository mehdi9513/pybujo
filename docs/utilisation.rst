Utilisation
===========

Créer des entrées
-----------------

Il existe trois types d'entrées : les tâches, les événements et les
notes.

.. code-block:: python

   from datetime import date, time

   from bujo.models import Event, Note, Signifier, Task

   task = Task("Faire les courses", "pain, lait")
   event = Event("Dentiste", date(2026, 12, 14), time(14, 30))
   note = Note("Idée de cadeau", signifier=Signifier.INSPIRATION)

   print(task.symbol, task.name)    # • Faire les courses
   print(event.symbol, event.name)  # ○ Dentiste
   print(note.symbol, note.name)    # – Idée de cadeau

Chaque entrée reçoit un identifiant unique (``task.id``). Deux tâches
peuvent donc porter le même nom sans être confondues.

Faire évoluer une tâche
-----------------------

.. code-block:: python

   task.complete()
   print(task.state.label)   # terminée
   print(task.symbol)        # ×

Une tâche terminée ne peut plus changer d'état :

.. code-block:: python

   from bujo.exceptions import InvalidTransitionError

   try:
       task.cancel()
   except InvalidTransitionError as error:
       print(error)   # Transition interdite : terminée -> abandonnée

Activer les logs
----------------

.. code-block:: python

   from bujo import setup_logging

   setup_logging("logs")

Les actions sont alors écrites dans ``logs/debug.log`` et les erreurs
dans ``logs/errors.log``.

Tenir un journal
----------------

La classe ``Journal`` range les entrées dans des Daily Logs, des Monthly
Logs, le Future Log et des collections.

.. code-block:: python

   from datetime import date, time

   from bujo.display.renderer import render_log
   from bujo.journal import Journal
   from bujo.models import Signifier

   journal = Journal()
   lundi = date(2026, 12, 14)
   mardi = date(2026, 12, 15)

   courses = journal.add_task("Faire les courses", day=lundi)
   journal.add_task("Rendre le projet", day=lundi,
                    signifier=Signifier.PRIORITY)
   journal.add_event("Dentiste", lundi, time(14, 30))

   journal.complete_task(courses.id)
   journal.migrate_day(lundi, mardi)   # reporte les tâches non faites

   print(render_log(journal.daily_log(mardi)))

Autres opérations :

* ``journal.migrate_month(2026, 12)`` : reporte les tâches du mois au
  mois suivant ;
* ``journal.schedule_task(task_id, 2027, 2)`` : planifie une tâche dans
  le Future Log ;
* ``journal.create_collection("Lecture")`` puis
  ``journal.add_task("Lire", collection="Lecture")`` ;
* ``search(journal, kind="task", keyword="projet")`` : recherche
  (module ``bujo.journal.search``).

Sauvegarder et exporter
-----------------------

.. code-block:: python

   from bujo.display.markdown import export_markdown, month_to_markdown
   from bujo.persistence.json_storage import load_journal, save_journal

   save_journal(journal, "journal.json")
   journal = load_journal("journal.json")

   export_markdown(month_to_markdown(journal, 2026, 12), "decembre.md")

En ligne de commande
--------------------

Après ``pip install -e .``, la commande ``bujo`` est disponible. Le
journal est enregistré par défaut dans ``~/.bujo/journal.json`` et les
logs dans ``~/.bujo/logs/``.

.. code-block:: bash

   bujo add "Faire les courses"
   bujo add "Rendre le projet" --priority
   bujo today
   bujo pending                 # affiche les identifiants
   bujo done <identifiant>
   bujo migrate <identifiant> 2026-12-16
   bujo search projet
   bujo export monthly 2026-12 -o decembre.md

Démonstration
-------------

.. code-block:: bash

   python examples/demo.py

Le script utilise toutes les fonctionnalités, provoque quelques erreurs
volontaires et écrit ``logs/debug.log`` et ``logs/errors.log``.
