#ifndef __ENCODER_H
#define	__ENCODER_H

#include "stm32f10x.h"

/* ============================ 接线 =================================
 * 左轮编码器  C1(A相) -> PA6   板上 PWM 端口1 / TIM3_CH1
 *             C2(B相) -> PA7   板上 PWM 端口2 / TIM3_CH2
 *             硬件正交编码器模式，4 倍频，纯硬件计数
 *
 * 右轮编码器  C1(A相) -> PB0   板上 PWM 端口3 / EXTI0
 *             C2(B相) -> PB1   板上 PWM 端口4 / EXTI1
 *             双边沿中断软件 4 倍频
 *
 * 两个编码器的 VCC -> 5V，GND -> GND
 * 电机的 M1/M2   -> 驱动板的电机输出接口（绝对不能接 5V/GND）
 * =================================================================== */

/* 手拧测试时，如果"往车头方向转"计数在变小，就把对应的 INVERT 改成 1。
 * 这只影响符号，不影响计数准不准。 */
#define ENC_LEFT_INVERT    1
#define ENC_RIGHT_INVERT   0

/* 速度采样周期（ms）：Encoder_Left_Speed() 返回这个周期内的有符号计数差 */
#define ENC_PERIOD_MS      10

/* 1 = 编码器专用调试模式：遥控和 K210 都不接管电机，串口0 每 500ms 打一行计数
 * 0 = 正常跑车（编码器照常计数，可以用 Encoder_xxx_Speed() 做闭环） */
#define ENCODER_DEBUG      1

void Encoder_Init(void);
void Encoder_Tick(void);            /* SysTick_Handler 里每 1ms 调一次 */

s32  Encoder_Left_Count(void);      /* 上电以来的累计计数（已 4 倍频） */
s32  Encoder_Right_Count(void);
void Encoder_Reset(void);           /* 计数和速度全部清零，重新开始 */

u32  Encoder_Ms(void);              /* 上电以来的毫秒数（SysTick 里累加） */

s32  Encoder_Left_Speed(void);      /* 最近 ENC_PERIOD_MS(10ms) 内的计数差 */
s32  Encoder_Right_Speed(void);

void Encoder_DebugPrint(void);
void Encoder_StatusPrint(void);   /* 打底层状态：A/B 电平、TIM3 CR1/CNT、IN1/IN2、CCR1 */      /* 仅 ENCODER_DEBUG=1 时需要，放在主循环里 */
void Encoder_FastPrint(void);     /* 立即打一行（不节流），联调时每 100ms 调一次 */

#endif /* __ENCODER_H */
