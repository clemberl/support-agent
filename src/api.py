import os

import fastapi.security
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from repondre import repondre

load_dotenv() 

# Poste 1 (le lecteur de badge) : lit la clé présentée par l'appelant dans l'en-tête X-API-Key.
# Il ne contient aucune clé et ne décide de rien.
lecteur_cle = fastapi.security.APIKeyHeader(name="X-API-Key", auto_error=False)
agent_api_key = os.environ.get("AGENT_API_KEY")

class Question(BaseModel):
    question: str

class Reponse(BaseModel):
    texte: str
    sources: list[str]

app = FastAPI()

# Poste 2 (le contrôle) : compare la clé présentée à celle du serveur et décide.
# 500 si le serveur n'a pas de clé, 401 si la clé présentée est absente ou fausse.
def verifier_cle(api_key: str = Depends(lecteur_cle)):
    if not agent_api_key:
        raise HTTPException(status_code=500, detail="Clé d'accès non configurée")
    elif api_key != agent_api_key:
        raise HTTPException(status_code=401, detail="Clé d'accès invalide")
    return api_key

# Poste 3 (la route) : dependencies=[Depends(verifier_cle)] branche le contrôle du poste 2 sur la route.
# Sans cette ligne, il ne serait jamais lancé et la route serait ouverte.
@app.post("/ask", dependencies=[Depends(verifier_cle)], response_model=Reponse)
def ask(donnees: Question):
    answer = repondre(donnees.question)
    return answer