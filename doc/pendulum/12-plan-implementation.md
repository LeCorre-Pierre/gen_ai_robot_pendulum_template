---
title: Plan d'implémentation progressif
description: Onze phases de mise en service, du brochage corrigé à l'équilibre, avec critère de sortie par phase
tags:
  - implémentation
  - bring-up
  - firmware
  - plan
---
# 12 — Plan d'implémentation progressif

Le projet `stm32wb5mm-dk` compile aujourd'hui (0 erreur, 13 avertissements) mais ne fait rien de vérifiable : les tests d'encodeurs sont vides, la boucle IMU est désactivée, le test ToF bloque la séquence et la direction du moteur droit pointe sur la mauvaise broche.

Ce plan découpe la mise en service en **onze phases**. Chacune produit un firmware flashable et un critère de sortie observable. On ne passe à la suivante que si le critère est atteint.

> [!IMPORTANT]
> **Règle du jeu** : une phase, un doute. Si quelque chose ne marche pas, on sait dans quelle phase on est — pas dans un système où tout est branché en même temps.

## 1. Choix structurant : pas de FreeRTOS avant la phase 7

Les phases 1 à 6 tournent en **boucle simple** (`while(1)` + menu). Raison : on ne débogue pas un ordonnanceur en même temps qu'un capteur. Le menu se rafraîchit à 20 Hz, aucun besoin de temps réel.

Le FreeRTOS n'arrive qu'en phase 7, quand il faut une boucle de commande à 1,66 kHz. Les pilotes sont écrits **sans appel bloquant** dès la phase 1 (`HAL_Delay` interdit hors init), pour que la migration ne soit qu'un recâblage.

## 2. Les onze phases

| # | Phase | Critère de sortie |
|---|---|---|
| 0 | Corrections de base | Le projet compile et aflashe, l'écran affiche le message de démarrage |
| 1 | Moteurs | Les deux roues tournent dans les deux sens et freinent |
| 2 | Encodeurs | Un tour de roue = 1 856 ± 2 counts, signe correct |
| 3 | IMU | Au repos az ≈ 1 g, gyro ≈ 0 ; incliner change les bonnes voies |
| 4 | ToF | La distance suit la main, 30 à 1 000 mm |
| 5 | Boutons + menu | Les sept pages défilent, B1 et B2 répondent |
| 6 | Machine à états | Les 12 transitions du modèle HTML se reproduisent |
| 7 | FreeRTOS | Boucle à 1,66 kHz, gigue mesurée < 50 µs |
| 8 | Estimateur | Angle stable à ±0,1° au repos, suit l'inclinaison |
| 9 | Commande en boucle fermée | Roues en l'air : la commande réagit dans le bon sens |
| 10 | Équilibre | Le robot tient seul 10 s, récupère une poussée de 5° |
| 11 | Télémétrie et réglage | Trames à 100 Hz, gains réglables par la console |

> [!NOTE]
> **État au 20 novembre 2026** — phases **0 et 5** écrites dans `stm32wb5mm-dk`.
> Compilation : 0 erreur, 0 avertissement (GNU Tools for STM32 14.3.rel1), 52 Ko de code.
> Rien n'a encore tourné sur la carte : les critères de sortie restent à vérifier.
>
> Livré : `app_button.c` (EXTI, anti-rebond, file), `app_sensors.c` (IMU, encodeurs, moteurs, ToF, ADC), `app_menu.c` (sept pages, navigation, bilan), `main.c` réécrit. Correction de broche PE3 → PE4 appliquée.
>
> Constaté en chemin : les chemins d'inclusion du makefile pointaient vers **l'ancienne copie** du projet (`gen_ai_robot_pendulum`). Le build réussissait en lisant les en-têtes de l'autre dossier — corrigé, toutes les `-I` pointent désormais vers `_deepseek`.

## 3. Détail des phases

### Phase 0 — Corrections de base

**Fichiers** : `Inc/pin_mapping.h`, `Src/main.c`.

