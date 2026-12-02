/*
 * WiFi 遥控 + K210 视觉控制 + 编码器电机 + 环境传感器 + 串口远程驱动
 *
 * 数据链路：
 *   手机 APP --(WiFi)--> Robot-Link --(串口3, 9600)--> 单片机   FF <模式> <内容> <预留> FF
 *   K210     --(串口4, 115200)--> 单片机                      每 100ms 一行 AV,<左>,<中>,<右>,<动作>,<强度>
 *   树莓派   --(串口0, 115200)--> 单片机                       每 100ms 下行 $C,<vL>,<vR>（counts/s）
 *              单片机 --(串口0)--> 树莓派                     每 100ms 上行 #TH=..,LIG=..,MQ2=..,MQR=..,DIST=..,VL=..,VR=..
 *
 * 引脚：
 *   PWM  ：ENA = PA0(TIM5_CH1)、ENB = PA1(TIM5_CH2)，CCR 200~1000
 *   方向 ：IN1 = PC6、IN2 = PC7（右轮 A 路）；IN3 = PC8、IN4 = PC9（左轮 B 路）
 *   编码 ：左轮 PA6/PA7 = TIM3_CH1/CH2 硬件正交；右轮 PB0/PB1 = EXTI0/EXTI1 双边沿
 *   传感器：热敏 PA4、光敏 PA5、MQ2 PA2、超声 PC4/PC5、蜂鸣器 PA8
 *   串口3：PB10(TX) / PB11(RX)  WiFi 9600
 *   串口4：PC10(TX) / PC11(RX)  K210 115200
 *   串口0：PA9(TX)  / PA10(RX)  CH340 / 树莓派 115200
 */

#include "Include.h"

/* 默认速度：TIM5 的 CCR 取值 200~1000 */
#define WIFI_DEFAULT_SPEED  600

/* 1 = 允许 K210 视觉接管电机；0 = 只做 WiFi 手动遥控 */
#define K210_ENABLE   1

/* 1 = 串口0 打日志 */
#define DEBUG_LOG     1

/* 1 = 把 K210 的告警（障碍 / 人数）转给树莓派：#ALERT=<obs>,<pn>,<age> */
#define K210_ALERT    1

/* 1 = 串口0 接收 "树莓派" 下发的 $C,<vL>,<vR> 速度指令（远程驱动）
 * 0 = 走原来的 WiFi / K210 接管
 * 注意：打开后 WiFi 遥控和 K210 避障都不再接管电机 */
#define REMOTE_DRIVE  1

/* 1 = 编码器调试打印（每 500ms 一行 enc） */
#define ENCODER_DEBUG 1

/* 1 = 传感器调试行（每 2 秒一行 sen） */
#define SENSOR_DEBUG  1

/* 上电自检：正转 1.2s -> 停 -> 反转 1.2s -> 停。确认接线用，平时可关 */
#define RD_BOOT_TEST  1

/* ---------------------------------------------------------------
 * 远程驱动参数
 *   指令单位：counts/s（10ms 计数差 x100）
 *   实测满占空比约 2500~3000 counts/s
 * --------------------------------------------------------------- */
#define RD_PWM_MIN     200        /* 低于这个 PWM 电机转不动 */
#define RD_PWM_MAX     1000
#define RD_SPD_MAX     4300
#define RD_TIMEOUT_MS  600        /* 这么久没收到指令就停 */
#define RD_FF_PCT      30         /* 前馈：目标速度的 30% 直接变成 PWM（1200 -> 360） */
#define RD_TRIM_DEAD   50         /* 误差小于这个就不积分（防抖） */
#define RD_I_LIM       12000      /* 积分限幅 */
#define RD_TRIM_LIM    300        /* 微调输出限幅 */
#define RD_SYNC        1          /* 1 = 两轮自动同步补偿 */

/* 编码器方向和电机转向反了就把对应的改成 1 */
#define RD_L_INVERT    0
#define RD_R_INVERT    0

#define BUILD_TAG  "build 2026-11-22 21:30  DRIVE24"

/* 远程驱动状态 */
static char g_rd_line[40];
static u8   g_rd_len   = 0;
static u8   g_rd_ready = 0;

