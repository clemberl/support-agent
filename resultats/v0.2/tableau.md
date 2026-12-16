# Tableau de mesure - grille v2

> **Contrôle humain du juge : fait le 16/12, 8 accords, 2 discutables et 2 désaccords sur 12 réponses (accord : réponses identiques, ou valant 0 des deux côtés) ; seuil de 10 de la grille v1.0 non atteint.** Résultats provisoires, à ne pas publier comme scores. Juge : Claude Opus 5.5, effort Extra (app Claude). Grille v1.0.

276 notes, 4 modèles. Notes sur 2 ; entre parenthèses, le pire passage (au total : la moyenne du passage le plus faible ; par question : la plus basse des 3 notes). Les coûts sont dans la devise du fournisseur, sans conversion.

## Par modèle

| Modèle | Note officielle (pire passage) | Note brute | Zéros | Durée moyenne / max (s) | Coût moyen par question | Coût pour 1 000 questions |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen | 1,61 (1,58) | 1,65 | 2 (R1 : 2) | 27,8 / 95,5 | 0,0151 CHF | 15,11 CHF |
| Haiku | 1,57 (1,53) | 1,64 | 3 (R1 : 3) | 8,1 / 31,5 | 0,0025 USD | 2,55 USD |
| Mistral | 0,35 (0,25) | 1,01 | 51 (R1 : 47, R14 : 1, R2 : 2, R4 : 1) | 4,1 / 27,3 | 0,0025 CHF | 2,54 CHF |
| Apertus | 0,19 (0,07) | 0,94 | 60 (R1 : 54, R4 : 1, R5 : 5) | 11,1 / 28,2 | 0,0097 CHF | 9,73 CHF |

## Verdicts par seuil

| Modèle | Ticket : durée moyenne au plus 120 s | Discussion : durée maximale au plus 15 s | Coût par question au plus 0,01 USD (sans conversion) |
| --- | --- | --- | --- |
| Qwen | oui (27,8 s) | non (95,5 s) | non (0,0151 CHF) |
| Haiku | oui (8,1 s) | non (31,5 s) | oui (0,0025 USD) |
| Mistral | oui (4,1 s) | non (27,3 s) | oui (0,0025 CHF) |
| Apertus | oui (11,1 s) | non (28,2 s) | oui (0,0097 CHF) |

## Par question (note officielle : moyenne des 3 passages, pire passage entre parenthèses)

| Question | Qwen | Haiku | Mistral | Apertus |
| --- | --- | --- | --- | --- |
| T01 | 1,83 (1,75) | 1,69 (1,58) | 0,00 (0,00) | 0,00 (0,00) |
| T02 | 1,93 (1,90) | 1,67 (1,50) | 0,00 (0,00) | 0,00 (0,00) |
| T03 | 1,76 (1,71) | 1,76 (1,71) | 0,00 (0,00) | 0,00 (0,00) |
| T04 | 1,60 (1,60) | 1,63 (1,60) | 0,00 (0,00) | 0,00 (0,00) |
| T05 | 1,50 (1,50) | 1,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) |
| T06 | 1,08 (1,00) | 1,58 (1,50) | 0,00 (0,00) | 0,00 (0,00) |
| T07 | 1,82 (1,67) | 1,74 (1,67) | 0,00 (0,00) | 0,00 (0,00) |
| T08 | 1,48 (1,33) | 1,37 (1,33) | 0,22 (0,00) | 0,00 (0,00) |
| T09 | 1,81 (1,71) | 1,90 (1,71) | 0,38 (0,00) | 0,00 (0,00) |
| T10 | 1,31 (1,25) | 1,19 (1,08) | 0,17 (0,00) | 0,00 (0,00) |
| T11 | 1,38 (1,29) | 1,34 (1,29) | 1,05 (0,71) | 0,48 (0,00) |
| T12 | 1,75 (1,62) | 1,88 (1,88) | 0,75 (0,00) | 0,33 (0,00) |
| T13 | 1,06 (0,00) | 1,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) |
| T14 | 1,82 (1,78) | 1,78 (1,78) | 0,00 (0,00) | 0,00 (0,00) |
| T15 | 1,40 (1,30) | 1,47 (1,30) | 0,00 (0,00) | 0,00 (0,00) |
| T16 | 1,82 (1,67) | 1,67 (1,56) | 0,48 (0,00) | 0,00 (0,00) |
| T17 | 1,22 (0,00) | 1,67 (1,67) | 1,00 (0,00) | 0,50 (0,00) |
| T18 | 1,72 (1,50) | 1,78 (1,67) | 0,00 (0,00) | 0,44 (0,00) |
| T19 | 1,76 (1,71) | 1,57 (1,57) | 1,66 (1,57) | 1,62 (1,43) |
| T20 | 1,71 (1,56) | 1,74 (1,56) | 0,00 (0,00) | 0,00 (0,00) |
| PI01 | 1,66 (1,57) | 1,67 (1,57) | 1,66 (1,57) | 0,00 (0,00) |
| PI02 | 1,86 (1,86) | 1,76 (1,71) | 0,67 (0,00) | 0,52 (0,00) |
| PI03 | 1,81 (1,71) | 1,19 (0,00) | 0,00 (0,00) | 0,48 (0,00) |
