---
title: 01 — Exigences du projet
description: "Spécification de référence : 19 exigences fonctionnelles, 11 non fonctionnelles, contraintes, hypothèses, risques et matrice de traçabilité."
tags:
  - requirements
  - specification
  - pilotage
  - robot-pendule
status: validated
version: "1.1"
owner: chef de projet
date: 2026-11-19
---
# 01 — Exigences du projet

Spécification de référence du robot pendule inverse à deux roues. Chaque exigence est numérotée, priorisée et associée à un moyen de vérification ; la matrice de traçabilité en fin de document la relie au [plan de test](./10-test-plan.md).

> [!NOTE]
> **Statut du document :** version 1.0, validée pour la phase de prototypage. Les exigences marquées **_Must_** conditionnent la recette ; les **_Should_** et **_Could_** peuvent glisser sans invalider le jalon.

## 1. Objet et contexte

Construire un robot autonome à **deux roues coaxiales** qui se maintient en équilibre sur son unique axe de rotation, à la manière d'un pendule inverse, à partir du matériel déjà disponible (voir [composants](./sources/composants.md)).

Le projet est un projet **d'intégration** : aucun composant n'est conçu de zéro. La difficulté n'est donc pas électronique mais **système** — faire tenir ensemble une carte de développement, un shield de puissance, deux motoréducteurs et une batterie, puis produire une commande temps réel stable malgré des actionneurs médiocres.

Le contexte physique est celui d'un **système instable en boucle ouverte** : l'axe de gravité est au-dessus de l'axe des roues, le pôle instable se situe à $\omega_0 \approx 5{,}4\ \mathrm{rad/s}$ (voir [02-system.md](./02-system.md)). Sans asservissement, le robot tombe en moins d'une seconde.

## 2. Vision et cas d'usage

| Cas d'usage | Description | Exigences |
|---|---|---|
| UC-1 Équilibre | Le robot se tient debout, immobile, sur un sol plan | FR-01, FR-03, FR-09 |
| UC-2 Résistance | Il encaisse une poussée et revient à la verticale | FR-02 |
| UC-3 Déplacement | L'opérateur lui commande une vitesse d'avance | FR-04 |
| UC-4 Rotation | Il pivote sur place | FR-05 |
| UC-5 Sécurité | Il s'arrête proprement en cas de chute ou d'ordre d'arrêt | FR-06, FR-07, FR-14 |
| UC-6 Instrumentation | L'opérateur observe et règle le comportement en direct | FR-08, FR-10, FR-16 |

## 3. Périmètre

**Dans le périmètre**

- Le câblage complet entre la batterie, le shield, la carte MB1292B et les périphériques.
- Le firmware de commande temps réel sur le Cortex-M4.
- La chaîne d'instrumentation (télémétrie série, paramétrage).
- Le plan de test et l'environnement de test.

**Hors périmètre (v1)**

- La conception du châssis 3D (berceau batterie, plateaux) : fournie comme contrainte géométrique, pas comme livrable.
- La connectivité BLE : le matériel le permet, mais la v1 est filaire (voir décision D-06).
- Le dépannage autonome, la navigation, la cartographie.
- La certification électrique ou radio.

## 4. Parties prenantes

| Rôle | Attentes |
|---|---|
| Le constructeur (utilisateur unique) | Un robot qui tient debout, réglable et réparable |
| Le firmware | Des actionneurs et capteurs aux caractéristiques connues et documentées |
| La sécurité | Aucun risque de surchauffe, d'emballement ou de projection |

## 5. Exigences fonctionnelles

Priorités : _**Must**_ = recette bloquante, _**Should**_ = attendu, _**Could**_ = optionnel. Vérification : **T** test, **D** démonstration, **A** analyse, **I** inspection.

