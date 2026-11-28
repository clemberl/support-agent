import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from answer import Answer

load_dotenv()  # Charge les variables d'environnement depuis le fichier .env

config = tomllib.load(Path("config.toml").open("rb"))
nom_section = config["llm"]

# [Claude 25/11] Le dossier des fiches est écrit une seule fois ici, au lieu de Path("kb") répété dans trois fonctions.
DOSSIER_KB = Path("kb")

# [Claude 25/11] Deux lignes vides entre deux fonctions (PEP 8).
def charger_base(dossier):

    # Liste des fichiers .md de kb/, triés par ordre alphabétique.
    fichiers = sorted(dossier.glob("*.md"))

    liste = []

    for fichier in fichiers:
        # Lit tout le texte de la fiche (utf-8 pour garder les accents).
        texte = fichier.read_text(encoding="utf-8")
        liste.append(texte)

    # [Claude 25/11] "\n\n" sépare les fiches par une ligne vide ; l'ancien " \n " laissait des espaces inutiles.
    return "\n\n".join(liste)


def lister_ids(dossier):

    fichiers = sorted(dossier.glob("*.md"))
    liste = []

    # À chaque tour, "fichier" désigne la fiche suivante de la liste.
    for fichier in fichiers:
        # Lit tout le texte de la fiche (utf-8 pour garder les accents).
        texte = fichier.read_text(encoding="utf-8")
        # Découpe le texte en lignes et garde les 5 premières (l'en-tête).
        liste_de_lignes = texte.splitlines()[:5]
        # Examine ces lignes une par une.
        for ligne in liste_de_lignes:
            # Si la ligne commence par "id:", on range l'identifiant, puis on l'ajoute à la liste.
            if ligne.startswith("id:"):
                identifiant = ligne.removeprefix("id:").strip()
                # [Claude 25/11] append dans le if : on n'ajoute que si un id a été trouvé.
                # Avant, une fiche sans ligne "id:" aurait répété l'identifiant de la fiche précédente.
                liste.append(identifiant)

    return liste

#print(lister_ids(Path("kb")))


# [Claude 25/11] Espace après la virgule entre deux paramètres (PEP 8).
def trouver_sources(texte, ids):

    liste = []

    for identifiant in ids:
        if identifiant in texte:
            liste.append(identifiant)
    return liste

#print(trouver_sources("D'après KB-04 et KB-10, il faut faire ça.", lister_ids(Path("kb"))))

def construire_messages(question):
    
    fiches = charger_base(DOSSIER_KB)

    messages = [
    {"role": "system", "content": f"""Réponds en français, uniquement à partir des fiches {fiches},
    dis-le clairement quand l'information n'y est pas,
    et indique l'identifiant des fiches utilisées (par exemple KB-03)."""},
    {"role": "user", "content": question}
    ]

    return messages


def repondre(question, llm=nom_section):

    model = config[llm]["model"]
    base_url = config[llm]["base_url"].format(**os.environ)
    api_key = os.environ[config[llm]["api_key"]]


    # [Claude 25/11] Pas d'espaces autour du "=" pour un argument nommé (PEP 8, le guide de style de Python).
    client = OpenAI(api_key=api_key, base_url=base_url)

    messages = construire_messages(question)

    reponse = client.chat.completions.create(model=model, messages=messages)

    usage = reponse.usage

    texte = reponse.choices[0].message.content

    # [Claude 25/11] lister_ids relit les 10 fiches à chaque question, comme charger_base.
    # Sans conséquence avec 10 fiches ; à revoir (lire une seule fois) si la base grandit.
    sources = trouver_sources(texte, lister_ids(DOSSIER_KB))

    answer = Answer(texte, sources, usage.prompt_tokens, usage.completion_tokens)

    return answer


# [Claude 25/11] Ce bloc ne s'exécute que si on lance ce fichier directement (python src/repondre.py),
# pas quand un autre fichier l'importe. Sans cette protection, importer repondre depuis la route FastAPI
# relancerait ces 3 appels payants au modèle.
if __name__ == "__main__":
    T03 = "bonjour ma rente a commence en aout. mon voisin a deja touche sa 13eme rente le mois passe il me dit et moi rien du tout!!! cest quoi ce bordel vous m'avez oublie ou quoi. et elle sera pareille que mes autres rentes? jai 2140 par mois"
    T09 = "Franchise rentiers AVS : on l'applique par mois ou par an, et pour un rentier qui a deux employeurs elle s'applique deux fois ?"
    T07 = "Salut, ma copine accouche fin fevrier, on habite a Lausanne. Je voulais savoir pour l'allocation paternité combien de jours j'ai et si je peux les prendre un par un, genre tous les vendredis ? Et ma copine elle aura 16 semaines comme sa soeur à Genève ou c'est différent ici ? Elle est indépendante (coiffeuse) ca change quelque chose ?"

    liste_question = [T03, T09, T07]

    for question in liste_question:

        answer = repondre(question)
        print(answer.texte)
        print(answer.sources)