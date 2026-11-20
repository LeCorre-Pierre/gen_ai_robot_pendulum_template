---
title: 07 — Architecture du contrôleur MB1292B (FreeRTOS)
description: Cinq tâches FreeRTOS, priorités, réveil 200 Hz par LPTIM2, base de temps HAL sur TIM17, encodeurs matériels et pilote d'écran.
tags:
  - firmware
  - architecture
  - stm32
  - freertos
  - temps-reel
status: validated
version: "3.0"
owner: chef de projet
date: 2026-11-19
---
# 07 — Architecture du contrôleur MB1292B (FreeRTOS)

Organisation du firmware STM32 : arborescence, rôle de chaque fichier, tâches temps réel, protocoles et conventions. Le brochage est dans [08-pin-allocation.md](./08-pin-allocation.md) et [03-boards-interfaces.md](./03-boards-interfaces.md).

> [!IMPORTANT]
> Le firmware est **préemptif sous FreeRTOS**. La boucle de commande n'est plus exécutée par la boucle principale : c'est une tâche de plus haute priorité, réveillée par une notification matérielle à 200 Hz. C'est ce qui garantit qu'un rafraîchissement d'écran ou une trame de télémétrie ne peut jamais retarder la commande.

## 1. Principes directeurs

| Principe | Conséquence |
|---|---|
| **FreeRTOS préemptif** | 5 tâches statiques, priorités fixées une fois pour toutes |
| **Allocation statique** | `xTaskCreateStatic`, files et sémaphores statiques : aucune fragmentation après l'init |
| **ISR minimales** | Une interruption pose une notification et sort. Aucun calcul en ISR |
| **Tout le code métier hors des fichiers générés** | CubeMX peut régénérer `main.c`, `freertos.c` et `stm32wbxx_it.c` sans écraser le travail |
| **Une responsabilité par fichier** | Un `.c` + un `.h` par module, état partagé uniquement dans `app_state.h` |
| **Aucun blocage dans la tâche de commande** | Ni `HAL_Delay`, ni attente de sémaphore, ni écriture écran |
| **Flottants simples** | Le M4 a une FPU ; le calcul de commande l'utilise sans réserve |

## 2. Arborescence

```text
robot_pendule/
├── robot_pendule.ioc              fichier CubeMX (copie de 05-stm32wb5m.ioc)
├── Core/
│   ├── Inc/
│   │   ├── main.h                 genere - declarations communes HAL
│   │   ├── FreeRTOSConfig.h       genere - configuration du noyau
│   │   ├── stm32wbxx_hal_conf.h   genere - modules HAL actifs
│   │   ├── stm32wbxx_it.h         genere - prototypes des IRQ
│   │   ├── app_config.h           ECRIT - constantes et gains par defaut
│   │   └── app_state.h            ECRIT - etat partage entre taches
│   ├── Src/
│   │   ├── main.c                 genere - init + demarrage ordonnanceur
│   │   ├── freertos.c             genere - MX_FREERTOS_Init (vide, voir app_tasks)
│   │   ├── stm32wbxx_hal_timebase_tim.c  genere - base de temps sur TIM17
│   │   ├── stm32wbxx_hal_msp.c    genere - init bas niveau
│   │   ├── stm32wbxx_it.c         genere - handlers d'interruption
│   │   ├── system_stm32wbxx.c     genere - horloge systeme
│   │   ├── app_entry.c            ECRIT - sequence d'initialisation applicative
│   │   ├── app_tasks.c            ECRIT - taches, notifications, files
│   │   ├── app_imu.c              ECRIT - pilote ISM330DHCX
│   │   ├── app_encoder.c          ECRIT - lecture des encodeurs TIM1/TIM2
│   │   ├── app_estimator.c        ECRIT - filtre complementaire
│   │   ├── app_motor.c            ECRIT - pilote L298P + zone morte
│   │   ├── app_control.c          ECRIT - loi de commande en cascade
│   │   ├── app_power.c            ECRIT - tension batterie et courants
│   │   ├── app_safety.c           ECRIT - machine a etats et chien de garde
│   │   ├── app_console.c          ECRIT - analyseur de commandes
│   │   ├── app_display.c          ECRIT - pilote OLED et ecran d'etat
│   │   ├── app_telemetry.c        ECRIT - trames binaires et DMA
│   │   └── app_params.c           ECRIT - stockage des gains en flash
│   └── Startup/
│       └── startup_stm32wb5mmghx.s  genere
└── Drivers/                       genere - HAL, CMSIS, FreeRTOS
```

