---
title: 03 — Cartes et interconnexions
description: "Harnais H1 à H6 en allocation v3 : nappe shield de 11 fils, encodeurs matériels sur D3/D9 et CN5-14/PB3, OLED conservé."
tags:
  - interface
  - cablage
  - brochage
  - integration
status: validated
version: "3.0"
owner: chef de projet
date: 2026-11-19
---
# 03 — Cartes et interconnexions

Liste exhaustive des liaisons entre la batterie, le Motor Shield R3, la carte MB1292B et les périphériques. C'est le document de référence du câblage ; les couleurs sont dans [06-connections_colors.md](./06-connections_colors.md), la liste machine dans [04-stm32wb5m-pins-allocations.txt](./04-stm32wb5m-pins-allocations.txt) et la vue par périphériques dans [08-pin-allocation.md](./08-pin-allocation.md).

> [!IMPORTANT]
> **Le Motor Shield n'est pas embroché dans le connecteur Arduino.** Il est relié par une nappe de 11 fils. C'est ce qui libère PA1, PA7 et PB4 pour le bus SPI1 de l'écran OLED, et D3/D9 pour l'encodeur gauche.

Quatre harnais sont nécessaires (H1 à H4) et deux sont optionnels (H5, H6).

## 1. Les cartes en présence

| Repère | Carte | Rôle | Alimentation |
|---|---|---|---|
| U1 | MB1292B (STM32WB5MM-DK) | Calculateur, IMU, écran, USB, debug | 5 V depuis son régulateur U9 |
| U2 | Motor Shield R3 (L298P) | Étage de puissance, mesure de courant | 12 V bornier, renvoie le 12 V à U1 |
| U3 | Batterie Ni-MH 12 V | Énergie | — |
| M1 / M2 | Motoréducteurs 37D | Actionneurs + encodeurs | 12 V (puissance), 5 V (encodeur) |

Les deux cartes sont **côte à côte ou superposées sur entretoises**, mais **non connectées par le connecteur Arduino**.

## 2. Matrice d'interfaces

| # | Interface | De | Vers | Support | Niveau |
|---|---|---|---|---|---|
| I1 | Énergie 12 V | U3 | U2 bornier VIN | **H1** | 12–14,4 V |
| I2 | Énergie 5 V / 12 V | U2 | U1 (VIN et 5V) | **H2** | 5 V et 12 V |
| I3 | Puissance moteur gauche | U2 sortie A | M1 | **H3** | PWM 20 kHz, 12 V |
| I4 | Puissance moteur droit | U2 sortie B | M2 | **H4** | PWM 20 kHz, 12 V |
| I5 | Commande moteur gauche | U1 | U2 (D3, D12, D9) | **H2** | 3,3 V |
| I6 | Commande moteur droit | U1 | U2 (D11, D13, D8) | **H2** | 3,3 V |
| I7 | Mesure courant gauche et droit | U2 (A0, A1) | U1 (PA5, PC3) | **H2** | 0–3,3 V |
| I8 | Encodeur gauche | M1 | U1 D3/D9 | **H3** | 5 V → 3,3 V |
| I9 | Encodeur droit | M2 | U1 CN5-14 / CN7-6 | **H4** | 5 V → 3,3 V |
| I10 | Attitude | U1 IMU interne | U1 | I2C3 interne | 3,3 V |
| I11 | Affichage | U1 | OLED interne | SPI1 interne | 3,3 V |
| I12 | Télémétrie / debug | U1 USART1 | PC via ST-LINK | USB CN11 | 3,3 V |
| I13 | Programmation | PC | U1 SWD | USB CN11 | 3,3 V |
| I14 | Tension batterie | U3 | U1 A1 | **H5** (option) | 0–2,6 V |
| I15 | IMU secondaire | MPU-6050 | U1 CN5-7/10 | **H6** (option) | 3,3 V |

## 3. I1 — Alimentation batterie (H1)

| Fil | De | Vers |
|---|---|---|
| +12 V | Jack DC de la batterie (rouge) | Bornier du shield, vis **VIN** |
| 0 V | Jack DC de la batterie (noir) | Bornier du shield, vis **GND** |

