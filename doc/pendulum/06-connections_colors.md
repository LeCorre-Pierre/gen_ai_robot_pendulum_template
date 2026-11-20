---
title: 06 — Code couleur du câblage
description: "Palette, harnais H1 à H6 en allocation v3 : nappe de 11 fils, encodeurs TIM1/TIM2, règles de repérage et contrôles."
tags:
  - cablage
  - couleurs
  - harnais
  - assemblage
status: validated
version: "3.0"
owner: chef de projet
date: 2026-11-19
---
# 06 — Code couleur du câblage

Proposition de code couleur pour les six harnais du robot. L'objectif est simple : pouvoir débrancher, rebrancher et dépanner sans schéma sous les yeux, y compris six mois plus tard.

> [!IMPORTANT]
> **Règle d'or : on ne recolore jamais un signal existant.** Les six fils sortent déjà du motoréducteur avec des couleurs imposées par Pololu. Toute rallonge reprend **exactement** ces couleurs, sinon la continuité visuelle est rompue au milieu du harnais — et c'est précisément là que naissent les erreurs.

## 1. Contrainte imposée par le matériel

Le câble du motoréducteur Pololu 1443 comporte six conducteurs de couleur fixe :

| Couleur d'origine | Fonction |
|---|---|
| Rouge | Moteur + |
| Noir | Moteur − |
| Vert | Encodeur GND |
| Bleu | Encodeur Vcc |
| Jaune | Encodeur sortie A |
| Blanc | Encodeur sortie B |

Ces couleurs sont **non négociables** : elles sont serties dans le connecteur du moteur. Le code couleur du projet se construit donc **autour** d'elles, pas contre elles.

## 2. Palette du projet

| Net | Couleur | Code | Section | Pourquoi cette couleur |
|---|---|---|---|---|
| +12 V puissance | Rouge | `#D62828` | 0,75 mm² | Convention universelle du positif |
| GND puissance | Noir | `#1A1A1A` | 0,75 mm² | Convention universelle de la masse |
| +5 V logique | Orange | `#EA580C` | 0,25 mm² | Différent du 12 V, jamais confondu |
| Signaux de la nappe H2 | Gris | `#6B7280` | 0,25 mm² | Huit signaux dans un même faisceau : le manchon identifie, pas la couleur |
| Encodeur Vcc (+5 V) | Bleu | `#1D4ED8` | 0,25 mm² | Imposé par le câble moteur |
| Encodeur GND | Vert | `#15803D` | 0,25 mm² | Imposé par le câble moteur |
| Encodeur A | Jaune | `#EAB308` | 0,25 mm² | Imposé par le câble moteur |
| Encodeur B | Blanc | `#F1F5F9` | 0,25 mm² | Imposé par le câble moteur |
| Mesure batterie | Violet | `#7C3AED` | 0,14 mm² | Signal analogique, jamais confondu avec le rouge |
| I2C SDA (option) | Brun | `#78350F` | 0,14 mm² | Paire distincte |
| I2C SCL (option) | Rose | `#DB2777` | 0,14 mm² | Compagnon du brun |

```html preview
<div style="font-family:system-ui,sans-serif;padding:16px;color:var(--foreground)">
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px">
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#D62828"></div>
      <div style="padding:8px;font-size:12px"><b>+12 V</b><br/>rouge · 0,75 mm²</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#1A1A1A"></div>
      <div style="padding:8px;font-size:12px"><b>GND puissance</b><br/>noir</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#EA580C"></div>
      <div style="padding:8px;font-size:12px"><b>+5 V</b><br/>orange</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#6B7280"></div>
      <div style="padding:8px;font-size:12px"><b>Signaux H2</b><br/>gris · S1 à S8</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#1D4ED8"></div>
      <div style="padding:8px;font-size:12px"><b>Vcc encodeur</b><br/>bleu · 5 V</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#15803D"></div>
      <div style="padding:8px;font-size:12px"><b>GND encodeur</b><br/>vert</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#EAB308"></div>
      <div style="padding:8px;font-size:12px"><b>Encodeur A</b><br/>jaune</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#F1F5F9"></div>
      <div style="padding:8px;font-size:12px"><b>Encodeur B</b><br/>blanc</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#7C3AED"></div>
      <div style="padding:8px;font-size:12px"><b>Mesure batterie</b><br/>violet</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#78350F"></div>
      <div style="padding:8px;font-size:12px"><b>I2C SDA</b><br/>brun (option)</div>
    </div>
    <div style="border:1px solid var(--border);border-radius:10px;overflow:hidden">
      <div style="height:34px;background:#DB2777"></div>
      <div style="padding:8px;font-size:12px"><b>I2C SCL</b><br/>rose (option)</div>
    </div>
  </div>
</div>
```

