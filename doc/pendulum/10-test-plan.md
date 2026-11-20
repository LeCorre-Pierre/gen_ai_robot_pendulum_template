---
title: 10 — Plan de test
description: "Stratégie en deux familles : 25 tests exhaustifs d'interface, 4 tests d'analyse temps réel et 26 tests fonctionnels, avec matrice de couverture."
tags:
  - test
  - verification
  - recette
  - qualite
  - validation
status: validated
version: "1.0"
owner: chef de projet
date: 2026-11-19
---
# 10 — Plan de test

Stratégie de vérification du robot pendule inverse, en deux familles complémentaires :

- **Tests exhaustifs (T-E, T-A)** — on vérifie *chaque interface, une par une*, avant même de faire rouler le robot. C'est l'inventaire systématique : une broche, un fil, un canal ADC, une interruption.
- **Tests fonctionnels (T-F)** — on vérifie *ce que le robot fait*, une fois le socle prouvé. Équilibre, rejet de perturbation, mobilité, sécurité.

Cet ordre n'est pas décoratif : **un test fonctionnel qui échoue sur un socle non vérifié ne prouve rien**. La procédure détaillée de chaque essai, le banc et les instruments sont dans [11-test-environment.md](./11-test-environment.md).

## 1. Stratégie

```mermaid
flowchart TD
  A["T-E : exhaustif<br/>24 tests d'interface"] --> B["T-A : analyse<br/>3 tests temps reel"]
  B --> C["T-F : fonctionnel<br/>24 tests de comportement"]
  C --> D["Recette"]
  A -.->|echec| X["Correctif materiel<br/>ou cablage"]
  C -.->|echec| Y["Correctif logiciel<br/>ou reglage"]
```

| Famille | Nombre | Objet | Prérequis |
|---|---|---|---|
| T-E | 25 | Énergie, puissance, mesure, dialogue, affichage, sécurité | Robot assemblé, non alimenté puis alimenté sur cales |
| T-A | 4 | Temps réel, charge et ordonnancement | T-E complet |
| T-F | 26 | Comportement du robot | T-A complet, zone de test dégagée |

## 2. Conventions

| Élément | Convention |
|---|---|
| Identifiant | `T-E-nn`, `T-A-nn`, `T-F-nn` |
| Statut | À faire / En cours / Réussi / Échoué / Bloqué |
| Sévérité d'une anomalie | Bloquant / Majeur / Mineur / Cosmétique |
| Preuve attendue | Relevé chiffré, capture d'écran, photo, ou journal de télémétrie |
| Environnement | Sol dur plan, 20 ± 5 °C, éclairage stable (voir [11](./11-test-environment.md)) |

Conditions d'entrée : firmware flashé, câblage conforme à [03](./03-boards-interfaces.md), outils du banc disponibles.
Conditions de sortie : tous les tests _**Must**_ réussis, aucun blocage ouvert, rapport de recette signé.

## 3. Tests exhaustifs — chaîne d'énergie

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-E-01 | Masse et encombrement | Peser le robot complet, mesurer hauteur et largeur | Masse ≤ 2,2 kg, hauteur ≤ 400 mm, largeur ≤ 230 mm | NFR-04, NFR-05 |
| T-E-02 | Centre de masse | Suspension bifilaire, mesure de la période d'oscillation | $L$ mesuré à ± 10 mm de l'hypothèse 254 mm, sinon recalcul des gains | AS-02 |
| T-E-03 | Contrôle avant alimentation | Inspection visuelle, ohmmètre entre +12 V et GND | Aucun court-circuit, aucune cosse libre | NFR-06 |
| T-E-04 | Continuité des harnais | Bip sur chaque fil H1 à H5, aux deux extrémités | 100 % des fils continus, aucune continuité entre fils voisins | FR-17 |
| T-E-07 | Configuration des cavaliers | Vérifier JP1, JP2, pont Vin Connect, JP3 | JP2 sur ARDUINO, pont Vin présent, JP3 ouvert | — |
| T-E-12 | Tensions d'alimentation | Multimètre sur 12 V, 5 V, 3,3 V, à vide puis en charge | 12 V = tension batterie ± 0,2 V · 5 V = 5,0 ± 0,25 V · 3,3 V = 3,3 ± 0,1 V | NFR-06 |
| T-E-10 | Autonomie | Décharge continue en équilibre, mesure du temps jusqu'à 10,5 V | ≥ 45 min | NFR-03 |
| T-E-11 | Robustesse horaire | 1 h de fonctionnement, compteur de reset et journal | Aucun reset, aucune anomalie bloquante | NFR-09 |

