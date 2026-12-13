"""Tests des exceptions personnalisées."""

import pytest

from bujo import exceptions


@pytest.mark.parametrize("error", [
    exceptions.EntryNotFoundError("abc"),
    exceptions.AmbiguousIdError("ab"),
    exceptions.EmptyNameError(),
    exceptions.InvalidDateError("date"),
    exceptions.InvalidTransitionError("terminée", "migrée"),
    exceptions.InvalidOperationError("op"),
    exceptions.CollectionError("col"),
    exceptions.StorageError("fichier"),
])
def test_toutes_les_erreurs_heritent_de_bujoerror(error):
    """Chaque exception peut être attrapée via BujoError."""
    assert isinstance(error, exceptions.BujoError)


def test_messages_explicites():
    """Les messages contiennent les informations utiles."""
    assert "abc" in str(exceptions.EntryNotFoundError("abc"))
    error = exceptions.InvalidTransitionError("terminée", "migrée")
    assert str(error) == "Transition interdite : terminée -> migrée"