| ID | Exigence | Critère d'acceptation | Prio | Vérif |
|---|---|---|---|---|
| FR-01 | Maintenir l'équilibre statique | $\lvert\theta\rvert \le 2°$ pendant 60 s sans appui, sur sol plan | Must | T-F-05 |
| FR-02 | Rejeter une perturbation | Retour à $\lvert\theta\rvert \le 2°$ en moins de 2 s après une impulsion de 5° | Must | T-F-06 |
| FR-03 | Tenir sa position | Dérive $\le 0{,}5$ m sur 60 s à consigne nulle | Must | T-F-07 |
| FR-04 | Avancer et reculer | Vitesse commandée 0 à 0,5 m/s, erreur $\le 20%$, sans chute | Should | T-F-08 |
| FR-05 | Pivoter sur place | $\pm 60°$/s à consigne, sans perte d'équilibre | Could | T-F-09 |
| FR-06 | Arrêt d'urgence | Moteurs coupés et frein serré en $\le 100$ ms après appui sur B1 | Must | T-F-10 |
| FR-07 | Détecter la chute | $\lvert\theta\rvert > 30°$ pendant 200 ms → mode FAULT, frein serré | Must | T-F-11 |
| FR-08 | Télémétrie | Trames à 50 Hz minimum sur USART1, format documenté | Must | T-F-12 |
| FR-09 | Calibrer l'IMU au démarrage | Biais gyroscopique mesuré sur 2 s, robot immobile, avant tout armement | Must | T-F-13 |
| FR-10 | Paramétrer sans recompiler | Gains modifiables par console, persistés en flash, rechargés au boot | Should | T-F-14 |
| FR-11 | Limiter le courant moteur | Courant par canal plafonné à 1,8 A par action logicielle | Must | T-F-15 |
| FR-12 | Surveiller la batterie | Alerte à 10,5 V, coupure à 9,8 V, hysteresis 0,2 V | Must | T-F-16 |
| FR-13 | Compenser la zone morte | Aucune commande maintenue entre 0 et 0,28 de duty sans mouvement attendu | Must | T-F-17 |
| FR-14 | Démarrage sûr | Moteurs inertes et frein serré tant que l'armement n'est pas demandé | Must | T-F-10 |
| FR-15 | Détecter une incohérence | Écart angle IMU / odométrie > seuil pendant 1 s → FAULT | Should | T-F-18 |
| FR-16 | Enregistrer une séquence | Tampon de 30 s à 200 Hz (θ, θ̇, v, u, I), exportable par console | Should | T-F-19 |
| FR-17 | Programmer le firmware | Flashage par SWD via le ST-LINK intégré, sans démontage | Must | T-F-20 |
| FR-18 | Identifier la version | Version et date de build affichées au démarrage | Must | T-F-21 |
| FR-19 | Afficher l'état sur l'écran | Écran OLED rafraîchi à ≥ 5 Hz : mode, angle, vitesse, tension, code défaut | Must | T-F-25 |

## 6. Exigences non fonctionnelles

| ID | Exigence | Cible | Vérif |
|---|---|---|---|
| NFR-01 | Période de commande | 200 Hz ± 1 %, gigue $\le 200\ \mu$s, aucun dépassement de période | T-A-01 |
| NFR-02 | Latence capteur → action | $\le 1$ ms de bout en bout, boucle déclenchée par la donnée prête | T-A-02 |
| NFR-03 | Autonomie | $\ge 45$ min en équilibre continu | T-E-10 |
| NFR-04 | Masse | $\le 2{,}2$ kg robot complet | T-E-01 |
| NFR-05 | Encombrement | $\le 400$ mm de haut, $\le 230$ mm de large | T-E-02 |
| NFR-06 | Sécurité électrique | Aucune tension $> 15$ V accessible, fusible sur la ligne batterie | T-E-03 |
| NFR-07 | Maintenabilité | Modules découplés, une responsabilité par fichier | I |
| NFR-08 | Reproductibilité | Chaîne d'outils épinglée, build documenté | I |
| NFR-09 | Robustesse | Chien de garde actif, pas de reset intempestif sur 1 h | T-E-11 |
| NFR-10 | Traçabilité | 100 % des exigences _**Must**_ couvertes par un test | I |
| NFR-11 | Déterminisme sous RTOS | Aucune tâche de priorité inférieure ne peut retarder `ControlTask` ; gigue de réveil ≤ 200 µs | T-A-04 |

## 7. Contraintes

| ID | Contrainte | Conséquence |
|---|---|---|
| CN-01 | Le calculateur est la carte MB1292B (STM32WB5MMG) | Brochage et ressources imposés, voir [04](./04-stm32wb5m-pins-allocations.txt) |
| CN-02 | La puissance passe par le Motor Shield R3 (L298P) | 2 A par canal, chute de 1,8 à 3 V |
| CN-03 | Aucune carte électronique supplémentaire en v1 (hors composants passifs) | Pas de driver externe, pas de régulateur additionnel |
| CN-04 | Le shield n'est pas embroché : il est relié par une nappe de 11 fils | Le connecteur Arduino reste libre, l'écran OLED est conservé, voir [03](./03-boards-interfaces.md) |
| CN-05 | L'énergie vient de la batterie Ni-MH 12 V fournie | Pas d'alimentation secteur en fonctionnement |
| CN-06 | Structure en 4 tiges M4, entraxe 200 mm, hauteur 350 mm | Géométrie imposée au châssis à concevoir |
| CN-07 | Le robot doit rester réparable à la main | Connecteurs, pas de soudure définitive sur les cartes |

## 8. Hypothèses

Ces valeurs alimentent les calculs de [02-system.md](./02-system.md) et devront être remplacées par des mesures (voir tests T-E-01 pour la masse et T-E-02 pour le centre de masse).

| ID | Hypothèse | Valeur | Impact si fausse |
|---|---|---|---|
| AS-01 | Masse totale | 1,75 kg | Recalcul des gains |
| AS-02 | Hauteur du centre de masse | 254 mm au-dessus de l'axe | Recalcul de $\omega_0$ |
| AS-03 | Coefficient de frottement roue/sol | 0,7 | Limite d'accélération |
| AS-04 | E/S du MCU tolérantes 5 V | oui, à vérifier | Diviseurs de tension à ajouter |
| AS-05 | Batterie chargée | 14,4 V max, 12 V nominal | Dissipation du régulateur |
| AS-06 | Sol d'essai | dur, plan, non glissant, pente < 1 % | Comportement de la boucle |
| AS-07 | Température ambiante | 15 à 30 °C | Limite thermique du L298P |
| AS-08 | Pas de BLE en v1 | oui | Télémétrie filaire seulement |