## 4. Tests exhaustifs — chaîne de puissance

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-E-08 | Niveaux logiques du shield | Oscilloscope sur D3, D11, D12, D13, D8, D9 | Niveau haut ≥ 3,0 V, niveau bas ≤ 0,3 V, fronts < 1 µs | CN-02 |
| T-E-15 | PWM | Oscilloscope sur sortie moteur, duty 10 à 90 % | Fréquence 20 kHz ± 2 %, linéarité ± 3 %, aucun temps mort anormal | FR-11 |
| T-E-16 | Table de vérité direction | Pour chaque canal : DIR 0/1 × PWM 0/1 × BRAKE 0/1 | Comportement conforme au tableau de [03](./03-boards-interfaces.md) §5 | FR-13 |
| T-E-17 | Frein | Roue lancée à la main, frein activé | Arrêt en moins de 0,5 s, couple résistant net | FR-06 |
| T-E-05 | Thermique | 15 min en équilibre, sonde sur le L298P et le régulateur U9 | Aucun point > 80 °C, pas de coupure thermique | RSK-01, RSK-02 |
| T-E-06 | Adhérence | Essai de traction sur le sol de test, mesure du glissement | Accélération possible ≥ 2 m/s² sans patinage | RSK-07 |

## 5. Tests exhaustifs — chaîne de mesure

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-E-13 | IMU | Lecture des registres d'identité, relevé 10 s au repos, rotation contrôlée | Identité correcte, bruit accéléromètre < 0,05 g RMS, gyroscope < 0,5 °/s RMS | FR-09 |
| T-E-14 | Encodeurs | Rotation manuelle d'un tour exact, comptage des fronts | 1856 counts ± 1 par tour, aucun front perdu à vitesse maximale | FR-04 |
| T-E-09 | Calibration du courant | Courant imposé de 0,5 / 1 / 1,5 A, relevé ADC | Erreur ≤ 5 % sur toute la plage, saturation à 2 A | FR-11 |
| T-E-18 | ADC tension batterie | Alimentation variable 10 à 14,5 V, relevé de la mesure | Erreur ≤ 0,15 V après calibration | FR-12 |
| T-E-24 | Niveaux 5 V encodeur | Oscilloscope sur les entrées avant et après diviseur | Niveau ≤ 3,6 V en entrée de MCU, fronts propres | RSK-05 |

## 6. Tests exhaustifs — dialogue et sécurité

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-E-19 | Liaison série | Envoi de 100 000 caractères, vérification de l'intégrité | 0 caractère perdu à 115 200 bauds, débit de trame ≥ 3 ko/s | FR-08 |
| T-E-20 | Boutons | 50 appuis sur B1 et B2, mesure des rebonds | Une seule détection par appui, latence < 20 ms | FR-06 |
| T-E-21 | OLED neutralisé | PWM actif à 100 %, observation de l'écran | Aucun scintillement, aucune consommation anormale | D-02 |
| T-E-22 | Paramètres en flash | Écriture, relecture, coupure pendant l'écriture, redémarrage | Paramètres relus identiques, défauts restaurés si CRC invalide | FR-10 |
| T-E-23 | Chien de garde | Blocage volontaire de la boucle rapide | Reset matériel en ≤ 500 ms, redémarrage en mode sûr | NFR-09 |
| T-E-25 | Écran OLED | Oscilloscope sur PA1/PA7/PH0 ; mise sous tension ; lecture en fonctionnement moteur | Bannière visible, horloge 8 MHz ± 5 %, aucune corruption quand les moteurs tournent | FR-19 |

## 7. Tests d'analyse temps réel (T-A)

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-A-01 | Gigue de la boucle | Compteur de cycles sur 10 000 périodes, export télémétrie | Période 5 ms ± 1 %, gigue ≤ 200 µs, 0 dépassement | NFR-01 |
| T-A-02 | Latence bout en bout | Deux GPIO togglés — front DRDY et écriture PWM — mesurés à l'oscilloscope sur 100 cycles | ≤ 1 ms entre l'échantillon et la mise à jour du rapport cyclique | NFR-02 |
| T-A-03 | Charge CPU | Mesure du temps d'inactivité sur 60 s | ≥ 70 % d'inactivité à 200 Hz | NFR-01 |
| T-A-04 | Gigue sous RTOS | Horodatage de 10 000 réveils de `ControlTask`, avec écran et télémétrie actifs | Réveil à 5 ms ± 200 µs, aucune priorité inversée, 0 dépassement | NFR-11 |

