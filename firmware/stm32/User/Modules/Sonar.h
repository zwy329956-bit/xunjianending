/*
 * Sonar.h —— HC-SR04 超声波：TIM4 跑 1MHz 数回波宽度
 *
 * 接线：
 *   VCC  --> 板上"超声波"接口的 5V
 *   GND  --> 板上"超声波"接口的 GND
 *   TRIG --> PC4（板上"超声波"4 针接口的 TRIG）
 *   ECHO --> PC5（板上"超声波"4 针接口的 ECHO；PC5 同时也是"车灯口"，只能二选一）
 *
 * ECHO 是 5V 输出：PC5 是 FT 脚，可以直连。
 * 注意：PC5 与车上"车灯口"是同一个脚，接了超声波车灯就不能用了（Sonar_Init 在 Light_Config 之后跑，会把 PC5 改成输入）。
 * 距离 = 回波宽度(us) / 58
 */
#ifndef __SONAR_H
#define __SONAR_H

#include "stm32f10x.h"

#define SONAR_TRIG_PORT   GPIOC
#define SONAR_TRIG_PIN    GPIO_Pin_4
#define SONAR_ECHO_PORT   GPIOC
#define SONAR_ECHO_PIN    GPIO_Pin_5

void  Sonar_Init(void);
float Sonar_Read_cm(void);          /* 返回 cm，超时（没模块/没回波）返回 -1 */
u16   Sonar_LastUs(void);           /* 上一次量到的回波宽度 us（诊断用） */
u8    Sonar_EchoLevel(void);        /* ECHO 脚现在的电平（空闲时应为 0） */

#endif /* __SONAR_H */
