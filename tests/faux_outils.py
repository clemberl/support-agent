import json
from types import SimpleNamespace


def appel_outil(nom, **arguments):
    """Un message du faux modèle qui demande l'outil `nom`, avec ses arguments."""
    # Le vrai modèle envoie les arguments sous forme de texte JSON : repondre.py les relit avec json.loads.
    appel = SimpleNamespace(id=f"appel-{nom}", function=SimpleNamespace(name=nom, arguments=json.dumps(arguments)))
    return SimpleNamespace(content=None, tool_calls=[appel])


def message_final(texte):
    """Un message du faux modèle qui ne demande plus d'outil : la boucle de repondre.py s'arrête."""
    return SimpleNamespace(content=texte, tool_calls=None)


def brancher_faux_modele_outils(monkeypatch, scenario):
    """Remplace le vrai modèle par un faux qui suit un scénario : une réponse par appel, dans l'ordre.

    Rend la liste des séries de messages reçues, une par appel au modèle.
    """
    messages_recus = []
    reponses = iter(scenario)

    def faux_create(**kwargs):
        # list(...) prend une photo des messages : repondre.py continue d'ajouter à la même liste après l'appel.
        messages_recus.append(list(kwargs["messages"]))
        message = next(reponses)
        return SimpleNamespace(
            usage=SimpleNamespace(completion_tokens=1, prompt_tokens=1),
            choices=[SimpleNamespace(message=message)],
        )

    def faux_openai(**kwargs):
        return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=faux_create)))

    monkeypatch.setattr("repondre.OpenAI", faux_openai)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fausse-cle")

    return messages_recus


def brancher_faux_jsm(monkeypatch):
    """Remplace les trois fonctions d'écriture de tickets.py par des faux qui notent leur appel.

    Rend la liste des appels : [] veut dire que rien n'a été écrit dans JSM.
    """
    appels = []

    def faux_creer_demande(resume):
        appels.append(("creer_demande", resume))
        return "TEST-1"

    def faux_ajouter_note_interne(cle_demande, texte):
        appels.append(("ajouter_note_interne", cle_demande, texte))

    def faux_repondre_usager(cle_demande, texte):
        appels.append(("repondre_usager", cle_demande, texte))

    # repondre.py fait « from tickets import ... » : on remplace les noms dans le module repondre.
    monkeypatch.setattr("repondre.creer_demande", faux_creer_demande)
    monkeypatch.setattr("repondre.ajouter_note_interne", faux_ajouter_note_interne)
    monkeypatch.setattr("repondre.repondre_usager", faux_repondre_usager)

    return appels


def brancher_fausse_confirmation(monkeypatch, *reponses):
    """Remplace demander_confirmation (qui attend le clavier) : elle répond True ou False dans l'ordre donné.

    Rend la liste des textes proposés au collaborateur.
    """
    textes_proposes = []
    suite = iter(reponses)

    def fausse_confirmation(texte):
        textes_proposes.append(texte)
        return next(suite)

    monkeypatch.setattr("repondre.demander_confirmation", fausse_confirmation)

    return textes_proposes