**11 fichiers générés, 15 fichiers écrits à la main.**

## 3. Les tâches

### 3.1 Ce que donnerait une tâche par capteur

L'investigation, chiffrée :

| Tâche | Période | WCET | CPU | Pile |
|---|---|---|---|---|
| `ImuGyroTask` | 0,6 ms | 180 µs (I2C bloquant) | 30 % | 2 Ko |
| `ImuAccelTask` | 5 ms | 180 µs | 3,6 % | 2 Ko |
| `EncoderTask` | 0,6 ms | 5 µs | 0,8 % | 1 Ko |
| `ToFTask` | 100 ms | 600 µs | 0,6 % | 2 Ko |
| `PowerTask` (ADC) | 5 ms | 40 µs | 0,8 % | 1 Ko |
| `ButtonTask` | événement | 10 µs | ~0 | 1 Ko |
| `ControlTask` | 0,6 ms | 35 µs | 5,8 % | 2 Ko |
| `SafetyTask` | 5 ms | 40 µs | 0,8 % | 1 Ko |
| `TelemetryTask` | 10 ms | 60 µs | 0,6 % | 1 Ko |
| `DisplayTask` | 100 ms | 200 µs | 0,2 % | 1,5 Ko |
| `ConsoleTask` | événement | 20 µs | ~0 | 1 Ko |

**Total : 43 % de CPU sans DMA (14 % avec), 15 Ko de piles, 11 tâches.** Et trois problèmes que les chiffres ne montrent pas :

1. **Le bus I2C3 est partagé.** L'IMU, le ToF et le STTS22H sont sur les mêmes deux fils. Trois tâches qui le lisent, c'est un mutex, donc une **inversion de priorité** : une transaction ToF de 0,35 ms retarde la lecture du gyroscope, qui a une échéance de 0,6 ms. La priorité héritée borne les dégâts, elle ne les supprime pas.
2. **L'état n'est plus cohérent.** La commande a besoin de θ et de v **au même instant**. Deux tâches séparées les échantillonnent à deux instants différents ; il faut les horodater et les corréler, ce qui coûte plus cher que de les lire ensemble.
3. **Le coût est payé pour rien.** La séparation n'apporte aucune performance : elle ajoute des commutations de contexte et des copies.

### 3.2 La décomposition retenue

**Une tâche par contrainte de temps, pas par composant.**

| Tâche | Priorité | Réveil | Période | WCET | CPU | Pile |
|---|---|---|---|---|---|---|
| `ControlTask` | 6 (max) | front DRDY (EXTI2) | 0,6 ms | 45 µs | 7,5 % | 2 Ko |
| `SafetyTask` | 5 | notification LPTIM2 | 5 ms | 60 µs | 1,2 % | 1 Ko |
| `ToFTask` | 4 | `vTaskDelayUntil` | 100 ms | 0,6 ms | 0,6 % | 2 Ko |
| `TelemetryTask` | 3 | `vTaskDelayUntil` | 10 ms | 60 µs | 0,6 % | 1 Ko |
| `DisplayTask` | 2 | `vTaskDelayUntil` | 100 ms | 0,2 ms | 0,2 % | 1,5 Ko |
| `ConsoleTask` | 1 | file de caractères | événement | 20 µs | ~0 | 1 Ko |

**Total : 6 tâches, ≈ 10 % de CPU, ≈ 9 Ko de piles.**