Le bornier du shield reste le **point de distribution unique** : il alimente les moteurs et porte le 12 V jusqu'à sa broche VIN de connecteur, d'où il repart vers la carte par la nappe H2.

> [!CAUTION]
> Ne **pas** couper le pont « Vin Connect » du shield : c'est lui qui relie le bornier à la broche VIN du connecteur, donc à la carte.

## 4. I2 — Nappe shield vers carte (H2)

**Onze fils.** Les deux extrémités sont repérées par **fonction**, jamais par le nom de la broche Arduino : les noms ne correspondent plus, et c'est le piège principal de ce montage.

| Fonction | Broche du shield | Broche de la carte | MCU | Signal | Sens |
|---|---|---|---|---|---|
| PWM gauche | D3 | **A3** | PC1 | LPTIM1_OUT | U1 → U2 |
| PWM droit | D11 | **D6** | PE0 | TIM16_CH1 | U1 → U2 |
| DIR gauche | D12 | **D2** | PD12 | GPIO | U1 → U2 |
| DIR droit | D13 | **D4** | PE4 | GPIO | U1 → U2 |
| BRAKE gauche | D9 | **D8** | PD13 | GPIO | U1 → U2 |
| BRAKE droit | D8 | **D7** | PB2 | GPIO | U1 → U2 |
| CS gauche | A0 | **A2** | PA5 | ADC1_IN10 | U2 → U1 |
| CS droit | A1 | **A0** | PC3 | ADC1_IN4 | U2 → U1 |
| +12 V | VIN | **VIN** (CN2-8) | — | — | U2 → U1 |
| +5 V | 5V | **5V** (CN2-5) | — | — | U1 → U2 |
| GND | GND | **GND** (CN2-6) | — | — | commun |

> [!WARNING]
> Le shield estampille « D3 » mais se branche sur **A3**, et « D11 » sur **D6**. Les broches D3 et D9 de la carte portent l'encodeur gauche, et D11/D12/D13 sont le bus SPI1 de l'écran. Un câblage « de même nom à même nom » détruirait l'écran et ferait tourner les moteurs au hasard.

Les deux PWM viennent de **deux périphériques différents** : TIM16 pour le droit, LPTIM1 pour le gauche. Ils ne sont pas synchrones en phase, ce qui est sans conséquence sur deux moteurs mécaniquement indépendants.

## 5. Commande des moteurs

| État | DIR | PWM | BRAKE | Effet |
|---|---|---|---|---|
| Avant | 1 | duty | 0 | Le moteur tourne dans le sens avant |
| Arrière | 0 | duty | 0 | Sens inverse |
| Roue libre | x | 0 | 0 | Moteur non alimenté |
| Frein | x | 0 | 1 | Enroulements court-circuités |

Les entrées du L298P commutent à un seuil de 2,3 V : les niveaux 3,3 V du MCU sont compatibles sans adaptation (à confirmer par T-E-08).

## 6. I7 — Mesure de courant

Chaque canal expose une tension proportionnelle au courant : **1,65 V/A**, pleine échelle 3,3 V à 2 A. Avec une référence ADC de 3,3 V et 12 bits :

- résolution ≈ 0,8 mA par LSB ;
- 2 A = code 4095 = saturation, ce qui coïncide avec la limite du L298P.

Le firmware convertit : $I = \frac{\mathrm{code}}{4095} \times 2{,}0$ A. Calibration par mesure réelle en T-E-09.

## 7. I8 et I9 — Encodeurs (dans H3 et H4)

Les quatre fils d'encodeur sortent du **même connecteur 6 broches** que l'alimentation du moteur : chaque moteur porte un harnais unique (H3 à gauche, H4 à droite).

| Signal | M1 (gauche) | M2 (droit) |
|---|---|---|
| Vcc encodeur (5 V) | CN5-6 | CN5-15 |
| GND encodeur | CN5-5 | CN5-16 |
| Canal A (jaune) | Arduino **D3** = PD14, TIM1_CH1 | CN5-14 = PA15, TIM2_CH1 |
| Canal B (blanc) | Arduino **D9** = PD15, TIM1_CH2 | **CN7-6** = PB3, TIM2_CH2 |

