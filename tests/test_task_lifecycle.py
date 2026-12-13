"""Tests du cycle de vie d'une tâche."""

import pytest

from bujo.exceptions import InvalidTransitionError
from bujo.models import Task, TaskState

ACTIONS = {
    TaskState.DONE: Task.complete,
    TaskState.CANCELLED: Task.cancel,
    TaskState.MIGRATED: Task.mark_migrated,
    TaskState.SCHEDULED: Task.mark_scheduled,
}


@pytest.mark.parametrize("target", list(ACTIONS))
def test_une_tache_a_faire_peut_changer_d_etat(target):
    """Depuis « à faire », les quatre transitions sont permises."""
    task = Task("Lire")
    ACTIONS[target](task)
    assert task.state is target
    assert not task.is_pending


@pytest.mark.parametrize("start", list(ACTIONS))
@pytest.mark.parametrize("target", list(ACTIONS))
def test_une_tache_figee_ne_change_plus(start, target):
    """Une tâche qui n'est plus « à faire » ne peut plus changer."""
    task = Task("Lire")
    ACTIONS[start](task)
    with pytest.raises(InvalidTransitionError):
        ACTIONS[target](task)
    assert task.state is start


def test_terminer_une_tache_abandonnee_message():
    """Le message d'erreur indique les états en français."""
    task = Task("Lire")
    task.cancel()
    with pytest.raises(InvalidTransitionError, match="abandonnée"):
        task.complete()


@pytest.mark.parametrize("state, symbol", [
    (TaskState.TODO, "•"),
    (TaskState.DONE, "×"),
    (TaskState.MIGRATED, ">"),
    (TaskState.SCHEDULED, "<"),
    (TaskState.CANCELLED, "•"),
])
def test_symbole_selon_l_etat(state, symbol):
    """Le symbole de la tâche suit son état."""
    assert Task("Lire", state=state).symbol == symbol


def test_libelles_des_etats():
    """Chaque état a un libellé français."""
    assert TaskState.TODO.label == "à faire"
    assert TaskState.SCHEDULED.label == "planifiée"
