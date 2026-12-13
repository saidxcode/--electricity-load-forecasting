# Prévision de la charge électrique et API

**Quel modèle prévoit le mieux la charge moyenne du lendemain ?** Sur les 365 jours de 2014, le modèle AR(9) obtient la plus faible erreur. Il réduit la MAE de 39,0 % par rapport à la reprise de la valeur observée sept jours plus tôt.

![Comparaison des prévisions et des erreurs en 2014](results.png)

| Méthode | MAE sur 2014 (MW) |
|---|---:|
| AR(9) | 2,505 |
| PAR hebdomadaire avec sélection génétique | 2,681 |
| Même jour de la semaine précédente | 4,106 |

[Mesures journalières](daily.csv) · [365 prévisions et observations](predictions.csv) · [Paramètres estimés](model.json)

## Données et attribution

Artur Trindade (2015), [ElectricityLoadDiagrams20112014](https://doi.org/10.24432/C58C86), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les données dérivées sont diffusées sous la même licence. Aucune donnée d’employeur.

La série représente un groupe de clients au Portugal, et non la demande nationale. Sur les 370 compteurs, on retient les 158 ayant enregistré une consommation positive au cours de janvier 2011. Ce choix, fixé avant le test, limite l’effet des arrivées tardives. Il ne garantit pas une activité constante par la suite.

Transformations effectuées dans [prepare.py](prepare.py) : contrôle des 140 256 quarts d’heure, affectation de chaque mesure à l’intervalle qui se termine à son horodatage, somme des puissances en kW puis moyenne des 96 intervalles par jour et conversion en MW. Les conventions de l’archive pour les changements d’heure sont conservées. Le fichier comporte 1 461 jours. La cible est une puissance moyenne, pas une énergie en MWh.

## Protocole

- Apprentissage de 2011 à 2013, soit 1 096 jours. Test chronologique sur 2014. Chaque prévision utilise les observations réelles jusqu’à la veille, sans réestimation. Il ne s’agit pas d’une prévision à horizon annuel.
- Même composante déterministe pour AR et PAR, ajustée uniquement sur l’apprentissage par moindres carrés : constante, tendance, jour de semaine et cycle annuel sinusoïdal. Les retards portent sur les résidus. Les deux ajustements excluent les 15 premiers jours.
- AR : minimisation du BIC sur les ordres de 1 à 15. PAR : sept régressions, chacune avec un masque binaire de 15 retards. Par jour, 48 individus, 12 élites, croisement uniforme, mutation de probabilité 1/15 par bit et 40 générations. Graine 73.
- Critère de sélection par régression : n log(SCR/n) + q log(n), avec q le nombre de retards libres. Les termes communs aux candidats sont omis. Le BIC guide le choix des retards, la MAE départage les modèles sur le test.
- Le PAR dispose de moins d’exemples par jour de semaine. Ce découpage peut augmenter la variance des estimations. Une seule année de test ne permet pas de généraliser ce classement. Les jours fériés et la météo ne sont pas modélisés.

## Reproduire avec Python 3.12

Depuis ce dossier, dans un environnement virtuel :

~~~sh
python -m pip install -r requirements.txt
python train.py
python check.py
python -m uvicorn api:app --host 127.0.0.1 --port 8000
~~~

Les paramètres fournis permettent aussi de démarrer directement après installation. Ouvrir [Swagger UI](http://127.0.0.1:8000/docs), ou exécuter dans un second terminal :

~~~sh
curl -X POST http://127.0.0.1:8000/forecast -H "Content-Type: application/json" --data-binary @example.json
~~~

Le champ target est la date prévue. history_mw contient les 15 moyennes consécutives précédentes, de la plus ancienne à la plus récente. Le service renvoie ar, par et weekly en MW. Vérifier l’ordre et la continuité des observations avant envoi. Les tests comparent les trois sorties aux prévisions hors échantillon pour les 365 dates et vérifient cinq requêtes invalides.

Pour reconstruire la série, télécharger [l’archive UCI](https://archive.ics.uci.edu/static/public/321/electricityloaddiagrams20112014.zip) puis lancer python prepare.py chemin/vers/archive.zip avant l’apprentissage. Pour régénérer la figure, installer matplotlib et lancer python chart.py.

Ce modèle historique est destiné à la démonstration locale. Avant un usage opérationnel, il faudrait réestimer les paramètres avec des mesures récentes et vérifier les erreurs sur plusieurs périodes.
