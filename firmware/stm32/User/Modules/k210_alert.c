#include "Include.h"

/* 超过这么久没收到 K210 数据，就认为视觉掉线 */
#define ALERT_TIMEOUT_MS   1000

static char s_line[24];
static u8   s_len   = 0;
static u8   s_obs   = 0;
static u8   s_pn    = 0;
static u8   s_fresh = 0;
static u8   s_seen  = 0;
static u32  s_ms    = 0;


static u8 alert_atoi(const char **pp)
{
  const char *p = *pp;
  u8 v = 0;

  while (*p == ' ') p++;
  if (*p == '-') p++;

  while (*p >= '0' && *p <= '9')
  {
    if (v < 200) v = (u8)(v * 10 + (u8)(*p - '0'));
    p++;
  }

  *pp = p;
  return v;
}


static void alert_parse(void)
{
  const char *p = s_line;

  s_line[s_len] = '\0';

  if (s_len < 8) return;
  if (p[0] != 'A' || p[1] != 'L' || p[2] != 'E' ||
      p[3] != 'R' || p[4] != 'T' || p[5] != ',') return;

  p += 6;
  s_obs = alert_atoi(&p);
  if (*p == ',') p++;
  s_pn  = alert_atoi(&p);

  if (s_obs > 1)  s_obs = 1;
  if (s_pn  > 99) s_pn  = 99;

  s_ms    = Encoder_Ms();
  s_seen  = 1;
  s_fresh = 1;
}


void K210_Alert_Init(void)
{
  s_len   = 0;
  s_obs   = 0;
  s_pn    = 0;
  s_fresh = 0;
  s_seen  = 0;
  s_ms    = 0;
}


void K210_Alert_FeedByte(u8 ch)
{
  if (ch == '\r' || ch == '\n')
  {
    if (s_len > 0) alert_parse();
    s_len = 0;
    return;
  }

  if (s_len < (u8)(sizeof(s_line) - 1))
  {
    s_line[s_len++] = (char)ch;
  }
  else
  {
    s_len = 0;               /* 行太长，丢弃重来 */
  }
}


/* 有新的解析结果就返回 1，并带出障碍标记与人数 */
u8 K210_Alert_Get(u8 *obs, u8 *pn)
{
  if (!s_fresh) return 0;
  s_fresh = 0;
  *obs = s_obs;
  *pn  = s_pn;
  return 1;
}


u32 K210_Alert_Age(void)
{
  if (!s_seen) return 0xFFFFFFFFu;
  return (u32)(Encoder_Ms() - s_ms);
}


u8 K210_Alert_Valid(void)
{
  if (!s_seen) return 0;
  return ((u32)(Encoder_Ms() - s_ms) < ALERT_TIMEOUT_MS) ? 1 : 0;
}
