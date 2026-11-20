---
title: Composants disponibles — fiches de référence
description: "Consolidation des fiches pièces : motoréducteurs Pololu, roues, Motor Shield L298P, batterie Ni-MH, châssis, MPU-6050."
tags:
  - source
  - composants
  - moteur
  - batterie
  - motor-shield
status: validated
source_file: parts/
---
# Composants disponibles — fiches de référence

Reprise consolidée des fiches `parts/*.md` fournies pour le projet. Chaque section est la source des exigences et des interfaces.

## 1. Motoréducteurs Pololu 1443 (×2)

| Caractéristique | Valeur |
|---|---|
| Type | Moteur CC balais 12 V, réducteur métal 29:1 |
| Encodeur | Quadratique 2 voies, effet Hall, **64 CPR** arbre moteur |
| Résolution sortie | **1856 counts/tour** (64 × 29) |
| Vitesse à vide (12 V) | 350 tr/min |
| Courant à vide | 300 mA |
| Courant de blocage | **5 A** |
| Couple de blocage | 8 kg·cm ≈ **0,784 N·m** |
| Arbre | 6 mm, méplat type D, longueur 15,5 mm |
| Corps | Ø 37 mm × 52 mm (+ ~20 mm d'encodeur) |
| Câbles | 6 fils de 28 cm, connecteur 1×6 au pas 2,54 mm |

Couleurs des fils moteur/encodeur :

| Couleur | Fonction |
|---|---|
| Rouge | Moteur + |
| Noir | Moteur − |
| Vert | Encodeur GND |
| Bleu | Encodeur Vcc (3,5 – 20 V) |
| Jaune | Encodeur sortie A |
| Blanc | Encodeur sortie B |

L'encodeur consomme 10 mA maximum ; ses sorties sont des créneaux 0…Vcc, déphasés de 90°.

## 2. Roues Pololu 1435

Paire de roues Ø 90 mm × 10 mm, noires, alésage compatible arbre 6 mm à méplat. Non imprimées, réutilisées.

## 3. Motor Shield Arduino R3 (L298P)

| Caractéristique | Valeur |
|---|---|
| Pilote | L298P, double pont complet |
| Tension moteur | 5 à 12 V (limite absolue 18 V aux bornes) |
| Courant | **2 A par canal**, 4 A total |
| Mesure de courant | 1,65 V/A, pleine échelle 3,3 V à 2 A |
| Frein | Actif haut (court-circuite le moteur) |

Brochage du shield :

| Fonction | Canal A | Canal B |
|---|---|---|
| Direction | D12 | D13 |
| PWM | D3 | D11 |
| Frein | D9 | D8 |
| Mesure de courant | A0 | A1 |

Le shield est alimenté **uniquement par une source externe** : le bornier VIN alimente les moteurs et peut aussi alimenter la carte hôte via le pin VIN du connecteur Arduino (pont « Vin Connect » soudé par défaut).

> [!CAUTION]
> Le L298P chute environ 1,8 à 3 V entre son alimentation et le moteur. À 2 A, il dissipe plusieurs watts et nécessite un refroidissement. Le couple maximal du moteur (5 A de blocage) est **inaccessible** avec ce shield.

## 4. Batterie Ni-MH 12 V / 3800 mAh

| Paramètre | Valeur |
|---|---|
| Tension nominale | 12 V (10 éléments) |
| Capacité | 3800 mAh |
| Section | ovale 50 × 25 mm |
| Longueur | 215 mm |
| Connecteur | jack DC barillet, câbles rouge/noir |

Position prévue : en haut du châssis, axe longitudinal parallèle à l'axe des roues.

## 5. Châssis

| Paramètre | Valeur |
|---|---|
| Hauteur totale | 350 mm (axe → sommet) |
| Entraxe roues | 200 mm |
| Ossature | 4 tiges filetées M4 |
| Empreinte carte | MB1292B ≈ 80 × 80 mm, 4 trous M2.5 |

## 6. MPU-6050 (breakout SparkFun)

| Caractéristique | Valeur |
|---|---|
| Accéléromètre | 3 axes, ±2 / ±4 / ±8 / ±16 g |
| Gyroscope | 3 axes, ±250 à ±2000 °/s |
| Alimentation | **2,3 – 3,4 V** (pas de régulateur embarqué) |
| Interface | I2C, adresse 0x68 (AD0 bas) ou 0x69 |
| Particularité | DMP intégré (non utilisé ici) |

Capteur disponible mais **non retenu comme IMU principale** : voir la décision D-03 dans [02-system.md](../02-system.md).

## Sources

- `parts/motors-encoders.md` — [Pololu 1443](https://www.pololu.com/product/1443)
- `parts/wheel.md` — [Pololu 1435](https://www.pololu.com/product/1435)
- `parts/arduino_motor_shield_rev3.md` — [Arduino Motor Shield Rev3](https://docs.arduino.cc/hardware/motor-shield-rev3/)
- `parts/battery.md`, `parts/chassis-dimensions.md`
- `parts/mpu-6050.md` — [SparkFun MPU-6050](https://www.sparkfun.com/sparkfun-triple-axis-accelerometer-and-gyro-breakout-mpu-6050.html)
