#ifndef __AVOID_H
#define __AVOID_H

/* K210 视觉避障：UART4（PC10/PC11）收 AV 行，单片机自己开/停电机 */

void Avoid_Init(void);
void Avoid_Task(void);
void Avoid_FeedByte(u8 ch);
void Avoid_SetEnabled(u8 en);
void Avoid_ManualOverride(void);
u8   Avoid_IsEnabled(void);
void Avoid_Tick(void);
u8   Avoid_PollEvent(char *cmd, u8 *zone);

extern volatile u32 g_avoid_ms;

#endif /* __AVOID_H */