1. `MOTOR_RIGHT_DIR` : **PE3 → PE4**. PE3 est une broche STMod+ libre ; D4 est PE4 (variant Arduino de la carte, UM2825 Table 19 se trompe). Sans ça, le moteur droit ne peut pas inverser son sens.
2. Retirer le `while (0)` de la boucle IMU et le `while (1)` du test ToF : la séquence linéaire devient un menu (phase 5).
3. Vérifier l'horloge : 64 MHz sur le cœur M4, 32 MHz sur le M0+. Un mauvais trim et le PWM n'est plus à 20 kHz.

**Critère** : flash OK, l'écran affiche `Robot Pendulum`, la LED verte clignote.

### Phase 1 — Moteurs

**Fichiers** : `Src/app_motor.c` (nouveau), `Src/main.c`.

- Quatre fonctions par roue : `set_duty`, `forward`, `reverse`, `brake`.
- Gauche : LPTIM1, `CMPOK` obligatoire après chaque écriture de compare.
- Droite : TIM16, écriture directe.
- Rampe de sécurité : le duty ne change pas de plus de 10 % par appel.

**Critère** : page moteur du menu, `B1` fait tourner la roue gauche en avant, `B2` en arrière ; idem à droite. Le frein tient la roue à la main. Aucun échauffement après 30 s à 20 %.

**Piège connu** : le L298P accepte 2 A par voie, le moteur en demande 5 au blocage. Ne jamais bloquer une roue plus d'une seconde en phase de test.

### Phase 2 — Encodeurs

**Fichiers** : `Src/app_encoder.c` (nouveau).

- Lecture `TIM1->CNT` (16 bits, débordement à gérer) et `TIM2->CNT` (32 bits, pas de débordement).
- Delta par différence, avec `int16_t` pour le 16 bits.
- Vitesse : fenêtre adaptative 2 à 10 ms (un count vaut 0,152 m/s par ms de fenêtre).

**Critère** : un tour complet à la main donne 1 856 ± 2 counts ; le signe suit la direction ; la roue droite et la gauche comptent pareil.

### Phase 3 — IMU

**Fichiers** : `Src/app_imu.c` (nouveau).

- `WHO_AM_I` = 0x6B, config ODR 208 Hz puis 1,66 kHz à partir de la phase 7.
- Lecture accel + gyro, conversion en unités physiques.
- **Déterminer l'orientation de montage** : quel axe est l'axe du pendule, quel signe pour l'avant. C'est la phase où on fixe la convention du projet.

**Critère** : à plat, `az ≈ +1 g` (ou −1 g, à noter) ; gyro < 2 °/s au repos ; incliner de 30° dans le sens de la chute change `ax` du bon côté.

### Phase 4 — ToF

**Fichiers** : `Src/app_tof.c` (nouveau).

- Séquence d'init privée (les écritures magiques 0x88/0x80/0xFF), puis mesure **single-shot non bloquante** : on lance, on revient 30 ms plus tard, on lit.
- Aucun `while` d'attente : un timeout de 500 ms suffit.

**Critère** : main à 10 cm → 100 ± 20 mm ; main retirée → 8190 (hors portée) ; pas de blocage du menu.

### Phase 5 — Boutons et menu

**Fichiers** : `Src/app_button.c`, `Src/app_menu.c`, `Src/app_display.c` (nouveaux).

C'est le cœur de ce que tu demandes — détail en §4.

**Critère** : les sept pages défilent, chaque `B1` et `B2` est compté une fois (pas de rebond), le bilan s'affiche.

### Phase 6 — Machine à états

**Fichiers** : `Src/app_state.c` (nouveau).

Six états, transitions identiques à `ecran-robot.html` :

```
BOOT --(B2 maintenu)--> TEST --(bilan 6/6)--> CALIB --(2 s)--> IDLE
                          └--(bilan <6)--> FAULT
IDLE --B1--> BALANCE --B1--> IDLE
IDLE/BALANCE --chute--> FAULT --B2--> IDLE
```

**Critère** : rejouer les 12 transitions du banc de test HTML sur la vraie carte, journal à la console.