static s32  s_rd_tgt_l = 0;
static s32  s_rd_tgt_r = 0;
static s32  s_rd_pwm_l = 0;
static s32  s_rd_pwm_r = 0;
static u32  s_rd_last  = 0;
static u32  s_rd_rx    = 0;
static u8   s_src      = 0;    /* 1 = 树莓派串口 $C，2 = WiFi 帧（决定要不要按 600ms 超时停车） */
static s32  s_wifi_spd = 1200; /* WiFi 档位换算出的目标速度 counts/s */

static void init_log(const char *tag)
{
  USART1_printf(USART1, (uint8_t *)"init: %s\r\n", tag);
}


/* ---------------------------------------------------------------
 * 左右轮输出
 *   左轮在驱动板"电机接口2" = B 路（PC8/PC9 + ENB=PA1）
 *   右轮在驱动板"电机接口1" = A 路（PC6/PC7 + ENA=PA0）
 * --------------------------------------------------------------- */
static void rd_apply_l(s32 pwm)
{
#if RD_L_INVERT
  pwm = -pwm;
#endif
  if (pwm > 0)
  {
    MOTOR_B_CON1_HIGH;
    MOTOR_B_CON2_LOW;
    Set_Right_Speed((u16)pwm);
  }
  else if (pwm < 0)
  {
    MOTOR_B_CON1_LOW;
    MOTOR_B_CON2_HIGH;
    Set_Right_Speed((u16)(-pwm));
  }
  else
  {
    MOTOR_B_CON1_LOW;
    MOTOR_B_CON2_LOW;
    Set_Right_Speed(0);
  }
}


static void rd_apply_r(s32 pwm)
{
#if RD_R_INVERT
  pwm = -pwm;
#endif
  if (pwm > 0)
  {
    MOTOR_A_CON1_HIGH;
    MOTOR_A_CON2_LOW;
    Set_Left_Speed((u16)pwm);
  }
  else if (pwm < 0)
  {
    MOTOR_A_CON1_LOW;
    MOTOR_A_CON2_HIGH;
    Set_Left_Speed((u16)(-pwm));
  }
  else
  {
    MOTOR_A_CON1_LOW;
    MOTOR_A_CON2_LOW;
    Set_Left_Speed(0);
  }
}


static s32 rd_clamp(s32 pwm, s32 target)
{
  if (target > 0)
  {
    if (pwm < RD_PWM_MIN) pwm = RD_PWM_MIN;
    if (pwm > RD_PWM_MAX) pwm = RD_PWM_MAX;
  }
  else if (target < 0)
  {
    if (pwm > -RD_PWM_MIN) pwm = -RD_PWM_MIN;
    if (pwm < -RD_PWM_MAX) pwm = -RD_PWM_MAX;
  }
  else
  {
    pwm = 0;
  }
  return pwm;
}


/* 前馈 + 死区积分微调：直接给出接近需要的 PWM，PI 只负责修小差 */
static s32 rd_trim(s32 err, s32 *iacc)
{
  s32 u;

  if (err > RD_TRIM_DEAD || err < -RD_TRIM_DEAD)
  {
    *iacc += err;
    if (*iacc >  RD_I_LIM) *iacc =  RD_I_LIM;
    if (*iacc < -RD_I_LIM) *iacc = -RD_I_LIM;
  }

  u = *iacc / 120;
  if (u >  RD_TRIM_LIM) u =  RD_TRIM_LIM;
  if (u < -RD_TRIM_LIM) u = -RD_TRIM_LIM;
  return u;
}


/* ---------------------------------------------------------------
 * 速度环：级联（只用于"两轮同向/单轮"）
 *   base = 前馈 + (目标均值 - 实测均值) 的 PI    -> 两轮共用
 *   trim = (左-右) 误差的 PI                      -> 差速补偿
 *   pwm_L = base - trim,  pwm_R = base + trim
 * 两轮天然同速，只有轮子阻力差异才由 trim 补。原地转（目标反号）仍走每轮独立 PI。
 * 参数可在线改：$P,<kpdiv>,<kidiv>,<ffpct>,<trimlim>
 * --------------------------------------------------------------- */
