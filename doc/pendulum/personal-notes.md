---
title: Notes personnelles
description: Réflexion sur les trois révisions de l'allocation des broches, et sur le passage à FreeRTOS.
tags:
  - notes
  - retrospective
  - allocation
  - freertos
status: note
date: 2026-11-19
---
# Notes personnelles

> [!WARNING]
> Notes libres, non normatives. Elles expliquent des choix et des erreurs, elles ne constituent pas une spécification. En cas de contradiction avec [01](./01-requirements.md) à [11](./11-test-environment.md), ce sont les documents numérotés qui font foi.

## 2026-11-19 — L'allocation des broches n'était pas idéale

Trois révisions en une journée, et à chaque fois pour la même raison : j'ai dessiné le brochage avant d'avoir listé les périphériques.

**v1 — le shield embroché.** C'était élégant : zéro fil, zéro erreur de brochage. Sauf que le Motor Shield réclame D11, D12 et D13, qui sont PA7, PB4 et PA1 — c'est-à-dire le bus SPI1 de l'écran OLED. J'ai donc sacrifié l'écran pour économiser huit fils. Mauvais arbitrage : l'écran est le seul retour visuel du robot, et on m'a dit clairement qu'il en fallait un.

**v2 — le shield en nappe.** J'ai récupéré l'écran en dés-embroquant le shield, puis j'ai gardé un décodage quadratique **logiciel** sur quatre EXTI. Or TIM1_CH1/CH2 sortent sur PD14/PD15 (D3/D9) et TIM2_CH1/CH2 sur PA15/PB3. J'ai écrit 15 000 interruptions par seconde pour refaire ce que le matériel intègre déjà dans un compteur. C'est le genre d'erreur qu'on ne voit pas quand on ne vérifie que la faisabilité électrique.

**v3 — les encodeurs en matériel.** TIM1 et TIM2 en interface encodeur, PWM sur TIM16 et LPTIM1. C'est la bonne allocation. Elle coûte une brasure sur le Tag-Connect CN7 pour PB3, et c'est un bien meilleur prix que 15 kHz d'interruptions et un front perdu de temps en temps.

### Ce que j'en retiens

1. **Lister les périphériques avant les broches.** Qui a besoin d'un timer ? d'un canal ADC ? d'un bus ? Ensuite seulement, placer. L'ordre inverse oblige à recommencer.
2. **Vérifier la contrainte matérielle avant de l'accepter.** Le conflit OLED/shield était dans deux tables de l'UM2825 ; je l'ai trouvé tard parce que j'ai commencé par le câblage.
3. **Sur ce MCU précis :** TIM1 et TIM2 sont les deux seuls timers à interface encodeur ; si les deux y passent, il ne reste que TIM16 et LPTIM1 pour le PWM. L'écran monopolise PA1/PA7/PB4 en dur, et le vrai chip select est PH0 — pas D10, contrairement à ce que laisse croire la table 19.
4. **La table 19 de l'UM2825 est fausse sur D4.** C'est PE4, pas PE3. La source fiable est le variant du core Arduino STM32, pas le manuel.

## 2026-11-19 — Passage à FreeRTOS

Décision : le firmware passe sous FreeRTOS. Ce n'est pas un caprice : avec trois sorties (console, télémétrie, écran) et une boucle à 200 Hz, un ordonnanceur coopératif maison finit toujours par faire passer le rendu de l'écran avant la commande. Un écran qui prend 1 ms tous les 100 ms, c'est 20 % d'une période de 5 ms si on l'exécute au mauvais moment.

Conséquences que je note ici pour ne pas les oublier :

- La boucle de commande devient une **tâche** de plus haute priorité, réveillée par LPTIM2 à 200 Hz (notification directe, pas de sémaphore).
- **SysTick appartient à FreeRTOS.** La base de temps du HAL passe donc sur TIM17, sinon `HAL_GetTick` et l'ordonnanceur se marchent dessus.
- LPTIM2 doit rester à une priorité **numériquement ≥ configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY** (5), sinon `xTaskNotifyFromISR` est illégal.
- L'écran et la télémétrie ne doivent jamais appeler une fonction bloquante dans la tâche de commande. Si un jour l'écran scintille pendant un déséquilibre, c'est que cette règle a été violée.
