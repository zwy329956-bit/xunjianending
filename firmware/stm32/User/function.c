/*
 * 指令解析（WiFi 模块透传 / 上位机串口）
 *
 * 帧格式：FF <模式> <内容> <预留> FF
 *   buffer[0] = 模式
 *   buffer[1] = 内容
 *   buffer[2] = 预留（调速时是档位，舵机时是角度）
 *
 * 模式 0x00 手动控制
 *   内容 0x00 停止     0x01 前进     0x02 后退     0x03 左转     0x04 右转
 *        0x05 左前     0x06 右前     0x07 左后     0x08 右后
 * 模式 0x01 舵机      内容 0x01~0x08 = 1~8 号舵机，预留 = 角度
 * 模式 0x02 调速      内容 0x01 左轮 / 0x02 右轮，预留 = 档位 0~100
 * 模式 0x04 车灯      内容 0x00 开 / 0x01 关
 *
 * 其它模式（巡线、避障、跟随等）本工程未启用，收到后直接忽略。
 */

#include "Include.h"

/* 串口中断收到完整一帧后置 1，主循环解析完清 0（在 function.h 里 extern 声明） */
int Communication_Decode_flag = 0;

/* 1 = 把每帧解析结果回显到串口，用串口助手调试指令时很方便；0 = 关闭 */
#define WIFI_DEBUG_ECHO   0

/* 转弯时内侧轮的速度，太低带不动电机（PWM 有效下限约 200） */
#define WIFI_TURN_SLOW    300

/*
 * 函数名：Communication_Decode
 * 描述  ：解析 buffer[] 里的一帧指令并执行
 * 输入  ：无
 * 输出  ：无
 * 调用  ：main 主循环里，检测到 Communication_Decode_flag 后调用
 */
void Communication_Decode(void)
{
  if (Communication_Decode_flag == 0)
  {
    return;
  }
  Communication_Decode_flag = 0;       // 先清标志，避免重复执行

#if WIFI_DEBUG_ECHO
      /* 本工程串口1 不再初始化，这条调试打印必须注释掉，
       * 否则会往一个没上时钟的外设写数据。
      USART1_printf(USART1, (uint8_t*)"\r\nmode=%d data=%d\r\n", buffer[0], buffer[1]); */
#endif

  switch (buffer[0])
  {
    /* ---------- 手动控制 ---------- */
    case 0x00:
      Avoid_ManualOverride();     // 手动指令优先：交出电机并静默 2 秒
      switch (buffer[1])
      {
        case 0x00: MOTOR_GO_STOP;    break;        // 停止
        case 0x01: MOTOR_GO_FORWARD; break;        // 前进
        case 0x02: MOTOR_GO_BACK;    break;        // 后退
        case 0x03: MOTOR_GO_LEFT;    break;        // 左转
        case 0x04: MOTOR_GO_RIGHT;   break;        // 右转

        /* 斜向：外侧轮给设定速度，内侧轮降速，走弧线 */
        case 0x05: MOTOR_GO_FORWARD;
                   Set_Left_Speed(WIFI_TURN_SLOW);
                   Set_Right_Speed(speed_right);   return;   // 左前
        case 0x06: MOTOR_GO_FORWARD;
                   Set_Left_Speed(speed_left);
                   Set_Right_Speed(WIFI_TURN_SLOW); return;   // 右前
        case 0x07: MOTOR_GO_BACK;
                   Set_Left_Speed(WIFI_TURN_SLOW);
                   Set_Right_Speed(speed_right);   return;   // 左后
        case 0x08: MOTOR_GO_BACK;
                   Set_Left_Speed(speed_left);
                   Set_Right_Speed(WIFI_TURN_SLOW); return;   // 右后

        default:   MOTOR_GO_STOP;    return;
      }
      /* 直行/转向/停止都按左右轮当前速度重装一次占空比 */
      Set_Left_Speed(speed_left);
      Set_Right_Speed(speed_right);
      return;

    /* ---------- 舵机角度（本工程未初始化 TIM2，接了云台再打开） ---------- */
    case 0x01:
      if (buffer[1] >= 0x01 && buffer[1] <= 0x08)
      {
        Angle[buffer[1] - 1] = buffer[2];
      }
      return;

    /* ---------- 左右轮调速：档位 0~100 换算成 CCR 200~1000 ---------- */
    case 0x02:
      if (buffer[2] > 100)
      {
        return;
      }
      if (buffer[1] == 0x01)              // 左轮
      {
        speed_left = buffer[2] * 8 + 200;
        Set_Left_Speed(speed_left);
      }
      else if (buffer[1] == 0x02)         // 右轮
      {
        speed_right = buffer[2] * 8 + 200;
        Set_Right_Speed(speed_right);
      }
      return;

    /* ---------- 车灯 ---------- */
    case 0x04:
      if (buffer[1] == 0x00)
      {
        Open_Light;
      }
      else
      {
        Closs_Light;
      }
      return;

    default:
      return;
  }
}
