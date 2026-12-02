/*
 * Motor3.h —— 第三个电机（单向，只有调速和开关，不用 H 桥）
 *
 * 驱动方式：低边 N 沟道 MOS 管开关 + PWM 调速（只能单向转，不能反转）
 *
 *           电池 + ──────────┐
 *                            │
 *                          [电机]
 *                            │
 *   PA11 ──100Ω── G    ┌──── D
 *                    [Q]  N-MOS（逻辑电平，IRLZ44N / AO3400 / IRL540N）
 *   G ─10k─ GND        └──── S ── GND
 *
 *   电机两端要反并一只二极管（1N4007 / 1N5819，阴极接 +），吸收断电反峰
 *
 * 说明：
 *   - PA11 = TIM1_CH4，扩展排针下排直接用，不用动 JTAG
 *   - PWM 走 TIM1_CH4（PA11）
 *   - 占空比 0 = 停，100 = 全速；频率 20kHz（听不见啸叫）
 */
#ifndef __MOTOR3_H
#define __MOTOR3_H

#include "stm32f10x.h"

void Motor3_Init(void);
void Motor3_SetDuty(u8 pct);        /* 0~100，超过自动夹紧 */
u8   Motor3_Duty(void);

#endif /* __MOTOR3_H */
