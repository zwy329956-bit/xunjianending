/*
 * 编码器电机测速（左右轮）
 *
 *   左轮：C1 -> PA6（PWM 端口1 / TIM3_CH1），C2 -> PA7（PWM 端口2 / TIM3_CH2）
 *         硬件正交编码器模式，4 倍频，纯硬件计数，不占 CPU
 *   右轮：C1 -> PB0（PWM 端口3 / EXTI0），C2 -> PB1（PWM 端口4 / EXTI1）
 *         双边沿中断软件 4 倍频
 *
 * 为什么一个用硬件一个用软件：本工程 TIM5 给了电机 PWM、TIM2 给了舵机、
 * TIM4 给了超声波计时，只剩 TIM3 是空的；板上现成的四根排针又正好是
 * PA6/PA7/PB0/PB1（全是 TIM3 通道），但一个定时器的编码器模式只能接一个
 * 轮子的 A/B 两相，所以另一个轮子只能用 EXTI 数边沿。
 * 这四个脚都是 FT（5V 容忍），编码器接 5V 供电不会伤 IO。
 *
 * 4 倍频判据（A、B 相差 90 度，A、B 各跳一次算一格，正反转共 4 种状态）：
 *   A 相跳变：(A == B) ? +1 : -1
 *   B 相跳变：(A == B) ? -1 : +1
 * 方向反了（前进时计数变小）就改 Encoder.h 里的 ENC_LEFT_INVERT / ENC_RIGHT_INVERT。
 */

#include "Include.h"


static volatile s32 s_right_count = 0;      /* 右轮累计计数，EXTI0/EXTI1 里加减 */

static s32          s_left_last   = 0;      /* 上次采样时的累计计数 */
static s32          s_right_last  = 0;
static volatile s32 s_left_speed  = 0;      /* 最近一个 ENC_PERIOD_MS 内的计数差 */
static volatile s32 s_right_speed = 0;
static u8           s_tick        = 0;      /* 1ms 计数，凑够 ENC_PERIOD_MS 采一次 */
static volatile u32 s_ms          = 0;      /* 上电毫秒数，只有调试打印用 */


/*
 * 左轮：TIM3 硬件编码器模式
 */
static void Encoder_TIM3_Config(void)
{
  GPIO_InitTypeDef        GPIO_InitStructure;
  TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
  TIM_ICInitTypeDef       TIM_ICInitStructure;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
  RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);

  /* PA6 = TIM3_CH1(A相)，PA7 = TIM3_CH2(B相)：上拉输入，编码器空载时线不乱跳 */
  GPIO_InitStructure.GPIO_Pin  = GPIO_Pin_6 | GPIO_Pin_7;
  GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
  GPIO_Init(GPIOA, &GPIO_InitStructure);

  /* 16 位计数器跑满量程：10ms 内不可能转过 65536 个计数，靠回绕取差值是准的 */
  TIM_TimeBaseStructure.TIM_Period        = 65535;
  TIM_TimeBaseStructure.TIM_Prescaler     = 0;
  TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
  TIM_TimeBaseStructure.TIM_CounterMode   = TIM_CounterMode_Up;
  TIM_TimeBaseInit(TIM3, &TIM_TimeBaseStructure);

  /* TI1 和 TI2 都计数 = 4 倍频（单相只数 1 倍，双相 2 倍，双边沿 4 倍） */
  TIM_EncoderInterfaceConfig(TIM3, TIM_EncoderMode_TI12,
                             TIM_ICPolarity_Rising, TIM_ICPolarity_Rising);

  /* 输入滤波：编码器线一般 20~30cm，电机 PWM 干扰大，必须滤。
   * 10 = 连续 10 个采样时钟电平一致才认，对应 72MHz 下几百 ns 的毛刺 */
  TIM_ICStructInit(&TIM_ICInitStructure);
  TIM_ICInitStructure.TIM_Channel     = TIM_Channel_1;
  TIM_ICInitStructure.TIM_ICPolarity  = TIM_ICPolarity_Rising;
  TIM_ICInitStructure.TIM_ICSelection = TIM_ICSelection_DirectTI;
  TIM_ICInitStructure.TIM_ICPrescaler = TIM_ICPSC_DIV1;
  TIM_ICInitStructure.TIM_ICFilter    = 10;
  TIM_ICInit(TIM3, &TIM_ICInitStructure);

  TIM_ICInitStructure.TIM_Channel = TIM_Channel_2;
  TIM_ICInit(TIM3, &TIM_ICInitStructure);

  TIM_SetCounter(TIM3, 0);
  TIM_Cmd(TIM3, ENABLE);
}


/*
 * 右轮：PB0/PB1 双边沿 EXTI，软件 4 倍频
 */
