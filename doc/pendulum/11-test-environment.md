---
title: 11 — Environnement et projet de test
description: Banc de test, équipement, zone, instrumentation logicielle, protocoles détaillés des essais critiques et campagne de 25 heures.
tags:
  - test
  - banc
  - instrumentation
  - procedure
  - qualite
status: validated
version: "1.0"
owner: chef de projet
date: 2026-11-19
---
# 11 — Environnement et projet de test

Projet détaillé du banc de test : matériel, zone, instrumentation logicielle, protocoles des essais critiques, gestion des données et campagne. Il rend exécutable le [plan de test](./10-test-plan.md).

## 1. Architecture du banc

```mermaid
flowchart LR
  subgraph BANC["Zone de test"]
    ROB["Robot pendule"]
    CAL["Cales de blocage"]
    SOL["Sol dur plan"]
  end
  subgraph INSTR["Instrumentation"]
    ALIM["Alimentation de labo<br/>0-30 V / 5 A"]
    OSC["Oscilloscope<br/>2 voies 100 MHz"]
    DMM["Multimetre"]
    SONDE["Sonde de courant"]
    THERM["Thermometre IR"]
    BAL["Balance 0,1 g"]
  end
  PC["PC portable<br/>Python + terminal serie"]
  ROB <-->|USB ST-LINK<br/>VCP 115200| PC
  ALIM -->|12 V a la place de la batterie| ROB
  OSC -->|D3 D11 A0 A1| ROB
  SONDE --> ROB
  THERM --> ROB
  DMM --> ROB
  CAL --- ROB
  ROB --- SOL
```

## 2. Équipement nécessaire

| # | Élément | Spécification minimale | Rôle | Tests |
|---|---|---|---|---|
| B1 | PC portable | Port USB, Python 3.10+ | Acquisition, analyse, flashage | tous |
| B2 | Alimentation de labo | 0-30 V, 5 A, limitation de courant | Remplacer la batterie, tests progressifs | T-E-03, T-E-12 |
| B3 | Multimètre | 3 digits et demi, mode capacité | Tensions, continuité, polarité | T-E-03, T-E-04 T-E-12 |
| B4 | Oscilloscope | 2 voies, 100 MHz, déclenchement | PWM, fronts, niveaux, I2C | T-E-08, T-E-15 T-E-24 |
| B5 | Sonde de courant | Pince ou shunt 10 A | Courant moteur réel | T-E-09, T-F-15 |
| B6 | Thermomètre infrarouge | −20 à 200 °C, ± 2 °C | Points chauds | T-E-05 |
| B7 | Balance | 0,1 g, portée 5 kg | Masse, répartition | T-E-01 |
| B8 | Mètre ruban et niveau | — | Géométrie, planéité du sol | T-E-01 |
| B9 | Cale de blocage | Bois ou impression 3D, 2 pièces | Roues levées ou bloquées | T-E-08 à T-E-18 |
| B10 | Chronomètre / téléphone | Vidéo 60 i/s minimum | Mesure des temps de réponse | T-F-06, T-F-10 |
| B11 | Câble USB micro-B | Données, pas seulement charge | Flashage et télémétrie | tous |

Aucun instrument exotique : le banc est volontairement réalisable avec un établi standard. L'oscilloscope est le seul indispensable pour la partie exhaustive.

## 3. Zone de test

| Paramètre | Exigence |
|---|---|
| Surface | 2 m × 2 m dégagés, sol dur non glissant |
| Nature du sol | Carrelage ou parquet ; pas de moquette (déformation) |
| Planéité | Pente < 1 % (vérifiée au niveau à bulle) |
| Protection | Mousse ou couverture au-delà de 1,5 m pour amortir les chutes |
| Éclairage | Stable, sans variation brutale (évite les artefacts vidéo) |
| Température | 20 ± 5 °C, mesurée et notée à chaque session |
| Accès | Aucun obstacle dans le rayon d'action, opérateur debout |
| Sécurité | Arrêt d'urgence accessible, aucun doigt dans les roues pendant les essais |

## 4. Instrumentation logicielle

### 4.1 Mode test du firmware

Le firmware embarque un **mode TEST** de sept pages, accessible par B2 maintenu à la mise sous tension ou par la commande `selftest`. Il déroule un sous-système par page — IMU, encodeurs, moteurs, mesure de courant, batterie, télémètre ToF — puis un bilan.

L'écran, les boutons et l'UART n'ont pas de page : les tester demanderait d'utiliser ce qu'on teste. L'écran se prouve en lisant les pages, les boutons en s'en servant pour avancer, et l'UART est une interface de développement, pas un sous-système du robot.