La règle qui a guidé le découpage :

- **gyroscope et accéléromètre restent dans `ControlTask`** — le gyro à chaque cycle, l'accel tous les 8 cycles (≈ 208 Hz), pour que l'état soit lu d'un seul tenant. Une seule tâche touche le bus pour l'IMU.
- **le ToF a sa propre tâche** : sa mesure prend ~30 ms d'attente, on ne peut pas la mettre dans la boucle.
- **les courants ne sont pas lus, ils sont déjà là** : l'ADC tourne en DMA continu et `ControlTask` lit simplement la dernière valeur, sans attendre.
- **les boutons restent en interruption** : ils ne méritent pas une tâche.
- **la batterie est lue par `SafetyTask`**, à 5 ms, en même temps que la supervision.

`configMAX_PRIORITIES = 7` (0 à 6). La priorité 0 est réservée à la tâche inactive.

`configMAX_PRIORITIES = 7` (0 à 6). La priorité 0 est réservée à la tâche inactive.

> [!IMPORTANT]
> **Le réveil de `ControlTask` ne passe ni par `vTaskDelayUntil`, ni par un timer logiciel.** Il vient du front **DRDY** de l'IMU (EXTI2) : la tâche démarre quelques microsecondes après que la mesure est disponible, au rythme de l'ODR (1,66 kHz). C'est ce qui ramène la latence du chemin de l'angle de 1,65 ms à 0,26 ms. LPTIM2 ne réveille plus que `SafetyTask`, à 200 Hz.

### Pourquoi ces priorités

1. **ControlTask au maximum** : elle préempte tout, sans exception. C'est la seule tâche dont une période manquée se voit physiquement.
2. **SafetyTask juste en dessous** : elle doit pouvoir couper les moteurs même si la télémétrie est bloquée, mais jamais retarder une période de commande.
3. **ToFTask au-dessus de la télémétrie** : sa mesure prend 30 ms, mais la lecture qui suit tient le bus I2C3 — mieux vaut qu'elle passe avant les tâches de confort.
4. **TelemetryTask** : 3,2 ko/s, largement dans les 11,5 ko/s du lien.
5. **DisplayTask basse** : une trame écran de 1 024 octets à 8 MHz prend ~1 ms ; hors de question qu'elle bloque quoi que ce soit d'autre.
6. **ConsoleTask au plus bas** : elle attend des caractères, elle peut attendre longtemps.

## 4. Description de chaque fichier écrit

### app_config.h

Constantes de compilation, sans dépendance.

- Fréquences : `CTRL_FREQ_HZ 200`, `PWM_FREQ_HZ 20000`, `TICK_HZ 1000`.
- Gains par défaut : `K_THETA 82.7f`, `K_OMEGA 18.0f`, `K_X 26.4f`, `K_XD 20.3f`, `K_PV 3.0f`, `K_YAW 0.4f`. Tous positifs : la loi est $F = -Kx$, donc $a_{cmd} = K_\theta\theta + K_\omega\dot\theta + K_x x + K_{\dot x}\dot x$.
- Modèle moteur : `MOTOR_KV 1.60f`, `MOTOR_DEADZONE 0.28f`.
- Limites : `TILT_FAULT_RAD 0.52f`, `CURRENT_LIMIT_A 1.8f`, `VBAT_WARN_V 10.5f`, `VBAT_CUT_V 9.8f`.
- Géométrie : `COUNTS_PER_M 6564.3f`, `WHEEL_RADIUS_M 0.045f`, `TRACK_M 0.200f`.
- Écran : `DISPLAY_PERIOD_MS 100`, `SPI1_BAUD 8000000`.

### app_state.h

Structure `app_state_t`, seul état partagé. Les champs lus par plusieurs tâches sont protégés par une section critique courte (`taskENTER_CRITICAL`) ou publiés par copie atomique de structure.

