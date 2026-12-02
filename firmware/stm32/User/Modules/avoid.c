/*
 * avoid.c —— K210 视觉避障（UART4 PC10/PC11 收，单片机自己开电机）
 *
 * 数据：K210 每 100ms 发一行 ASCII，115200 8-N-1
 *       AV,<左>,<中>,<右>,<动作>,<强度>\r\n
 *       左中右 = 1 表示那一块被挡
 *       动作   F 前进 / L 左转 / R 右转 / B 后退 / S 停
 *
 * 什么时候开：
 *   收到第一条 AV 行就自动接管电机（不用上位机发指令）
 * 什么时候让开：
 *   收到任何一条手动指令（FF 00 xx .. FF）立刻退出，并静默 2 秒，
 *   免得手动开的时候 K210 又在旁边抢；2 秒后没手动指令才重新接管
 * 安全：
 *   1.5 秒没收到 AV 行就停车（K210 掉线、线松了都不会乱冲）
 */

#include "Include.h"

#define AVOID_TIMEOUT_MS       1500    /* 多久没数据就停车 */
#define AVOID_MANUAL_HOLD_MS   2000    /* 手动指令后多久不理 K210 */
#define AVOID_TURN_SLOW        300     /* 转弯时内侧轮速度（PWM 有效下限约 200） */

/* 由 SysTick_Handler 每 1ms 加一，避障逻辑里只读它 */
volatile u32 g_avoid_ms = 0;

static u8   s_enabled      = 0;        /* 避障是否在接管电机 */
static u8   s_cmd          = 'S';      /* K210 最近一次给的动作 */
static u8   s_applied      = 0xFF;     /* 已经写到电机上的动作 */
static u32  s_last_ms      = 0;        /* 最近一次收到 AV 行的时刻 */
static u32  s_manual_until = 0;        /* 手动指令的静默截止时刻 */
static u8   s_zone_c       = 0;        /* 只留中间区，用来做前进时的安全兜底 */
static volatile u8 s_evt      = 0;     /* 1 = 有新动作等主循环打印 */
static volatile u8 s_evt_cmd  = 'S';
static volatile u8 s_evt_zone = 0;
static char s_line[28];
static u8   s_len          = 0;

/*
 * 函数名：Avoid_Init
 * 描述  ：上电初始化。避障默认关着，等 K210 发数据或上位机发 FF 03 00 00 FF
 */
void Avoid_Init(void)
{
  s_enabled      = 0;
  s_cmd          = 'S';
  s_applied      = 0xFF;
  s_len          = 0;
  s_manual_until = 0;
  MOTOR_GO_STOP;
}

/*
 * 函数名：Avoid_Tick
 * 描述  ：SysTick 中断里调用，累计毫秒数
 */
void Avoid_Tick(void)
{
  g_avoid_ms++;
}

u8 Avoid_IsEnabled(void)
{
  return s_enabled;
}

/*
 * 函数名：Avoid_PollEvent
 * 描述  ：主循环里调用。K210 的动作发生变化时返回 1，并把动作/中间区带出来，
 *         给调试打印用（在中断里打印会堵死串口，所以放到主循环）
 */
u8 Avoid_PollEvent(char *cmd, u8 *zone)
{
  if (!s_evt)
  {
    return 0;
  }
  s_evt = 0;
  if (cmd)  { *cmd  = (char)s_evt_cmd; }
  if (zone) { *zone = s_evt_zone; }
  return 1;
}

/*
 * 函数名：Avoid_SetEnabled
 * 描述  ：强制开/关避障（上位机 FF 03 00/01 用）
 */
void Avoid_SetEnabled(u8 en)
{
  if (en == s_enabled)
  {
    return;
  }
  s_enabled = en;
  s_cmd     = 'S';
  s_applied = 0xFF;
  s_last_ms = g_avoid_ms;
  MOTOR_GO_STOP;
}

/*
 * 函数名：Avoid_ManualOverride
 * 描述  ：收到手动指令时调用。交出电机控制权，并静默 2 秒
 */
void Avoid_ManualOverride(void)
{
  s_manual_until = g_avoid_ms + AVOID_MANUAL_HOLD_MS;

  if (s_enabled)
  {
    s_enabled = 0;
    s_cmd     = 'S';
    s_applied = 0xFF;
    MOTOR_GO_STOP;
  }
}

/*
 * 函数名：Avoid_Atoi
 * 描述  ：从 *pp 开始读一串数字，读到哪里就把指针推到哪里
 */
static int Avoid_Atoi(char **pp)
{
  int v = 0;
  char *p = *pp;

  while (*p >= '0' && *p <= '9')
  {
    v = v * 10 + (*p - '0');
    p++;
  }
  *pp = p;
  return v;
}

/*
 * 函数名：Avoid_FeedByte
 * 描述  ：串口1 中断里逐字节喂进来，按行解析
 */
