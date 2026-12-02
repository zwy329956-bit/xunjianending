/*
 * Sonar.c —— HC-SR04 超声波测距（TIM4 计时，轮询等回波，最多等 40ms）
 */
#include "Include.h"

#define SONAR_WAIT_MAX    100000      /* 等回波的最大循环数，约 35~40ms */

static u16 s_last_us = 0;

void Sonar_Init(void)
{
  GPIO_InitTypeDef gpio;
  TIM_TimeBaseInitTypeDef tb;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC, ENABLE);
  RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM4, ENABLE);

  gpio.GPIO_Pin   = SONAR_TRIG_PIN;
  gpio.GPIO_Mode  = GPIO_Mode_Out_PP;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(SONAR_TRIG_PORT, &gpio);

  gpio.GPIO_Pin   = SONAR_ECHO_PIN;
  gpio.GPIO_Mode  = GPIO_Mode_IPD;
  GPIO_Init(SONAR_ECHO_PORT, &gpio);

  GPIO_ResetBits(SONAR_TRIG_PORT, SONAR_TRIG_PIN);

  tb.TIM_Prescaler     = 72 - 1;          /* 72MHz/72 = 1MHz，1 个计数 = 1us */
  tb.TIM_Period        = 0xFFFF;
  tb.TIM_CounterMode   = TIM_CounterMode_Up;
  tb.TIM_ClockDivision = TIM_CKD_DIV1;
  TIM_TimeBaseInit(TIM4, &tb);

  TIM_SetCounter(TIM4, 0);
  TIM_Cmd(TIM4, DISABLE);
}

/*
 * 函数名：Sonar_Read_cm
 * 描述  ：发 15us 触发脉冲，等回波高电平，用 TIM4 数宽度
 * 返回  ：厘米；超时返回 -1
 */
static float Sonar_Read_One(void)
{
  u32 wait;
  u16 t;

  GPIO_SetBits(SONAR_TRIG_PORT, SONAR_TRIG_PIN);
  Delay_us(15);
  GPIO_ResetBits(SONAR_TRIG_PORT, SONAR_TRIG_PIN);

  wait = 0;
  while (GPIO_ReadInputDataBit(SONAR_ECHO_PORT, SONAR_ECHO_PIN) == RESET)
  {
    if (++wait > SONAR_WAIT_MAX)
    {
      return -1.0f;
    }
  }

  TIM_SetCounter(TIM4, 0);
  TIM_Cmd(TIM4, ENABLE);

  wait = 0;
  while (GPIO_ReadInputDataBit(SONAR_ECHO_PORT, SONAR_ECHO_PIN) != RESET)
  {
    if (++wait > SONAR_WAIT_MAX)
    {
      TIM_Cmd(TIM4, DISABLE);
      s_last_us = 0xFFFF;
      return -1.0f;
    }
  }
  TIM_Cmd(TIM4, DISABLE);

  t = TIM_GetCounter(TIM4);
  s_last_us = t;
  return (float)t / 58.0f;
}

/*
 * 函数名：Sonar_Read_cm
 * 描述  ：连测 3 次，丢掉 <2cm 和 >400cm 的（模块无回波时会吐出约 47ms 的长脉宽，
 *         换算成 817cm，属于"没测到"），剩下的取中值
 * 返回  ：厘米；三次全废返回 -1
 */
float Sonar_Read_cm(void)
{
  float v[3];
  float tmp;
  u8 n = 0;
  u8 i, j;

  for (i = 0; i < 3; i++)
  {
    tmp = Sonar_Read_One();
    if (tmp >= 2.0f && tmp <= 400.0f)
    {
      v[n++] = tmp;
    }
    Delay_ms(10);
  }

  if (n == 0) { return -1.0f; }
  if (n == 1) { return v[0]; }

  for (i = 0; i < (u8)(n - 1); i++)
  {
    for (j = 0; j < (u8)(n - 1 - i); j++)
    {
      if (v[j] > v[j + 1])
      {
        tmp = v[j];
        v[j] = v[j + 1];
        v[j + 1] = tmp;
      }
    }
  }
  return v[n / 2];
}

u16 Sonar_LastUs(void)
{
  return s_last_us;
}

u8 Sonar_EchoLevel(void)
{
  return GPIO_ReadInputDataBit(SONAR_ECHO_PORT, SONAR_ECHO_PIN) ? 1 : 0;
}
