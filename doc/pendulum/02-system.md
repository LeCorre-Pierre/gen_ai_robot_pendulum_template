---
title: 02 — Vue système
description: "Vue haut niveau : contexte, fonctions, modes, loi de commande, budgets de puissance et de temps, décisions d'architecture."
tags:
  - systeme
  - architecture
  - commande
  - budget
  - robot-pendule
status: validated
version: "1.0"
owner: chef de projet
date: 2026-11-19
---
# 02 — Vue système

Description haut niveau du robot : ce qu'il fait, comment les fonctions se répartissent, quels flux le traversent et quels budgets il doit respecter.

> [!NOTE]
> Les périphériques cités ici sont ceux de l'allocation v3 : encodeurs matériels sur TIM1 et TIM2, PWM sur TIM16 et LPTIM1, réveil de la tâche de commande par LPTIM2, base de temps du HAL sur TIM17. Voir [08-pin-allocation.md](./08-pin-allocation.md). Les détails de câblage sont dans [03-boards-interfaces.md](./03-boards-interfaces.md), le logiciel dans [07-mb1292b-controller.md](./07-mb1292b-controller.md).

## 1. Le système en une image

```mermaid
flowchart LR
  OP["Opérateur<br/>console série + boutons"]
  subgraph ROBOT["Robot pendule inverse"]
    MCU["MB1292B<br/>STM32WB5MMG"]
    SH["Motor Shield R3<br/>L298P"]
    ML["Moteur gauche<br/>+ encodeur"]
    MR["Moteur droit<br/>+ encodeur"]
    IMU["IMU ISM330DHCX<br/>(sur carte)"]
    LCD["Ecran OLED<br/>128x64 SPI1"]
    BAT["Batterie Ni-MH<br/>12 V 3800 mAh"]
  end
  SOL[("Sol")]
  OP -->|USB VCP 115200| MCU
  OP -->|boutons B1 B2| MCU
  BAT -->|12 V| SH
  BAT -->|12 V via VIN| MCU
  MCU -->|PWM + DIR + BRAKE via nappe H2| SH
  MCU -->|SPI1 8 MHz| LCD
  SH -->|puissance| ML
  SH -->|puissance| MR
  ML -->|encodeur A/B| MCU
  MR -->|encodeur A/B| MCU
  SH -->|courant 1,65 V/A| MCU
  IMU -->|I2C3| MCU
  ML -->|adhérence| SOL
  MR -->|adhérence| SOL
```

Le robot est un **système à deux actionneurs indépendants** qui doit stabiliser un degré de liberté instable (le tangage) tout en régulant deux degrés de liberté neutres (avance et lacet).

## 2. Décomposition fonctionnelle

| Fonction | Rôle | Support |
|---|---|---|
| F1 Acquérir l'attitude | Angle et vitesse angulaire de tangage | IMU I2C3, 200 Hz |
| F2 Acquérir l'odométrie | Position et vitesse des roues | Encodeurs EXTI, 200 Hz |
| F3 Estimer l'état | Fusion IMU + odométrie | Filtre complémentaire |
| F4 Commander | Loi de commande en cascade | LPTIM2, 200 Hz, tâche prioritaire |
| F5 Actionner | PWM, sens, frein, limitation de courant | TIM1, TIM17, GPIO, ADC |
| F6 Superviser | Tension, courant, température, chien de garde | ADC, IWDG |
| F7 Dialoguer | Télémétrie et paramétrage | USART1 |
| F8 Sécuriser | Arrêt d'urgence, détection de chute | Boutons, EXTI |
| F9 Alimenter | 12 V → 5 V → 3,3 V, distribution | Batterie, U9 de la carte |
| F10 Afficher | Mode, angle, vitesse, tension, défaut | OLED SPI1, 10 Hz |

## 3. Chaîne d'asservissement

```mermaid
flowchart LR
  IMU["IMU<br/>a, w"] --> EST["Estimateur<br/>filtre complémentaire"]
  ENC["Encodeurs<br/>counts"] --> ODO["Odométrie<br/>v, x"]
  ODO --> EST
  EST --> CTRL["Commande en cascade<br/>200 Hz"]
  CONS["Consigne<br/>v_ref, wz_ref"] --> CTRL
  CTRL --> MIX["Mixage<br/>differentiel"]
  MIX --> DRV["L298P<br/>PWM DIR BRAKE"]
  DRV --> MOT["Moteurs"]
  MOT --> ENC
  MOT --> ROB["Châssis"]
  ROB --> IMU
  DRV --> CS["Mesure de courant"] --> CTRL
```