void Avoid_FeedByte(u8 ch)
{
  char *p;

  if (ch == '\r')
  {
    return;
  }

  if (ch == '\n')
  {
    u8 zone_c;
    u8 cmd;

    s_line[s_len] = '\0';
    s_len = 0;

    p = s_line;
    if (!(p[0] == 'A' && p[1] == 'V' && p[2] == ','))
    {
      return;                          /* 不是避障行，丢掉 */
    }

    /* 先把整行解析完、校验通过，再动全局状态。
       没接 K210 时线上会有噪声，半截垃圾数据绝不能让它误接管电机 */
    p += 3;
    (void)Avoid_Atoi(&p);              /* 左区：K210 已经算进 cmd 了，这里只跳过 */
    if (*p == ',') p++;
    zone_c = (u8)Avoid_Atoi(&p);       /* 中区：留着做兜底 */
    if (*p == ',') p++;
    (void)Avoid_Atoi(&p);              /* 右区：同上，跳过 */
    if (*p == ',') p++;

    if (*p == '\0')
    {
      return;                          /* 没有动作字段，不是完整行 */
    }
    cmd = (u8)(*p);
    p++;
    if (!(cmd == 'F' || cmd == 'B' || cmd == 'L' || cmd == 'R' || cmd == 'S'))
    {
      return;                          /* 动作字符不合法，丢掉 */
    }
    if (*p == ',')
    {
      p++;
    }
    (void)Avoid_Atoi(&p);              /* 强度：只用来观察，不用 */

    /* 手动优先期：K210 的数据先不理 */
    if ((int)(g_avoid_ms - s_manual_until) < 0)
    {
      return;
    }

    if (!s_enabled)                    /* 有数据就自动接管 */
    {
      s_enabled = 1;
      s_applied = 0xFF;
    }

    s_zone_c = zone_c;

    /* 安全兜底：K210 说前进，但中间是中/近障碍（2/3）就别走。
       1 = 远处有东西，仍允许低速前进 */
    if ((cmd == 'F') && (s_zone_c >= 2))
    {
      cmd = 'S';
    }

    /* 动作变了就记一个事件，由主循环去打印。
       Avoid_FeedByte 是在串口中断里跑的，这里绝不能 printf：
       一次打印在 115200 下要几毫秒，会把中断堵死、别的串口都会丢字节 */
    if (cmd != s_cmd)
    {
      s_evt_cmd  = cmd;
      s_evt_zone = zone_c;
      s_evt      = 1;
    }

    s_cmd     = cmd;
    s_last_ms = g_avoid_ms;            /* 刷新看门狗 */
    return;
  }

  if (s_len < (u8)(sizeof(s_line) - 1))
  {
    s_line[s_len++] = (char)ch;
  }
  else
  {
    s_len = 0;                         /* 太长说明对不上，重新同步 */
  }
}

/*
 * 函数名：Avoid_Apply
 * 描述  ：把动作写到电机（只在动作变化时调用）
 */
static void Avoid_Apply(u8 cmd)
{
  switch (cmd)
  {
    case 'F':                          /* 前进 */
      MOTOR_GO_FORWARD;
      Set_Left_Speed(speed_left);
      Set_Right_Speed(speed_right);
      break;

    case 'B':                          /* 后退，慢一点 */
      MOTOR_GO_BACK;
      Set_Left_Speed(AVOID_TURN_SLOW);
      Set_Right_Speed(AVOID_TURN_SLOW);
      break;

    case 'L':                          /* 左转：左轮慢、右轮正常 */
      MOTOR_GO_LEFT;
      Set_Left_Speed(AVOID_TURN_SLOW);
      Set_Right_Speed(speed_right);
      break;

    case 'R':                          /* 右转：右轮慢、左轮正常 */
      MOTOR_GO_RIGHT;
      Set_Left_Speed(speed_left);
      Set_Right_Speed(AVOID_TURN_SLOW);
      break;

    default:                           /* 'S' 或认不出的字符都当停车 */
      MOTOR_GO_STOP;
      break;
  }
}

/*
 * 函数名：Avoid_Task
 * 描述  ：主循环里跑。避障开着时按 K210 的动作驱动电机，超时就停
 */
void Avoid_Task(void)
{
  u8 cmd;

  if (!s_enabled)
  {
    return;
  }

  if ((u32)(g_avoid_ms - s_last_ms) > AVOID_TIMEOUT_MS)
  {
    if (s_applied != 'S')
    {
      MOTOR_GO_STOP;
      s_applied = 'S';
    }
    return;
  }

  cmd = s_cmd;
  if (cmd == s_applied)
  {
    return;                            /* 动作没变，别重复写 PWM */
  }
  Avoid_Apply(cmd);
  s_applied = cmd;
}