| Champ | Type | Écrit par | Lu par |
|---|---|---|---|
| `mode` | énumération | SafetyTask | toutes |
| `theta`, `theta_dot` | float | ControlTask | Display, Telemetry |
| `x`, `x_dot` | float | ControlTask | Telemetry |
| `count_l`, `count_r` | int32 | ControlTask (QEI) | Telemetry |
| `v_bat`, `i_l`, `i_r` | float | SafetyTask | Display, Telemetry |
| `gains` | struct | Console | Control |
| `fault_code` | uint16 | Safety | toutes |

### app_entry.c

Initialisation, avant le démarrage de l'ordonnanceur :

1. Freins serrés, PWM à zéro — **avant toute autre chose**.
2. Écran : reset matériel, séquence d'init SSD1315, bannière.
3. Chargement des paramètres depuis la flash.
4. Initialisation I2C3 et vérification de l'identité de l'ISM330DHCX.
5. ADC, calibration, premier relevé de tension batterie.
6. Encodeurs : démarrage de TIM1 et TIM2 en mode encodeur, remise à zéro des compteurs.
7. USART1 et DMA.
8. PWM : TIM16 et LPTIM1 à 20 kHz, rapport cyclique 0.
9. LPTIM2 à 200 Hz et chien de garde.
10. `app_tasks_create()` puis `vTaskStartScheduler()`.

Toute erreur bloque en mode FAULT avec un code sur la console ; le robot ne s'arme jamais sur un périphérique absent.

### app_tasks.c

Création statique des cinq tâches, de la file de console et des notifications. Contient les corps de tâches (`vControlTask`, `vSafetyTask`, …) qui ne font qu'appeler les modules.

```c
void vControlTask(void *arg) {
    for (;;) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
        control_step();
    }
}
```

Le handler LPTIM2 ne fait que notifier :

```c
void HAL_LPTIM_AutoReloadMatchCallback(LPTIM_HandleTypeDef *hlptim) {
    BaseType_t woken = pdFALSE;
    vTaskNotifyGiveFromISR(hControlTask, &woken);
    portYIELD_FROM_ISR(woken);
}
```

### app_encoder.c

Lecture directe des compteurs matériels — **aucune interruption**.

- `encoder_init()` : TIM1 et TIM2 en mode encodeur, filtre d'entrée 4 échantillons, compteurs à zéro.
- `encoder_update()` : lit `TIM1->CNT` (16 bits) et `TIM2->CNT` (32 bits), calcule les deltas.
- Fenêtre **adaptative** : 2 ms à pleine vitesse, 10 ms à basse vitesse. Un count vaut 0,152 m/s par milliseconde de fenêtre : sur 1 ms la résolution serait de 0,15 m/s, inutilisable.
- Delta gauche : `(int16_t)(now - prev)` — le cast 16 bits gère le débordement sur 35 tours.
- Delta droit : `(int32_t)(now - prev)` — TIM2 est 32 bits, aucun débordement pratique.
- Conversion : `v = delta / COUNTS_PER_M / dt`.
- `encoder_get_position()` : intégration trapézoïdale.

### app_imu.c

Pilote minimal de l'ISM330DHCX sur I2C3, adresse 0x6B.

- `imu_init()` : identité, ±4 g et ±500 °/s, sortie 416 Hz, filtre passe-bas.
- `imu_read_gyro()` : **6 octets**, appelée par `ControlTask` à chaque front DRDY. Chemin rapide, 0,18 ms à 400 kHz, en DMA pour ne pas bloquer la tâche.
- `imu_read_accel()` : **6 octets**, appelée par `SafetyTask` à 200 Hz ; sert uniquement à corriger la dérive du filtre complémentaire.
- `imu_init()` : ODR 1,66 kHz et filtre passe-bas large, pour limiter le retard de groupe.
- `imu_calibrate_gyro()` : moyenne sur 2 s, robot immobile.
- Trois erreurs I2C consécutives → FAULT.

### app_estimator.c