La boucle est **fermée sur deux grandeurs différentes** : l'attitude (rapide, sans dérive mais bruitée) et l'odométrie (lente, précise mais dérivante). L'estimateur fusionne les deux.

## 4. Architecture physique

Le shield n'est **pas** embroché sous la carte : il est posé à côté et relié par la nappe H2 (11 fils). Les deux cartes gardent leurs propres trous de fixation, ce qui simplifie aussi la mécanique du plateau.

| Étage | Altitude | Contenu | Masse estimée |
|---|---|---|---|
| Berceau batterie | 300 mm | Batterie Ni-MH, axe parallèle aux roues | 0,70 kg |
| Plateau électronique | 220 mm | MB1292B + Motor Shield empilés | 0,25 kg |
| Pont moteurs | 100 mm | 2 motoréducteurs 37D, axe commun | 0,40 kg |
| Roues | 0 mm | 2 roues Ø 90 mm, entraxe 200 mm | 0,10 kg |
| Ossature | — | 4 tiges M4, 350 mm de haut | 0,30 kg |

**Masse totale estimée : 1,75 kg** (AS-01), **centre de masse à 254 mm** au-dessus de l'axe (AS-02).

La batterie est en haut **volontairement** : un centre de masse haut ralentit la dynamique du pendule ($\omega_0 = \sqrt{g/L}$) et laisse plus de temps au calculateur. Le coût est un couple plus élevé à fournir, encore admissible avec 2 × 0,784 N·m.

## 5. Modes de fonctionnement

```mermaid
stateDiagram-v2
  [*] --> INIT
  INIT --> TEST: B2 maintenu a la mise sous tension
  INIT --> CALIB: horloges et peripheriques prets
  TEST --> CALIB: tout OK
  TEST --> FAULT: au moins un KO
  CALIB --> IDLE: biais gyro mesure
  IDLE --> BALANCE: appui B1
  BALANCE --> IDLE: appui B1 (arret immediat)
  IDLE --> CALIB: appui B2
  BALANCE --> FAULT: chute ou survitesse
  IDLE --> FAULT: tension basse
  FAULT --> IDLE: acquittement B2
  FAULT --> [*]: coupure alimentation
```

| Mode | Moteurs | Frein | Condition de sortie |
|---|---|---|---|
| INIT | inactifs | serré | initialisation terminée |
| TEST | inactifs | serré | 7 pages, B1 = oui / B2 = non ; bilan vers CALIB si 6/6, sinon FAULT |
| CALIB | inactifs | serré | 2 s d'immobilité mesurée |
| IDLE | inactifs | serré | appui B1 (armement) ou B2 (calibration) |
| BALANCE | asservis | relâché | appui B1 (arrêt), chute, surintensité |
| FAULT | coupés | serré | acquittement B2 + conditions normales |

L'état par défaut après reset est **IDLE, frein serré** : le robot ne peut pas partir tout seul (FR-14).

## 6. La commande

### 6.1 Modèle et instabilité

En linéarisant autour de la verticale, avec $\theta$ l'angle de tangage, $x$ la position, $M$ la masse roulante et $m$ la masse du corps haut placée à $L$ :

$$
\begin{bmatrix} \ddot{\theta} \\ \ddot{x} \end{bmatrix} =
\begin{bmatrix} 29{,}02\,\theta - 1{,}69\,F \\ -5{,}27\,\theta + 0{,}88\,F \end{bmatrix}
$$

Les pôles en boucle ouverte sont $\pm 5{,}39\ \mathrm{rad/s}$ : **un pôle instable réel**, plus deux intégrateurs. Le système est commandable (rang 4 sur 4).

Un placement de pôles donne les gains de retour d'état (en force, N). Les pôles en boucle fermée effectivement obtenus sont **−10,3 ± 2,8j** et **−2,3 ± 1,6j** :

