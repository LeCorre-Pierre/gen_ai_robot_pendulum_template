---
title: STM32WB5MMG — fonctions disponibles par broche
description: Table des fonctions alternatives extraite du fichier CubeMX, et conséquences sur les timers PWM et encodeurs.
tags:
  - source
  - stm32wb5mmg
  - brochage
  - cubeMX
  - timers
status: validated
source_file: parts/STM32WB5MMGHx.xml
---
# STM32WB5MMG — fonctions disponibles par broche

Table extraite par script du fichier de description MCU fourni par ST (`STM32WB5MMGHx.xml`, format CubeMX), qui fait foi pour les fonctions alternatives. Le script d'extraction est `tools/pinmap.py` ; le fichier complet des 86 broches s'obtient avec `python tools/pinmap.py --all`.

## Broches utilisées par le projet

| Broche | Position LGA86 | Fonctions pertinentes |
|---|---|---|
| PA0 | 3 | TIM2_CH1, TIM2_ETR, ADC1_IN5, WKUP1, GPIO |
| PA1 | 2 | TIM2_CH2, SPI1_SCK, ADC1_IN6, GPIO |
| PA2 | 1 | ADC1_IN7, TIM2_CH3, LPUART1_TX, GPIO |
| PA5 | 54 | ADC1_IN10, TIM2_CH1, SPI1_SCK, GPIO |
| PA7 | 52 | TIM17_CH1, TIM1_CH1N, SPI1_MOSI, ADC1_IN12, GPIO |
| PA10 | 28 | I2C1_SDA, TIM1_CH3, USART1_RX, GPIO |
| PB4 | 20 | SPI1_MISO, TIM17_BKIN, I2C3_SDA, SYS_JTRST, GPIO |
| PB8 | 14 | I2C1_SCL, TIM16_CH1, TIM1_CH2N, GPIO |
| PB10 | 47 | TIM2_CH3, I2C3_SCL, LPUART1_RX, SPI2_SCK, GPIO |
| PB11 | 46 | I2C3_SDA, TIM2_CH4, GPIO |
| PB13 | 35 | I2C3_SCL, TIM1_CH1N, GPIO |
| PC1 | 9 | ADC1_IN2, I2C3_SDA, LPUART1_TX, LPTIM1_OUT, GPIO |
| PC3 | 7 | ADC1_IN4, LPTIM1_ETR, LPTIM2_ETR, GPIO |
| PC4 | 49 | ADC1_IN13, GPIO |
| PC5 | 45 | ADC1_IN14, WKUP5, GPIO |
| PC8 | 83 | GPIO (LCD_SEG26, TSC_G4_IO3) |
| PC9 | 69 | TIM1_BKIN, USB_NOE, GPIO |
| PC10 | 22 | GPIO (LCD_COM4, TSC_G3_IO2) |
| PC11 | 23 | GPIO, EXTI11 (LCD_COM5, TSC_G3_IO3) |
| PC12 | 24 | GPIO, WKUP3 (bouton B1) |
| PC13 | 40 | GPIO, WKUP2 (bouton B2) |
| PD2 | 68 | GPIO, EXTI (INT IMU) |
| PD9 | 74 | GPIO, EXTI (INT ToF) |
| PD12 | 66 | GPIO (LPTIM2_IN1) |
| PD13 | 65 | GPIO (LPTIM2_OUT, TSC_G6_IO4) |
| PD14 | 63 | TIM1_CH1, GPIO |
| PD15 | 76 | TIM1_CH2, GPIO |
| PE0 | 79 | TIM16_CH1, TIM1_ETR, GPIO |
| PE1 | 64 | TIM17_CH1, GPIO (DRDY température) |
| PE3 | 72 | GPIO uniquement |
| PH0 | 61 | GPIO uniquement (NSS OLED) |
| PH1 | 62 | GPIO uniquement (sélection LED) |

## Conséquences de conception

1. **Un seul timer motorisé disponible par broche PWM** : PD14 ne propose que TIM1_CH1, PA7 que TIM17_CH1. Les deux canaux PWM viennent donc de deux timers différents.
2. **Aucune paire CH1/CH2 libre pour le mode encodeur matériel** : TIM1_CH1/CH2 sortent sur PA8/PA9 (micro MEMS, non exposés) et TIM2_CH1/CH2 sur PA0/PA1 — or PA1 est pris par le Motor Shield. Le décodage quadratique des encodeurs se fera donc **en logiciel par interruptions EXTI**.
3. **PE3 n'a aucune fonction alternative** : parfait pour un signal d'encodeur (aucun conflit de fonction), et disponible sur CN5.
4. Le fichier XML ne renseigne pas la tolérance 5 V des E/S : ce point reste une **hypothèse à vérifier** (AS-07).

## Timers du STM32WB55

Le STM32WB55 dispose de TIM1, TIM2, TIM16 et TIM17 (pas de TIM3/TIM4). TIM2 est 32 bits ; TIM1 est le timer de contrôle moteur. Seuls TIM1 et TIM2 possèdent une interface encodeur matérielle.

## Source

- Fichier local : `parts/STM32WB5MMGHx.xml` (description MCU CubeMX, `RefName="STM32WB5MMGHx"`, `Package="LGA86"`)
- Référence : RM0434 (reference manual STM32WB55), `parts/rm0434-STM32WB55.pdf`
