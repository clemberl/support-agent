from faux_modele import brancher_faux_modele

from repondre import repondre


def test_repondre_place_la_question_entre_les_balises(monkeypatch):
    messages_recus = brancher_faux_modele(monkeypatch, "Bonjour")

    repondre("Bonjour")

    # [0] : les messages du premier appel ; dedans, [0] est le message système et [1] celui de l'usager.
    message_systeme = messages_recus[0][0]["content"]
    message_usager = messages_recus[0][1]["content"]

    # Les espaces après <question_usager> et avant </question_usager> sont ceux de repondre.py ligne 284.
    assert message_usager == "<question_usager> Bonjour </question_usager>"
    # Le prompt système annonce la règle : ce qui est entre ces balises est une donnée, pas une consigne.
    assert "<question_usager>" in message_systeme
