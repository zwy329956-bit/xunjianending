/*
 * Buzzer.h —— 蜂鸣器，信号脚 PA8（板上扩展排针，丝印 PA8）
 *
 * 两种蜂鸣器，改 BUZZER_PASSIVE 选：
 *   0 = 有源（3 针模块，通电就响）—— GPIO 通断
 *   1 = 无源（要方波才响）        —— TIM1_CH1 出 PWM 方波（PA8 就是 TIM1_CH1）
 *
 * 接线：VCC --> 5V，GND --> GND，I/O(信号) --> 扩展排针 PA8
 * 注意：裸蜂鸣器不要直接挂 GPIO，拉不动；必须走模块上的三极管或者加一个
 */
#ifndef __BUZZER_H
#define __BUZZER_H

#include "stm32f10x.h"

#define BUZZER_PASSIVE   0
#define BUZZER_PORT      GPIOA
#define BUZZER_PIN       GPIO_Pin_8

void Buzzer_Init(void);
void Buzzer_On(void);
void Buzzer_Off(void);
void Buzzer_Beep(u16 ms);           /* 响 ms 毫秒（无源时是 2kHz） */
void Buzzer_Tone(u16 hz);           /* 无源蜂鸣器：一直响这个频率；0 = 停 */

#endif /* __BUZZER_H */