Chaque page combine une **consigne manuelle** (« bougez le robot », « bloquez une roue ») et un **critère mesuré** : la page ne se contente pas d'afficher une valeur, elle indique si le stimulus a été vu. C'est ce qui rend le test unitaire possible sans instrument : l'opérateur agit, l'écran juge.

`B1` répond oui, `B2` non ; les deux passent à la page suivante. Le bilan vaut recette partielle : 8/8 envoie vers la calibration, sinon la machine part en FAULT avec le nombre d'échecs affiché.

| Commande | Usage |
|---|---|
| `selftest` | Rapport PASS/FAIL par interface |
| `stream on 100` | Flux binaire 100 Hz pour l'analyse |
| `stat` | Compteurs d'erreurs, dépassements de période, charge |
| `dump` | Valeurs courantes des gains et du zéro |
| `zero` | Recaler l'angle sur la position courante |

### 4.2 Scripts d'acquisition

> [!NOTE]
> Seuls `tools/analyze_deadzone.py`, `tools/analyze_deadzone2.py` et `tools/validate_ioc.py` existent aujourd'hui. Les trois scripts d'acquisition sont spécifiés ici et restent à écrire au moment de la campagne.

| Script | Rôle | Sortie |
|---|---|---|
| `tools/test_capture.py` | Lecture du port série, décodage des trames, écriture CSV | `capture_<test>_<date>.csv` |
| `tools/test_plot.py` | Tracé θ, θ̇, v, u, I dans le temps | PNG |
| `tools/test_report.py` | Comparaison aux critères du plan de test | Tableau de verdicts |
| `tools/analyze_deadzone*.py` | Ré-identification du modèle moteur | Statistiques |
| `tools/validate_ioc.py` | Non-régression de l'allocation des broches | Rapport |

Format CSV minimal : `ts_ms, theta_deg, theta_dot_dps, v_ms, u_l, u_r, i_l, i_r, vbat, mode, fault`.

### 4.3 Horodatage

Toute capture porte l'heure de début, la version du firmware, les gains actifs et la tension de batterie. Sans ces quatre champs, une capture n'est pas exploitable et n'est pas acceptée comme preuve.

## 5. Protocoles détaillés

### 5.1 T-F-03 — Identification du modèle moteur

Objectif : retrouver $K_v$ et la zone morte sur le robot réel, et comparer aux valeurs de la [campagne existante](./sources/campagne-zone-morte.md).

1. Robot sur cales, roues libres, télémétrie à 100 Hz.
2. Rampe de duty de 0 à 1 par pas de 0,01 toutes les 200 ms (100 s).
3. Repos de 10 s.
4. Rampe inverse de −1 à 0.
5. Balayage sinusoèdal 0,1 Hz pendant 30 s.
6. Tracer $v$ en fonction de $u$ ; extraire le point de décollage (zone morte) et la pente.

Critère : zone morte et $K_v$ à ± 10 % des valeurs de référence (0,28 et 1,60). Un écart plus grand invalide les gains de départ et impose un nouveau calcul.

### 5.2 T-F-05 — Équilibre statique

1. Placement au centre de la zone, robot vertical à la main.
2. Appui sur B1, bras retirés dès la première correction.
3. Chronomètre 60 s, enregistrement vidéo et télémétrie.
4. Mesurer $\max\lvert\theta\rvert$, le nombre de corrections et l'éventuelle dérive.
5. Répéter trois fois avec 2 min de repos.

Critère : 3/3 réussis, $\max\lvert\theta\rvert \le 2°$, aucun FAULT.

### 5.3 T-F-06 — Rejet de perturbation

La perturbation est appliquée **à la main** en s'aidant de la télémétrie : l'opérateur pousse latéralement jusqu'à lire 5° ± 0,5°, puis relâche.

1. Équilibre stable depuis au moins 10 s.
2. Pousser, lire θ, relâcher.
3. Mesurer le temps de retour à $\lvert\theta\rvert \le 2°$.
4. Répéter 5 fois, alterner les sens, 30 s entre chaque.

Critère : 5/5 retours en moins de 2 s, aucun FAULT, pas de chute.

### 5.4 T-E-05 — Thermique

1. Équilibre continu 15 min, température ambiante relevée.
2. Mesure au thermomètre IR toutes les 3 min : L298P, régulateur U9, moteurs.
3. Noter tout arrêt ou perte de couple.

