import os

from langchain_openai import ChatOpenAI

from answer import Answer
from masquage import masquer
from repondre import (
    DOSSIER_KB,
    config,
    construire_messages,
    lister_ids,
    nom_section,
    trouver_sources,
)


def repondre_langchain(question, llm=nom_section):

    model = config[llm]["model"]
    base_url = config[llm]["base_url"].format(**os.environ)
    api_key = os.environ[config[llm]["api_key"]]

    client = ChatOpenAI(model=model, base_url=base_url, api_key=api_key)

    messages = construire_messages(question)

    reponse = client.invoke(messages)

    texte = reponse.content

    texte = masquer(texte)  # Masque les informations sensibles dans la réponse

    sources = trouver_sources(texte, lister_ids(DOSSIER_KB))

    answer = Answer(texte, sources, reponse.usage_metadata["input_tokens"], reponse.usage_metadata["output_tokens"])

    return answer

if __name__ == "__main__":
    T03 = "bonjour ma rente a commence en aout. mon voisin a deja touche sa 13eme rente le mois passe il me dit et moi rien du tout!!! cest quoi ce bordel vous m'avez oublie ou quoi. et elle sera pareille que mes autres rentes? jai 2140 par mois"

    answer = repondre_langchain(T03)
    print(answer.texte)
    print(answer.sources)
    print(answer.prompt_tokens)
    print(answer.completion_tokens)

