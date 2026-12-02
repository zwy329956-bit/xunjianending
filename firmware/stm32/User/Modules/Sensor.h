/*
 * Sensor.h —— 模拟量传感器：热敏 NTC / 光敏 / MQ2 烟雾 / 超声波 / DHT11(备用)
 *
 * 接线（信号脚都在扩展排针或舵机三针排针上）
 *   热敏  AC  --> PA4 = ADC1_IN4   （模块 5V ─ 10k ─ 节点 ─ NTC ─ GND）
 *   光敏  AO  --> PA5 = ADC1_IN5   （亮 = 电压低，暗 = 电压高；模块建议 3.3V 供电）
 *   MQ2   AO  --> PA2 = ADC1_IN2   （输出 0~5V，进 ADC 前用 10k/10k 对半分）
 *   DHT11 out --> PC12（备用，暂时不调用）
 *
 * ADC1：独立模式、软件触发、12 位、参考 VDDA=3.3V、采样 239.5 周期、每路 8 次平均
 */
#ifndef __SENSOR_H
#define __SENSOR_H

#include "stm32f10x.h"

#define SENSOR_MQ2_DIV  2      /* MQ2 分压比：10k/10k 对半分填 2，不接分压填 1 */

void Sensor_Init(void);
void Sensor_Task(void);             /* 采一轮（热敏+光敏+MQ2），放主循环里调 */
s16  Sensor_Therm_x10(void);        /* 热敏温度 ×10，201 = 20.1 度 */
u16  Sensor_Light(void);            /* 光敏 0~100，0=全黑 100=最亮 */
u16  Sensor_MQ2_mv(void);
u16  Sensor_MQ_Ratio(void);     /* 相对清洁空气基线的百分比，100=干净 */           /* MQ2 传感器侧电压 mV（已乘分压比） */
u16  Sensor_NTC_mv(void);
u16  Sensor_Temp_x10(void);         /* 旧的 LM35 通道（现在不接） */
void Sensor_Print(float dist_cm);   /* 一行串口输出；dist_cm 为负时打印 --- */
u8   Sensor_Dht_Read(void);         /* DHT11 单总线，成功返回 1（备用） */
void Sensor_PrintDht(void);
u16  Sensor_Raw(u8 idx);            /* 原始 ADC 计数：0=PA4 1=PA5 2=PA2 */
void Sensor_PrintRaw(void);         /* 诊断行：原始计数 + 下拉探针 */

#endif /* __SENSOR_H */