static s32 s_kp_div   = 4;
static s32 s_ki_div   = 40;
static s32 s_ff_pct   = 30;
static s32 s_trim_lim = 300;
static s32 s_i_base   = 0;
static s32 s_i_trim   = 0;

static void rd_ctrl_stop(void)
{
  s_i_base = 0;
  s_i_trim = 0;
  s_rd_pwm_l = 0;
  s_rd_pwm_r = 0;
}


static void rd_ctrl(s32 dt, s32 spdl, s32 spdr)
{
  s32 tgt, spd, err, edir, ff, base, trim, lim;

  if (s_rd_tgt_l == 0 && s_rd_tgt_r == 0)
  {
    rd_ctrl_stop();
    return;
  }

  tgt = (s_rd_tgt_l + s_rd_tgt_r) / 2;
  spd = (spdl + spdr) / 2;
  err = tgt - spd;

  s_i_base += err * dt / 50;
  if (s_i_base >  40000) s_i_base =  40000;
  if (s_i_base < -40000) s_i_base = -40000;

  ff   = s_ff_pct * tgt / 100;
  base = ff + err / s_kp_div + s_i_base / s_ki_div;
  if (base >  RD_PWM_MAX) base =  RD_PWM_MAX;
  if (base < -RD_PWM_MAX) base = -RD_PWM_MAX;

  /* 差速判据（不用按方向翻符号）：
   * 前进时"左轮慢"= spdl < spdr -> edir<0 -> trim<0 -> pwm_l = base-trim 变大，正确
   * 倒车时"左轮慢"= spdl > spdr -> edir>0 -> trim>0 -> pwm_l 更负（幅度更大），也正确
   * 之前这里对倒车翻了符号，导致倒车时把慢的那轮越调越慢。 */
  edir = spdl - spdr;

  s_i_trim += edir * dt / 50;
  if (s_i_trim >  20000) s_i_trim =  20000;
  if (s_i_trim < -20000) s_i_trim = -20000;

  trim = edir / 8 + s_i_trim / 80;

  lim = s_trim_lim + (tgt < 0 ? -tgt : tgt) / 6;
  if (lim > 800) lim = 800;
  if (trim >  lim) trim =  lim;
  if (trim < -lim) trim = -lim;

  s_rd_pwm_l = rd_clamp(base - trim, s_rd_tgt_l);
  s_rd_pwm_r = rd_clamp(base + trim, s_rd_tgt_r);
}


static s32 rd_speed_to_pwm(s32 target, s32 spd, s32 *iacc)
{
  s32 ff, pwm;

  if (target == 0)
  {
    *iacc = 0;
    return 0;
  }

  if (target >  RD_SPD_MAX) target =  RD_SPD_MAX;
  if (target < -RD_SPD_MAX) target = -RD_SPD_MAX;

  ff  = target * RD_FF_PCT / 100;
  pwm = ff + rd_trim(target - spd, iacc);
  return rd_clamp(pwm, target);
}


/* 解析 "C,<vL>,<vR>"（$ 已经剥掉） */
static s32 rd_atoi(const char **pp)
{
  const char *p = *pp;
  s32 v = 0;
  s32 sign = 1;

  while (*p == ' ' || *p == '\t' || *p == ',') p++;
  if (*p == '-') { sign = -1; p++; }
  else if (*p == '+') { p++; }

  while (*p >= '0' && *p <= '9')
  {
    v = v * 10 + (*p - '0');
    p++;
  }

  *pp = p;
  return v * sign;
}


static volatile u32 s_beep_until = 0;      /* 非阻塞蜂鸣：到点自己关 */

/* 响 ms 毫秒（不阻塞控制环） */
static void Buzzer_BeepAsync(u16 ms)
{
  if (ms < 10)   ms = 10;
  if (ms > 5000) ms = 5000;
  Buzzer_On();
  s_beep_until = Encoder_Ms() + (u32)ms;
}

/* 主循环里调用：到点关掉 */
static void Buzzer_Task(void)
{
  if (s_beep_until && (s32)(Encoder_Ms() - s_beep_until) >= 0)
  {
    Buzzer_Off();
    s_beep_until = 0;
  }
}


