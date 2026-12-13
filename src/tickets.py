import os
import tomllib
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

with Path("config.toml").open("rb") as config_file:
    config = tomllib.load(config_file)

SECTION_JSM = "JSM"


def _appeler_jsm(methode, chemin, corps=None):
    base_url = config[SECTION_JSM]["base_url"].format(**os.environ)
    api_key = os.environ[config[SECTION_JSM]["api_key"]]

    url = f"{base_url.rstrip('/')}/{chemin.lstrip('/')}"
    headers = {"Authorization": f"Bearer {api_key}"}

    reponse = requests.request(methode, url, headers=headers, json=corps)
    reponse.raise_for_status()
    return reponse.json()


def creer_demande(resume):
    chemin = "/request"
    corps = {"serviceDeskId": config[SECTION_JSM]["service_desk_id"], "requestTypeId": config[SECTION_JSM]["request_type_id"], "requestFieldValues": {"summary": resume}}

    donnees = _appeler_jsm("POST", chemin, corps)
    cle_demande = donnees["issueKey"]
    return cle_demande


def ajouter_note_interne(cle_demande, texte):
    chemin = f"/request/{cle_demande}/comment"
    corps = {"body": texte, "public": False}

    _appeler_jsm("POST", chemin, corps)


def repondre_usager(cle_demande, texte):
    chemin = f"/request/{cle_demande}/comment"
    corps = {"body": texte, "public": True}

    _appeler_jsm("POST", chemin, corps)
