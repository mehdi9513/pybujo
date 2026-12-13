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