static void rd_parse(void)
{
  const char *p = g_rd_line;
  s32 l, r;

  if (*p == 'P')
  {
    p++;
    s_kp_div   = rd_atoi(&p);
    s_ki_div   = rd_atoi(&p);
    s_ff_pct   = rd_atoi(&p);
    s_trim_lim = rd_atoi(&p);
    if (s_kp_div < 1)     s_kp_div = 1;
    if (s_ki_div < 10)    s_ki_div = 10;
    if (s_ff_pct < 0)     s_ff_pct = 0;
    if (s_ff_pct > 100)   s_ff_pct = 100;
    if (s_trim_lim < 0)   s_trim_lim = 0;
    if (s_trim_lim > 900) s_trim_lim = 900;
    rd_ctrl_stop();
    s_rd_rx++;
    s_rd_last = Encoder_Ms();
    return;
  }

  if (*p == 'M')                     /* $M,<0~100> 第三个电机占空比 */
  {
    s32 v;
    p++;
    v = rd_atoi(&p);
    if (v < 0)   v = 0;
    if (v > 100) v = 100;
    Motor3_SetDuty((u8)v);
    s_rd_rx++;
    s_rd_last = Encoder_Ms();
    return;
  }

  if (*p == 'B')                     /* $B,<ms> 响一下 */
  {
    p++;
    Buzzer_BeepAsync((u16)rd_atoi(&p));
    s_rd_rx++;
    s_rd_last = Encoder_Ms();
    return;
  }

  if (*p != 'C') return;             /* 只认 $C,... / $P,... / $B,... */
  p++;
  l = rd_atoi(&p);
  r = rd_atoi(&p);

  if (l >  RD_SPD_MAX) l =  RD_SPD_MAX;
  if (l < -RD_SPD_MAX) l = -RD_SPD_MAX;
  if (r >  RD_SPD_MAX) r =  RD_SPD_MAX;
  if (r < -RD_SPD_MAX) r = -RD_SPD_MAX;

  s_rd_tgt_l = l;
  s_rd_tgt_r = r;
  s_rd_last  = Encoder_Ms();
  s_rd_rx++;
}


/* ---------------------------------------------------------------
 * WiFi 遥控桥：把 FF <模式> <内容> <预留> FF 翻译成速度目标
 *   0x00 手动：停止/前进/后退/左转/右转（斜向用一个半速）
 *   0x02 调速：档位 0~100 -> 700~4300 counts/s
 *   0x04 车灯：0x00 开 / 0x01 关
 * 收到 WiFi 帧后不再按 600ms 超时停车（和原来 WiFi 版行为一致），
 * 只有收到"停止 / 新指令"才改目标，靠速度环去跟。
 * --------------------------------------------------------------- */
static void Wifi_Bridge_Task(void)
{
  if (!Communication_Decode_flag)
  {
    return;
  }
  Communication_Decode_flag = 0;
  s_src = 2;
  s_rd_last = Encoder_Ms();

  if (buffer[0] == 0x00)
  {
    switch (buffer[1])
    {
      case 0x00: s_rd_tgt_l = 0;               s_rd_tgt_r = 0;               break;
      case 0x01: s_rd_tgt_l =  s_wifi_spd;     s_rd_tgt_r =  s_wifi_spd;     break;
      case 0x02: s_rd_tgt_l = -s_wifi_spd;     s_rd_tgt_r = -s_wifi_spd;     break;
      case 0x03: s_rd_tgt_l = -s_wifi_spd;     s_rd_tgt_r =  s_wifi_spd;     break;
      case 0x04: s_rd_tgt_l =  s_wifi_spd;     s_rd_tgt_r = -s_wifi_spd;     break;
      case 0x05: s_rd_tgt_l =  s_wifi_spd / 2; s_rd_tgt_r =  s_wifi_spd;     break;
      case 0x06: s_rd_tgt_l =  s_wifi_spd;     s_rd_tgt_r =  s_wifi_spd / 2; break;
      case 0x07: s_rd_tgt_l = -s_wifi_spd / 2; s_rd_tgt_r = -s_wifi_spd;     break;
      case 0x08: s_rd_tgt_l = -s_wifi_spd;     s_rd_tgt_r = -s_wifi_spd / 2; break;
      default:   s_rd_tgt_l = 0;               s_rd_tgt_r = 0;               break;
    }
  }
  else if (buffer[0] == 0x02)
  {
    if (buffer[2] <= 100)
    {
      s_wifi_spd = 700 + (4300 - 700) * (s32)buffer[2] / 100;
    }
  }
  else if (buffer[0] == 0x04)
  {
    if (buffer[1] == 0x00)
    {
      Open_Light;
    }
    else
    {
      Closs_Light;
    }
  }
}

