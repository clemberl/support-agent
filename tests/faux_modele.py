from types import SimpleNamespace


def brancher_faux_modele(monkeypatch, texte_reponse):
    """Remplace le vrai modèle par un faux, le temps d'un test.

    Rend la liste où le faux range chaque série de messages qu'il reçoit.
    """
    messages_recus = []

    faux_retour = SimpleNamespace(
        usage=SimpleNamespace(completion_tokens=1, prompt_tokens=1),
        # choices est une liste d'un élément : c'est ce qui permet à repondre.py d'écrire choices[0]
        choices=[SimpleNamespace(message=SimpleNamespace(content=texte_reponse))],
    )

    # **kwargs : le faux accepte tous les arguments nommés (model=..., messages=...) et les range
    # dans un dictionnaire. On ne se sert que de messages ; model est reçu et ignoré.
    def faux_create(**kwargs):
        messages_recus.append(kwargs["messages"])
        return faux_retour

    # Le code appelle OpenAI(api_key=..., base_url=...), puis client.chat.completions.create(...) :
    # trois niveaux d'objets à imiter.
    def faux_openai(**kwargs):
        return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=faux_create)))

    # repondre.py fait « from openai import OpenAI » : le nom OpenAI existe donc dans le module repondre.
    monkeypatch.setattr("repondre.OpenAI", faux_openai)
    # Fausse clé : repondre.py exige que la variable existe, mais le faux client ne s'en sert jamais.
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fausse-cle")

    return messages_recus