Les deux encodeurs sont décodés **en matériel** : TIM1 pour le gauche (16 bits), TIM2 pour le droit (32 bits), avec filtre d'entrée. Aucune interruption, aucun front perdu, aucun CPU consommé.

> [!WARNING]
> L'encodeur droit voie B arrive sur **PB3**, disponible uniquement sur le footprint Tag-Connect CN7 (pas 1,27 mm). Cela impose une brasure et la **désactivation de la trace SWO**. C'est le seul canal TIM2_CH2 accessible : PA1 est pris par l'écran, PB10 est un CH3.

> [!WARNING]
> Les sorties de l'encodeur sont des créneaux 0–5 V (alimentation 5 V). Les E/S du STM32WB5MMG sont réputées tolérantes 5 V, mais **le fichier de description MCU ne le documente pas** (AS-04). Vérifier avant de brancher ; en cas de doute, insérer un diviseur 2,2 kΩ / 3,3 kΩ par ligne. Un diviseur abaisse le niveau à 3,0 V et ne perturbe pas les fronts aux fréquences en jeu (≤ 8 kHz).

## 8. I11 — Écran OLED (SPI1)

L'écran SSD1315 128×64 est **câblé en dur sur la carte** et retrouve son bus complet puisque le shield n'y touche plus.

| Signal | MCU | Rôle |
|---|---|---|
| SCK | PA1 | horloge SPI1, 8 MHz |
| MOSI | PA7 | données écran |
| MISO | PB4 | non utilisé (écran en écriture seule) |
| CS | PH0 | sélection, actif bas |
| RST | PC8 | reset, actif bas |
| D/C | PC9 | donnée / commande |

> [!NOTE]
> PA7 est partagé avec l'entrée du pilote de LED RGB (TLC59731), sélectionné par PH1. PH1 reste forcé à 0 : la LED peut scintiller au rythme des écritures écran, sans conséquence électrique. Ne jamais appeler les fonctions `BSP_PWM_LED_*`.

Le SPI1 est configuré en maître, 8 bits, mode 0, prédiviseur 8 soit **8 MHz** — sous la limite de 10 MHz du SSD1315.

## 9. I10 — IMU embarquée

Aucun câblage : l'ISM330DHCX est sur le bus I2C3 interne (PB13 = SCL, PB11 = SDA, adresse 0x6B). Le même bus porte le capteur de température STTS22H et le ToF VL53L0X.

Son **INT1 (PD2)** sert de top de conversion : chaque donnée prête réveille la tâche de commande par EXTI2, à 1,66 kHz. C'est ce qui supprime l'attente de 1,2 ms liée à l'ODR (voir [02-system.md](./02-system.md) §7.2).

## 10. I12 et I13 — USB, télémétrie, programmation

| Connecteur | Usage | Remarque |
|---|---|---|
| CN11 (USB ST-LINK) | Programmation SWD + port COM virtuel | Alimente aussi la carte en 5 V si JP2 le permet |
| CN6 (USB USER) | Non utilisé | — |
| CN7 (Tag-Connect) | SWD alternatif **et PB3** | PB3 y est repiqué pour l'encodeur droit |

La télémétrie utilise **USART1** (PB6 TX, PB7 RX) à 115 200 bauds, 8N1, exposée par le ST-LINK comme port COM virtuel.

## 11. I14 et I15 — Options

**H5 — mesure de tension batterie** : diviseur 100 kΩ / 22 kΩ entre le +12 V et la masse, point milieu sur **A1 (PA2, ADC1_IN7)**. Rapport 0,180 : 14,4 V → 2,60 V, 12 V → 2,16 V, 10 V → 1,80 V. Courant de fuite ≈ 120 µA.

**H6 — IMU secondaire** : MPU-6050 sur CN5-7 (PB8, I2C1_SCL) et CN5-10 (PA10, I2C1_SDA). CN5 ne distribue que du **+5 V**, alors que le MPU-6050 exige 2,3–3,4 V : prévoir un régulateur 3,3 V sur la plaquette. Usage : validation croisée (T-F-22).