static void Drive_Remote_Task(void)
{
  static u32 t_pi  = 0;
  static u32 t_rep = 0;
  static s32 c_last_l = 0, c_last_r = 0;
  static s32 i_l = 0, i_r = 0;
  u32 now = Encoder_Ms();
  s32 spdl, spdr;

  Wifi_Bridge_Task();          /* 先看有没有 WiFi 帧，有就翻成速度目标 */

  if (g_rd_ready)
  {
    g_rd_ready = 0;
    rd_parse();
    s_src = 1;                 /* 串口 $C 指令：照旧 600ms 失联停车 */
    t_pi = now;
    c_last_l = Encoder_Left_Count();
    c_last_r = Encoder_Right_Count();
  }

  /* 超时：目标清零（下文的 PI 会把 PWM 拉到 0） */
  if (s_src == 1 && (s_rd_tgt_l != 0 || s_rd_tgt_r != 0))
  {
    if ((u32)(now - s_rd_last) > RD_TIMEOUT_MS)
    {
      s_rd_tgt_l = 0;
      s_rd_tgt_r = 0;
    }
  }

  /* 50ms 一轮 PI */
  if ((s32)(now - t_pi) >= 50)
  {
    s32 cl = Encoder_Left_Count();
    s32 cr = Encoder_Right_Count();

    {
      u32 dt = now - t_pi;
      if (dt == 0) dt = 1;
      spdl = (cl - c_last_l) * 1000 / (s32)dt;   /* 用真实 dt 换算 counts/s */
      spdr = (cr - c_last_r) * 1000 / (s32)dt;
      if (dt > 400) { spdl = 0; spdr = 0; }      /* 时间戳跳变直接用老值 */
      c_last_l = cl;
      c_last_r = cr;

      /* 目标反号 = 原地转，用每轮独立 PI；否则用级联（两轮同速） */
      if ((s_rd_tgt_l > 0 && s_rd_tgt_r < 0) ||
          (s_rd_tgt_l < 0 && s_rd_tgt_r > 0))
      {
        s_rd_pwm_l = rd_speed_to_pwm(s_rd_tgt_l, spdl, &i_l);
        s_rd_pwm_r = rd_speed_to_pwm(s_rd_tgt_r, spdr, &i_r);
      }
      else
      {
        rd_ctrl((s32)dt, spdl, spdr);
      }
    }
    t_pi = now;



    rd_apply_l(s_rd_pwm_l);
    rd_apply_r(s_rd_pwm_r);
  }

  /* 每 200ms 上报一次遥控状态：rx,tgtL,tgtR,pwmL,pwmR,age */
  if ((s32)(now - t_rep) >= 200)
  {
    s32 age;

    t_rep = now;
    if (s_rd_last == 0) age = 9999;
    else age = (s32)(now - s_rd_last);

    USART1_printf(USART1, (uint8_t *)"#RD=%d,%d,%d,%d,%d,%d\r\n",
                  (int)s_rd_rx,
                  (int)s_rd_tgt_l, (int)s_rd_tgt_r,
                  (int)s_rd_pwm_l, (int)s_rd_pwm_r,
                  (int)age);
  }
}


/* 一行机器可读数据帧，给树莓派端解析 */
static void Sensor_PrintPacket(float dcm)
{
  s32 dmm;

  if (dcm < 0) dmm = -1;
  else         dmm = (s32)(dcm * 10.0f);

  USART1_printf(USART1,
    (uint8_t *)"#TH=%d,LIG=%d,MQ2=%d,MQR=%d,DIST=%d,VL=%d,VR=%d\r\n",
    (int)Sensor_Therm_x10(),
    (int)Sensor_Light(),
    (int)Sensor_MQ2_mv(),
    (int)Sensor_MQ_Ratio(),
    (int)dmm,
    (int)(Encoder_Left_Speed()  * 100),
    (int)(Encoder_Right_Speed() * 100));
}