| Gain | $K_\theta$ | $K_\omega$ | $K_x$ | $K_{\dot x}$ |
|---|---|---|---|---|
| Valeur | −144,8 | −31,4 | −46,1 | −35,5 |

### 6.2 Loi implémentée

Le firmware n'applique pas un couple mais une **consigne de vitesse** aux roues. La loi est une cascade :

$$
a_{cmd} = K_\theta\,\theta + K_\omega\,\dot\theta + K_x\,x + K_{\dot x}\,\dot x
$$

$$
v_{set} \mathrel{+}= a_{cmd}\,\Delta t \quad\text{(borné à } \pm 1{,}2\ \mathrm{m/s})
$$

$$
u = \underbrace{\frac{v_{set}}{K_v}}_{\text{feedforward}} + \underbrace{u_{dz}\,\mathrm{sign}(v_{set})}_{\text{zone morte}} + \underbrace{K_{p,v}\,(v_{set} - v)}_{\text{correction}}
$$

avec $K_v = 1{,}60\ \mathrm{(m/s)/duty}$ et $u_{dz} = 0{,}28$ identifiés sur banc (voir [campagne de mesure](./sources/campagne-zone-morte.md)).

Une **bande morte** s'ajoute sur $v_{set}$ : en dessous de $0{,}02\ \mathrm{m/s}$, la commande est forcée à zéro. Sans elle, $\mathrm{sign}(v_{set})$ bascule à chaque période et le duty RMS monte à 0,49 pour la même performance ; avec elle, il tombe à 0,11.

| Gain | Valeur de départ | Justification |
|---|---|---|
| $K_\theta$ (m/s²/rad) | 82,7 | retour d'état du modèle nominal |
| $K_\omega$ (m/s²/(rad/s)) | 18,0 | idem |
| $K_x$ (m/s²/m) | 26,4 | retour d'état, $46{,}13 / 1{,}75$ |
| $K_{\dot x}$ (m/s²/(m/s)) | 20,3 | retour d'état, $35{,}46 / 1{,}75$ |
| $K_{p,v}$ (duty/(m/s)) | 3,0 | rend la boucle vitesse ~5× plus rapide que l'équilibre |
| $K_{yaw}$ (duty/(rad/s)) | 0,4 | différentiel sur le gyroscope Z |