## 12. Matrice de conflits

Chaque broche du MCU n'a qu'un seul propriétaire. Il ne reste aucun conflit.

| Broche | Propriétaire retenu | Remarque |
|---|---|---|
| PA1 | SPI1_SCK (OLED) | — |
| PA2 | Tension batterie (H5) | était courant droit en v2 |
| PA5 | Courant gauche (H2) | était tension batterie en v2 |
| PA7 | SPI1_MOSI (OLED) | partagé avec la LED RGB |
| PA10 | I2C1_SDA (option H6) | libre en v1 |
| PA13, PA14 | SWD | — |
| PA15 | Encodeur droit A, TIM2_CH1 | — |
| PB2 | BRAKE droit (H2) | — |
| PB3 | Encodeur droit B, TIM2_CH2 | SWO perdu |
| PB4 | SPI1_MISO (OLED) | — |
| PB6, PB7 | USART1 VCP | — |
| PB8 | I2C1_SCL (option H6) | — |
| PB11, PB13 | I2C3 capteurs | — |
| PC1 | PWM gauche, LPTIM1_OUT | — |
| PC3 | Courant droit (H2) | — |
| PC8, PC9, PH0 | Écran (RST, D/C, CS) | — |
| PC12, PC13 | Boutons B1, B2 | — |
| PD2 | IMU_DRDY, EXTI2 | réveil de la boucle rapide |
| PD12 | DIR gauche (H2) | — |
| PD13 | BRAKE gauche (H2) | — |
| PD14 | Encodeur gauche A, TIM1_CH1 | — |
| PD15 | Encodeur gauche B, TIM1_CH2 | — |
| PE0 | PWM droit, TIM16_CH1 | — |
| PE4 | DIR droit (H2) | D4 = PE4, pas PE3 |
| PH1 | LED_SEL forcé bas | — |

> [!TIP]
> Les quatre broches du décodage logiciel v2 (PA0, PC10, PC11, PE3) sont désormais **libres**, ainsi que D5, D10, D14, D15, A4 et A5.

## 13. Règles de câblage

1. **Coupure d'alimentation avant tout câblage.**
2. **Masse commune unique** au bornier GND du shield.
3. **Repérer chaque fil par sa fonction aux deux extrémités** — impératif pour H2 et pour l'encodeur droit.
4. **Ne jamais connecter le 5 V de l'encodeur à une sortie du MCU** : le 5 V vient de CN5-6/15.
5. **Vérifier la polarité du jack** au multimètre avant la première connexion.
6. **Contrôler la continuité** de chaque harnais avant mise sous tension (T-E-04).
7. **La brasure PB3 sur CN7 doit être vérifiée avant tout essai moteur** : un faux contact sur la voie B fausse la mesure de vitesse.

## 14. Ordre de mise sous tension

1. Robot sur cales, roues libres, batterie débranchée, JP2 sur ARDUINO.
2. Brancher l'USB ST-LINK, vérifier l'énumération et la version (FR-18).
3. Vérifier l'écran : bannière visible.
4. Vérifier les deux encodeurs à la main : les compteurs doivent bouger dans le bon sens (T-E-14).
5. Débrancher l'USB, brancher la batterie : 12–14,4 V au bornier.
6. Vérifier 5 V et 3,3 V, absence d'échauffement en 30 s.
7. Mode IDLE : moteurs inertes, frein serré.
8. Seulement ensuite : armement.

## 15. Références

- [index.md](./index.md) — point d'entrée du dossier
- [08-pin-allocation.md](./08-pin-allocation.md) — vue par périphériques
- [02-system.md](./02-system.md), [04-stm32wb5m-pins-allocations.txt](./04-stm32wb5m-pins-allocations.txt), [06-connections_colors.md](./06-connections_colors.md)
- [sources/um2825-mb1292b.md](./sources/um2825-mb1292b.md) — brochages officiels
- [sources/stm32wb5mmg-pinout.md](./sources/stm32wb5mmg-pinout.md) — fonctions par broche