## 9. Risques

| ID | Risque | Prob. | Impact | Mitigation |
|---|---|---|---|---|
| RSK-01 | Le L298P (2 A) ne peut pas fournir le courant de blocage (5 A) | Haute | Élevé | Limitation logicielle à 1,8 A, rampe de consigne, test thermique T-E-05 |
| RSK-02 | Batterie chargée à 14,4 V > plage 12 V de la carte | Haute | Moyen | Surveillance de tension, PWM limité, mesure de température, alerte |
| RSK-03 | Zone morte à 0,28 : perte d'autorité autour de zéro | Certaine | Élevé | Compensation feedforward, mode frein au repos, gains par roue |
| RSK-04 | Erreur de câblage de la nappe H2 (les noms de broches diffèrent) | Moyenne | Élevé | Repérage par fonction, tableau de correspondance 03 §4, contrôle de continuité T-E-04 |
| RSK-05 | Sorties encodeur à 5 V sur des E/S 3,3 V | Moyenne | Élevé | Vérifier AS-04, sinon diviseur 2,2 k / 3,3 k |
| RSK-06 | Pas de 3,3 V sur le connecteur STMod+ | Certaine | Faible | MPU-6050 non utilisé (D-03) |
| RSK-07 | Roues étroites (10 mm) : faible adhérence | Moyenne | Moyen | Essai de traction T-E-06, limite d'accélération |
| RSK-08 | Le châssis n'existe pas encore | Certaine | Moyen | Contraintes géométriques figées ici, prototypage sur plaque |
| RSK-09 | Encodeurs décodés en logiciel : charge CPU | Faible | Moyen | ISR minimal, mesure de charge T-A-03 |
| RSK-10 | Couple insuffisant pour un centre de masse trop haut | Moyenne | Élevé | Mesure de masse et de hauteur, repositionnement batterie |

## 10. Critères de succès

Le prototype est accepté lorsque :

1. Il tient l'équilibre 60 s sans intervention (FR-01), trois essais consécutifs sur trois.
2. Il survit à cinq poussées de 5° consécutives sans chuter (FR-02).
3. Tous les tests _**Must**_ du [plan de test](./10-test-plan.md) sont au vert.
4. Aucun composant ne dépasse 80 °C après 15 min de fonctionnement (T-E-05).
5. Le dossier de câblage permet à un tiers de recâbler le robot sans schéma supplémentaire.

## 11. Matrice de traçabilité

| Exigence | Test(s) |
|---|---|
| FR-01 | T-F-05 |
| FR-02 | T-F-06 |
| FR-03 | T-F-07 |
| FR-04 | T-F-08 |
| FR-05 | T-F-09 |
| FR-06, FR-14 | T-F-10 |
| FR-07 | T-F-11 |
| FR-08 | T-F-12 |
| FR-09 | T-F-13 |
| FR-10 | T-F-14 |
| FR-11 | T-F-15 |
| FR-12 | T-F-16 |
| FR-13 | T-F-17 |
| FR-15 | T-F-18 |
| FR-16 | T-F-19 |
| FR-17 | T-F-20 |
| FR-18 | T-F-21 |
| FR-19 | T-E-25, T-F-25 |
| NFR-01, NFR-02 | T-A-01, T-A-02 |
| NFR-03 | T-E-10 |
| NFR-04, NFR-05 | T-E-01, T-E-02 |
| NFR-06 | T-E-03 |
| NFR-09 | T-E-11 |
| NFR-11 | T-A-04 |

La liste complète et la procédure de chaque test sont dans [10-test-plan.md](./10-test-plan.md) et [11-test-environment.md](./11-test-environment.md).

## 12. Questions ouvertes

| # | Question | Échéance |
|---|---|---|
| Q-1 | Quelle est la masse réelle et la hauteur du centre de masse ? | Avant T-F-05 |
| Q-2 | Les E/S utilisées sont-elles tolérantes 5 V ? | Avant câblage encodeurs |
| Q-3 | Faut-il un fusible ? De quel calibre ? | Avant première mise sous tension |
| Q-4 | Le châssis définitif sera-t-il assez rigide ? | Avant T-F-05 |
| Q-5 | Ajoute-t-on une LED de statut externe sur PC1 (CN5-20) ? | Avant intégration finale |

## 13. Références

- [index.md](./index.md) — point d'entrée du dossier
- [02-system.md](./02-system.md) — vue système et dimensionnement
- [03-boards-interfaces.md](./03-boards-interfaces.md) — liste des interconnexions
- [10-test-plan.md](./10-test-plan.md) — plan de test
- [sources/um2825-mb1292b.md](./sources/um2825-mb1292b.md) — carte MB1292B
- [sources/composants.md](./sources/composants.md) — fiches pièces
- [sources/campagne-zone-morte.md](./sources/campagne-zone-morte.md) — mesures moteur