## 8. Tests fonctionnels — mise en service

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-F-01 | Orientation des axes | Incliner le robot de 10° vers l'avant, lire θ | Signe et amplitude corrects, erreur < 1° | FR-01 |
| T-F-02 | Sens des encodeurs | Pousser le robot vers l'avant à la main, lire les vitesses | Les deux roues comptent positivement vers l'avant | FR-04 |
| T-F-03 | Identification moteur | Rampe de duty 0 à 1, relevé de vitesse (protocole de la campagne existante) | $K_v$ et zone morte mesurés à ± 10 % des valeurs de référence | FR-13 |
| T-F-04 | Dérive du gyroscope | Repos 5 min, relevé de θ estimé | Dérive < 1° sur 5 min | FR-09 |

## 9. Tests fonctionnels — équilibre

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-F-05 | Équilibre statique | 3 essais de 60 s, robot libre, consigne nulle | 3/3 réussis, $\lvert\theta\rvert \le 2°$, aucun arrêt de sécurité | FR-01 |
| T-F-06 | Rejet de perturbation | 5 impulsions de 5° (impulseur calibré), 30 s entre chaque | Retour à $\lvert\theta\rvert \le 2°$ en < 2 s, aucun échec | FR-02 |
| T-F-07 | Maintien de position | 60 s à consigne nulle, mesure de $x$ par télémétrie | Dérive ≤ 0,5 m | FR-03 |
| T-F-23 | Endurance | 10 min d'équilibre continu avec perturbations légères | Aucune chute, aucune dérive thermique des gains | NFR-03 |

## 10. Tests fonctionnels — mobilité

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-F-08 | Avance et recul | Consignes 0,1 / 0,25 / 0,5 m/s, mesure de la vitesse réelle | Erreur ≤ 20 %, pas de chute, arrêt propre | FR-04 |
| T-F-09 | Rotation | Consigne de lacet ± 30 / ± 60 °/s, lecture du gyroscope Z | Erreur ≤ 25 %, équilibre conservé | FR-05 |

## 11. Tests fonctionnels — sécurité

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-F-10 | Arrêt d'urgence et démarrage sûr | Appui B1 en équilibre ; puis mise sous tension, attente sans armement | Moteurs coupés < 100 ms ; aucun mouvement avant armement | FR-06, FR-14 |
| T-F-11 | Détection de chute | Incliner à 35° à la main, puis laisser tomber | Passage en FAULT, frein serré, aucun redémarrage automatique | FR-07 |
| T-F-15 | Limitation de courant | Bloquer une roue pendant l'équilibre | Courant plafonné à 1,8 A, aucun arrêt brutal du firmware | FR-11 |
| T-F-16 | Surveillance batterie | Alimentation variable décroissante | Alerte à 10,5 V, coupure à 9,8 V, hystérésis respectée | FR-12 |
| T-F-17 | Compensation de zone morte | Consigne faible autour de zéro, observation de la vitesse | Aucune plage morte résiduelle en fonctionnement asservi | FR-13 |
| T-F-18 | Incohérence IMU / odométrie | Débrancher puis rebrancher l'IMU en fonctionnement | Détection en < 1 s, passage en FAULT | FR-15 |
| T-F-24 | Récupération après défaut | Provoquer un défaut, acquitter, réarmer | Retour en équilibre sans redémarrage complet | FR-14 |
| T-F-26 | Navigation par boutons | Parcourir toute la machine à états avec B1 et B2, y compris les appuis ignorés | Toutes les transitions conformes à [02-system.md](./02-system.md) §5, aucun état bloqué | FR-14 |

## 12. Tests fonctionnels — instrumentation

