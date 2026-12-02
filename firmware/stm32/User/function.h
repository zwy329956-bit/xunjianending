#ifndef __FUNCTION_H
#define	__FUNCTION_H


void Communication_Decode(void);
void Cruising(void);

extern int Communication_Decode_flag;   // 中断收到完整一帧后置 1，主循环解析完清 0


#endif /* __FUNCTION_H */
