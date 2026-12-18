from faux_modele import brancher_faux_modele

from masquage import masquer
from repondre import repondre

# --- Tests de masquer seule (fonction pure : du texte entre, du texte sort) ---

def test_masquer_cache_un_numero_avs():
    assert masquer("Mon AVS : 756.1234.5678.97") == "Mon AVS : [AVS]"


def test_masquer_cache_un_avs_sans_separateur():
    assert masquer("Mon AVS : 7561234567890") == "Mon AVS : [AVS]"


def test_masquer_cache_un_iban():
    assert masquer("Mon IBAN : FR93 0076 2011 6238 5295 5326 097.") == "Mon IBAN : [IBAN]."


def test_masquer_cache_une_carte_bancaire():
    assert masquer("Ma carte : 4111 1111 1111 1111") == "Ma carte : [CARTE]"


def test_masquer_cache_un_compte_postal():
    assert masquer("Compte : 10-1234-5") == "Compte : [COMPTE]"


def test_masquer_laisse_une_date_intacte():
    texte = "Rendez-vous DE 15 MARS 2027"
    assert masquer(texte) == texte


def test_masquer_cache_un_avs_et_un_iban():
    assert masquer("Mon AVS : 756.1234.5678.90 et mon IBAN : FR93 0076 2011 6238 5295 5326 098.") == "Mon AVS : [AVS] et mon IBAN : [IBAN]."


# Piège de l'ordre des motifs : un IBAN dont un groupe contient « 756 » ressemble à un AVS.
def test_masquer_ne_laisse_pas_un_avs_dans_un_iban():
    assert masquer("Mon AVS : 756.1234.5678.90 et mon IBAN : FR93 0076 2756 6238 5295 5326 098.") == "Mon AVS : [AVS] et mon IBAN : [IBAN]."


# Même piège avec une carte bancaire (le commentaire de masquage.py cite l'IBAN et la carte).
def test_masquer_ne_laisse_pas_un_avs_dans_une_carte():
    assert masquer("Ma carte : 4756 1234 5678 9012") == "Ma carte : [CARTE]"


# --- Tests de repondre() : masquer est-elle bien appelée, sans appeler le vrai modèle ? ---

def test_repondre_cache_un_numero_avs_au_modele(monkeypatch):
    messages_recus = brancher_faux_modele(monkeypatch, "Bonjour")

    repondre("Mon AVS est 756.1234.5678.90, quand est versée ma rente ?")

    # messages_recus[0] : les messages du premier appel ; [1] : celui de l'usager (le [0] est le système).
    message_usager = messages_recus[0][1]["content"]
    assert "756.1234.5678.90" not in message_usager
    assert "[AVS]" in message_usager


def test_repondre_cache_un_numero_avs_dans_la_reponse(monkeypatch):
    brancher_faux_modele(monkeypatch, "Votre AVS 756.1234.5678.90")

    answer = repondre("Bonjour")

    assert answer.texte == "Votre AVS [AVS]"
