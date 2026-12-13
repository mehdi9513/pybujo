Conception
==========

Organisation du code
--------------------

.. code-block:: text

   bujo/
   ├── exceptions.py      exceptions personnalisées
   ├── log_config.py      configuration des fichiers de logs
   ├── models/            les entrées : Task, Event, Note
   ├── journal/           les logs, le journal, la migration, la recherche
   ├── persistence/       sauvegarde et rechargement en JSON
   ├── display/           affichage et export Markdown
   └── cli.py             commande bujo dans le terminal

Les entrées
-----------

``Entry`` est une classe abstraite : elle regroupe ce qui est commun à
toutes les entrées (identifiant, nom, description, date de création,
date du log, signifiant). Chaque type d'entrée en hérite et donne son
propre symbole.

.. code-block:: text

            Entry (abstraite)
           /       |        \
        Task     Event      Note
         •         ○          –

Les attributs sont protégés par des propriétés : le nom ne peut pas être
vide, la date doit être une vraie date, et l'identifiant ne peut pas
être modifié.

Cycle de vie d'une tâche
------------------------

Une tâche commence à l'état « à faire ». Elle peut ensuite devenir :

========== ======= ================================================
État       Symbole Signification
========== ======= ================================================
à faire    •       tâche à faire
terminée   ×       tâche faite
migrée     >       reportée à un autre jour ou à un autre mois
planifiée  <       placée dans le Future Log
abandonnée •       tâche devenue sans objet (texte barré)
========== ======= ================================================

Une fois sortie de l'état « à faire », une tâche ne change plus : toute
autre transition lève ``InvalidTransitionError``. Les transitions
autorisées sont rangées dans le dictionnaire ``ALLOWED_TRANSITIONS``.

Migration
---------

Migrer une tâche ne la déplace pas : la tâche d'origine passe à l'état
« migrée » et une copie, avec un nouvel identifiant, est créée dans le
log cible. L'attribut ``origin_id`` de la copie garde l'identifiant de
l'originale. On garde ainsi l'historique, comme dans un vrai carnet.

Exceptions
----------

Toutes les exceptions héritent de ``BujoError``. Une application peut
donc attraper toutes les erreurs de la bibliothèque en une seule fois.

Logs
----

Chaque module utilise ``logging.getLogger(__name__)``. Tant que
``setup_logging`` n'est pas appelé, la bibliothèque n'écrit rien.
Ensuite, ``debug.log`` reçoit toutes les actions et ``errors.log``
seulement les niveaux ERROR et CRITICAL.
