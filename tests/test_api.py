from fastapi.testclient import TestClient

from answer import Answer
from api import app


def test_ask_repond_401_si_la_cle_est_fausse(monkeypatch):
    # Le serveur connaît la clé "fausse-cle" ; l'appelant en présente une autre.
    monkeypatch.setattr("api.agent_api_key", "fausse-cle")
    client = TestClient(app)
    reponse = client.post("/ask", json={"question": "Bonjour"}, headers={"X-API-Key": "autre-cle"})
    assert reponse.status_code == 401


def test_ask_repond_401_si_la_cle_est_absente(monkeypatch):
    monkeypatch.setattr("api.agent_api_key", "fausse-cle")
    client = TestClient(app)
    reponse = client.post("/ask", json={"question": "Bonjour"})
    assert reponse.status_code == 401


def test_ask_repond_500_si_le_serveur_na_pas_de_cle(monkeypatch):
    # Clé vide : « if not agent_api_key » est vrai, le serveur n'est pas configuré.
    monkeypatch.setattr("api.agent_api_key", "")
    client = TestClient(app)
    reponse = client.post("/ask", json={"question": "Bonjour"}, headers={"X-API-Key": "fausse-cle"})
    assert reponse.status_code == 500


def test_ask_repond_200_avec_texte_et_sources_si_la_cle_est_bonne(monkeypatch):
    monkeypatch.setattr("api.agent_api_key", "fausse-cle")
    # Faux modèle : repondre est remplacée dans api.py (le nom importé), aucun appel réel.
    # Le faux Answer contient aussi des jetons : la réponse de /ask ne doit pas les montrer.
    monkeypatch.setattr("api.repondre", lambda question: Answer("Réponse de test", ["KB-03"], 1, 1))
    client = TestClient(app)
    reponse = client.post("/ask", json={"question": "Bonjour"}, headers={"X-API-Key": "fausse-cle"})
    assert reponse.status_code == 200
    assert reponse.json() == {"texte": "Réponse de test", "sources": ["KB-03"]}