#if RD_BOOT_TEST
static void Boot_Test(void)
{
  USART1_printf(USART1, (uint8_t *)"boot test: FWD\r\n");
  rd_apply_l(600);
  rd_apply_r(600);
  Delay_ms(1200);

  USART1_printf(USART1, (uint8_t *)"boot test: STOP\r\n");
  rd_apply_l(0);
  rd_apply_r(0);
  Delay_ms(500);

  USART1_printf(USART1, (uint8_t *)"boot test: REV\r\n");
  rd_apply_l(-600);
  rd_apply_r(-600);
  Delay_ms(1200);

  rd_apply_l(0);
  rd_apply_r(0);
  USART1_printf(USART1, (uint8_t *)"boot test: done, wait $C,<vL>,<vR>\r\n");
}
#endif


int main(void)
{
  volatile u32 d;
  u8  k;
  static u32 t_rep2 = 0;
  static u32 t_alert = 0;
  u8 a_obs = 0;
  u8 a_pn  = 0;
  u32 t_frame = 0;
  u32 t_sen   = 0;
  float dcm   = -1.0f;

  SystemInit();                              /* 72MHz */

  USART1_Config();                           /* 调试口 115200 */
#if REMOTE_DRIVE
  USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);   /* 远程驱动要收 */
#else
  USART_ITConfig(USART1, USART_IT_RXNE, DISABLE);
#endif

  USART1_printf(USART1, (uint8_t *)"\r\n===== " BUILD_TAG " =====\r\n");
  init_log("1 usart1 115200 ok");

  LED_GPIO_Config();                         /* 板载 LED1(PB5) 快闪 3 下 */
  for (k = 0; k < 3; k++)
  {
    LED1_High;  for (d = 0; d < 300000; d++) { }
    LED1_Low;   for (d = 0; d < 300000; d++) { }
  }
  init_log("2 led blink done");

  SysTick_Configuration();                   /* 1ms 节拍 */
  init_log("3 systick 1ms ok");

  MOTOR_GPIO_Config();                       /* PC6~PC9 方向 */
  init_log("4 motor gpio ok");

  Light_Config();                            /* PC5 车灯口 */
  TIM5_PWM_Init();                           /* PA0/PA1 PWM 24kHz */
  speed_left  = WIFI_DEFAULT_SPEED;
  speed_right = WIFI_DEFAULT_SPEED;
  init_log("5 tim5 pwm ok");

  MOTOR_GO_STOP;                             /* 上电先停住 */

  Encoder_Init();
  init_log("6 encoder ok");

  Sensor_Init();
  Sonar_Init();
  Buzzer_Init();
  Motor3_Init();                     /* 第三个电机：PA15 / TIM2_CH1，占空比 0 起步 */
  init_log("6c motor3 pa11 ok");
  Buzzer_Beep(60);                   /* 上电"嘀-嘀"，用来确认蜂鸣器接好了 */
  Delay_ms(90);
  Buzzer_Beep(60);
  init_log("6b sensor sonar buzzer ok");

  USART3_Config();                           /* WiFi 模块 9600 */
  init_log("7 usart3 9600 ok");

#if K210_ENABLE
  UART4_Config();                            /* K210 115200（PC10 / PC11） */
#if !REMOTE_DRIVE
  Avoid_Init();                              /* 视觉自己接管电机 */
#else
  K210_Alert_Init();                         /* 只取告警，电机归树莓派 */
#endif
  init_log("8 uart4 115200 ok");
#endif

  USART1_printf(USART1, (uint8_t *)"ready: remote@115200  sensors ok\r\n");

#if RD_BOOT_TEST
  Boot_Test();
