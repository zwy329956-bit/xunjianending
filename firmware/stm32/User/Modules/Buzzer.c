/*
 * Buzzer.c —— 蜂鸣器驱动（有源 GPIO / 无源 TIM1_CH1 PWM，PA8）
 */
#include "Include.h"

#define BUZZER_TONE_HZ    2000

void Buzzer_Init(void)
{
  GPIO_InitTypeDef gpio;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

  gpio.GPIO_Pin   = BUZZER_PIN;
  gpio.GPIO_Mode  = GPIO_Mode_Out_PP;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(BUZZER_PORT, &gpio);
  GPIO_ResetBits(BUZZER_PORT, BUZZER_PIN);

#if BUZZER_PASSIVE
  {
    TIM_TimeBaseInitTypeDef tb;
    TIM_OCInitTypeDef oc;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_TIM1, ENABLE);

  /* 关键：无源模式下 PA8 必须切成复用推挽，否则 TIM1_CH1 的波形出不到引脚，
     只会在 GPIO 输出上静音（老版本这里漏了，无源蜂鸣器一直不响） */
  gpio.GPIO_Pin   = BUZZER_PIN;
  gpio.GPIO_Mode  = GPIO_Mode_AF_PP;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(BUZZER_PORT, &gpio);

    tb.TIM_Prescaler     = 72 - 1;                /* 1MHz */
    tb.TIM_Period        = (1000000 / BUZZER_TONE_HZ) - 1;
    tb.TIM_CounterMode   = TIM_CounterMode_Up;
    tb.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseInit(TIM1, &tb);

    oc.TIM_OCMode      = TIM_OCMode_PWM1;
    oc.TIM_OutputState = TIM_OutputState_Enable;
    oc.TIM_Pulse       = (tb.TIM_Period + 1) / 2; /* 50% 占空比 */
    oc.TIM_OCPolarity  = TIM_OCPolarity_High;
    TIM_OC1Init(TIM1, &oc);
    TIM_OC1PreloadConfig(TIM1, TIM_OCPreload_Enable);
    TIM_ARRPreloadConfig(TIM1, ENABLE);

    TIM_Cmd(TIM1, ENABLE);
    TIM_CtrlPWMOutputs(TIM1, ENABLE);   /* 高级定时器必须开主输出，否则 PA8 没波形 */
    TIM_SetCompare1(TIM1, 0);                     /* 先静音 */
  }
#endif
}

void Buzzer_On(void)
{
#if BUZZER_PASSIVE
  TIM_SetCompare1(TIM1, (TIM1->ARR + 1) / 2);
#else
  GPIO_SetBits(BUZZER_PORT, BUZZER_PIN);
#endif
}

void Buzzer_Off(void)
{
#if BUZZER_PASSIVE
  TIM_SetCompare1(TIM1, 0);
#else
  GPIO_ResetBits(BUZZER_PORT, BUZZER_PIN);
#endif
}

void Buzzer_Tone(u16 hz)
{
  if (hz == 0)
  {
    Buzzer_Off();
    return;
  }
#if BUZZER_PASSIVE
  TIM1->ARR = (1000000 / hz) - 1;
  TIM_SetCompare1(TIM1, (TIM1->ARR + 1) / 2);
#else
  Buzzer_On();                                  /* 有源蜂鸣器没有音调 */
#endif
}

void Buzzer_Beep(u16 ms)
{
  Buzzer_On();
  Delay_ms(ms);
  Buzzer_Off();
}
