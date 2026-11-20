---
title: Robot pendule inverse à deux roues
description: "Point d'entrée du dossier : le robot en bref, la carte des documents, l'ordre de lecture et l'état d'avancement."
tags:
  - index
  - robot-pendule
  - projet
  - documentation
status: validated
date: 2026-11-19
---
# Robot pendule inverse à deux roues

Dossier de conception complet d'un robot auto-équilibré construit à partir du matériel disponible : carte MB1292B (STM32WB5MMG), Motor Shield R3 (L298P), deux motoréducteurs Pololu 37D et une batterie Ni-MH 12 V.

> [!NOTE]
> **La base de connaissances est la référence.** Le site HTML à la racine du dépôt n'en est qu'un visualisateur : toute correction se fait ici, puis le site est régénéré.

## Le robot en bref

```html preview
<div style="font-family:system-ui,sans-serif;padding:16px;color:var(--foreground)">
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px">
    <div style="padding:14px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)">
      <div style="font-size:12px;color:var(--muted-foreground)">Hauteur</div>
      <div style="font-size:26px;font-weight:700;color:var(--chart-1)">350 mm</div>
    </div>
    <div style="padding:14px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)">
      <div style="font-size:12px;color:var(--muted-foreground)">Masse estimée</div>
      <div style="font-size:26px;font-weight:700;color:var(--chart-2)">1,75 kg</div>
    </div>
    <div style="padding:14px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)">
      <div style="font-size:12px;color:var(--muted-foreground)">Boucle</div>
      <div style="font-size:26px;font-weight:700;color:var(--chart-3)">200 Hz</div>
    </div>
    <div style="padding:14px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)">
      <div style="font-size:12px;color:var(--muted-foreground)">Pôle instable</div>
      <div style="font-size:26px;font-weight:700;color:var(--chart-5)">5,4 rad/s</div>
    </div>
  </div>
</div>
```

## Carte du dossier

| Document | Contenu |
|---|---|
| [01-requirements.md](./01-requirements.md) | Exigences, hypothèses, risques, traçabilité |
| [02-system.md](./02-system.md) | Vue système, commande, budgets, décisions |
| [03-boards-interfaces.md](./03-boards-interfaces.md) | Interconnexions et matrice de conflits |
| [04-stm32wb5m-pins-allocations.txt](./04-stm32wb5m-pins-allocations.txt) | Allocation des broches, forme machine |
| [05-stm32wb5m.ioc](./05-stm32wb5m.ioc) | Projet CubeMX de l'allocation |
| [06-connections_colors.md](./06-connections_colors.md) | Code couleur et harnais |
| [07-mb1292b-controller.md](./07-mb1292b-controller.md) | Architecture et fichiers du firmware |
| [08-pin-allocation.md](./08-pin-allocation.md) | Allocation des broches, révision 3 (encodeurs matériels) — proposition |
| [10-test-plan.md](./10-test-plan.md) | Plan de test exhaustif et fonctionnel |
| [personal-notes.md](./personal-notes.md) | Notes personnelles : rétrospective des allocations et choix du RTOS |
| [11-test-environment.md](./11-test-environment.md) | Banc, instruments, protocoles |
| [12-plan-implementation.md](./12-plan-implementation.md) | Plan progressif en 11 phases, critère de sortie par phase |

```mermaid
flowchart TD
  IDX["index"] --> RQ["01 exigences"]
  RQ --> SY["02 systeme"]
  SY --> IF["03 interconnexions"]
  IF --> AL["04 allocation"]
  AL --> IO["05 ioc"]
  IF --> CO["06 couleurs"]
  SY --> FW["07 firmware"]
  RQ --> TP["10 plan de test"]
  TP --> TE["11 environnement"]
  SRC["sources"] -.-> RQ
  SRC -.-> SY
  SRC -.-> FW
```

## Par où commencer

1. **Comprendre le défi** : [02-system.md](./02-system.md) §1 et §6 expliquent pourquoi un pendule inverse est instable et comment la boucle le stabilise.
2. **Câbler** : [03-boards-interfaces.md](./03-boards-interfaces.md) puis [06-connections_colors.md](./06-connections_colors.md).
3. **Programmer** : [07-mb1292b-controller.md](./07-mb1292b-controller.md) pour l'architecture, [05-stm32wb5m.ioc](./05-stm32wb5m.ioc) pour la configuration, puis [12-plan-implementation.md](./12-plan-implementation.md) pour l'ordre des phases.
4. **Vérifier** : [10-test-plan.md](./10-test-plan.md), dans l'ordre — exhaustif d'abord, fonctionnel ensuite.

## Sources

Toutes les affirmations techniques s'appuient sur des documents conservés dans la base :

| Source | Objet |
|---|---|
| [sources/um2825-mb1292b.md](./sources/um2825-mb1292b.md) | Manuel de la carte MB1292B |
| [sources/stm32wb5mmg-pinout.md](./sources/stm32wb5mmg-pinout.md) | Fonctions par broche du MCU |
| [sources/composants.md](./sources/composants.md) | Fiches des pièces |
| [sources/campagne-zone-morte.md](./sources/campagne-zone-morte.md) | Mesures moteur |

## État d'avancement

| Jalon | État |
|---|---|
| Conception système | Terminé |
| Câblage documenté | Terminé, à valider par T-E-04 |
| Configuration CubeMX | Terminée, validée par script |
| Firmware | Squelette de bring-up fourni, compile ; plan en 11 phases, phase 0 à faire |
| Assemblage mécanique | En attente du châssis 3D |
| Tests | Planifiés, non exécutés |

## Conventions documentaires

- Les exigences portent un identifiant `FR-`, `NFR-`, `CN-`, `AS-` ou `RSK-`.
- Les tests portent `T-E-` (exhaustif), `T-A-` (analyse) ou `T-F-` (fonctionnel).
- Les décisions d'architecture portent `D-` et sont justifiées dans [02-system.md](./02-system.md) §8.
- Toute valeur numérique non mesurée est déclarée comme hypothèse et liée à un test.