static void Encoder_EXTI_Config(void)
{
  GPIO_InitTypeDef GPIO_InitStructure;
  EXTI_InitTypeDef EXTI_InitStructure;
  NVIC_InitTypeDef NVIC_InitStructure;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_AFIO, ENABLE);

  GPIO_InitStructure.GPIO_Pin  = GPIO_Pin_0 | GPIO_Pin_1;
  GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
  GPIO_Init(GPIOB, &GPIO_InitStructure);

  GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource0);
  GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource1);

  EXTI_InitStructure.EXTI_Line    = EXTI_Line0 | EXTI_Line1;
  EXTI_InitStructure.EXTI_Mode    = EXTI_Mode_Interrupt;
  EXTI_InitStructure.EXTI_Trigger = EXTI_Trigger_Rising_Falling;   /* 双边沿 */
  EXTI_InitStructure.EXTI_LineCmd = ENABLE;
  EXTI_Init(&EXTI_InitStructure);

  NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);

  /* EXTI0 和 EXTI1 必须是同一个抢占优先级：同优先级的中断互相不打断，
   * s_right_count 的"读-加-写"才不会在中途被另一个中断插进来丢计数。 */
  NVIC_InitStructure.NVIC_IRQChannel                   = EXTI0_IRQn;
  NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 0;
  NVIC_InitStructure.NVIC_IRQChannelSubPriority        = 0;
  NVIC_InitStructure.NVIC_IRQChannelCmd                = ENABLE;
  NVIC_Init(&NVIC_InitStructure);

  NVIC_InitStructure.NVIC_IRQChannel = EXTI1_IRQn;
  NVIC_Init(&NVIC_InitStructure);

  EXTI_ClearITPendingBit(EXTI_Line0 | EXTI_Line1);
}


void Encoder_Init(void)
{
  Encoder_TIM3_Config();
  Encoder_EXTI_Config();
  Encoder_Reset();
}


void Encoder_Reset(void)
{
  TIM_SetCounter(TIM3, 0);

  __disable_irq();
  s_right_count = 0;
  __enable_irq();

  s_left_last   = 0;
  s_right_last  = 0;
  s_left_speed  = 0;
  s_right_speed = 0;
  s_tick        = 0;
}


s32 Encoder_Left_Count(void)
{
  /* 计数器 0~65535 回绕，按有符号读差值才连得上（65535 -> -1） */
  s32 v = (s32)(s16)TIM_GetCounter(TIM3);
#if ENC_LEFT_INVERT
  v = -v;
#endif
  return v;
}


s32 Encoder_Right_Count(void)
{
  s32 v = s_right_count;
#if ENC_RIGHT_INVERT
  v = -v;
#endif
  return v;
}


u32 Encoder_Ms(void)
{
  return s_ms;
}


s32 Encoder_Left_Speed(void)
{
  return s_left_speed;
}


s32 Encoder_Right_Speed(void)
{
  return s_right_speed;
}


/*
 * SysTick_Handler 每 1ms 调一次。绝大多数节拍只做一次比较就返回，
 * 每 ENC_PERIOD_MS(10ms) 才读一次计数器算差值。
 */
void Encoder_Tick(void)
{
  s32 now;

  s_ms++;

  if (++s_tick < ENC_PERIOD_MS)
  {
    return;
  }
  s_tick = 0;

  now = Encoder_Left_Count();
  s_left_speed = now - s_left_last;
  s_left_last  = now;

  now = Encoder_Right_Count();
  s_right_speed = now - s_right_last;
  s_right_last  = now;
}


/* 串口那个 USART1_printf 的 %d 只支持 5 位数字（内部 itoa 从 10000 开始除），
 * 累计计数很容易超过 9999，所以这里自己转成字符串，用 %s 打出去。 */
static char *enc_itoa32(s32 v, char *buf)
{
  char tmp[12];
  u8   n = 0;
  u32  u;
  char *p = buf;

  if (v < 0)
  {
    *p++ = '-';
    u = (u32)(-v);
  }
  else
  {
    u = (u32)v;
  }

  do
  {
    tmp[n++] = (char)('0' + (u % 10u));
    u /= 10u;
  } while (u != 0);

  while (n > 0)
  {
    *p++ = tmp[--n];
  }
  *p = 0;

  return buf;
}


void Encoder_DebugPrint(void)
{
  static u32 next_ms = 0;
  char a[13], b[13], c[13], d[13];

  if ((s32)(s_ms - next_ms) < 0)
  {
    return;
  }
  next_ms = s_ms + 500;

  USART1_printf(USART1, (uint8_t *)"enc  L %s (%s)   R %s (%s)\r\n",
                enc_itoa32(Encoder_Left_Count(),   a),
                enc_itoa32(Encoder_Left_Speed(),   b),
                enc_itoa32(Encoder_Right_Count(),  c),
                enc_itoa32(Encoder_Right_Speed(),  d));
}


