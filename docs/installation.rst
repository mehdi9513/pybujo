Installation
============

Récupérer le projet
-------------------

.. code-block:: bash

   git clone https://github.com/mehdi9513/pybujo.git
   cd pybujo

Avec Anaconda
-------------

.. code-block:: bash

   conda env create -f environment.yml
   conda activate bujo

Avec venv
---------

.. code-block:: bash

   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # Linux / macOS
   pip install -r requirements.txt
   pip install -e .

La bibliothèque n'utilise que la bibliothèque standard de Python.
Les paquets de ``requirements.txt`` servent aux tests, aux vérifications
et à la documentation.

Vérifier le code
----------------

.. code-block:: bash

   flake8 bujo tests examples
   pydocstyle --convention=google bujo tests examples
   pytest --cov=bujo

Générer la documentation
------------------------

.. code-block:: bash

   sphinx-build -b html docs docs/_build/html

La page d'accueil est ensuite ``docs/_build/html/index.html``.