Filtre complémentaire (voir [02-system.md](./02-system.md) §6.3), `tau = 1,5 s`. Matrice d'orientation 2×2 pour que le firmware ne dépende pas du montage physique de la carte.

### app_motor.c

Couche d'abstraction du L298P.

- `motor_init()` : freins actifs, PWM à 0.
- `motor_set(int16_t left, int16_t right)` : commande en pour-mille signé.
- `motor_brake(bool)` : force le frein, indépendamment de la commande.
- `motor_apply_deadzone(float u)` : ajoute `u_dz` dans le bon sens.
- `motor_limit_current(...)` : réduit symétriquement si un courant dépasse 1,8 A.

Mapping : gauche = PWM `TIM16->CCR1` / DIR PD12 / BRAKE PD13 ; droite = PWM LPTIM1 (CMP) / DIR PE4 / BRAKE PB2.

> [!WARNING]
> Les deux PWM ne viennent pas du même périphérique : `TIM16` (droit) et `LPTIM1` (gauche). Il n'y a donc **pas** de synchronisation de phase entre les deux roues. C'est acceptable ici, mais il ne faut jamais compter sur un front simultané.

### app_control.c

Loi en cascade décrite en [02-system.md](./02-system.md) §6.2 : `a_cmd`, intégration de `v_set` avec butée, feedforward, compensation de zone morte, correction proportionnelle, différentiel de lacet. En mode IDLE ou FAULT, force `v_set = 0` et applique le frein.

### app_power.c

Conversion des trois canaux ADC (courant gauche, courant droit, tension batterie), moyenne glissante sur 8 échantillons, seuils et hystérésis de FR-12.

### app_safety.c

Propriétaire de la machine à états et du chien de garde.

- Évalue angle, courant, tension, erreurs I2C, dépassements de période.
- `safety_kick_watchdog()` : rafraîchit l'IWDG **seulement** si `ControlTask` a tourné dans les 100 dernières millisecondes. C'est le vrai garde-fou : si la commande se bloque, le robot redémarre.
- Codes : `0x01` angle, `0x02` surintensité, `0x04` tension basse, `0x08` IMU, `0x10` dépassement, `0x20` paramètres.

### app_console.c

Analyseur ASCII non bloquant, alimenté par la file de caractères remplie en ISR USART1.

| Commande | Effet |
|---|---|
| `help`, `ver` | Aide, version |
| `arm` / `stop` | Armement / arrêt d'urgence |
| `zero` | Recaler la verticale |
| `gain <nom> <valeur>` | Modifier un gain |
| `save` / `load` | Flash |
| `dump` | Afficher les gains |
| `stream on <hz>` | Télémétrie binaire |
| `stat` | Erreurs, charge CPU, dépassements de période |
| `selftest` | Rapport PASS/FAIL par interface |

### app_display.c

Pilote SSD1315 sur SPI1, au-dessus de la HAL (pas le BSP).

- `display_init()` : reset par PC8, séquence d'init, bannière.
- `display_render(const app_state_t *)` : cinq lignes, seules les lignes modifiées sont réécrites.
- Tampon de 1 024 octets (1 bit/pixel).

| Caractéristique | Valeur |
|---|---|
| Résolution | 128 × 64, monochrome 1 bit |
| Trame | 1 024 octets |
| Font16 | 11 × 16 px → 11 caractères par ligne |
| Font12 | 7 × 12 px → 18 caractères par ligne |
| Bandes | 16 px (titre) + 4 × 12 px = 64 px exactement |

**Écran d'accueil**, affiché au démarrage puis en mode IDLE :

| y | Police | Contenu |
|---|---|---|
| 0 | Font16 inversé | `PENDULE` |
| 16 | Font12 | `ROBOT 2 ROUES` |
| 28 | Font12 | ` ETAT      PRET` |
| 40 | Font12 | ` BATT    12.1 V` |
| 52 | Font12 inversé | `[B1] DEMARRER` |

