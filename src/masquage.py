import re

MOTIF_AVS = r"756[. -]?\d{4}[. -]?\d{4}[. -]?\d{2}"
MOTIF_IBAN = r"\b[A-Za-z]{2} ?\d{2}( ?\d{4}){2,7}( ?\d{1,3})?"
# [Claude 7/12] IBAN avec un code de banque en lettres (britannique, néerlandais). Le code pays et les
# chiffres sont collés, pour ne pas prendre « DE 15 MARS 2027 » pour un IBAN.
MOTIF_IBAN_LETTRES = r"\b[A-Za-z]{2}\d{2} ?[A-Za-z]{4}( ?\d{4}){2,6}( ?\d{1,3})?"
# [Claude 7/12] Carte bancaire : 16 chiffres par groupes de 4, ou 15 chiffres (American Express).
MOTIF_CARTE = r"\b(\d{4}([ -]?\d{4}){3}|3[47]\d{2}[ -]?\d{6}[ -]?\d{5})\b"
# [Claude 7/12] Compte postal suisse (00-000000-0). Les \b évitent de prendre un morceau de date.
# Limite : un numéro de compte sans forme fixe n'est pas reconnu.
MOTIF_COMPTE = r"\b\d{2}-\d{1,6}-\d\b"

# [Claude 7/12] L'ordre compte : l'IBAN et la carte d'abord, car leurs chiffres peuvent contenir « 756 ».
# Le motif AVS en masquerait alors un morceau et laisserait le reste visible.
MOTIFS = [
    (MOTIF_IBAN, "[IBAN]"),
    (MOTIF_IBAN_LETTRES, "[IBAN]"),
    (MOTIF_CARTE, "[CARTE]"),
    (MOTIF_AVS, "[AVS]"),
    (MOTIF_COMPTE, "[COMPTE]"),
]


def masquer(texte):
    # [Claude 7/12] Un texte copié d'un PDF contient souvent des espaces insécables : on les rend ordinaires.
    texte = re.sub(r"[\u00a0\u202f]", " ", texte)
    for motif, etiquette in MOTIFS:
        texte = re.sub(motif, etiquette, texte)
    return texte


if __name__ == "__main__":
    texte = "Le numéro AVS 7561234567890 et le numéro IBAN est FR93 0076 2011 6238 5295 5326 097."
    texte_masque = masquer(texte)
    print(texte_masque)