/*
 * 底层状态打印：接线排查用
 *
 *   A6A7 = 左轮 C1/C2 引脚当前电平（手拧轮子应该看到这两位循环变化）
 *   SMCR = TIM3 从模式寄存器，SMS=011 编码器模式时等于 3（不是 3 就是没进编码器模式）
 *   CCER = TIM3 捕获/比较使能，两位输入都开时低字节是 0x11（17）
 *   CNT  = TIM3 计数器（手拧左轮这个数应该动）
 *   IN   = PC6/PC7 方向脚输出电平（FWD 应为 10，STOP 为 00）
 *   CCR1 = TIM5 通道1 比较值（PWM 占空比，测试模式应为 399）
 *   B0B1 = 右轮 C1/C2 引脚电平
 *
 * 判断：
 *   A6A7 一直是 11（被上拉）→ 编码器没供电，或者两根信号线没通
 *   A6A7 会变但 CNT 不动   → TIM3 没启动 / 引脚没切到复用
 *   CCR1 是 399 但轮子不转 → MCU 侧没问题，查驱动板 ENA、电机线、电池
 */
void Encoder_StatusPrint(void)
{
  static u32 next_ms = 0;
  char s_smcr[13], s_ccer[13], s_cnt[13], s_ccr[13];
  char s_ab[3], s_in[3], s_rb[3];
  u8   a, b, ra, rb, in1, in2;

  if ((s32)(s_ms - next_ms) < 0)
  {
    return;
  }
  next_ms = s_ms + 500;

  a   = GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_6);
  b   = GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_7);
  ra  = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_0);
  rb  = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_1);
  in1 = GPIO_ReadOutputDataBit(GPIOC, GPIO_Pin_6);
  in2 = GPIO_ReadOutputDataBit(GPIOC, GPIO_Pin_7);

  s_ab[0] = a  ? '1' : '0';  s_ab[1] = b  ? '1' : '0';  s_ab[2] = 0;
  s_rb[0] = ra ? '1' : '0';  s_rb[1] = rb ? '1' : '0';  s_rb[2] = 0;
  s_in[0] = in1 ? '1' : '0'; s_in[1] = in2 ? '1' : '0'; s_in[2] = 0;

  USART1_printf(USART1,
    (uint8_t *)"dbg A6A7=%s SMCR=%s CCER=%s CNT=%s IN=%s CCR1=%s B0B1=%s\r\n",
    s_ab,
    enc_itoa32((s32)TIM3->SMCR,                s_smcr),
    enc_itoa32((s32)TIM3->CCER,                s_ccer),
    enc_itoa32((s32)(u16)TIM_GetCounter(TIM3), s_cnt),
    s_in,
    enc_itoa32((s32)TIM5->CCR1,                s_ccr),
    s_rb);
}


/*
 * 立即打一行（不做 500ms 节流），电机联调时每 100ms 调一次
 * 格式：t <上电毫秒> A6A7=<PA6PA7电平> L=<左轮累计> R=<右轮累计>
 * 转的过程中 A6A7 应该乱跳、L 应该单调变化；A6A7 一直不动就是霍尔没信号。
 */
void Encoder_FastPrint(void)
{
  char s_t[13], s_l[13], s_r[13], s_ab[3];
  u8   a, b;

  a = GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_6);
  b = GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_7);
  s_ab[0] = a ? '1' : '0';
  s_ab[1] = b ? '1' : '0';
  s_ab[2] = 0;

  USART1_printf(USART1,
    (uint8_t *)"t %s A6A7=%s L=%s R=%s\r\n",
    enc_itoa32((s32)s_ms,             s_t),
    s_ab,
    enc_itoa32(Encoder_Left_Count(),  s_l),
    enc_itoa32(Encoder_Right_Count(), s_r));
}


/*
 * 右轮 A 相（PB0）跳变：双边沿都进
 */
void EXTI0_IRQHandler(void)
{
  if (EXTI_GetITStatus(EXTI_Line0) != RESET)
  {
    u8 a = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_0);
    u8 b = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_1);

    s_right_count += (a == b) ? 1 : -1;

    EXTI_ClearITPendingBit(EXTI_Line0);
  }
}


/*
 * 右轮 B 相（PB1）跳变：双边沿都进
 */
void EXTI1_IRQHandler(void)
{
  if (EXTI_GetITStatus(EXTI_Line1) != RESET)
  {
    u8 a = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_0);
    u8 b = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_1);

    s_right_count += (a == b) ? -1 : 1;

    EXTI_ClearITPendingBit(EXTI_Line1);
  }
}