La barre de titre inversée sert de séparateur sans coûter une ligne. Seuls le mot d'état et la tension changent au repos. La ligne d'action, inversée, est le seul élément interactif et disparaît hors de l'état IDLE.

**Écran de fonctionnement**, en mode BALANCE :

| y | Police | Contenu |
|---|---|---|
| 0 | Font16 inversé | `EQUILIBRE` |
| 16 | Font12 | ` THETA    +1.2` |
| 28 | Font12 | ` VITESSE  0.34` |
| 40 | Font12 | ` COURANT 0.8/0.7` |
| 52 | Font12 | ` BATT 11.8V  04:12` |

**Campagne de test**, état TEST : **sept pages**, une par sous-système puis un bilan. Chaque page suit la même grille :

| y | Police | Contenu |
|---|---|---|
| 0 | Font16 inversé | `1/6 IMU` … `6/6 TOF`, puis `BILAN` |
| 16 | Font12 | consigne pour l'opérateur |
| 28 | Font12 | valeur mesurée, en direct |
| 40 | Font12 | `=> VERDICT` |
| 52 | Font12 inversé | `B1 OUI   B2 NON` |

| Page | Consigne | Critère |
|---|---|---|
| 1 IMU | Bouger le robot | gyroscope > 15 °/s |
| 2 ENC | Tourner les roues à la main | les deux compteurs varient |
| 3 MOTEURS | Roues en l'air, PWM 15 % | courant > 100 mA sur les deux voies |
| 4 COURANT | Bloquer une roue | une voie dépasse nettement l'autre |
| 5 BATT | — | 10,5 à 15 V |
| 6 TOF | Passer la main devant | distance lue entre 30 et 1 000 mm |
| 7 BILAN | — | CALIB si 6/6, sinon FAULT |

`B1` = oui, `B2` = non ; **les deux passent à la page suivante**. Un bilan non nul envoie en FAULT avec la cause affichée : `AUTOTEST 2 KO` remplace `CHUTE DETECTEE`.

> [!NOTE]
> Trois pages ont été **écartées** : *écran* (si l'opérateur peut lire la page, l'écran fonctionne — le test est circulaire), *boutons* (il appuie dessus pour avancer, donc ils fonctionnent — même circularité), *UART* (interface de développement, pas un sous-système du robot).

Les écrans `DEFAUT` et `CALIBRATION` suivent la même grille de cinq bandes. Maquette interactive de référence : `ecran-robot.html`, à la racine du dépôt (hors base de connaissances).

Rafraîchissement à 10 Hz dans `DisplayTask`, jamais dans `ControlTask`.

**Séquence de démarrage** : avant l'écran d'accueil, `display_boot()` joue une animation de **700 à 900 ms**, soit 21 à 27 trames à 30 i/s. Elle se termine sur le nom du robot centré, juste avant la bascule sur l'accueil : la dernière image est un titre, pas une scène, ce qui rend la transition sobre.

**Séquence retenue : « La puce s'étend »** (série B, thème électronique, 900 ms) — les pattes du boîtier poussent le long de la carte, puis les pistes se tracent vers les bords. Les vingt variantes restent consultables dans `animations.html`.

La référence maintenue des écrans et de la navigation est `ecran-robot.html` (racine du dépôt) : les cinq états, le diagramme de transition et les deux boutons B1/B2 qui pilotent réellement la machine à états.

> [!NOTE]
> Une trame complète à 8 MHz coûte environ 1 ms : 27 trames représentent environ 3 % du CPU pendant le démarrage, avant même que l'ordonnanceur ne soit lancé. La séquence ne doit jamais être jouée en mode BALANCE.

### app_telemetry.c

Trames binaires, DMA.

```text
0xA5 0x5A | ver(1) | type(1) | len(1) | payload(len) | crc16(2)
```

Trame d'état : `tick(4) | theta(2) | theta_dot(2) | v(2) | u_l(2) | u_r(2) | i_l(2) | i_r(2) | vbat(2) | mode(1) | fault(1)`, en virgule fixe. 32 octets, soit 3,2 ko/s à 100 Hz.