#endif

  while (1)
  {
#if REMOTE_DRIVE
    Drive_Remote_Task();                     /* 解析 $C / $B / $M + 50ms PI + 200ms 上报 */
    Buzzer_Task();                           /* 非阻塞蜂鸣到时关闭 */

    /* 100ms 一帧数据给树莓派 */
    if ((s32)(Encoder_Ms() - t_frame) >= 100)
    {
      t_frame = Encoder_Ms();

      /* 超声 500ms 量一次，中间帧沿用上次结果 */
      if ((s32)(Encoder_Ms() - t_sen) >= 500)
      {
        t_sen = Encoder_Ms();
        dcm   = Sonar_Read_cm();
      }

      Sensor_Task();
      Sensor_PrintPacket(dcm);
    }

#if K210_ENABLE && K210_ALERT
    /* K210 告警：障碍 + 人数，每 500ms 一行给树莓派 */
    if ((s32)(Encoder_Ms() - t_alert) >= 500)
    {
      u8  obs, pn;
      u32 age;

      t_alert = Encoder_Ms();

      if (K210_Alert_Get(&obs, &pn))
      {
        a_obs = obs;
        a_pn  = pn;
      }

      age = K210_Alert_Age();
      if (age == 0xFFFFFFFFu)
      {
        USART1_printf(USART1, (uint8_t *)"#ALERT=0,0,-1\r\n");
      }
      else
      {
        USART1_printf(USART1, (uint8_t *)"#ALERT=%d,%d,%d\r\n",
                      (int)a_obs, (int)a_pn, (int)age);
      }
    }
#endif

#if SENSOR_DEBUG
    if ((s32)(Encoder_Ms() - t_rep2) >= 2000)
#else
    if (0)
#endif
    {
      t_rep2 = Encoder_Ms();
      Sensor_Print(dcm);
    }
#else
    /* 原来的 WiFi 遥控 / K210 避障 */
    Avoid_Task();
    if (Communication_Decode_flag)
    {
      Communication_Decode();
    }
#endif
  }
}


/*
 * 串口3 接收中断：FF <模式> <内容> <预留> FF
 */
void USART3_IRQHandler(void)
{
  static u8 i = 0;
  u8 ch;

  if (USART_GetFlagStatus(USART3, USART_FLAG_RXNE) != SET)
  {
    return;
  }

  ch = USART_ReceiveData(USART3);

  if (rec_flag == 0)
  {
    if (ch == 0xFF)
    {
      rec_flag = 1;
      i = 0;
    }
  }
  else
  {
    if (ch == 0xFF)
    {
      rec_flag = 0;
      if (i == 3)
      {
        Communication_Decode_flag = 1;
      }
      i = 0;
    }
    else if (i < 3)
    {
      buffer[i++] = ch;
    }
    else
    {
      rec_flag = 0;
      i = 0;
    }
  }
}


/*
 * 串口4 接收中断：K210 的 AV 行
 */
void UART4_IRQHandler(void)
{
  u8 ch;

  if (USART_GetFlagStatus(UART4, USART_FLAG_ORE) == SET)
  {
    (void)USART_ReceiveData(UART4);
    return;
  }

  if (USART_GetFlagStatus(UART4, USART_FLAG_RXNE) == SET)
  {
    ch = USART_ReceiveData(UART4);
#if K210_ENABLE && !REMOTE_DRIVE
    Avoid_FeedByte(ch);
#elif K210_ENABLE
    K210_Alert_FeedByte(ch);
#else
    (void)ch;
#endif
  }
}


/*
 * 串口0 接收中断：收 "树莓派" 下发的 $C,<vL>,<vR>\n
 * 只做逐字节收集，解析放到主循环（中断里别干重活）
 */
void USART1_IRQHandler(void)
{
  u8 ch;

  if (USART_GetFlagStatus(USART1, USART_FLAG_ORE) == SET)
  {
    (void)USART_ReceiveData(USART1);
    return;
  }

  if (USART_GetFlagStatus(USART1, USART_FLAG_RXNE) == SET)
  {
    ch = USART_ReceiveData(USART1);

#if REMOTE_DRIVE
    if (ch == '$')
    {
      g_rd_len = 0;
    }
    else if (ch == '\n' || ch == '\r')
    {
      if (g_rd_len > 0)
      {
        g_rd_line[g_rd_len] = '\0';
        if (!g_rd_ready)
        {
          g_rd_ready = 1;
        }
        g_rd_len = 0;
      }
    }
    else if (g_rd_len < (u8)(sizeof(g_rd_line) - 1))
    {
      g_rd_line[g_rd_len++] = (char)ch;
    }
#endif
  }
}
