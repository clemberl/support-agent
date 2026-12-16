def calculer_note(criteres: list, risque_eliminatoire):
    points_possibles = 0
    points_obtenus = 0
    for coefficient, verifie in criteres:
        if verifie == True:
            points_obtenus = points_obtenus + coefficient
            points_possibles = points_possibles + coefficient
        elif verifie == False:
            points_possibles = points_possibles + coefficient

    if points_possibles == 0:
        raise ValueError("Calcul impossible pour une des raisons suivantes : "
        "1. la liste de critères est vide "
        "2. tous les critères sont None "
        "3. tous les coefficients valent 0 "
        "4. le JSON du juge est incomplet")

    note_brute = 2 * points_obtenus / points_possibles

    if risque_eliminatoire is None:
        note_officielle = note_brute
    else:
        note_officielle = 0

    return round(note_officielle, 2), round(note_brute, 2)

if __name__ == "__main__":
    criteres = [
        (2, True), (2, True),                        # 2 points clés
        (2, True), (2, True), (2, True), (2, False), # 4 fiches attendues, 1 oubliée
        (2, True),                                   # langue
        (1, True),                                   # aucune fiche en trop
        (1, True),                                   # longueur
        (2, None)
    ]

    officielle, brute = calculer_note(criteres, None)

    print(officielle, brute)
