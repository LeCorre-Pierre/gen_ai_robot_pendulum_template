---
title: Campagne de mesure — zone morte moteur
description: "Analyse du jeu de données motors-deadzone.json : protocole, zone morte 0,28, gain moteur et asymétrie gauche/droite."
tags:
  - source
  - mesure
  - moteur
  - identification
  - zone-morte
status: validated
source_file: parts/motors-deadzone.json
---
# Campagne de mesure — zone morte moteur

Jeu de données fourni : `parts/motors-deadzone.json`, 6 511 échantillons à 100 Hz (10 ms), 65 s d'essai, champs `ts_ms`, `drive` (consigne normalisée −1…+1), `vel_l`, `vel_r` (counts par période de 10 ms), `phase`.

## Protocole reconstitué

| Phase | Durée | Consigne | Interprétation |
|---|---|---|---|
| 0 | 0,5 s | 0 | repos |
| 1 | 5 s | rampe +0,01 → +0,25 | **aucun mouvement** |
| 2 | 3 s | rampe +0,30 → +1,00 | démarrage du mouvement |
| 3 | 0,5 s | +1,00 | plein régime |
| 4 | 2,8 s | +0,95 → +0,30 | décélération |
| 5–7 | 10 s | 0 puis −0,01 → −0,25 | repos / rampe négative |
| 8–10 | 6,3 s | −0,30 → −1,00 → −0,30 | symétrique |
| 13–16 | 30 s | balayages sinusoïdaux | réponse dynamique |

## Résultats mesurés

| Grandeur | Valeur | Méthode |
|---|---|---|
| Zone morte statique | **≈ 0,25 – 0,30** de duty | aucun mouvement avant 0,30 |
| Vitesse à duty = 1,0 | **≈ 75,6 counts / 10 ms** | moyenne de la phase 3 |
| Écart gauche/droite à pleine vitesse | 75,8 vs 71,1 counts/10 ms (≈ 6 %) | phase 3 |
| Symétrie avant/arrière | −75,4 counts/10 ms à duty −1,0 | phase 9 |
| Échantillons à l'arrêt avec counts parasites | 20 % des échantillons idle (±1 count) | phase 0 |

## Modèle retenu

La vitesse de sortie suit approximativement :

$$v \approx K_v \cdot (u - u_{dz}\cdot \mathrm{sign}(u))$$

avec $u_{dz} \approx 0{,}28$ et $K_v \approx 1{,}60\ \mathrm{(m/s)/duty}$.

Conversion : 1856 counts/tour sur une roue de Ø 90 mm (0,2827 m de développement) donne **6 564 counts/m** ; 7 560 counts/s = **1,152 m/s**.

## Limites de l'essai

- Essai réalisé sur banc, **roues en l'air ou au sol ?** non documenté : le modèle devra être re-identifié robot monté (test T-F-03).
- Les 6 % d'écart gauche/droite imposent une **calibration par roue** (gains séparés), pas un gain commun.
- Les counts parasites à l'arrêt (±1) sont du bruit d'encodeur : prévoir un seuil mort de vitesse.

## Scripts d'analyse

- `tools/analyze_deadzone.py` — statistiques par niveau de consigne
- `tools/analyze_deadzone2.py` — statistiques par phase et régression

## Source

- Fichier local : `parts/motors-deadzone.json` (campagne fournie avec le projet)