> [!NOTE]
> **Pourquoi les huit signaux de la nappe sont tous gris ?** Parce qu'il faut huit couleurs distinctes pour des fils qui passent dans le même faisceau, et que les six couleurs du moteur sont déjà prises. Un code à onze couleurs serait illisible. Ici, c'est le **manchon numéroté** qui porte l'information, la couleur ne sert qu'à distinguer une alimentation d'un signal.

## 3. Les six harnais

```mermaid
flowchart LR
  BAT["Batterie 12 V"] -->|H1 rouge noir| BORN["Bornier du shield"]
  BORN -->|H2 nappe 11 fils| DK["MB1292B"]
  BORN -->|H3 puissance| M1["Moteur gauche"]
  BORN -->|H4 puissance| M2["Moteur droit"]
  M1 -->|H3 encodeur D3 D9| ARD["Header Arduino"]
  M2 -->|H4 encodeur CN5-14 et CN7-6| CN5["CN5 et CN7"]
  DK -->|SPI1 interne| OLED["Ecran OLED"]
  BAT -.->|H5 violet option| ARD
  MPU["MPU-6050"] -.->|H6 brun rose option| CN5
```

### H1 — Alimentation batterie

| Fil | Couleur | De | Vers | Longueur |
|---|---|---|---|---|
| +12 V | rouge | Jack batterie | Bornier shield, vis VIN | 300 mm |
| 0 V | noir | Jack batterie | Bornier shield, vis GND | 300 mm |

### H2 — Nappe shield vers carte

Onze fils, dont huit signaux. **Repérage par fonction obligatoire** : les noms de broches ne correspondent plus.

| Repère | Fonction | Couleur | Broche shield | Broche carte |
|---|---|---|---|---|
| S1 | PWM gauche | gris | D3 | **A3** |
| S2 | PWM droit | gris | D11 | **D6** |
| S3 | DIR gauche | gris | D12 | **D2** |
| S4 | DIR droit | gris | D13 | **D4** |
| S5 | BRAKE gauche | gris | D9 | **D8** |
| S6 | BRAKE droit | gris | D8 | **D7** |
| S7 | CS gauche | gris | A0 | **A2** |
| S8 | CS droit | gris | A1 | **A0** |
| — | +12 V | rouge | VIN | VIN (CN2-8) |
| — | +5 V | orange | 5V | 5V (CN2-5) |
| — | GND | noir | GND | GND (CN2-6) |

Longueur : 200 mm, ou 250 mm si les cartes sont espacées sur le plateau.

### H3 — Moteur gauche

| Fil | Couleur | De | Vers | Longueur |
|---|---|---|---|---|
| Moteur + | rouge | Connecteur moteur M1 | Bornier shield A+ | 250 mm |
| Moteur − | noir | Connecteur moteur M1 | Bornier shield A− | 250 mm |
| Encodeur Vcc | bleu | Connecteur moteur M1 | CN5-6 | 450 mm |
| Encodeur GND | vert | Connecteur moteur M1 | CN5-5 | 450 mm |
| Encodeur A | jaune | Connecteur moteur M1 | D3 (PD14, TIM1_CH1) | 450 mm |
| Encodeur B | blanc | Connecteur moteur M1 | D9 (PD15, TIM1_CH2) | 450 mm |

### H4 — Moteur droit

| Fil | Couleur | De | Vers | Longueur |
|---|---|---|---|---|
| Moteur + | rouge | Connecteur moteur M2 | Bornier shield B+ | 250 mm |
| Moteur − | noir | Connecteur moteur M2 | Bornier shield B− | 250 mm |
| Encodeur Vcc | bleu | Connecteur moteur M2 | CN5-15 | 450 mm |
| Encodeur GND | vert | Connecteur moteur M2 | CN5-16 | 450 mm |
| Encodeur A | jaune | Connecteur moteur M2 | CN5-14 (PA15, TIM2_CH1) | 450 mm |
| Encodeur B | blanc | Connecteur moteur M2 | CN7-6 (PB3, TIM2_CH2) | 500 mm |

