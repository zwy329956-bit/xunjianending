/*
 * Sensor.c —— 模拟量（热敏 NTC / MQ2 / LM35D）+ DHT11 温湿度
 * 引脚：PA4 热敏(AC)、PA5 光敏(AO)、PA2 MQ2、PC12 DHT11(备用)
 */
#include "Include.h"

#define SENSOR_VREF_MV    3300
#define SENSOR_FULL       4095

/* 热敏模块（LM393 板）电路：模块 VCC 5V ─ R1(10k) ─┬─ N1(NTC 10k/B3950) ─ GND
 *                                                   └─ AC 脚（模拟输出，分压节点）
 * 4 针排针：1=AC 模拟  2=OUT 数字  3=GND  4=VCC
 * 所以引脚电压 V = 5V * Rntc / (10k + Rntc)
 */
#define NTC_VCC_MV     5000.0f
#define NTC_R_SERIES   10000.0f
#define NTC_R25        10000.0f
#define NTC_BETA       3950.0f
#define NTC_T25_K      298.15f
#define MQ_WARM_TICKS  3000        /* 上电预热 600 次采样（约 5 分钟）后才建 MQ2 基线 */

static u16 s_temp10 = 0;
static u16 s_light = 0;      /* 光敏 0~100 */
static s16 s_therm_t10 = 0;   /* 热敏温度 ×10 */
static u16 s_rntc = 0;        /* 热敏电阻值 Ω（标定用） */
static u16 s_mq2_mv = 0;
static u16 s_mq2_base = 0;   /* 清洁空气基线（自动跟踪） */
static u16 s_mq_warm = 0;    /* 预热计数（每次 Sensor_Task +1） */
static u16 s_ntc_mv = 0;
static u16 s_raw[4] = {0};   /* T / 热敏 / MQ2 / A10 的原始计数 */

/* 每路对应的物理脚，做下拉探针用 */
typedef struct { GPIO_TypeDef *port; u16 pin; u8 ch; } Sensor_Pin;
static const Sensor_Pin s_pins[3] =
{
  { GPIOA, GPIO_Pin_4,  ADC_Channel_4  },   /* 热敏   PA4 */
  { GPIOA, GPIO_Pin_5,  ADC_Channel_5  },   /* 光敏   PA5 */
  { GPIOA, GPIO_Pin_2,  ADC_Channel_2  },   /* MQ2    PA2 */
};

/*
 * 函数名：Sensor_ADC
 * 描述  ：单通道读 8 次取平均（读 DR 会自动清 EOC）
 */
static u16 Sensor_ADC(u8 ch)
{
  u32 sum = 0;
  u8  i;

  ADC_RegularChannelConfig(ADC1, ch, 1, ADC_SampleTime_239Cycles5);
  for (i = 0; i < 8; i++)
  {
    ADC_SoftwareStartConvCmd(ADC1, ENABLE);
    while (ADC_GetFlagStatus(ADC1, ADC_FLAG_EOC) == RESET);
    sum += ADC_GetConversionValue(ADC1);
  }
  return (u16)(sum >> 3);
}

/*
 * 函数名：Sensor_Init
 * 描述  ：PA2/PA3/PA4/PA5 + PC0 配成模拟输入，ADC1 校准
 */
void Sensor_Init(void)
{
  GPIO_InitTypeDef gpio;
  ADC_InitTypeDef  adc;

  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOC | RCC_APB2Periph_ADC1, ENABLE);
  RCC_ADCCLKConfig(RCC_PCLK2_Div6);          /* 72MHz/6 = 12MHz，ADC 上限 14MHz */

  gpio.GPIO_Pin   = GPIO_Pin_2 | GPIO_Pin_3 | GPIO_Pin_4 | GPIO_Pin_5;
  gpio.GPIO_Mode  = GPIO_Mode_AIN;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(GPIOA, &gpio);

  ADC_DeInit(ADC1);
  adc.ADC_Mode               = ADC_Mode_Independent;
  adc.ADC_ScanConvMode       = DISABLE;
  adc.ADC_ContinuousConvMode = DISABLE;
  adc.ADC_ExternalTrigConv   = ADC_ExternalTrigConv_None;
  adc.ADC_DataAlign          = ADC_DataAlign_Right;
  adc.ADC_NbrOfChannel       = 1;
  ADC_Init(ADC1, &adc);

  ADC_Cmd(ADC1, ENABLE);

  ADC_ResetCalibration(ADC1);
  while (ADC_GetResetCalibrationStatus(ADC1) == SET);
  ADC_StartCalibration(ADC1);
  while (ADC_GetCalibrationStatus(ADC1) == SET);

  Sensor_Task();
}