> [!NOTE]
> **Ces gains ont été validés en simulation** (modèle non linéaire complet : courant, contre-électromotrice, blocage statique, quantification d'encodeur, bruit gyro, retard). Avec une perturbation de 4 N·m pendant 20 ms — un écart de 6,4° — le robot se rétablit en 1,1 s avec 0,3 % de saturation. Une simulation antérieure, avec $K_{\dot x}$ de signe inverse, faisait tomber le robot dans tous les cas : le signe du terme de vitesse est le point le plus fragile de cette loi.
>
> La simulation a aussi établi que **5 ms de latence font tomber le robot** et que le seuil est à 3 ms, alors que la chaîne actuelle est à 1,65 ms. C'est la justification chiffrée du travail sur la latence (§7.2). Reste à confirmer sur le robot par T-F-03 et T-F-05.

### 6.3 Estimateur d'attitude

Filtre complémentaire à 200 Hz, avec $\tau = 1{,}5$ s :

$$
\alpha = \frac{\tau}{\tau + \Delta t}, \qquad
\hat\theta_k = \alpha\,(\hat\theta_{k-1} + \omega_y \Delta t) + (1-\alpha)\,\operatorname{atan2}(a_x, a_z)
$$

Choix de $\tau$ : assez grand pour ignorer les accélérations parasites de la translation, assez petit pour corriger la dérive du gyroscope en quelques secondes.

## 7. Budgets

### 7.1 Budget de puissance

| Poste | Courant (5 V) | Puissance |
|---|---|---|
| Module + capteurs (3,3 V) | 30 mA | 0,10 W |
| Écran OLED (3,3 V, pompe de charge) | 20 mA | 0,07 W |
| Logique du shield | 20 mA | 0,10 W |
| Encodeurs (2 × 10 mA) | 20 mA | 0,10 W |
| Moteurs au repos équilibré (2 × 0,4 A à 11 V) | — | 8,8 W |
| Pertes L298P (≈ 2 V × 0,8 A) | — | 1,6 W |
| **Total moyen** | | **≈ 11 W** |
| **Pointe (2 × 2 A)** | | **≈ 48 W** |

Énergie utile de la batterie : $12\ \mathrm{V} \times 3{,}8\ \mathrm{Ah} \times 0{,}8 \approx 36{,}5\ \mathrm{Wh}$, soit **environ 3 h théoriques** et **2 h réalistes**. L'exigence de 45 min (NFR-03) est largement couverte.

Dissipation du régulateur linéaire U9 de la carte : $(12 - 5) \times 0{,}07 \approx 0{,}49$ W à 12 V, **0,66 W à 14,4 V**. Acceptable mais chaud : voir RSK-02.

### 7.2 Budget de latence

La latence qui compte n'est pas la durée de calcul, c'est le délai entre l'instant où le robot bouge et l'instant où la commande change.

**Chaîne actuelle** (boucle à 200 Hz, IMU à 416 Hz) :

| Terme | Contribution |
|---|---|
| Âge de l'échantillon IMU (ODR 416 Hz) | 1,2 ms en moyenne |
| Lecture I2C 12 octets à 400 kHz | 0,35 ms |
| Calcul de la commande | 0,05 ms |
| Écriture PWM + période 20 kHz | 0,05 ms |
| **Chemin de l'angle** | **≈ 1,65 ms** |
| Fenêtre de mesure de la vitesse (2 compteurs sur 5 ms) | **2,5 ms** |

Le terme dominant n'est pas celui qu'on croit : ce n'est pas le capteur, c'est **la différenciation des encodeurs**. Sur 5 ms, la vitesse est la moyenne de la fenêtre, donc disponible avec 2,5 ms de retard.

**Chaîne cible** (boucle déclenchée par la donnée prête, IMU à 1,66 kHz) :

| Terme | Contribution |
|---|---|
| Attente de la donnée prête (EXTI PD2) | ~0, réveil sur front |
| Lecture I2C 6 octets du gyroscope, DMA | 0,18 ms |
| Calcul | 0,03 ms |
| Écriture PWM | 0,05 ms |
| **Chemin de l'angle** | **≈ 0,26 ms** |
| Fenêtre de vitesse adaptative | 2 à 10 ms selon la vitesse |

**La vitesse ne peut pas descendre à 1 ms — et c'est une contrainte physique.** Avec 1 856 counts/tour et une roue de 282,7 mm, un count vaut **0,152 m/s par milliseconde de fenêtre**. Sur 1 ms, la résolution est de 0,15 m/s : inutilisable. Il faut 5 à 10 ms pour une vitesse exploitable.

La fenêtre doit donc être **adaptative** : 2 ms à pleine vitesse (assez de counts), 10 ms à basse vitesse. On ne gagne pas de latence sur ce chemin, et ce n'est pas grave : la vitesse ne sert qu'à l'amortissement, dont la constante de temps est de 160 ms.

**Le gain réel porte donc sur le chemin de l'angle, pas sur celui de la vitesse.** À 8 rad/s, 1,65 ms coûtent 0,8° de phase ; 0,26 ms en coûtent 0,1°. C'est modeste pour la stabilité, mais ça compte pour la **réjection de perturbation** (la réponse démarre 1,4 ms plus tôt) et ça permet de rallier la boucle d'attitude si les gains sont revus à la hausse.

**Moyens, par ordre de rendement** :

1. Boucle déclenchée par le front DRDY de l'IMU (PD2) au lieu d'un timer : supprime la quantification de 5 ms.
2. ODR porté à 1,66 kHz, lecture du seul gyroscope (6 octets) par DMA.
3. Accéléromètre lu à 200 Hz seulement, dans la tâche lente : il ne sert qu'à corriger la dérive.
4. Fenêtre de vitesse adaptative 2–10 ms, pas de gain de latence mais pas de perte de résolution.
5. PWM maintenu à 20 kHz : 50 µs de quantification, négligeable.

Coût : environ 5 % de CPU avec DMA, 15 % sans. LPTIM2 reste à 200 Hz pour la tâche lente et le chien de garde.

> [!NOTE]
> Cette réduction ne remplace pas le travail sur les deux vrais risques de l'algorithme : la **saturation du gain d'angle à 4,8°** et la **bande morte manquante** dans la compensation de zone morte. La latence améliorait la marge ; elle ne crée pas celle qui manque.

### 7.3 Charge CPU des encodeurs

Aucune. TIM1 et TIM2 comptent en matériel : les deux compteurs sont lus une fois par période de 5 ms, soit deux accès registre. C'est le gain principal de la révision 3 par rapport au décodage logiciel de la v2, qui coûtait 15 100 interruptions par seconde.

### 7.4 Budget mémoire

| Ressource | Disponible | Cible |
|---|---|---|
| Flash | 1 Mo (dont zone réservée pile radio) | < 200 Ko applicatif |
| RAM CM4 | 196 Ko | ≈ 9 Ko de piles + 2 Ko de files |
| CPU | 64 MHz | ≈ 10 % en régime nominal, 6 tâches |

Le détail des tâches et leur justification sont dans [07-mb1292b-controller.md](./07-mb1292b-controller.md) §3 : une tâche par contrainte de temps, pas une tâche par capteur.

## 8. Décisions d'architecture

| ID | Décision | Justification | Conséquence |
|---|---|---|---|
| D-01 | Le shield est câblé en nappe, pas embroché | Libère PA1, PA7 et PB4 pour le bus SPI1 de l'écran | Nappe de 11 fils, repérage par fonction obligatoire |
| D-02 | L'écran OLED est conservé | Besoin d'un état local lisible sans PC (mode, angle, défaut) | SPI1 à 8 MHz, rafraîchi par la tâche de fond, jamais dans la boucle |
| D-03 | IMU principale = ISM330DHCX embarquée, pas le MPU-6050 | Déjà câblée, meilleure spécification, pas besoin de 3,3 V sur CN5 | MPU-6050 réservé à la validation croisée en test |
| D-04 | Encodeurs sur le connecteur STMod+ (CN5) | Le connecteur Arduino est entièrement occupé par le shield | Décodage quadratique logiciel (aucun timer encodeur disponible) |
| D-05 | PWM sur TIM16_CH1 (PE0) et LPTIM1_OUT (PC1), 20 kHz | TIM1 et TIM2 sont monopolisés par les encodeurs matériels | Deux périphériques distincts, non synchrones, sans conséquence |
| D-06 | Pas de BLE en v1 | Le filaire suffit à régler et instrumenter | Le matériel reste capable de BLE pour une v2 |
| D-07 | Boucle à 200 Hz réveillée par LPTIM2 | 200 Hz ≫ 10 × la dynamique du pendule (1 Hz) | Marge de phase confortable |
| D-08 | Firmware sous FreeRTOS préemptif | Une boucle coopérative ne garantit pas qu'un rendu d'écran ne retarde pas la commande | 5 tâches statiques, ControlTask prioritaire réveillée par notification |

## 9. Limites connues

- Le L298P **ne peut pas** délivrer le courant de blocage des moteurs : le couple maximal réel est divisé par 2,5 (RSK-01).
- Les roues de 10 mm de large limitent l'accélération avant glissement (RSK-07).
- L'IMU est solidaire du plateau électronique à 220 mm de l'axe : les accélérations de translation créent une erreur d'angle d'environ $\arctan(a/g)$, soit 5,8° pour 1 m/s². Le filtre complémentaire la lisse mais ne l'annule pas : c'est la raison pour laquelle le plateau doit rester **le plus bas possible** dans le châssis final.
- La nappe H2 est le point de défaillance le plus probable du montage : onze fils, dont deux dont le nom de broche ne correspond pas à la destination.
- L'écran ajoute 20 mA et un rafraîchissement SPI : il doit rester dans la tâche de fond, jamais dans la boucle de 5 ms.

## 10. Références

- [index.md](./index.md) — point d'entrée du dossier
- [01-requirements.md](./01-requirements.md)
- [03-boards-interfaces.md](./03-boards-interfaces.md)
- [07-mb1292b-controller.md](./07-mb1292b-controller.md)
- [sources/um2825-mb1292b.md](./sources/um2825-mb1292b.md)
- [sources/stm32wb5mmg-pinout.md](./sources/stm32wb5mmg-pinout.md)
- [sources/campagne-zone-morte.md](./sources/campagne-zone-morte.md)