### Phase 7 — FreeRTOS

**Fichiers** : `Src/app_tasks.c` (nouveau), `Src/freertos.c`.

- Six tâches, priorités et piles du document 07 §3.2.
- `ControlTask` réveillée par `EXTI2` (PD2) sur la donnée prête de l'IMU, ODR 1,66 kHz.
- `SafetyTask` sur LPTIM2 à 200 Hz.
- Lecture du gyroscope seul (6 octets) en DMA ; accéléromètre tous les 8 cycles.

**Critère** : deux GPIO togglés (entrée DRDY, sortie écriture PWM), mesurés à l'oscilloscope : **≤ 1 ms** entre les deux (NFR-02), gigue < 50 µs.

### Phase 8 — Estimateur

**Fichiers** : `Src/app_estimator.c` (nouveau).

- Filtre complémentaire τ = 1,5 s, calibration du biais gyro sur 2 s immobile.
- Compensation du bras de levier si l'IMU n'est pas sur l'axe.

**Critère** : angle stable à ±0,1° robot immobile ; incliner de 10° puis revenir donne une erreur finale < 0,2°.

### Phase 9 — Commande en boucle fermée, roues en l'air

**Fichiers** : `Src/app_control.c` (nouveau).

- La loi du document 02 §6.2, avec la bande morte sur `v_set` (0,02 m/s).
- **Premier test critique** : robot suspendu, on l'incline à la main, on vérifie que le duty part dans le bon sens. Une erreur de signe ici et il faut tout reprendre.
- Butée de duty à 30 % dans cette phase.

**Critère** : incliner vers l'avant fait accélérer les roues vers l'avant ; relâcher ramène le duty à zéro.

### Phase 10 — Équilibre

- Démarrer butée à 30 %, puis 60 %, puis 100 %.
- Régler dans l'ordre : `K_θ`, puis `K_ω`, puis `K_x` et `K_ẋ`.
- La simulation donne les valeurs de départ et les seuils (5 ms de latence = chute).

**Critère** : 10 s d'équilibre sans intervention, puis récupération d'une poussée de 5° sans dépasser 30° d'inclinaison (FR-02).

### Phase 11 — Télémétrie et réglage

- Trames binaires à 100 Hz (format du document 07).
- Commandes console : `p`, `i`, `d`, `gains`, `selftest`, `log`.

**Critère** : la trace à l'oscilloscope ou au terminal permet de refaire le réglage sans recompiler.

## 4. Les menus, en détail

### 4.1 Modèle de page

Une page est une structure, pas un `switch` géant :

```c
typedef struct {
    const char *titre;          /* "1/6 IMU" */
    void (*enter)(void);        /* reset des compteurs, armement du stimulus */
    void (*draw)(void);         /* rendu complet, appelé à 20 Hz max */
    bool (*valide)(void);       /* critère automatique, true = OK */
} page_t;

static const page_t PAGES[6] = {
    {"1/6 IMU",     imu_enter,  imu_draw,  imu_valide},
    {"2/6 ENC",     enc_enter,  enc_draw,  enc_valide},
    {"3/6 MOTEUR",  mot_enter,  mot_draw,  mot_valide},
    {"4/6 COURANT", cur_enter,  cur_draw,  cur_valide},
    {"5/6 BATT",    bat_enter,  bat_draw,  bat_valide},
    {"6/6 TOF",     tof_enter,  tof_draw,  tof_valide},
};
```

Le bilan est une septième page, sans `valide` : elle agrège les six résultats.

### 4.2 Rendu

La grille est celle de `ecran-robot.html`, cinq bandes :

| y | Contenu | Police |
|---|---|---|
| 0 | `1/6 IMU` | Font16 inversé |
| 16 | consigne | Font12 |
| 28 | valeur mesurée | Font12 |
| 40 | `=> VERDICT` | Font12 |
| 52 | `B1 OUI   B2 NON` | Font12 inversé |