/*
 * 函数名：Sensor_Task
 * 描述  ：四路各采一次并换算（放主循环，别放中断）
 */
void Sensor_Task(void)
{
  u32 r;
  float rt, tk, mv;

  /* PA4：热敏模块 AC 脚（5V ─ 10k ─ 节点 ─ NTC ─ GND） */
  r = Sensor_ADC(ADC_Channel_4);
  s_raw[0] = (u16)r;
  s_temp10 = (u16)((r * SENSOR_VREF_MV) / SENSOR_FULL);
  if (r >= SENSOR_FULL) { r = SENSOR_FULL - 1; }
  mv = (float)r * (float)SENSOR_VREF_MV / (float)SENSOR_FULL;
  if (mv >= (NTC_VCC_MV - 100.0f))
  {
    s_rntc = 99999;
    s_therm_t10 = 9999;                      /* 分压接近 VCC，热敏开路 */
  }
  else
  {
    rt = NTC_R_SERIES * mv / (NTC_VCC_MV - mv);
    s_rntc = (u16)rt;
    tk = 1.0f / ((1.0f / NTC_T25_K) + logf(rt / NTC_R25) / NTC_BETA);
    s_therm_t10 = (s16)((tk - 273.15f) * 10.0f);
  }

  /* PA5：光敏模块 AO（亮 → 电压低，暗 → 电压高） */
  r = Sensor_ADC(ADC_Channel_5);
  s_raw[1] = (u16)r;
  s_light = (u16)(100u - ((r * 100u) / SENSOR_FULL));   /* 亮=电阻小=电压低，翻成 100 最亮 */

  r = Sensor_ADC(ADC_Channel_2);             /* PA2  MQ2（分压后） */
  s_raw[2] = (u16)r;
  s_mq2_mv = (u16)((r * SENSOR_VREF_MV * SENSOR_MQ2_DIV) / SENSOR_FULL);

  /* 上电预热：MQ2 加热丝刚开始是冷的，读数只有 100mV 出头；
     这段时间不建基线，否则 MQR 会虚高到 250% 以上 */
  if (s_mq_warm < MQ_WARM_TICKS)
  {
    s_mq_warm++;
  }

  /* 基线跟踪：往下跟得快（回到清洁空气立刻记），往上极慢（避免把气体当成基线） */
  if (s_mq_warm < MQ_WARM_TICKS)
  {
    /* 预热中：基线待定，MQR 输出 0（页面显示 --） */
  }
  else if (s_mq2_base == 0)
  {
    s_mq2_base = s_mq2_mv;
  }
  else if (s_mq2_mv < s_mq2_base)
  {
    s_mq2_base = (u16)((s_mq2_base * 3 + s_mq2_mv) / 4);
  }
  else
  {
    s_mq2_base = (u16)((s_mq2_base * 255 + s_mq2_mv) / 256);
  }

  s_ntc_mv = 0;                              /* PC0 不再采样 */
}

u16 Sensor_Raw(u8 idx)
{
  if (idx > 3) { return 0; }
  return s_raw[idx];
}

/*
 * 函数名：Sensor_PrintRaw
 * 描述  ：诊断用。先把脚改成下拉输入 5ms，再改回模拟输入立刻读一次：
 *         真接了传感器（有源驱动）→ 读数基本不变
 *         什么都没有（悬空）      → 被下拉电阻拉到 0
 */
