"""Configuration de la documentation Sphinx."""

import os
import sys

sys.path.insert(0, os.path.abspath(".."))

project = "pybujo"
author = "Mehdi Abderrahmane, Zakaria Dihaj, Ilyes Moudakkir"
release = "1.0.0"
language = "fr"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

autodoc_member_order = "bysource"
autodoc_typehints = "description"

html_theme = "alabaster"
exclude_patterns = ["_build"]
