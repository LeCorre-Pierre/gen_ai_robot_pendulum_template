---
title: 08 — Allocation des broches (révision 3)
description: "Allocation par périphériques (v3.1) : encodeurs matériels TIM1/TIM2, PWM TIM16/LPTIM1, réveil 200 Hz LPTIM2, HAL sur TIM17, FreeRTOS."
tags:
  - allocation
  - brochage
  - stm32
  - peripheriques
  - proposition
status: validated
version: "3.1"
owner: chef de projet
date: 2026-11-19
---
# 08 — Allocation des broches (révision 3)

Proposition d'allocation par périphériques, dans le format de travail retenu. Elle remplace le plan de brochage de [04-stm32wb5m-pins-allocations.txt](./04-stm32wb5m-pins-allocations.txt) et de [05-stm32wb5m.ioc](./05-stm32wb5m.ioc), qui restent à régénérer.

> [!IMPORTANT]
> **Ce qui change par rapport à la révision 2 :** les deux encodeurs passent en **interface quadrature matérielle** (TIM1 et TIM2) au lieu d'un décodage logiciel par EXTI. C'est un gain de robustesse réel : plus d'interruption à 15 kHz, plus de front perdu, filtrage d'entrée matériel. Le prix est le PWM gauche sur LPTIM1 et une brasure sur le Tag-Connect pour PB3.

==============================================================
1. Peripheral usage
==============================================================

| Peripheral | Role                        | Pins                                      |
|------------|-----------------------------|-------------------------------------------|
| TIM1       | Left encoder (QEI)          | PD14=CH1 (D3), PD15=CH2 (D9)               |
| TIM2       | Right encoder (QEI)         | PA15=CH1 (CN5-14), PB3=CH2 (CN7-6)         |
| TIM16      | Right motor PWM             | PE0=CH1 (D6)                               |
| LPTIM1     | Left motor PWM              | PC1=OUT (A3)                               |
| TIM17      | HAL timebase (SysTick = FreeRTOS) | aucun pin (interne)                  |
| LPTIM2     | 200 Hz slow-task trigger    | aucun pin (interne)                        |
| EXTI2      | IMU data-ready → fast loop  | PD2=EXTI2                                  |
| USART1     | ST-Link VCP (PC interface)  | PB6=TX, PB7=RX                             |
| I2C3       | IMU ISM330DHCX (native)     | PB13=SCL, PB11=SDA                         |
| I2C1       | External MPU-6050 (option)  | PB8=SCL (CN5-7), PA10=SDA (CN5-10)         |
| ADC1       | Currents + battery sense    | PA5=IN10 (A2), PC3=IN4 (A0), PA2=IN7 (A1)  |
| SPI1       | OLED display (native)       | PA1=SCK (D13), PA7=MOSI (D11), PB4=MISO (D12) |
| QUADSPI    | Flash memory (native)       | PD3=NCS, PA3=SCK, PB9=IO0, PD5=IO1, PD6=IO2, PD7=IO3 |

Note on encoder timers and PWM sharing:
  In encoder interface mode (SMS bits), TIMx_CNT is clocked by encoder pulses,
  not by CK_INT. The counter represents position, not time. Output compare on
  CH3/CH4 of an encoder timer cannot produce a fixed-frequency PWM signal.
  TIM1 and TIM2 are therefore exclusively dedicated to their encoder functions.
  LPTIM1 (PCLK1=64 MHz, ARR=3200) delivers 20 kHz PWM at 11.6-bit resolution.

Note on LPTIM1:
  The .ioc originally had LPTIM1 in counterModeInternalClock (MB1292B demo
  firmware). This must be replaced by continuous PWM output on PC1 (A3).

Note on I2C3 vs I2C1 (correction) :
  Les capteurs natifs de la MB1292B (ISM330DHCX, STTS22H, VL53L0X) sont tous
  sur I2C3, pas sur I2C1. I2C1 est libre et ne sert qu'a l'option MPU-6050.

Note on encoder widths:
  TIM2 est 32 bits (aucun debordement en pratique), TIM1 est 16 bits : 65 536
  counts = 35 tours de roue. Les deltas se calculent en int16_t.


==============================================================
2. Pin allocation
==============================================================

------------------------------------------------------------
2.1 Left encoder
------------------------------------------------------------

| Function       | Signal        | Pin  | Connector    | Peripheral  |
|----------------|---------------|------|--------------|-------------|
| Left enc CHA   | ENC_LEFT_CHA  | PD14 | Arduino D3   | TIM1_CH1    |
| Left enc CHB   | ENC_LEFT_CHB  | PD15 | Arduino D9   | TIM1_CH2    |

------------------------------------------------------------
2.2 Right encoder
------------------------------------------------------------

| Function       | Signal         | Pin  | Connector      | Peripheral |
|----------------|----------------|------|----------------|------------|
| Right enc CHA  | ENC_RIGHT_CHA  | PA15 | STMod+ pin 14  | TIM2_CH1   |
| Right enc CHB  | ENC_RIGHT_CHB  | PB3  | Direct-fit     | TIM2_CH2   |

