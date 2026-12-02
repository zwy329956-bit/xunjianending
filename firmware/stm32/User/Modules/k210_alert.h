#ifndef __K210_ALERT_H
#define __K210_ALERT_H

/* K210 告警上报（UART4，115200）
 *
 * K210 每 200ms 发一行：
 *   ALERT,<obstacle>,<persons>\r\n
 *     obstacle = 0 前方无障碍 / 1 前方有障碍（中间或近处有东西）
 *     persons  = 画面里检测到的人数
 *
 * 单片机只在主循环里取值，转成给树莓派的：
 *   #ALERT=<obstacle>,<persons>,<age_ms>
 *     age_ms = -1 表示上电后还没收到过 K210 数据
 */

void K210_Alert_Init(void);
void K210_Alert_FeedByte(u8 ch);
u8   K210_Alert_Get(u8 *obs, u8 *pn);
u32  K210_Alert_Age(void);
u8   K210_Alert_Valid(void);

#endif /* __K210_ALERT_H */