void Sensor_PrintRaw(void)
{
  GPIO_InitTypeDef gpio;
  u16 pd[4];
  u8  i;

  for (i = 0; i < 3; i++)
  {
    gpio.GPIO_Pin   = s_pins[i].pin;
    gpio.GPIO_Mode  = GPIO_Mode_IPD;
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(s_pins[i].port, &gpio);
    Delay_ms(5);
    gpio.GPIO_Mode  = GPIO_Mode_AIN;
    GPIO_Init(s_pins[i].port, &gpio);
    pd[i] = Sensor_ADC(s_pins[i].ch);
  }

  USART1_printf(USART1, (uint8_t *)"raw T=%d TH=%d MQ=%d R=%d   pd T=%d TH=%d MQ=%d\r\n",
                s_raw[0], s_raw[1], s_raw[2], s_rntc,
                pd[0], pd[1], pd[2]);
}

/* 当前值相对清洁空气基线的百分比，100 = 干净空气 */
static u16 MQ_RATIO(void)
{
  if (s_mq2_base == 0) { return 0; }
  return (u16)(((u32)s_mq2_mv * 100u) / (u32)s_mq2_base);
}

u16 Sensor_Temp_x10(void)  { return s_temp10; }
s16 Sensor_Therm_x10(void) { return s_therm_t10; }
u16 Sensor_MQ_Ratio(void) { return MQ_RATIO(); }

u16 Sensor_MQ2_mv(void)    { return s_mq2_mv; }
u16 Sensor_NTC_mv(void)    { return s_ntc_mv; }
u16 Sensor_Light(void)     { return s_light; }

/*
 * 函数名：Sensor_Print
 * 描述  ：一行打完四路 + 超声波距离（串口 115200）
 */
void Sensor_Print(float dist_cm)
{
  int d, f;
  s16 th = s_therm_t10;
  const char *sg = "";

  if (th < 0) { th = (s16)(-th); sg = "-"; }

  if (dist_cm < 0.0f)
  {
    d = 0;
    f = 0;
    USART1_printf(USART1, (uint8_t *)"sen TH %s%d.%dC  LIG %d  MQ2 %dmV x%d  dist ---\r\n",
                  sg, th / 10, th % 10, s_light, s_mq2_mv, MQ_RATIO());
  }
  else
  {
    d = (int)dist_cm;
    f = (int)((dist_cm - (float)d) * 10.0f);
    USART1_printf(USART1, (uint8_t *)"sen TH %s%d.%dC  LIG %d  MQ2 %dmV x%d  dist %d.%dcm\r\n",
                  sg, th / 10, th % 10, s_light, s_mq2_mv, MQ_RATIO(), d, f);
  }
}


/* ==================== DHT11 单总线（数据脚 PC12） ====================
 * 接线：DHT11 的 + → 3.3V，- → GND，out → PC12（扩展排针顶排 PC12）。
 * 为什么用 3.3V：PC12 不是 5V 容忍脚，数据线高电平必须 <=3.3V。
 * DHT11 支持 3.3V 供电；模块自带上拉，裸传感器要在 data-5V 之间加 4.7k~10k。
 * 时序用 TIM2 做 1MHz 计时（本工程 Delay_us 已退化成毫秒级，不能用）。
 */
#define DHT_PORT   GPIOC
#define DHT_PIN    GPIO_Pin_12

static u8 s_dht_t  = 0;
static u8 s_dht_h  = 0;

static void Dht_Pin_Out(void)
{
  GPIO_InitTypeDef gpio;
  gpio.GPIO_Pin   = DHT_PIN;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  gpio.GPIO_Mode  = GPIO_Mode_Out_PP;
  GPIO_Init(DHT_PORT, &gpio);
}