PB3 conflicts with SWO. SWO debug trace must be disabled in firmware configuration.

------------------------------------------------------------
2.3 Motor PWM
------------------------------------------------------------

| Function        | Signal           | Pin  | Connector  | Peripheral  |
|-----------------|------------------|------|------------|-------------|
| Left motor PWM  | MOTOR_LEFT_PWM   | PC1  | Arduino A3 | LPTIM1_OUT  |
| Right motor PWM | MOTOR_RIGHT_PWM  | PE0  | Arduino D6 | TIM16_CH1   |

------------------------------------------------------------
2.4 Motor direction and brake
------------------------------------------------------------

| Function        | Signal              | Pin  | Connector  | Type        |
|-----------------|---------------------|------|------------|-------------|
| Left direction  | MOTOR_LEFT_DIR      | PD12 | Arduino D2 | GPIO output |
| Left brake      | MOTOR_LEFT_BRAKE    | PD13 | Arduino D8 | GPIO output |
| Right direction | MOTOR_RIGHT_DIR     | PE4  | Arduino D4 | GPIO output |
| Right brake     | MOTOR_RIGHT_BRAKE   | PB2  | Arduino D7 | GPIO output |

------------------------------------------------------------
2.5 Motor current sensing
------------------------------------------------------------

| Function              | Signal                      | Pin  | Connector  | ADC channel |
|-----------------------|-----------------------------|------|------------|-------------|
| Left current sense    | MOTOR_LEFT_CURRENT_SENSE    | PA5  | Arduino A2 | ADC1_IN10   |
| Right current sense   | MOTOR_RIGHT_CURRENT_SENSE   | PC3  | Arduino A0 | ADC1_IN4    |

------------------------------------------------------------
2.6 PC communication
------------------------------------------------------------

| Function      | Signal      | Pin | Connector        | Peripheral  |
|---------------|-------------|-----|------------------|-------------|
| VCP TX        | CTRL_VCP_TX | PB6 | ST-Link onboard  | USART1_TX   |
| VCP RX        | CTRL_VCP_RX | PB7 | ST-Link onboard  | USART1_RX   |

------------------------------------------------------------
2.7 Battery sense (extension proposee)
------------------------------------------------------------

| Function      | Signal     | Pin | Connector  | ADC channel |
|---------------|------------|-----|------------|-------------|
| Battery sense | VBAT_SENSE | PA2 | Arduino A1 | ADC1_IN7    |

------------------------------------------------------------
2.8 Native board functions (cablage fixe, ne pas rerouter)
------------------------------------------------------------

| Function      | Signal    | Pin | Peripheral  |
|---------------|-----------|-----|-------------|
| OLED clock    | OLED_SCK  | PA1 | SPI1_SCK    |
| OLED data     | OLED_MOSI | PA7 | SPI1_MOSI   |
| OLED MISO     | OLED_MISO | PB4 | SPI1_MISO   |
| OLED chip sel | OLED_CS   | PH0 | GPIO output |
| OLED reset    | OLED_RST  | PC8 | GPIO output |
| OLED data/cmd | OLED_DC   | PC9 | GPIO output |
| IMU SCL       | IMU_SCL   | PB13| I2C3_SCL    |
| IMU SDA       | IMU_SDA   | PB11| I2C3_SDA    |
| RGB/IR select | LED_SEL   | PH1 | GPIO output |

Les broches de l'ecran ne sont pas sur un connecteur : elles sont routees en dur
sur la carte. Elles sont donc intouchables, et c'est pour elles que le shield
n'est pas embroche.

==============================================================
3. Connector summary
==============================================================

Arduino header:

| Pin | STM32 | Signal                    |
|-----|-------|---------------------------|
| D2  | PD12  | MOTOR_LEFT_DIR            |
| D3  | PD14  | ENC_LEFT_CHA              |
| D4  | PE4   | MOTOR_RIGHT_DIR           |
| D6  | PE0   | MOTOR_RIGHT_PWM           |
| D7  | PB2   | MOTOR_RIGHT_BRAKE         |
| D8  | PD13  | MOTOR_LEFT_BRAKE          |
| D9  | PD15  | ENC_LEFT_CHB              |
| A0  | PC3   | MOTOR_RIGHT_CURRENT_SENSE |
| A1  | PA2   | VBAT_SENSE                |
| A2  | PA5   | MOTOR_LEFT_CURRENT_SENSE  |
| A3  | PC1   | MOTOR_LEFT_PWM            |

STMod+ connector:

| Pin | STM32 | Signal        |
|-----|-------|---------------|
| 7   | PB8   | I2C1_SCL (option H6) |
| 10  | PA10  | I2C1_SDA (option H6) |
| 14  | PA15  | ENC_RIGHT_CHA |

Direct-fit wiring:

| STM32 | Signal        | Note                     |
|-------|---------------|--------------------------|
| PB3   | ENC_RIGHT_CHB | CN7 pin 6 (TAG_SWO), desactive la trace SWO |