### app_params.c

Gains et zéro dans la dernière page de flash (`0x080FF000`), en-tête magique, version et CRC32. Contrôle préalable de `FLASH_SFR.SFSA` : si la page empiète sur la zone de la pile radio, refus d'écriture et code `0x20`.

## 5. Ordonnancement des interruptions

| Priorité | Source | Durée | Peut appeler l'API FreeRTOS |
|---|---|---|---|
| 0 | TIM17 (base de temps HAL) | < 2 µs | **non** |
| 5 | EXTI2 (DRDY IMU) | < 3 µs | oui |
| 6 | LPTIM2 (200 Hz) | < 3 µs | oui |
| 6 | USART1 | < 10 µs | oui |
| 6 | EXTI15_10 (boutons) | < 3 µs | oui |
| 15 | SysTick, PendSV | — | noyau |

`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`.

> [!CAUTION]
> Toute ISR de priorité 0 à 4 qui appellerait `xTaskNotifyFromISR` ou `xQueueSendFromISR` corromprait le noyau. C'est pour cette raison que TIM17 (priorité 0) ne fait **que** incrémenter `uwTick`.

## 6. Séquence de démarrage

```mermaid
sequenceDiagram
    participant R as Reset
    participant H as HAL
    participant A as app_entry
    participant T as app_tasks
    participant S as Ordonnanceur
    participant C as ControlTask
    R->>H: startup, horloges 64 MHz
    H->>A: app_entry_init()
    A->>A: freins serres, ecran, params, IMU, ADC, QEI, PWM
    A->>T: app_tasks_create()
    T->>S: vTaskStartScheduler()
    S->>C: premiere notification LPTIM2
    C->>C: control_step() toutes les 5 ms
```

## 7. Conventions de code

- C11, `-Wall -Wextra` sans exception.
- Préfixe de module pour toute fonction exportée : `imu_`, `encoder_`, `control_`, `safety_`.
- Types à largeur fixe dans les structures partagées.
- Aucune allocation dynamique après `app_tasks_create()`.
- Aucun magic number : tout seuil est dans `app_config.h`.
- Commentaire d'en-tête par fichier : rôle, dépendances, auteur, date.

## 8. Points de vigilance

> [!WARNING]
> **PA7 est partagé entre la ligne MOSI de l'écran et l'entrée du pilote de LED RGB.** PH1 doit rester à 0. La LED peut scintiller au rythme des écritures écran, sans conséquence électrique. Ne jamais utiliser le bit-bang de la LED sur PA7.

> [!CAUTION]
> **Ne pas appeler les fonctions BSP de la carte.** `BSP_LCD_*` définit son propre handle `hspi1` en conflit avec CubeMX ; `BSP_PWM_LED_*` utilise PA7 en bit-bang et corromprait l'affichage.

> [!CAUTION]
> **Aucun appel bloquant dans `ControlTask`.** Une seule écriture écran ou un `HAL_Delay` dans cette tâche suffit à faire chuter le robot. Les accès à l'écran, à la console et à la télémétrie passent par des files ou des copies d'état.

> [!NOTE]
> La brasure PB3 (encodeur droit voie B) est le point fragile du montage : si elle lâche, TIM2 compte dans le vide sans erreur apparente. `SafetyTask` compare en permanence l'odométrie à l'attitude pour détecter une incohérence (FR-15).

## 9. Références

- [index.md](./index.md) — point d'entrée du dossier
- [02-system.md](./02-system.md) — loi de commande et budgets
- [03-boards-interfaces.md](./03-boards-interfaces.md) — câblage
- [08-pin-allocation.md](./08-pin-allocation.md) — allocation par périphériques
- [10-test-plan.md](./10-test-plan.md) — tests d'intégration
- [sources/stm32wb5mmg-pinout.md](./sources/stm32wb5mmg-pinout.md) — fonctions par broche