Critère : aucun point > 80 °C. Entre 70 et 80 °C, ajouter un dissipateur ou limiter le duty. Un arrêt thermique est un échec bloquant.

### 5.5 T-A-01 — Gigue de la boucle

1. Le firmware enregistre le compteur de cycles libre entre deux tops TIM2 sur 10 000 périodes.
2. `stat` renvoie min, max, moyenne et écart-type.
3. Critère : moyenne 5 ms ± 1 %, max − min ≤ 200 µs, zéro dépassement de période.

### 5.6 T-E-14 — Résolution des encodeurs

1. Marque de référence sur la roue et sur le châssis.
2. Remise à zéro des compteurs par console.
3. Un tour exact à la main, retour à la marque.
4. Lire le compteur.

Critère : 1856 counts ± 1. Un écart multiple de 64 indique une erreur de décodage (fronts manqués).

## 6. Sécurité du banc

> [!WARNING]
> **Batterie Ni-MH** : ne jamais charger sans surveillance, ne jamais court-circuiter, ne jamais percer. Une batterie qui chauffe anormalement est immédiatement débranchée et isolée.

> [!CAUTION]
> **Moteurs bloqués** : un moteur bloqué sous 2 A chauffe en quelques secondes et peut dépasser 100 °C. Le test T-F-15 ne dure jamais plus de 5 s.

> [!CAUTION]
> **Roues en rotation** : aucun essai bras nus au-dessus du robot en mode BALANCE. Coupure systématique avant tout intervention.

Règles :

1. L'alimentation de labo est réglée en limitation de courant **avant** la mise sous tension.
2. Lors d'un premier essai, le robot est sur cales ou retenu par une laisse.
3. Le doigt reste sur l'interrupteur de la multiprise pendant tout essai nouveau.
4. Aucune modification de câblage sous tension.

## 7. Campagne de test

| Étape | Tests | Durée estimée | Dépend de |
|---|---|---|---|
| C0 Contrôles statiques | T-E-01 à T-E-04, T-E-07 | 2 h | Assemblage |
| C1 Mise sous tension progressive | T-E-12, T-E-08, T-E-15 T-E-16, T-E-17 | 3 h | C0 |
| C2 Mesures | T-E-09, T-E-13, T-E-14 T-E-18, T-E-24 | 3 h | C1 |
| C3 Dialogue et robustesse | T-E-19 à T-E-23 | 2 h | C2 |
| C4 Temps réel | T-A-01 à T-A-03 | 1 h | C3 |
| C5 Mise en service | T-F-01 à T-F-04 | 2 h | C4 |
| C6 Équilibre et mobilité | T-F-05 à T-F-09 | 4 h (itératif) | C5 |
| C7 Sécurité | T-F-10, T-F-11 T-F-15 à T-F-18, T-F-24 | 3 h | C6 |
| C8 Instrumentation et endurance | T-F-12 à T-F-14, T-F-19 à T-F-23 | 3 h | C7 |
| C9 Recette | Tous les _**Must**_ | 2 h | C8 |

Total : environ 25 h de banc, hors itérations de réglage. Les étapes C6 et C7 sont les plus itératives : prévoir deux à trois passages.

## 8. Données et livrables de test

```text
rapport_recette/
├── captures/
│   ├── capture_T-F-05_2026-11-20.csv
│   └── ...
├── figures/
│   └── T-F-05_theta.png
├── anomalies/
│   └── A-01.md
└── rapport_recette.md
```

Chaque anomalie reçoit sa fiche au format décrit dans [10-test-plan.md](./10-test-plan.md) §14. Le rapport de recette reprend la matrice de couverture et le verdict de chaque ligne.

## 9. Traçabilité des résultats

| Niveau | Preuve | Conservation |
|---|---|---|
| Interface | Relevé d'oscilloscope, capture de console | Capture d'écran datée |
| Fonctionnel | CSV, vidéo, photo | Dossier de campagne |
| Analyse | `stat`, histogramme de période | CSV + figure |
| Recette | Rapport signé | Dépôt du projet |

Un test sans preuve n'est pas validé : il est au mieux « non concluant ».

## 10. Références

- [index.md](./index.md) — point d'entrée du dossier
- [10-test-plan.md](./10-test-plan.md) — liste et critères des tests
- [03-boards-interfaces.md](./03-boards-interfaces.md) — câblage à vérifier
- [07-mb1292b-controller.md](./07-mb1292b-controller.md) — commandes de console et télémétrie
- [sources/campagne-zone-morte.md](./sources/campagne-zone-morte.md) — modèle moteur de référence
