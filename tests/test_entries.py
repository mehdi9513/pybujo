"""Tests des entrées : classe de base, événements et notes."""

from datetime import date, datetime, time

import pytest

from bujo.exceptions import EmptyNameError, InvalidDateError
from bujo.models import Entry, Event, Note, Signifier, Task, TaskState

DAY = date(2026, 12, 14)


def test_entry_est_abstraite():
    """On ne peut pas instancier directement la classe de base."""
    with pytest.raises(TypeError):
        Entry("test")


def test_attributs_minimaux_d_une_tache():
    """Une tâche possède les attributs demandés par le sujet."""
    task = Task("Faire les courses", "pain, lait", log_date=DAY)
    assert task.name == "Faire les courses"
    assert task.description == "pain, lait"
    assert task.log_date == DAY
    assert isinstance(task.created_at, datetime)
    assert len(task.id) == 32
    assert task.state is TaskState.TODO
    assert task.kind == "task"


def test_identifiants_uniques_meme_nom():
    """Deux tâches de même nom ont des identifiants différents."""
    assert Task("Courses").id != Task("Courses").id


def test_date_du_log_par_defaut_aujourd_hui():
    """Sans date, l'entrée appartient au log du jour."""
    assert Note("idée").log_date == date.today()


def test_nom_nettoye():
    """Les espaces autour du nom sont retirés."""
    assert Task("  Lire  ").name == "Lire"


@pytest.mark.parametrize("name", ["", "   ", None])
def test_nom_vide_refuse(name):
    """Un nom vide lève EmptyNameError."""
    with pytest.raises(EmptyNameError):
        Task(name)


def test_renommer_avec_nom_vide_refuse():
    """Le setter du nom valide aussi la nouvelle valeur."""
    task = Task("Lire")
    with pytest.raises(EmptyNameError):
        task.name = ""


@pytest.mark.parametrize("value", ["2026-12-14", datetime(2026, 12, 14)])
def test_date_invalide_refusee(value):
    """Seuls les objets date sont acceptés."""
    with pytest.raises(InvalidDateError):
        Note("note", log_date=value)


def test_signifiant():
    """Une entrée peut porter un signifiant."""
    note = Note("Projet", signifier=Signifier.INSPIRATION)
    assert note.signifier.value == "!"
    assert note.signifier.label == "idée"
    assert Signifier.PRIORITY.label == "priorité"


def test_symboles():
    """Chaque type d'entrée a son symbole."""
    assert Task("t").symbol == "•"
    assert Event("e", DAY).symbol == "○"
    assert Note("n").symbol == "–"


def test_evenement_date_et_heure():
    """Un événement a une date et éventuellement une heure."""
    event = Event("Dentiste", DAY, time(14, 30))
    assert event.event_date == DAY
    assert event.event_time == time(14, 30)
    assert event.log_date == DAY
    assert Event("Anniversaire", DAY).event_time is None


def test_evenement_heure_invalide():
    """Une heure qui n'est pas un objet time est refusée."""
    with pytest.raises(InvalidDateError):
        Event("Dentiste", DAY, "14h30")


def test_evenement_date_invalide():
    """La date d'un événement est obligatoire et valide."""
    with pytest.raises(InvalidDateError):
        Event("Dentiste", "demain")


def test_recherche_par_mot_cle():
    """matches cherche dans le nom et la description."""
    task = Task("Appeler Paul", "pour le Projet")
    assert task.matches("paul")
    assert task.matches("PROJET")
    assert not task.matches("courses")


def test_repr():
    """La représentation contient la classe et le nom."""
    text = repr(Task("Lire", log_date=DAY))
    assert text.startswith("Task(")
    assert "'Lire'" in text