**Politique de rafraîchissement** : trame de 1 024 octets en SPI à 8 MHz ≈ 1 ms. On redessine au maximum toutes les 50 ms, et seulement si le contenu a changé (drapeau `dirty`). Sans ça, l'écran scintille et le CPU passe son temps en SPI.

### 4.3 Navigation

| Événement | Effet |
|---|---|
| `B1` | marque OK, page suivante |
| `B2` | marque KO, page suivante |
| sur le bilan, `B1` | rejouer depuis la page 1 |
| sur le bilan, `B2` | sortir : CALIB si 6/6, sinon FAULT |

Le résultat enregistré est `B1 && critere_auto`, de sorte qu'un `B1` sur une page dont le critère est faux enregistre un échec : l'opérateur ne peut pas valider une mesure qui ne passe pas.

### 4.4 Boutons

- `EXTI12` / `EXTI13`, front descendant, tirage interne.
- Anti-rebond **logiciel** : 20 ms, pas de `HAL_Delay`. On horodate le dernier front et on ignore ce qui arrive trop tôt.
- File de deux événements, consommée par le menu. Un appui est traité au plus une fois.
- `B2` maintenu 300 ms au démarrage → mode TEST.

### 4.5 Pourquoi six pages et pas neuf

L'écran, les boutons et l'UART n'ont pas de page : les tester demanderait d'utiliser ce qu'on teste. L'écran se prouve en lisant les pages, les boutons en s'en servant pour avancer. Décision motivée au document 07.

## 5. Fichiers visés

```
Src/
  main.c              init, horloges, boucle principale
  app_motor.c/h       duty, sens, frein, rampe
  app_encoder.c/h     lecture CNT, deltas, vitesse adaptative
  app_imu.c/h         I2C3, identité, lecture rapide/lente
  app_tof.c/h         séquence d'init, mesure non bloquante
  app_button.c/h      EXTI, anti-rebond, file
  app_display.c/h     bandes, polices, drapeau dirty
  app_menu.c/h        pages, navigation, bilan
  app_state.c/h       machine à états, modes
  app_control.c/h     loi de commande, butées
  app_tasks.c/h       tâches FreeRTOS, notifications, DMA
  app_telemetry.c/h   trames binaires
```

Les fichiers `stm32wbxx_hal_msp.c` et `stm32wbxx_it.c` restent ceux de CubeMX, avec seulement les handlers ajoutés.

## 6. Ce qui peut faire échouer chaque phase

| Phase | Risque principal |
|---|---|
| 0 | PE4 ne correspond pas au câblage réel — vérifier au multimètre avant de coder |
| 1 | L298P à 2 A contre 5 A au blocage : ne jamais caler une roue |
| 2 | PB3 brasé sur CN7 : fragile, une soudure froide donne un comptage erratique |
| 3 | Mauvais axe ou mauvais signe : tout le reste en dépend, à figer par écrit |
| 4 | La séquence d'init du VL53L0X est tatillonne ; un seul registre faux et la mesure reste à 8190 |
| 5 | Rebonds de bouton : sans anti-rebond, le menu saute deux pages |
| 6 | Transition oubliée : le banc HTML en a 12, les reproduire une à une |
| 7 | Gigue de l'ordonnanceur : mesurer avant de croire |
| 8 | Bras de levier : l'IMU à 220 mm de l'axe amplifie l'accélération de translation |
| 9 | **Signe** : la simulation a montré qu'une erreur de signe fait tomber le robot dans tous les cas |
| 10 | Saturation du couple : au-delà de 5° d'inclinaison, la commande sature |

## 7. Correspondance avec le plan de test

| Phase | Tests du document 10 |
|---|---|
| 0–1 | T-E-01 à T-E-06, T-A-01 |
| 2–3 | T-E-07 à T-E-12 |
| 4 | T-E-13, T-E-14 |
| 5–6 | T-F-26 (navigation), T-F-22 |
| 7 | T-A-02 (latence), T-A-03 (charge CPU) |
| 8–10 | T-F-01 à T-F-21, T-F-05 en premier |
| 11 | T-F-23 à T-F-25 |
