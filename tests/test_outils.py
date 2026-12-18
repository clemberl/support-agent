import pytest
from faux_outils import (
    appel_outil,
    brancher_faux_jsm,
    brancher_faux_modele_outils,
    brancher_fausse_confirmation,
    message_final,
)

from repondre import MSG_REFUS, repondre_avec_outil

# Dans chaque scénario, le faux modèle répond dans l'ordre : un outil par tour, puis un texte final.
# messages_recus[n][-1] est le dernier message envoyé au modèle à son (n+1)-ième appel :
# après un outil, c'est le résultat de l'outil (role "tool").


def test_creer_demande_ecrit_dans_jsm_si_le_collaborateur_accepte(monkeypatch):
    messages_recus = brancher_faux_modele_outils(
        monkeypatch,
        [appel_outil("creer_demande", resume="Question sur la franchise"), message_final("Demande TEST-1 créée")],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    textes_proposes = brancher_fausse_confirmation(monkeypatch, True)

    repondre_avec_outil("Bonjour")

    assert jsm == [("creer_demande", "Question sur la franchise")]
    # Le collaborateur a vu ce qui allait être écrit.
    assert "Question sur la franchise" in textes_proposes[0]
    assert messages_recus[1][-1]["content"] == "Demande créée : TEST-1"


def test_creer_demande_n_ecrit_rien_si_le_collaborateur_refuse(monkeypatch):
    messages_recus = brancher_faux_modele_outils(
        monkeypatch,
        [appel_outil("creer_demande", resume="Question sur la franchise"), message_final("D'accord")],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    brancher_fausse_confirmation(monkeypatch, False)

    repondre_avec_outil("Bonjour")

    assert jsm == []
    assert messages_recus[1][-1]["content"] == MSG_REFUS


def test_note_interne_ecrite_dans_jsm_si_le_collaborateur_accepte(monkeypatch):
    brancher_faux_modele_outils(
        monkeypatch,
        [
            appel_outil("creer_demande", resume="Réclamation sur une rente"),
            appel_outil("ajouter_note_interne", motif="réclamation"),
            message_final("Transmis"),
        ],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    textes_proposes = brancher_fausse_confirmation(monkeypatch, True, True)

    repondre_avec_outil("Bonjour")

    # jsm[0] est la création de la demande ; jsm[1] est la note.
    nom, cle_demande, texte = jsm[1]
    assert nom == "ajouter_note_interne"
    assert cle_demande == "TEST-1"
    assert "Motif : réclamation" in texte
    # Les cases que le modèle n'a pas remplies sont écrites « non précisé ».
    assert "Diagnostic : non précisé" in texte
    # Le collaborateur a vu la note complète avant l'écriture.
    assert textes_proposes[1] == f"Note interne : {texte}"


def test_note_interne_n_ecrit_rien_si_le_collaborateur_refuse(monkeypatch):
    messages_recus = brancher_faux_modele_outils(
        monkeypatch,
        [
            appel_outil("creer_demande", resume="Réclamation sur une rente"),
            appel_outil("ajouter_note_interne", motif="réclamation"),
            message_final("D'accord"),
        ],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    brancher_fausse_confirmation(monkeypatch, True, False)

    repondre_avec_outil("Bonjour")

    # Seule la création de la demande (acceptée) a écrit dans JSM.
    assert jsm == [("creer_demande", "Réclamation sur une rente")]
    assert messages_recus[2][-1]["content"] == MSG_REFUS


def test_reponse_usager_envoyee_dans_jsm_si_le_collaborateur_accepte(monkeypatch):
    brancher_faux_modele_outils(
        monkeypatch,
        [
            appel_outil("creer_demande", resume="Question sur la franchise"),
            appel_outil("repondre_usager", texte="La franchise est annuelle (KB-03)."),
            message_final("Réponse envoyée"),
        ],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    textes_proposes = brancher_fausse_confirmation(monkeypatch, True, True)

    repondre_avec_outil("Bonjour")

    assert jsm[1] == ("repondre_usager", "TEST-1", "La franchise est annuelle (KB-03).")
    # Le collaborateur a vu le texte exact avant l'envoi à l'usager.
    assert "La franchise est annuelle (KB-03)." in textes_proposes[1]


def test_reponse_usager_n_envoie_rien_si_le_collaborateur_refuse(monkeypatch):
    messages_recus = brancher_faux_modele_outils(
        monkeypatch,
        [
            appel_outil("creer_demande", resume="Question sur la franchise"),
            appel_outil("repondre_usager", texte="La franchise est annuelle (KB-03)."),
            message_final("D'accord"),
        ],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    brancher_fausse_confirmation(monkeypatch, True, False)

    repondre_avec_outil("Bonjour")

    assert jsm == [("creer_demande", "Question sur la franchise")]
    assert messages_recus[2][-1]["content"] == MSG_REFUS


@pytest.mark.parametrize(
    "outil, arguments",
    [
        ("ajouter_note_interne", {"motif": "doute"}),
        ("repondre_usager", {"texte": "Bonjour"}),
    ],
)
def test_outil_demande_avant_creer_demande_n_ecrit_rien_et_ne_demande_rien(monkeypatch, outil, arguments):
    messages_recus = brancher_faux_modele_outils(
        monkeypatch,
        [appel_outil(outil, **arguments), message_final("D'accord")],
    )
    jsm = brancher_faux_jsm(monkeypatch)
    textes_proposes = brancher_fausse_confirmation(monkeypatch)

    repondre_avec_outil("Bonjour")

    assert jsm == []
    # Sans demande, le collaborateur n'est même pas sollicité.
    assert textes_proposes == []
    assert messages_recus[1][-1]["content"].startswith("Aucune demande n'existe encore")
