import sys
import time
from pathlib import Path

import yaml

from repondre import config, repondre
from repondre_langchain import repondre_langchain

DOSSIER_RESULTATS = Path("resultats/v0.2")

DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

LISTE_PASSAGES = range(1, 4)

texte_questions = Path("eval/questions.yaml").read_text(encoding="utf-8")
questions = yaml.safe_load(texte_questions)   # safe_load lit des données, sans jamais exécuter de code
texte_pieges = Path("eval/pieges.yaml").read_text(encoding="utf-8")
pieges = yaml.safe_load(texte_pieges)
questions += pieges


if "essai" in sys.argv:
    fonction = repondre
    sections = ["Haiku"]
    suffixe = "-essai"
    LISTE_PASSAGES = range(1, 2)
    questions = questions[-2:]
elif "langchain" in sys.argv:
    fonction = repondre_langchain
    sections = ["Haiku"]
    suffixe = "-LangChain"
else:
    fonction = repondre
    sections = config["banc"]
    suffixe = ""    


for nom_section in sections:
    resultats = []
    for passage in LISTE_PASSAGES:
        for ticket in questions:
            debut = time.perf_counter()
            reponse = fonction(ticket["question"],nom_section)
            duree = time.perf_counter() - debut
            cout = reponse.prompt_tokens / 1_000_000 * config[nom_section]["prix_entree"] + reponse.completion_tokens / 1_000_000 * config[nom_section]["prix_sortie"]
            resultats.append({"passage": passage, "id": ticket["id"], "modele": config[nom_section]["model"], "reponse": reponse.texte, "sources": reponse.sources, "secondes": round(duree, 1), "jetons_entree": reponse.prompt_tokens, "jetons_sortie": reponse.completion_tokens, "cout": round(cout, 8), "devise": config[nom_section]["devise"]})
            contenu = yaml.safe_dump(resultats, allow_unicode=True, sort_keys=False)
            Path(DOSSIER_RESULTATS / f"{nom_section}{suffixe}.yaml").write_text(contenu, encoding="utf-8")
            print(config[nom_section]["model"], ticket["id"], round(duree, 1), "secondes", reponse.prompt_tokens, reponse.completion_tokens, round(cout, 8))