| ID | Test | Procédure | Critère d'acceptation | Exig. |
|---|---|---|---|---|
| T-F-12 | Télémétrie | Flux à 50 et 100 Hz pendant 60 s, contrôle du CRC | 0 trame corrompue, 0 perte au-delà de 1 %, cadence respectée | FR-08 |
| T-F-13 | Calibration au démarrage | Démarrage sur sol incliné de 3°, puis sur sol plat | Refus d'armer si immobilité non prouvée ; sinon biais < 0,5 °/s | FR-09 |
| T-F-14 | Paramétrage persistant | Modifier un gain, sauver, redémarrer | Gain conservé, comportement cohérent | FR-10 |
| T-F-19 | Enregistrement | Déclencher une capture de 30 s, l'exporter | 6 000 échantillons, aucun trou, horodatage cohérent | FR-16 |
| T-F-20 | Programmation SWD | Flashage sans démontage, vérification | Programmation et vérification réussies, robot opérationnel | FR-17 |
| T-F-21 | Version au démarrage | Lire la bannière au reset | Version et date correctes, identiques au binaire | FR-18 |
| T-F-22 | Validation croisée IMU | MPU-6050 à l'axe, comparaison des angles sur 60 s | Écart moyen < 2°, écart de crête < 5° hors transitoires | D-03 |
| T-F-25 | Affichage d'état | Comparer les cinq lignes de l'écran à la télémétrie pendant 10 min d'équilibre | Angle affiché à ± 0,5° près, mise à jour ≤ 200 ms, aucun gel | FR-19 |

## 13. Matrice de couverture

| Exigence | Tests |
|---|---|
| FR-01 | T-F-01, T-F-05, T-F-23 |
| FR-02 | T-F-06 |
| FR-03 | T-F-07 |
| FR-04 | T-F-02, T-F-08 |
| FR-05 | T-F-09 |
| FR-06 | T-E-17, T-E-20, T-F-10 |
| FR-07 | T-F-11 |
| FR-08 | T-E-19, T-F-12 |
| FR-09 | T-E-13, T-F-04, T-F-13 |
| FR-10 | T-E-22, T-F-14 |
| FR-11 | T-E-09, T-E-15, T-F-15 |
| FR-12 | T-E-18, T-F-16 |
| FR-13 | T-E-16, T-F-03, T-F-17 |
| FR-14 | T-F-10, T-F-24, T-F-26 |
| FR-15 | T-F-18 |
| FR-16 | T-F-19 |
| FR-17 | T-E-04, T-F-20 |
| FR-18 | T-F-21 |
| FR-19 | T-E-25, T-F-25 |
| NFR-01 | T-A-01, T-A-03 |
| NFR-02 | T-A-02 |
| NFR-03 | T-E-10, T-F-23 |
| NFR-04, NFR-05 | T-E-01 |
| NFR-06 | T-E-03, T-E-12 |
| NFR-09 | T-E-11, T-E-23 |

Aucune exigence _**Must**_ n'est sans test. Les exigences _**Should**_ et _**Could**_ non couvertes sont signalées dans le rapport de recette.

## 14. Gestion des anomalies

Chaque échec produit une fiche :

| Champ | Contenu |
|---|---|
| Identifiant | `A-nn` |
| Test source | `T-x-nn` |
| Symptôme | Ce qui a été observé, chiffré |
| Attendu | Le critère non atteint |
| Sévérité | Bloquant / Majeur / Mineur / Cosmétique |
| Cause racine | À remplir après analyse |
| Correctif | Modification et test de non-régression associé |
| Statut | Ouverte / Corrigée / Vérifiée / Fermée |

Une anomalie bloquante interdit la recette. Une anomalie majeure doit être corrigée ou acceptée explicitement avec justification.

## 15. Critères de recette

1. **100 %** des tests _**Must**_ réussis.
2. **Aucun** point chaud > 80 °C après 15 min.
3. **Trois** équilibres consécutifs de 60 s sur trois essais.
4. Toutes les anomalies bloquantes fermées.
5. Le dossier de câblage permet à un tiers de recâbler le robot sans aide (test de passation).

## 16. Références

- [index.md](./index.md) — point d'entrée du dossier
- [01-requirements.md](./01-requirements.md) — exigences et matrice de traçabilité
- [11-test-environment.md](./11-test-environment.md) — banc, instruments, protocoles détaillés
- [03-boards-interfaces.md](./03-boards-interfaces.md) — câblage de référence
- [07-mb1292b-controller.md](./07-mb1292b-controller.md) — architecture firmware