==============================================================
4. Arduino pins not used by the project
==============================================================

Free (available for future use):

| Pin | STM32 | Current function |
|-----|-------|-----------------|
| D0  | PC0   | LPUART1_RX      |
| D1  | PB5   | LPUART1_TX      |
| D5  | PB10  | libre (TIM2_CH3 non utilise) |
| D10 | PA4   | libre (SPI1_NSS alternatif, NON relie a l'ecran) |
| D14 | PA10  | I2C1_SDA (option) |
| D15 | PB8   | I2C1_SCL (option) |
| A4  | PC4   | ADC1_IN13       |
| A5  | PC5   | ADC1_IN14       |

Reserved by native MB1292B functions — do not use:

| Pin | STM32 | Native function            |
|-----|-------|----------------------------|
| D11 | PA7   | SPI1_MOSI (OLED + LED RGB) |
| D12 | PB4   | SPI1_MISO (OLED)           |
| D13 | PA1   | SPI1_SCK  (OLED)           |

Correction : D10 n'est pas le CS de l'ecran. D10 = PA4 est un SPI1_NSS alternatif
qui n'est pas relie au SSD1315 ; le vrai chip select est PH0, interne a la carte.

==============================================================
5. CubeMX actions required
==============================================================

1. PA15 : STMod+ pin 14  -> TIM2_CH1 (encoder mode)
2. PB3  : change signal SYS_JTDO-SWO -> TIM2_CH2 (encoder mode)
          et desactiver la trace SWO dans les options de debug
3. PD14, PD15 : TIM1_CH1 + TIM1_CH2 en "Encoder Interface" (SMS=001),
                pas en PWM Generation
4. PC1  : change signal ADC1_IN2 -> LPTIM1_OUT
   LPTIM1 : remove counterMode config -> enable continuous PWM output on PC1
            clock source = PCLK1 (64 MHz), ARR = 3200, CMP = 0
            verifier la convention ARR/ARR+1 et la frequence reelle (T-E-15)
5. PE0  : TIM16_CH1 en PWM Generation, PSC = 0, ARR = 3199 (20 kHz)
6. PD12, PD13, PE4, PB2 : set as GPIO_Output (actuellement GPIO_Input ou libre)
   Note: D4 = PE4. PE3 est STMod+ pin 11 (INT), non route sur l'en-tete Arduino :
   ne pas confondre les deux.
7. PA5 -> ADC1_IN10, PC3 -> ADC1_IN4, PA2 -> ADC1_IN7 (3 canaux reguliers)
8. PA1, PA7, PB4 -> SPI1 (maitre, 8 bits, mode 0, 8 MHz)
   PH0, PC8, PC9 -> GPIO_Output (CS haut, RST haut, DC bas)
9. PB13, PB11 -> I2C3 (400 kHz)
10. PB6, PB7 -> USART1 (115200 8N1)
11. PB10 : remove TIM2_CH3 assignment -> unassigned
12. TIM17 : base de temps du HAL, 1 kHz (PSC 63, ARR 999), aucune sortie broche
14. LPTIM2 : reveil de la tache de commande a 200 Hz (PCLK1/128, ARR 2499), sans sortie
15. FreeRTOS : activer le noyau, tick 1 kHz ; SysTick lui appartient donc TIM17 est
    la base de temps du HAL ; configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5
13. Confirm TIM16 / PE0 has no conflict with RGB LED or IR native behavior :
    aucun conflit, PE0 n'est partage avec ni PA7/PH1 (LED RGB) ni PB9/PH1 (IR)

==============================================================
6. Consequences and open points
==============================================================

- Le shield n'est pas embroche : ses broches D3, D11, D12, D13, D8, D9, A0, A1
  se cablent sur les broches de la carte listees ci-dessus, par fonction.
  Un cablage "de meme nom a meme nom" detruirait le SPI1 de l'ecran.
- PB3 exige une brasure sur le Tag-Connect CN7 (pas 1,27 mm). Si cette brasure
  n'est pas acceptable, le repli est le decodage logiciel sur PC10/PC11
  (STMod+ 18/17), au prix de 15 kHz d'interruptions.
- TIM1 en mode encodeur 16 bits : prevoir des deltas en int16_t.
- LPTIM1 PWM n'a pas de prechargement : une ecriture de CMP peut produire une
  impulsion d'une periode. Sans effet sur un moteur a 20 kHz.
- Deux PWM sur deux peripheriques differents ne sont pas synchrones. Sans objet
  ici : les deux moteurs sont mecaniquement independants.

## References

- [index.md](./index.md)
- [03-boards-interfaces.md](./03-boards-interfaces.md) — harnais et matrice de conflits
- [04-stm32wb5m-pins-allocations.txt](./04-stm32wb5m-pins-allocations.txt) — forme machine v2
- [sources/stm32wb5mmg-pinout.md](./sources/stm32wb5mmg-pinout.md) — fonctions par broche