### H5 — Mesure de tension batterie (option)

| Fil | Couleur | De | Vers | Longueur |
|---|---|---|---|---|
| Point milieu du diviseur | violet | Jonction 100 k / 22 k | A1 (PA2, ADC1_IN7) | 200 mm |
| Masse | noir | Masse du diviseur | CN5-16 | 200 mm |

### H6 — Liaison I2C optionnelle

| Fil | Couleur | De | Vers | Longueur |
|---|---|---|---|---|
| SDA | brun | MPU-6050 SDA | CN5-10 (PA10) | 250 mm |
| SCL | rose | MPU-6050 SCL | CN5-7 (PB8) | 250 mm |

## 4. Règles de repérage

1. **Étiqueter les deux extrémités** de chaque fil avec un manchon : `<harnais>-<repère>`, par exemple `H2-S2` ou `H3-D3`.
2. **Poser une gaine de couleur** sur chaque harnais et y inscrire son identifiant au marqueur indélébile.
3. **Toujours dans le même ordre** dans un connecteur : Vcc, GND, A, B. Un connecteur monté à l'envers est ainsi immédiatement visible.
4. **Ne jamais utiliser le même vert pour deux masses différentes dans le même connecteur** : la masse encodeur (vert) et la masse de puissance (noir) ne se croisent qu'au bornier du shield.
5. **Un fil = un seul brin** : pas de fil doublé pour « passer plus de courant ». Si la section est insuffisante, changer de fil.
6. **Pour H2 uniquement** : vérifier trois fois, à froid, que `S1` va de D3 à **A3** et `S2` de D11 à **D6** — jamais de même nom à même nom.

## 5. Contrôles avant mise sous tension

| # | Contrôle | Outil |
|---|---|---|
| C1 | Polarité du jack batterie | Multimètre, continuité |
| C2 | Absence de court-circuit entre +12 V et GND | Multimètre, ohmmètre |
| C3 | Continuité de chaque fil du harnais | Multimètre, mode bip |
| C4 | Absence de continuité entre deux fils voisins | Multimètre |
| C5 | Les 6 fils du moteur gauche sont repérés | Visuel |
| C6 | Les 6 fils du moteur droit sont repérés | Visuel |
| C7 | Correspondance exacte des 11 fils de H2 | Tableau §3, un fil à la fois |
| C8 | Tension du 5 V encodeur (hors charge) | Multimètre |
| C9 | Tension du 3,3 V carte | Multimètre |

Ces contrôles correspondent aux tests T-E-03, T-E-04 et T-E-25 du [plan de test](./10-test-plan.md).

## 6. Erreurs à ne pas commettre

> [!CAUTION]
> **Le bleu est du 5 V, pas du 3,3 V.** Une erreur de repérage qui enverrait le bleu sur une entrée analogique du MCU injecterait 5 V dans un convertisseur prévu pour 3,3 V.

> [!CAUTION]
> **Ne jamais câbler « de même nom à même nom » sur H2.** Le shield D11 sur la carte D11 brancherait le PWM droit sur la ligne MOSI de l'écran. Voir le tableau §3.

> [!WARNING]
> **Le vert n'est pas la terre de puissance.** C'est la masse de l'encodeur. Les deux sont réunies au niveau de la carte, mais les confondre dans un connecteur revient à faire passer le courant moteur dans un fil de 0,25 mm².

> [!NOTE]
> Le blanc est peu visible sur fond clair et se salit vite. Sur les harnais exposés, le remplacer par du gris clair `#CBD5E1` — même fonction, meilleure lisibilité. Attention : gris clair ne veut pas dire gris de la nappe.

## 7. Références

- [index.md](./index.md) — point d'entrée du dossier
- [03-boards-interfaces.md](./03-boards-interfaces.md) — correspondance broche à broche
- `cablage_robot_pendule.pptx` — aide-mémoire de câblage (à la racine du dépôt, hors base de connaissances)
- [sources/composants.md](./sources/composants.md) — couleurs d'origine des câbles moteur
