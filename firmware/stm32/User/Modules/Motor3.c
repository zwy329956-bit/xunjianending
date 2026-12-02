/*
 * Motor3.c —— 第三个电机：TIM1_CH4(PA11) PWM 调速，单向下桥 MOS 开关
 *
 * 为什么用 PA11：
 *   TIM5 给左右轮、TIM3 给左轮编码器、TIM4 给超声计时、TIM2 的默认脚全被占；
 *   PA11 = TIM1_CH4 是扩展排针上现成能出 PWM 的脚（下排，PA8 与 PB8 之间）。
 *   不用动 JTAG、不用重映射，接一根杜邦线就能用。
 *
 * 和蜂鸣器的关系：蜂鸣器也是 TIM1_CH1，但它现在是"有源模式"（纯 GPIO 通断），
 *   不占用 TIM1 的计数器，所以这里把 TIM1 设成 20kHz 不影响蜂鸣器。
 *   如果哪天线改回无源模式（Buzzer.h 里 BUZZER_PASSIVE=1），两者共用 ARR，
 *   蜂鸣器音调会跟着变成 20kHz（听不见）——那时把蜂鸣器改回 GPIO 通断即可。
 */
#include "Include.h"

#define MOTOR3_ARR        49          /* 1MHz / 50 = 20kHz */
#define MOTOR3_GPIO_PORT  GPIOA
#define MOTOR3_GPIO_PIN   GPIO_Pin_11

static u8 s_m3_duty = 0;

void Motor3_Init(void)
{
  GPIO_InitTypeDef  gpio;
  TIM_TimeBaseInitTypeDef tb;
  TIM_OCInitTypeDef oc;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_TIM1, ENABLE);

  /* PA11 配成复用推挽，交给 TIM1_CH4 */
  gpio.GPIO_Pin   = MOTOR3_GPIO_PIN;
  gpio.GPIO_Mode  = GPIO_Mode_AF_PP;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(MOTOR3_GPIO_PORT, &gpio);

  tb.TIM_Prescaler     = 72 - 1;              /* 1MHz 计数 */
  tb.TIM_Period        = MOTOR3_ARR;          /* 20kHz */
  tb.TIM_CounterMode   = TIM_CounterMode_Up;
  tb.TIM_ClockDivision = TIM_CKD_DIV1;
  tb.TIM_RepetitionCounter = 0;
  TIM_TimeBaseInit(TIM1, &tb);

  oc.TIM_OCMode      = TIM_OCMode_PWM1;
  oc.TIM_OutputState = TIM_OutputState_Enable;
  oc.TIM_Pulse       = 0;
  oc.TIM_OCPolarity  = TIM_OCPolarity_High;
  oc.TIM_OCIdleState = TIM_OCIdleState_Reset;
  TIM_OC4Init(TIM1, &oc);
  TIM_OC4PreloadConfig(TIM1, TIM_OCPreload_Enable);
  TIM_ARRPreloadConfig(TIM1, ENABLE);

  TIM_SetCompare4(TIM1, 0);
  TIM_Cmd(TIM1, ENABLE);
  TIM_CtrlPWMOutputs(TIM1, ENABLE);           /* 高级定时器必须开主输出，否则 PA11 没波形 */

  s_m3_duty = 0;
}

void Motor3_SetDuty(u8 pct)
{
  u32 ccr;

  if (pct > 100) pct = 100;
  s_m3_duty = pct;

  ccr = ((u32)(MOTOR3_ARR + 1) * pct) / 100u;
  TIM_SetCompare4(TIM1, (u16)ccr);
}

u8 Motor3_Duty(void)
{
  return s_m3_duty;
}
