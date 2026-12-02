# 车屏幕（kiosk）与巡检相关的树莓派服务 —— 部署说明

Pi：`sleeper@192.168.1.108`（手机热点或实验室 WiFi，IP 会变；校园网走 `raspberrypi.local`）

本目录保存的是 `/etc/systemd/system/` 下这些单元的**副本**，改完要重新拷回去并 `daemon-reload`。

| 单元 | 端口 | 用途 | 状态 |
|---|---|---|---|
| `kiosk-ctl.service` | 8011 | 车屏幕控制：换页 `/go?url=`、截图 `/shot.png`、崩溃看守 | enabled |
| `manual-flow.service` | 8010 | 六步手动巡检流程页 + 语音播报 | enabled |
| `mjpeg-relay.service` | 8013 | USB 摄像头原样透传（含 ffmpeg 卡死看守） | enabled |
| `selfcheck.service` | 8014 | 自检自愈守护 | **disabled**（屏幕问题定型前别开） |
| `calib-web.service` | 8005 | 里程计标定面板 | enabled |
| `hdmi-audio-fix.service` | — | 强制 HDMI 重新识别 EDID（播报出声） | enabled |
| `lidar-stack.service` | 8000 | 雷达/建图容器（不在此目录，见 `stack_inner.sh`） | enabled |

## 部署

```bash
scp 我的代码/树莓派端/systemd/*.service sleeper@<pi>:/tmp/
ssh sleeper@<pi> 'sudo cp /tmp/*.service /etc/systemd/system/ && sudo systemctl daemon-reload'
ssh sleeper@<pi> 'sudo systemctl enable --now kiosk-ctl manual-flow mjpeg-relay hdmi-audio-fix'
```

`mjpeg-relay.service` 的源文件在 `nav/` 下（和 `mjpeg_relay.py` 一起改），这里放的是同步副本。

## 两次踩过的坑（改这些文件时务必保留）

1. **排序环**：`After=graphical.target` + `WantedBy=multi-user.target` 会与 `graphical.target` 自身的
   `After=multi-user.target` 成环，systemd 直接删掉该任务、**不报错**（只有在 `dmesg` 里能看到
   `Job xxx.service/start deleted to break ordering cycle`）。`hdmi-audio-fix` 和 `kiosk-ctl` 都踩过。
2. **系统级服务没有 `XDG_RUNTIME_DIR`**：`pw-play` 会静默失败（返回非 0 但没人看），
   必须显式 `Environment=XDG_RUNTIME_DIR=/run/user/1000`。

## 屏幕相关的一键检查

```bash
# 现在屏幕上画的是什么（抓 framebuffer，不看面板）
DISPLAY=:0 XAUTHORITY=~/.Xauthority scrot -o /tmp/s.png
# 分辨率是不是原生 1024x600、有没有幽灵第二输出
DISPLAY=:0 XAUTHORITY=~/.Xauthority xrandr --listmonitors
# 欠压情况（必须是 0x0）
vcgencmd get_throttled
```

## 开机自启链（说明为什么屏幕会黑）

`lightdm` 自动登录 sleeper → X 会话 autostart 依次跑：
`~/.config/autostart/hdmi-1024.desktop`（`set-hdmi-1024.sh` 切模式）→ `kiosk.desktop`（`~/kiosk.sh` 再切一次模式 + 起 Chromium）→ `noblank.desktop`（关屏保/DPMS）。

**三处代码都在改显示模式**，加上内核 cmdline 的 `video=HDMI-A-1:1024x600@60`，
排查黑屏时它们互相干扰。2026-12-02 已把内核模式固定为 1024×600@60，
kiosk.sh 里的 modeline 兜底只在"模式表里没有 1024x600"时才动手，正常情况下不碰。
