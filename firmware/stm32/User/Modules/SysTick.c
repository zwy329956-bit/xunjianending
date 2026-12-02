/*
版权声明：
深圳市小二极客科技（小R科技）旗下：WIFI机器人网·机器人创意工作室版权所有www.wifi-robots.com
您可以任意修改本程序，并应用于自行研发的智能小车机器人及其他电子产品上，但是禁止用于商业牟利。
小R科技保留付诸法律起诉侵权的权利！2016-4-1
BY WIFI机器人网·机器人创意工作室
*/
#include "SysTick.h"

static __IO u32 TimingDelay;

/*
 * 函数名：SysTick_Init
 * 描述  ：启动系统滴答定时器 SysTick
 * 输入  ：无
 * 输出  ：无
 * 调用  ：外部调用 
 */
void SysTick_Init(void)
{
	/* SystemCoreClock / 1000    1ms中断一次
	 * SystemCoreClock / 100000	 10us中断一次
	 * SystemCoreClock / 1000000 1us中断一次
	 */
	if (SysTick_Config(SystemCoreClock / 1000))
  { 
    /* Capture error */ 
    while (1);
  }
}


/*
 * 函数名：Delay_us
 * 描述  ：us延时程序,10us为一个单位
 * 输入  ：- nTime
 * 输出  ：无
 * 调用  ：Delay_us( 1 ) 则实现的延时为 1 * 10us = 10us
 *       ：外部调用 
 */

void Delay_us(__IO u32 nTime)//已改为us
{
  /* 节拍改成 1ms 后，这里只能四舍五入到毫秒级（本工程没用到，仅兜底） */
  TimingDelay = (nTime + 999u) / 1000u;

  while(TimingDelay != 0);
}



/*
 * 函数名：Delay_ms
 * 描述  ：ms延时程序
 * 输入  ：- nTime
 * 输出  ：无
 * 调用  ：
 *       ：外部调用 
 */

void Delay_ms(__IO u32 nTime)
{
  /* 节拍已改为 1ms，nTime 直接就是毫秒数 */
  TimingDelay = nTime;

  while(TimingDelay != 0);
}


/*
 * 函数名：Delay_s
 * 描述  ：秒延时程序
 * 输入  ：- nTime
 * 输出  ：无
 * 调用  ：
 *       ：外部调用 
 */

void Delay_s(__IO u32 nTime)
{
  TimingDelay = nTime*1000;      /* 1ms 节拍：1 秒 = 1000 个节拍 */

  while(TimingDelay != 0);
}



/*
 * 函数名：TimingDelay_Decrement
 * 描述  ：获取节拍程序
 * 输入  ：无
 * 输出  ：无
 * 调用  ：在 SysTick 中断函数 SysTick_Handler()调用
 */  
void TimingDelay_Decrement(void)
{
  if (TimingDelay != 0x00)
  { 
    TimingDelay--;
  }
}


void SysTick_Configuration(void)
{
  /* 原来是 SystemCoreClock/1000000 = 1us 一次中断（72 个时钟一次）。
     中断里还要调两个函数，光进出中断就吃掉 60~80 个时钟，
     CPU 几乎全耗在中断上，main 基本不前进（表现为"卡在 SysTick 这一步"）。
     改成 1ms 一次：SystemCoreClock/1000 = 72000 个时钟一次，余量充足。 */
  if (SysTick_Config(SystemCoreClock / 1000))
  {
    while (1);   /* Capture error */
  }
  NVIC_SetPriority(SysTick_IRQn, 0x0);
}