static void Dht_Pin_In(void)
{
  GPIO_InitTypeDef gpio;
  gpio.GPIO_Pin   = DHT_PIN;
  gpio.GPIO_Speed = GPIO_Speed_50MHz;
  gpio.GPIO_Mode  = GPIO_Mode_IN_FLOATING;
  GPIO_Init(DHT_PORT, &gpio);
}

/* TIM2 在别的模块里从没初始化过，借它做 1MHz 计时器（16 位，65.5ms 回绕） */
static void Dht_Tim_Init(void)
{
  static u8 inited = 0;
  TIM_TimeBaseInitTypeDef tb;

  if (inited) { return; }
  inited = 1;

  RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);
  tb.TIM_Prescaler         = 72 - 1;      /* 72MHz / 72 = 1MHz，1 个数 = 1us */
  tb.TIM_Period            = 0xFFFF;
  tb.TIM_CounterMode       = TIM_CounterMode_Up;
  tb.TIM_ClockDivision     = TIM_CKD_DIV1;
  tb.TIM_RepetitionCounter = 0;
  TIM_TimeBaseInit(TIM2, &tb);
  TIM_SetCounter(TIM2, 0);
  TIM_Cmd(TIM2, ENABLE);
}

static void Dht_DelayUs(u16 us)
{
  u16 t0 = (u16)TIM_GetCounter(TIM2);
  while ((u16)((u16)TIM_GetCounter(TIM2) - t0) < us);
}

/* 等引脚电平变成 level，超过 us_max 微秒就算超时，返回 1 */
static u8 Dht_WaitLevel(u8 level, u16 us_max)
{
  u16 t0 = (u16)TIM_GetCounter(TIM2);

  while (GPIO_ReadInputDataBit(DHT_PORT, DHT_PIN) == level)
  {
    if ((u16)((u16)TIM_GetCounter(TIM2) - t0) >= us_max) { return 1; }
  }
  return 0;
}

/*
 * 函数名：Sensor_Dht_Read
 * 描述  ：读一次 DHT11（温湿度各 1 字节整数部分），成功返回 1
 */
u8 Sensor_Dht_Read(void)
{
  u8  buf[5] = {0, 0, 0, 0, 0};
  u8  i, j, bit;
  u16 sum;

  Dht_Tim_Init();

  /* 起始信号：拉低 >=18ms，再释放 30us */
  Dht_Pin_Out();
  GPIO_ResetBits(DHT_PORT, DHT_PIN);
  Delay_ms(20);
  GPIO_SetBits(DHT_PORT, DHT_PIN);
  Dht_DelayUs(30);
  Dht_Pin_In();

  if (Dht_WaitLevel(1, 100)) { return 0; }   /* 传感器 20~40us 后拉低 */
  if (Dht_WaitLevel(0, 200)) { return 0; }   /* 80us 低电平 */
  if (Dht_WaitLevel(1, 200)) { return 0; }   /* 80us 高电平 */

  for (i = 0; i < 5; i++)
  {
    for (j = 0; j < 8; j++)
    {
      if (Dht_WaitLevel(0, 120)) { return 0; }  /* 每位前面 50us 低 */
      Dht_DelayUs(40);                          /* 高电平 26us=0，70us=1 */
      bit = GPIO_ReadInputDataBit(DHT_PORT, DHT_PIN) ? 1 : 0;
      buf[i] = (u8)((buf[i] << 1) | bit);
      if (Dht_WaitLevel(1, 120)) { return 0; }  /* 等高电平结束 */
    }
  }

  sum = (u16)buf[0] + (u16)buf[1] + (u16)buf[2] + (u16)buf[3];
  if ((u8)(sum & 0xFF) != buf[4]) { return 0; }

  s_dht_h = buf[0];
  s_dht_t = buf[2];
  return 1;
}

void Sensor_PrintDht(void)
{
  if (Sensor_Dht_Read())
  {
    USART1_printf(USART1, (uint8_t *)"dht T=%dC H=%d\r\n", s_dht_t, s_dht_h);
  }
  else
  {
    USART1_printf(USART1, (uint8_t *)"dht no-response\r\n");
  }
}
