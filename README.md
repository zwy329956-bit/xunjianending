<div align="center">
  <h1>轮曲 · 井巷巡航系统</h1>
  <p><strong>面向模拟煤矿井巷的多模态移动巡检、二维激光建图与视觉取证机器人系统</strong></p>
  <p>
    <a href="https://robot.qinxuan.xyz/"><img alt="Live Site · robot.qinxuan.xyz" src="https://img.shields.io/badge/Live%20Site-robot.qinxuan.xyz-C85D3B?style=flat-square"></a>
    <a href="https://github.com/zwy329956-bit/Mine-Inspection-Rover-Raspberry-Pi-5"><img alt="Pi 5 Frontend & Backend · Companion Repo" src="https://img.shields.io/badge/Pi%205%20UI%20%26%20Backend-Mine--Inspection--Rover--Raspberry--Pi--5-2E6844?style=flat-square"></a>
    <img alt="MCU · STM32F103" src="https://img.shields.io/badge/MCU-STM32F103-2563A8?style=flat-square">
    <img alt="Edge · Raspberry Pi 5" src="https://img.shields.io/badge/Edge-Raspberry%20Pi%205-C51A4A?style=flat-square">
    <img alt="Firmware · Embedded C" src="https://img.shields.io/badge/Firmware-Embedded%20C-00599C?style=flat-square">
    <img alt="Services · Python 3" src="https://img.shields.io/badge/Services-Python%203-3776AB?style=flat-square">
    <img alt="SLAM · ROS 2 Jazzy + Cartographer" src="https://img.shields.io/badge/SLAM-ROS%202%20Jazzy%20%2B%20Cartographer-22314E?style=flat-square">
    <br>
    <img alt="Vision · OpenCV + ONNX" src="https://img.shields.io/badge/Vision-OpenCV%20%2B%20ONNX-5C3EE8?style=flat-square">
    <img alt="Voice · Vosk + PipeWire" src="https://img.shields.io/badge/Voice-Vosk%20%2B%20PipeWire-0F766E?style=flat-square">
    <img alt="UI · Web Kiosk + PDF" src="https://img.shields.io/badge/UI-Web%20Kiosk%20%2B%20PDF-438A65?style=flat-square">
    <img alt="Codebase · 91 Files / 15k+ LOC" src="https://img.shields.io/badge/Codebase-91%20Files%20%2F%2015k%2B%20LOC-D97706?style=flat-square">
    <img alt="Metrics · 6 Categories / 84 Items" src="https://img.shields.io/badge/Metrics-6%20Categories%20%2F%2084%20Items-0284C7?style=flat-square">
  </p>
  <p>
    <a href="#01--系统架构数据流与坐标系设计">系统架构</a> ·
    <a href="#02--硬件平台-bom引脚映射与三路串口总线">硬件与总线</a> ·
    <a href="#03--树莓派微服务拓扑与全栈通信协议手册">服务与协议</a> ·
    <a href="#04--核心子系统深度工程实现">核心实现</a> ·
    <a href="#05--核心性能指标与六类-84-项测评证据">实测指标</a> ·
    <a href="#06--建图成果与车载交互实拍">建图与界面</a> ·
    <a href="#07--项目完成度与验证矩阵">完成度</a> ·
    <a href="#08--快速验证部署运维手册与仓库全景目录">部署与目录</a> ·
    <a href="#09--工程踩坑复盘关键架构决策与后续规划">复盘与规划</a> ·
    <a href="#10--项目海报角色设定与文档归档">海报与归档</a>
  </p>
</div>

---

**轮曲（Lunqu）**是一套以 **STM32F103 实时电控底层** 与 **Raspberry Pi 5 边缘计算平台** 为双核心的模拟煤矿巷道履带巡检原型系统。项目完整打通了从**裸机嵌入式 C 电机闭环与多传感采集、三路独立串口总线、Docker 容器化 ROS 2 Jazzy 二维激光 SLAM、顶板/侧壁双摄视觉裂缝取证、离线中文语音交互与回声抑制、车载 1024×600 HDMI Kiosk 界面，到 SQLite 缺陷归档与无头 Chromium A4 PDF 自动报告**的全栈软硬件工程链路。

> **演示与验证口径**：现场演示采用**人工遥控 + 到点双摄取证 + 车载 HDMI 语音播报 + 自动巡检报告生成**；二维激光建图、Cartographer 纯定位与短距离坐标闭环作为独立实验模块分别验证，完整自主往返巡检仍在分段联调阶段。

<table>
  <tr>
    <td width="74%" valign="middle">
      <p><strong>🔗 关联子仓与在线展示网站</strong></p>
      <ul>
        <li><strong>树莓派 5 车载桌面与前后端独立仓</strong>：<a href="https://github.com/zwy329956-bit/Mine-Inspection-Rover-Raspberry-Pi-5"><code>zwy329956-bit/Mine-Inspection-Rover-Raspberry-Pi-5</code></a>（含 GTK3+Cairo 透明 HUD / 悬浮 Dock、7 套暖羊皮纸与深色双主题 Web 前端、<code>:8016</code> 系统设置中心及全套实机现截 UI 图集）</li>
        <li><strong>项目在线展示网站</strong>：<a href="https://robot.qinxuan.xyz/"><strong>https://robot.qinxuan.xyz/</strong></a>（支持手机扫码或 NFC 触碰直接打开浏览）</li>
      </ul>
    </td>
    <td width="26%" align="center" valign="middle">
      <a href="https://robot.qinxuan.xyz/"><img src="docs/img/qr-robot-qinxuan.png" width="144" alt="扫码访问项目在线展示网站 https://robot.qinxuan.xyz/"></a><br>
      <sub><b>扫码访问在线网站</b><br><code>robot.qinxuan.xyz</code></sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="docs/img/robot-prototype.jpg"><img src="docs/img/robot-prototype.jpg" width="680" alt="模拟巷道中的履带样机，装有雷达、双摄和车载屏"></a><br>
  <sub>模拟煤矿巷道中的履带巡检样机实拍（集成 LD14P 2D 激光雷达、顶板 IMX219 CSI / 侧壁 USB 双摄、环境传感阵列与 7 寸车载 HDMI 屏）</sub>
</p>

### 工程规模量化明细

本公开仓库完整收录了自研嵌入式固件、边缘微服务、导航标定工具链、车载前端、systemd 运维单元及实测证据资产，共 **91 个源码/配置文件（15,057 行）** + **18 份工程与测评文档（2,000+ 行）**：

| 工程子系统 | 仓库路径 | 文件数 | 代码 / 配置行数 | 核心技术栈与交付内容 |
| :--- | :--- | ---: | ---: | :--- |
| **STM32 实时电控固件** | [`firmware/stm32/`](firmware/stm32/) | 45 | 6,878 | Embedded C、18 kHz TIM5 PWM、TIM3+EXTI 双路 4 倍频编码器、50 ms 级联 PI、ADC1 环境传感、TIM4 超声波、三路串口 |
| **树莓派核心微服务** | [`pi/`](pi/) | 8 | 3,030 | Python 3 标准库 + OpenCV/Picamera2/Vosk：串口桥接、CSI 相机流、双摄取证入库、PDF 报告、离线语音、轮速里程计、Docker 启动脚本 |
| **导航标定与交互工具链** | [`pi/nav/`](pi/nav/) | 16 | 3,322 | 五步图形化标定面板、合成遥测单元测试、Cartographer 纯定位与地图导出、点停转正闭环、六步巡检引导页、Kiosk 切页、FFmpeg 推流与自检守护 |
| **车载暗色前端界面** | [`pi/www/`](pi/www/) | 5 | 492 | 零框架原生 HTML/CSS/JS + Canvas 2D + WebSocket：`sensors` / `cams` / `defects` / `map` 四页暗色仪表与地图构建脚本 |
| **系统运维与自启编排** | [`pi/systemd/`](pi/systemd/) | 7 | 166 | 6 套生产环境 `systemd` 单元（自启、重启拉起、PipeWire 环境变量注入、HDMI 音频 EDID 重探）与排障手册 |
| **K210 边缘视觉实验** | [`firmware/k210/`](firmware/k210/) | 6 | 712 | CanMV MicroPython：OV2640 采图、模型校验、JSON 串口帧协议与树莓派接收端实验脚本 |
| **绘图与数据复核脚本** | [`assets/`](assets/) · [`复核.py`](docs/evidence/metrics/原始数据/复核.py) | 4 | 457 | 系统架构图/指标图自动生成脚本 + 零第三方依赖的原始实测数据复核程序 |
| **工程文档与测评证据** | [`docs/`](docs/) | 18+ | 2,000+ | 方案设计、硬件接线、ADR 决策记录、操作卡、**6 大类 84 项测评总表**（CSV / XLSX）与 **6 份原始可复核数据** |

### 核心技术亮点总览

| 实时电控与底盘闭环 | 边缘感知与二维 SLAM | 双摄视觉取证与报告 | 车载交互、语音与运维 |
| :--- | :--- | :--- | :--- |
| 18 kHz 无啸叫 PWM 驱动 | Pi 5 + Debian 13 Docker ROS 2 Jazzy | IMX219 顶板 3280×2464 全幅抓拍 | 1024×600 暗色四页 Kiosk |
| TIM3 硬件 + EXTI 软件 4 倍频测速 | LD14P 6 Hz 雷达 udev 序列号锁定 | 1×–8× 传感器级 `ScalerCrop` 数字变焦 | 宿主页 + iframe 1 s 无白屏切页 |
| 真实 `dt` 级联 PI（均速误差 0.15%） | 2 cm/px 巷道冻结栅格与纯定位 | TinyU-Net ONNX 95 ms CPU 推理 | PipeWire HDMI 音频掉声自愈 |
| 履带有效轨距 `0.245 m` 标定建模 | 点停 + 原地转正 + 分段直行闭环 | Canny/霍夫长直线吊顶结构误报守卫 | Vosk 离线中文语音（98.9% 命中） |
| 串口 600 ms 失联清零与双串口隔离 | 栅格节点自动重启看守防 4 GB OOM | SQLite 归档 + 一键导出 A4 PDF | `pw-dump -m` 播报回声抑制 |

---

## 01 · 系统架构、数据流与坐标系设计

### 总体系统架构

![轮曲井巷巡航系统系统架构图](docs/architecture/system-overview.svg)

<sub>阅读说明：节点标签标明模块当前状态；实线表示已有实现链路，琥珀色虚线表示实验或条件链路，灰色点线表示规划方向。具体验收边界见「项目完成度与验证矩阵」。</sub>

### 硬件互联与分层控制拓扑

<p align="center">
  <a href="docs/img/diag1-hardware-topology.png"><img src="docs/img/diag1-hardware-topology.png" width="880" alt="硬件互联与五层解耦控制拓扑"></a><br>
  <sub>五层解耦硬件互联与控制拓扑（2× Retina 渲染源码：<a href="assets/render_html_diagrams.py"><code>render_html_diagrams.py</code></a>）</sub>
</p>

### 程序模块与三条核心数据流

系统按「**底盘控制与遥测**」「**双摄取证与报告**」「**ROS 2 建图与定位**」三条独立链路解耦，任一模块可单独启动、联调与回归测试：

![程序模块与数据流：底盘控制与遥测、双摄取证与报告、ROS 2 建图与定位](docs/img/program-data-flow-desktop.png)

### 六步巡检端到端交互时序

<p align="center">
  <a href="docs/img/diag2-inspection-sequence.png"><img src="docs/img/diag2-inspection-sequence.gif" width="880" alt="六步巡检端到端业务交互时序动态演示"></a><br>
  <sub>六步巡检端到端业务交互时序动态演示（18 帧循环，含实时泳道高亮与底部时间轴；<a href="docs/img/diag2-inspection-sequence.png">点击查看 2× 高清静态版</a> · 渲染源码：<a href="assets/render_seq_gif.py"><code>render_seq_gif.py</code></a>）</sub>
</p>

### ROS 2 TF 坐标系树与模式分工

<p align="center">
  <a href="docs/img/diag3-tf-tree.png"><img src="docs/img/diag3-tf-tree.png" width="840" alt="ROS 2 TF 坐标系树与建图/纯定位模式分工"></a><br>
  <sub>ROS 2 TF 坐标系树与建图/纯定位模式分工（2× Retina 渲染源码：<a href="assets/render_html_diagrams.py"><code>render_html_diagrams.py</code></a>）</sub>
</p>

---

## 02 · 硬件平台 BOM、引脚映射与三路串口总线

### 硬件平台与外设清单（BOM）

| 类别 | 选型与型号 | 接口 / 总线 | 关键规格与实测说明 |
| :--- | :--- | :--- | :--- |
| **实时电控主控** | STM32F103RCT6（轮趣 V25 驱动板） | USART1 / USART3 / UART4 | 72 MHz Cortex-M3；负责电机闭环、编码器解码、环境传感与失联保护（无板载 IMU） |
| **边缘计算主机** | Raspberry Pi 5 Model B Rev 1.0 | GPIO UART / USB 3.0 / CSI / HDMI | 4 GB RAM，Debian 13 trixie aarch64，内核 `6.18.50+rpt-rpi-2712` |
| **二维激光雷达** | 乐动 LD14P 单线激光雷达 | USB 转串口（CH9102 `1a86:55d4`） | 6.0 Hz 扫描、约 667 束/圈；udev 按序列号锁定为 `/dev/ldlidar`（`MODE="0666"`） |
| **顶板视觉相机** | IMX219 800 万像素 CSI 相机（CAM0） | MIPI-CSI 22-pin | 无 EEPROM，需 `dtoverlay=imx219,cam0`；全幅 `3280×2464`，支持 1×–8× `ScalerCrop` |
| **侧壁视觉相机** | Microdia USB 相机（`0c45:64ab`） | USB 2.0 UVC | MJPG `1280×720@30` 直通转发，用于侧壁裂缝监测与抓拍 |
| **履带驱动与编码器** | 双路直流减速电机 + 红色后盖霍尔编码器 | TIM5 PWM + TIM3 / EXTI0-1 | 4 倍频 **1804 counts/圈**；左轮接驱动板 B 路、右轮接 A 路（`LEFT_ON_B=1`） |
| **环境与测距阵列** | 热敏 / 光敏 / MQ-2 气敏 / HC-SR04 超声 | ADC1（12-bit）+ TIM4 捕脉冲 | 10 Hz 打包为 `#TH=,LIG=,MQ2=,MQR=,DIST=`；实时监测温度、光照、烟雾与前向距 |
| **无线遥控模块** | Robot-Link V5.0 MT（MT7620N / OpenWRT） | USART3（9600 8N1） | 默认 AP 模式，TCP `2001` 透传 `FF ... FF` 遥控帧，与 USART1 物理隔离 |
| **车载显示与音频** | 7 寸 `1024×600` HDMI 屏（带内置喇叭） | `HDMI-A-1`（DRM EDID 注入） | 内核 cmdline 锁定 `1024x600@60`；音频走 PipeWire `pw-play`（150% 增益） |
| **边缘视觉扩展** | 创乐博 CanMV K210（OV2640 + ST7789V） | UART4（115200 8N1） | 预留 `AV,...` 视觉避障与 JSON 实验扩展口（当前 `REMOTE_DRIVE=1` 下关闭） |
| **供电系统** | 底盘 12V 电池 + Pi 5 独立 **5V/5A (27W)** | 独立降压 / Type-C PD | **强制要求 5V/5A**：欠压（`throttled!=0x0`）会导致 CH9102 反复重枚举与雷达断流 |

### STM32 外设、定时器与引脚分配全表

| 功能模块 | STM32 外设 / 通道 | 物理引脚 | 电气与软件配置 |
| :--- | :--- | :--- | :--- |
| **右轮电机（A 路）** | `TIM5_CH1` + GPIO | `PA0` (ENA), `PC6` (IN1), `PC7` (IN2) | 18 kHz PWM（`PSC=3, ARR=999`），CCR 200–1000，`TIM_SetCompare` 无毛刺更新 |
| **左轮电机（B 路）** | `TIM5_CH2` + GPIO | `PA1` (ENB), `PC8` (IN3), `PC9` (IN4) | 同上，`#define LEFT_ON_B 1` 映射硬件接线 |
| **左轮 4 倍频编码器** | `TIM3` 硬件正交模式 | `PA6` (A 相 / 舵机1), `PA7` (B 相 / 舵机4) | `ICFilter=10`，`ENC_LEFT_INVERT=1` 软件统一正转符号 |
| **右轮 4 倍频编码器** | `EXTI0` / `EXTI1` 软件正交 | `PB0` (A 相 / 舵机3), `PB1` (B 相 / 舵机2) | 双边沿中断，同抢占优先级防丢计数，4 倍频与左轮严格一致 |
| **STM32 ↔ 树莓派** | `USART1`（双向 + RXNE） | `PA9` (TX1), `PA10` (RX1) | **115200 8N1**；发 `#TH=/#RD=` 遥测，收 `$C/$P/$M/$B` 指令（CH340 与 Pi GPIO 择一） |
| **Wi-Fi 遥控模块** | `USART3`（中断接收） | `PB10` (TX3), `PB11` (RX3) | **9600 8N1**；收 `FF <模式> <内容> <预留> FF` 并经 `Wifi_Bridge_Task` 接入速度环 |
| **K210 视觉扩展** | `UART4` | `PC10` (TX4), `PC11` (RX4) | **115200 8N1**；收 `AV,<左>,<中>,<右>,<动作>,<强度>`，避开 CH340 抢线冲突 |
| **环境传感 ADC** | `ADC1`（12 位采样） | `PA4` (热敏), `PA5` (光敏), `PA2` (MQ-2) | 分别占用 8 路舵机排针的 5 / 6 / 7 号口 |
| **超声波与蜂鸣器** | `TIM4` 计时 + GPIO | `PC4` (TRIG), `PC5` (ECHO / 车灯二选一), `PA3` (蜂鸣器) | 前向测距单位 `mm`（无回波返回负值）；板载 LED1=`PB5` 低电平亮 |
| **系统时钟节拍** | `SysTick` | 内部时钟 72 MHz | **1 ms** 中断周期（`SystemCoreClock / 1000`），驱动毫秒计时与超时判定 |

> 详细 6 针编码器线序坑点、厂商丝印勘误、树莓派 `config.txt` 覆盖项与网络拓扑见 [硬件与网络说明](docs/硬件与网络.md) · [巡检车电控实现](docs/电控实现.md)。

---

## 03 · 树莓派微服务拓扑与全栈通信协议手册

### 边缘微服务与容器编排总表

树莓派 5 宿主机采用**零重型框架的轻量 Python 标准库 + OpenCV/FFmpeg 微服务架构**，按功能拆分进程，单模块故障可由 `systemd` 独立自愈而不影响整车安全；ROS 2 Jazzy 运行在 `--network host` Docker 容器内，通过本地 HTTP/TF 与宿主机解耦互通：

| 端口 | 服务脚本 / systemd 单元 | 核心职责与容错机制 |
| ---: | :--- | :--- |
| `:8000` | [`pi/stack_inner.sh`](pi/stack_inner.sh)（Docker `lidar-stack`） | 容器内拉起 LD14P 驱动、[`wheel_odom.py`](pi/wheel_odom.py)、Cartographer、栅格节点自动重启环与静态网页 |
| `:8001` | [`pi/cam_stream.py`](pi/cam_stream.py) | IMX219 CSI 顶板相机 Picamera2 服务：多播 MJPEG、传感器级数字变焦、`/snap_full` 全幅抓拍与 **6 s 无帧看门狗** |
| `:8002` | [`pi/sensor_reader.py`](pi/sensor_reader.py) | STM32 串口桥接：HTTP/1.1 Keep-Alive、10 Hz `/data` JSON、`/cmd` 限幅控制、`/tune` 在线调参、30 min 滚动历史 |
| `:8003` | [`pi/defect_service.py`](pi/defect_service.py) + [`pi/report_page.py`](pi/report_page.py) | 双摄拍照取证、裂缝分割与宽度估计、SQLite 缺陷库、`/gallery` 图墙、`/report` & `/report.pdf`、`/speak` HDMI 播报自愈 |
| `:8005` | [`pi/nav/calib_server.py`](pi/nav/calib_server.py)（`calib-web.service`） | 五步图形化里程计标定面板：链路自检 / 原地转圈求轨距 / 推车或自动直行求 CPM / 写入环境配置 / `/odom` 复核 |
| `:8009` | [`pi/voice_service.py`](pi/voice_service.py) | Vosk 中文离线关键词识别（5 指令）、长轮询 `/events`、PipeWire 播报回声抑制、ack 语音确认与急停直连 |
| `:8010` | [`pi/nav/manual_flow.py`](pi/nav/manual_flow.py)（`manual-flow.service`） | 车载/手机六步巡检大按钮引导页（3 s 防连点冷却锁、`/api/estop` 急停、按 `since=` 过滤本次报告） |
| `:8011` | [`pi/nav/screen_ctl.py`](pi/nav/screen_ctl.py)（`kiosk-ctl.service`） | 车载 `1024×600` 屏幕宿主页 `/host` + iframe 秒级无白屏切页、远程截图 `/shot.png` 与浏览器进程看守 |
| `:8013` | [`pi/nav/mjpeg_relay.py`](pi/nav/mjpeg_relay.py)（`mjpeg-relay.service`） | USB 侧视相机 FFmpeg 30 fps 原样直通转发 + **4 s 无数据强杀拉起看门狗** |
| `:8014` | [`pi/nav/selfcheck.py`](pi/nav/selfcheck.py)（`selfcheck.service`） | 整机服务健康巡检与自愈守护进程（默认 disabled，按需启用） |
| `:9090` | `rosbridge_server`（容器内） | 向车载雷达前端 WebSocket 推送 `/map`、`/scan`、`/scan_matched_points2`、`/tf` 与 `/tracked_pose` |
| — | [`pi/systemd/hdmi-audio-fix.service`](pi/systemd/hdmi-audio-fix.service) | 开机重探 HDMI EDID 音频通道并重启 wireplumber，根治树莓派 RP1 PipeWire 音频 sink 丢失 |

### 全栈 HTTP REST & WebSocket API 速查

| 服务端口 | 方法与路径 | 参数 / 负载 | 返回与行为说明 |
| ---: | :--- | :--- | :--- |
| `:8001` | `GET /cam.mjpg` · `/snap.jpg` | — | 顶板相机多播 MJPEG 流 / 预览单帧快照 |
| `:8001` | `GET /snap_full` | `w=3280&h=2464` | 暂停编码器切静态模式抓全幅图后恢复视频流（约 1–2 s） |
| `:8001` | `GET /zoom` · `/stats.json` | `z=1..8` | 调整 libcamera `ScalerCrop` 数字变焦 / 查询帧率、帧龄与当前倍数 |
| `:8002` | `GET /data` · `/history` | `secs=1800` | 返回最新 10 Hz 传感器与轮速 JSON / 30 分钟滚动历史序列 |
| `:8002` | `GET /cmd` · `/tune` | `l=&r=` / `kp=&ki=&ff=&trim=` | 下发 `$C` 双轮目标速度（夹限 ±4300 counts/s）/ 在线修改 `$P` PI 参数 |
| `:8003` | `GET /capture` | `cam=top\|side&note=&quiet=1` | 触发指定相机抓拍、执行裂缝检测与画框、入库 SQLite（`quiet=1` 静音） |
| `:8003` | `GET /gallery` · `/api/list` | `limit=20` | 缺陷图墙管理页面 / 分页查询缺陷记录 JSON |
| `:8003` | `GET /report` · `/report.pdf` | `batch=0` / `all=1` / `since=<ts>` | 批次汇总 HTML 报告 / 无头 Chromium 一键渲染导出 A4 PDF |
| `:8003` | `POST /speak` · `GET /health` | `key=` 或文本 | 检测 PipeWire sink（缺失则自动触发自愈）并以 150% 音量播报 |
| `:8005` | `GET /` · `POST /api/*` | 标定步骤参数 | 五步里程计标定 Web UI（含 0.2 s 重发 `$C` 自动直行与急停） |
| `:8009` | `GET /events` · `POST /cmd` | `since=<seq>&wait=25` / `name=` | 离线语音事件长轮询（1.5 s 去重）/ Web 按钮兜底触发命令 |
| `:8010` | `GET /` · `POST /api/estop` | — | 六步手动巡检流程引导页 / 立即广播零速急停 |
| `:8011` | `GET /host` · `/go` · `/shot.png` | `url=<target>` | 车载 Kiosk 宿主页 / 约 1 s 无白屏 iframe 切页 / X11 远程截屏 |
| `:9090` | `WS ws://<pi>:9090` | rosbridge JSON | 订阅 `/map`（OccupancyGrid）、`/scan`（best_effort）、`/tf` |

### 关键通信帧、JSON 负载与 SQLite 契约

```text
# 1. STM32 -> 树莓派 10 Hz 遥测帧（USART1, 115200 8N1；VL/VR 单位已为 counts/s）
#TH=236,LIG=19,MQ2=273,MQR=100,DIST=853,VL=1500,VR=1500\r\n

# 2. 树莓派 -> STM32 控制与在线调参指令（USART1, 115200 8N1）
$C,1500,1500\n            # 双轮目标速度（counts/s，有效范围 ±4300，600 ms 超时清零）
$P,4,40,30,300\n          # 在线修改速度环参数（kp_div=4, ki_div=40, ff_pct=30%, trim_lim=300）

# 3. Wi-Fi 遥控帧（USART3, 9600 8N1）与 K210 扩展帧（UART4, 115200 8N1）
FF <mode> <val> <rsv> FF  # 0x00 手动方向 / 0x02 档位 0~100 映射 700~4300 counts/s / 0x04 车灯
AV,<left>,<mid>,<right>,<act>,<strength>\n   # K210 3x3 区域避障分级帧（0~3 距离等级）
```

```json
// GET http://<pi>:8002/data 实时遥测 JSON 样例（已启用 CORS）
{
  "ok": true, "th": 23.6, "lig": 19, "mq2": 273, "mqr": 100,
  "dist_mm": 853, "vl": 1500, "vr": 1500, "age_ms": 42,
  "port": "/dev/ttyAMA0", "ts": 1795243348.98
}

// GET http://<pi>:8009/events 离线语音事件 JSON 样例（seq 持久化防重启回退）
{
  "seq": 3, "cmd": "shot", "label": "拍照", "text": "拍 一 张",
  "src": "voice", "ts": 1795949612.3
}
```

```sql
-- 树莓派缺陷取证库核心表结构（pi/defect_service.py, ~/defects.db）
CREATE TABLE defects (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  ts        REAL,       -- 抓拍 Unix 时间戳（用于 10 min 自动切分巡检批次）
  mileage_m REAL,       -- 累计估算里程（用于 0.3 m 站点分档去重）
  width_mm  REAL,       -- 裂缝最大估算宽度（mm）
  conf      REAL,       -- 分割/检测置信度
  pixels    INTEGER,    -- 裂缝掩膜像素面积
  dist_mm   INTEGER,    -- 抓拍瞬间前向超声距离（mm）
  raw       TEXT,       -- 原始图像路径
  annot     TEXT,       -- 红框标注图像路径
  note      TEXT,       -- 站点/相机备注（cam=top|side）
  acked     INTEGER     -- 车载端弹窗确认标志
);
```

---

## 04 · 核心子系统深度工程实现

### ① STM32 实时电控、级联 PI 闭环与固件模块全景

- **高频无啸叫驱动**：将 TIM5 电机 PWM 载波从 `1 kHz`（`PSC=71`）抬升至 **`18 kHz`**（`PSC=3, ARR=999`）彻底消除人耳敏感频段啸叫；改用单条 `TIM_SetCompare` 更新占空比消除 20 Hz 调速时的重初始化毛刺，并修复旧驱动 `v=0` 下溢为 `65535` 导致满速的隐患。
- **异构双路 4 倍频正交解码**：左轮使用 **TIM3 硬件正交模式**（`PA6/PA7`, `ICFilter=10`），右轮在 **EXTI0/EXTI1 中断**内实现同抢占优先级软件 4 倍频正交解码（`PB0/PB1`），软件配置 `ENC_LEFT_INVERT=1` 统一正转计数极性，停转 200 ms 内零毛刺冻结。
- **真实 `dt` 级联 PI 控制律**：主循环以 **50 ms** 为更新门槛，按 `Encoder_Ms()` 实测时间间隔 $\Delta t$ 计算真实轮速（$\Delta t > 400\text{ ms}$ 保护置零），取代写死周期导致的 14% 测速系统偏差。目标反号（原地转向）走左右轮独立 PI（`rd_speed_to_pwm()`）；同向行驶时采用「前馈 + 均速 PI + 左右差速同步 PI」级联结构（`rd_ctrl()`）解决双轮独立 PI 互搏问题：

$$
v_{\text{ref}} = \frac{v_{L,\text{ref}} + v_{R,\text{ref}}}{2}, \qquad v_{\text{avg}} = \frac{v_L + v_R}{2}, \qquad u_{\text{base}} = k_{\text{ff}} \cdot v_{\text{ref}} + \mathrm{PI}_{\text{avg}}(v_{\text{ref}} - v_{\text{avg}})
$$

$$
u_{\text{trim}} = \mathrm{clamp}\big(\mathrm{PI}_{\text{diff}}(v_L - v_R), -u_{\text{lim}}, u_{\text{lim}}\big), \qquad \text{PWM}_L = \mathrm{rd\_clamp}(u_{\text{base}} - u_{\text{trim}}), \qquad \text{PWM}_R = \mathrm{rd\_clamp}(u_{\text{base}} + u_{\text{trim}})
$$

  | 符号 | 含义 | 单位 / 固件对应（[`main.c`](firmware/stm32/User/main.c)） |
  | :---: | :--- | :--- |
  | $v_{L,\text{ref}}, v_{R,\text{ref}}$ | 左、右轮目标速度 | `counts/s`（`s_rd_tgt_l`, `s_rd_tgt_r`，范围 ±4300） |
  | $v_{\text{ref}}, v_{\text{avg}}$ | 目标均值与实测均值速度 | `counts/s`（`tgt`, `spd`） |
  | $v_L, v_R$ | 按真实 $\Delta t$ 换算的左、右轮实测速度 | `counts/s`（`spdl`, `spdr`） |
  | $k_{\text{ff}}$ | 速度前馈系数 | 无量纲（`s_ff_pct / 100`，默认 `0.30`） |
  | $u_{\text{base}}$ | 两轮共用的基础驱动量（前馈 + 均速 PI） | PWM 占空比计数（限幅 ±1000） |
  | $u_{\text{trim}}, u_{\text{lim}}$ | 左右差速同步补偿量及其动态限幅 | PWM 计数（$u_{\text{lim}} = \min(s_{\text{trim\_lim}} + |v_{\text{ref}}|/6, 800)$，默认底限 `300`） |
  | $\text{PWM}_L, \text{PWM}_R$ | 经死区与上下限钳位（`rd_clamp`）后的最终输出 | PWM CCR 值（死区底 200，上限 1000） |

- **多源控制权与失联安全边界**：
  - 串口来源（`s_src == 1`）下至少一轮目标非零且 `now - s_rd_last > 600 ms` 时自动清零轮速目标；`$C/$P/$M/$B` 与 Wi-Fi 帧均刷新 `s_rd_last`。
  - 主循环先处理 Wi-Fi 帧（`s_src = 2`）再处理 USART1 行（`s_src = 1` 并重置 PI 基准）；Wi-Fi 模式下断链固件保留上一目标，现场仍需以人工接管/断电作为最终安全兜底。
  - K210 模式源码（[`avoid.c`](firmware/stm32/User/Modules/avoid.c)）内建 **1500 ms** 数据超时停车、手动指令后 **2000 ms** 视觉静默期与中区中/近障碍禁行，当前 `REMOTE_DRIVE=1` 下未启用。

<details>
<summary>展开 STM32 固件 20+ 驱动与业务模块清单（<code>firmware/stm32/User/</code>）</summary>

| 源码文件 | 核心职责 |
| :--- | :--- |
| [`main.c`](firmware/stm32/User/main.c) / [`Interrupt.c`](firmware/stm32/User/Interrupt.c) | 主循环状态调度、50 ms 级联 PI 闭环、`Wifi_Bridge_Task`、多串口与 EXTI 中断分发 |
| [`Encoder.c`](firmware/stm32/User/Modules/Encoder.c) / [`Motor.c`](firmware/stm32/User/Modules/Motor.c) / [`Timer.c`](firmware/stm32/User/Modules/Timer.c) | TIM3/EXTI 双路 4 倍频测速、18 kHz TIM5 PWM 输出、方向控制与无毛刺占空比更新 |
| [`Sensor.c`](firmware/stm32/User/Modules/Sensor.c) / [`Sonar.c`](firmware/stm32/User/Modules/Sonar.c) / [`Ultrasonic.c`](firmware/stm32/User/Modules/Ultrasonic.c) | ADC1 热敏/光敏/MQ-2 采样滤波、TIM4 超声波回波测距 |
| [`usart1.c`](firmware/stm32/User/Modules/usart1.c) / [`usart2.c`](firmware/stm32/User/Modules/usart2.c) / [`SysTick.c`](firmware/stm32/User/Modules/SysTick.c) | 115200/9600 串口收发缓冲、格式化遥测输出、1 ms 系统滴答计时 |
| [`avoid.c`](firmware/stm32/User/Modules/avoid.c) / [`k210_alert.c`](firmware/stm32/User/Modules/k210_alert.c) / [`Buzzer.c`](firmware/stm32/User/Modules/Buzzer.c) | K210 避障协议解析、超时保护、安全层状态机与蜂鸣器提示 |
| [`Config.c`](firmware/stm32/User/Modules/Config.c) / [`Init.c`](firmware/stm32/User/Modules/Init.c) / [`i2c_eeprom.c`](firmware/stm32/User/Modules/i2c_eeprom.c) / [`12864.c`](firmware/stm32/User/Modules/12864.c) / [`Dht11.c`](firmware/stm32/User/Modules/Dht11.c) | 板级引脚初始化、外设参数持久化、12864 屏与扩展传感驱动支持 |

</details>

### ② 履带差速运动学建模、里程计标定与无车自测

- **消除 100× 单位错与 2× 重复积分**：排查定位 STM32 遥测 `VL/VR` 单位已是 `counts/s`（早期脚本再乘 100 造成百倍虚高），且 ROS 里程计节点 20 Hz 轮询 10 Hz 遥测会把同一帧积两遍；[`wheel_odom.py`](pi/wheel_odom.py) 改为**按 `/data` 的 `ts` 时间戳严格去重积分**：

$$
\Delta s = \frac{v_L + v_R}{2 \cdot \text{CPM}} \cdot \Delta t, \qquad \Delta \theta = \frac{v_R - v_L}{\text{CPM} \cdot W_{\text{eff}}} \cdot \Delta t
$$

$$
x_{k+1} = x_k + \Delta s \cos\left(\theta_k + \frac{\Delta \theta}{2}\right), \qquad y_{k+1} = y_k + \Delta s \sin\left(\theta_k + \frac{\Delta \theta}{2}\right), \qquad \theta_{k+1} = \theta_k + \Delta \theta
$$

  | 符号 | 含义 | 单位 / 实测标定值（[`wheel_odom.py`](pi/wheel_odom.py)） |
  | :---: | :--- | :--- |
  | $v_L, v_R$ | 去重后的左、右轮编码器速度 | `counts/s`（来自 `/data` 遥测 `vl`, `vr`） |
  | $\Delta t$ | 相邻两帧不同 `ts` 遥测的时间差 | `s`（单次积分上限 `MAX_DT = 0.30 s`） |
  | $\text{CPM}$ | 每米编码器脉冲数（`COUNTS_PER_M`） | `counts/m`（实测标定 **8860**，代码回退默认 `5000`） |
  | $W_{\text{eff}}$ | 履带转向有效轨距（`WHEEL_BASE`） | `m`（原地转圈反推 **0.245 m**，几何间距 `0.185 m`） |
  | $\Delta s, \Delta \theta$ | 单步中心弧长位移与航向角增量 | `m` / `rad`（采用中点航向 $\theta_k + \Delta\theta/2$ 积分） |
  | $(x_k, y_k, \theta_k)$ | 第 $k$ 步在 `odom` 坐标系下的平面位姿 | `m`, `m`, `rad` |

- **履带有效轨距建模**：履带原地转向存在显著接地滑移与刮擦，直接使用机械几何轮距 `0.185 m` 会导致航向角严重低估。通过原地整圈标定反推出**有效轨距 $W_{\text{eff}} = 0.245\text{ m}$**（较几何值大 32%），直线 66.5 cm / 203 cm 两段卷尺互证定出 **$\text{CPM} = 8860\text{ counts/m}$**（与理论值 $1804 / 0.204 = 8843$ 仅差 0.19%）。
- **五步图形化标定面板与合成单元测试**：[`calib_server.py`](pi/nav/calib_server.py)（`:8005`）提供「链路自检 → 原地转圈求轨距 → 推车/自动直行求 CPM → 写入 `odom_env.sh` → `/odom` 实测验证」闭环流程；配套 [`selftest_calib.py`](pi/nav/selftest_calib.py) 与 [`fake_data.py`](pi/nav/fake_data.py) 可在无实车主机端注入合成帧验证去重积分逻辑（理论误差 **0.00%**）。

### ③ Docker ROS 2 Jazzy 二维建图、纯定位与短程闭环

| 配置维度 | 建图模式（[`stack_inner.sh`](pi/stack_inner.sh)） | 纯定位模式（[`localize.sh`](pi/nav/localize.sh)） | 工程调优依据 |
| :--- | :--- | :--- | :--- |
| **容器运行时** | `ros:jazzy-ros-base` (`--network host`) | 同镜像，加载冻结 `.pbstream` | Pi 5 Debian 13 无原生 ROS 1/2 源，容器化隔离依赖 |
| **地图分辨率** | 探索 `0.03 m/px` / 模拟巷道 **`0.02 m/px`** | 读取冻结地图（`tunnel_1131`） | LD14P 3 m 处点距约 4 cm，0.02–0.03 m 兼顾细节与无空洞 |
| **最大匹配量程** | **`max_range = 3.0 m`** | **`max_range = 3.0 m`** | `6.0 m` 在长直平行墙 + 玻璃反射下发散飞出千米，收紧至 3 m 收敛 |
| **状态加载参数** | 新建轨迹实时建图 | **`-load_frozen_state false`** | `true` + `/start_trajectory` 会触发 `Topics already used` 冲突 |
| **节点容错与位姿** | 栅格节点挂掉自动重启看守环 | [`pose_log.py`](pi/nav/pose_log.py) 10 Hz 拼 `map→base_link` | 防止 4 GB 内存下 OOM 或栅格进程退出导致前端地图空白 |
| **运动控制策略** | 人工遥控慢速推扫建图 | [`lap4.py`](pi/nav/lap4.py) **点停 + 原地转正 + 分段直行** | 履带连续差速转向权限仅 ≈0.5°/s，必须拆分为原地对准再直行 |

### ④ 双摄视觉裂缝取证、传感器级变焦与报告自动化

- **异步双摄取证链路**：顶板 IMX219（`:8001`）与侧壁 USB 相机（`:8013`）独立推流预览；停车触发取证后由 `:8003` 拉取顶板全幅 `/snap_full`（`3280×2464`）与侧壁帧，完成分割、最大宽度估计（基于距离变换 `2 × max(distanceTransform)`）、画框标注并写入 SQLite。
- **IMX219 传感器级数字变焦（`ScalerCrop`）**：直接裁切 CMOS 感光区而非软件插值放大，兼顾远距细缝清晰度与预览带宽：

| 变焦倍数 | 水平视场角（HFOV） | 1.0 m 处空间分辨率 | 0.5 m 处空间分辨率 | 适用场景 |
| :---: | :---: | :---: | :---: | :--- |
| **1×** | ~62° | `0.94 mm/px` | `0.47 mm/px` | 顶板大范围巡视与全局定位 |
| **2×** | ~33° | `0.47 mm/px` | `0.23 mm/px` | 常规巷道顶板裂缝巡检（默认推荐） |
| **3×** | ~22° | `0.31 mm/px` | `0.16 mm/px` | 局部细微裂隙近距核查 |
| **4×** | ~17° | `0.23 mm/px` | `0.12 mm/px` | 亚毫米级精细裂缝取证 |

- **双路径检测与结构场景误报守卫**：
  - **深度学习路径**：自研轻量 **TinyU-Net**（0.49 M 参数 / 1.95 MB ONNX，320×240 灰度输入），Pi 5 CPU 单图推理 **95 ms**（合成数据测试 Dice **0.898**）；对比验证显示原生分块推理对 2.2 px 细缝检出 **4/4**，显著优于整图缩放（2/4）。
  - **几何形态学 + 结构守卫路径**：采用 4 方向线状黑帽 + PCA 形状细长度筛选，并针对仰视吊顶灯槽/龙骨引入 **Canny + 霍夫长直线结构场景守卫**，将吊顶误报从 8–11 条/帧压降至 **≤2 条/帧**（结构场景整帧静默）。
- **批次化巡检报告与 A4 PDF**：[`report_page.py`](pi/report_page.py) 按相邻记录间隔 >10 min 自动切分巡检批次、按 `0.3 m` 里程分档统计独立检查站，支持 HTML 回看、按 `since=<ts>` 仅导出本趟演示记录，以及无头 Chromium 一键渲染 A4 PDF（2–8 s）。

### ⑤ 车载 HDMI Kiosk、音频自愈与离线中文语音

- **1 s 无白屏四页 Kiosk**：内核 cmdline 锁定 `video=HDMI-A-1:1024x600@60` 并禁用撑乱画布的幽灵 `HDMI-2`；[`screen_ctl.py`](pi/nav/screen_ctl.py)（`:8011`）维持常驻宿主页 + iframe 切换（约 1 s，不重启 Chromium、不闪白屏）；[`pi/www/`](pi/www/) 统一采用暖灰暗底 + 琥珀高亮（`#f5bd59`）深色工业仪表风格。
- **PipeWire HDMI 音频自愈链**：树莓派 RP1 HDMI 音频无法通过 `aplay` 直接出声，统一走 PipeWire `pw-play`，并在 systemd 单元中显式注入 `XDG_RUNTIME_DIR=/run/user/1000`；每次播报前检测音频 sink，缺失时自动执行 `hdmi-audio-fix.sh` 重探 EDID 并拉升至 150% 增益。
- **离线中文语音（Vosk）与回声抑制**：[`voice_service.py`](pi/voice_service.py)（`:8009`）常驻 Vosk 中文小模型，只发长轮询事件与安全急停，不直接接管运动规划；通过 `pw-dump -m` 实时监听 PipeWire 输出流，在车端播报与 ack 确认语播放期间自动静音并在结束后冷却 `0.6 s`，彻底避免自说自听误触发。

| 指令名 | 匹配关键词（含同音词容错） | 播报确认语（不含触发词） | 联动动作 |
| :--- | :--- | :--- | :--- |
| `start` | 开始巡检 / 开始检查 / 出发 / 启动 / 出罚 | 「巡检已就绪」 | 写入事件流通知流程页/巡检脚本 |
| `stop` | 紧急停止 / 急停 / 停下 / 停车 / 停 | 「已刹车」 | **直连 `:8002/cmd?l=0&r=0` 立即停轮** |
| `shot` | 拍照 / 拍张照 / 拍一张 / 照一张 / 牌照 | 「好，拍到了」 | 触发双摄抓拍与缺陷入库 |
| `cont` | 继续巡检 / 继续 / 接着走 / 往下走 | 「好，前行」 | 继续下一阶段巡检流程 |
| `return` | 返回 / 返航 / 回去 / 回来 / 调头 / 掉头 | 「好，回程」 | 切换返航与报告收尾流程 |

---

## 05 · 核心性能指标与六类 84 项测评证据

2026-12-04 证据快照。下表汇总六大类 **84 项**测评记录中的关键指标、标定口径与实测边界，全部原始数据、分项说明与零依赖 Python 复核脚本均已归档在 [指标证据归档](docs/evidence/metrics/README.md) · [CSV 总表](docs/evidence/metrics/指标数据总表.csv) · [Excel 总表](docs/evidence/metrics/指标数据总表.xlsx) · [复核脚本](docs/evidence/metrics/原始数据/复核.py)。

| 测评模块与测试条件 | 设定 / 参照基准 | 已实测与推算结果 | 口径说明与验证边界 |
| :--- | :--- | :--- | :--- |
| [01 · 底盘运动控制](docs/evidence/metrics/01-轮速控制.md)<br>架空前进 8 s / 全速域 | 目标 1500 counts/s；PI 更新门槛 50 ms；调速范围 700–4300 | 左右轮累计 12018 / 12019 counts，均速 **1502.31 counts/s**，单次误差 **0.15%**；1000–4300 全速域误差 **≤3%**，左右轮差 **≤3%** | 倒车左右差修复前最差 700 → 修复后 <100 counts/s；全速域 ≤3% 为历史汇总，缺逐档原始表 |
| [02 · 里程计与标定](docs/evidence/metrics/02-里程标定.md)<br>短距离直线与往返 | 实测标定 **8860 counts/m**、有效轨距 **0.245 m**；卷尺 **2.03 m** | 里程计 **2.047 m**，差 +1.7 cm（约 **0.8%**）；66.5 cm 与 203 cm 两段互差 0.6%；29.6 s 往返 `/odom` 航向净漂 **1.02°** | 代码默认回退值：`wheel_odom.py` 为 `5000 / 0.16 m`，`defect_service.py` 为 `5000`；5–10 m 长距离往返未测 |
| [03 · 串口通信性能](docs/evidence/metrics/03-通信.md)<br>USART1 115200 8N1 | 遥测周期 100 ms（10 Hz，带宽占用 ~5.2%）；超时阈值 600 ms | 5 s 检查窗口记录 **9.8 Hz**，最大帧间隔 **100 ms**；29.6 s odom 采样无 >100 ms 断流 | 未附串口逐帧时间戳日志；**端到端延迟与丢包率未测**；断链至停稳耗时待实测 |
| [04 · SLAM 建图与定位](docs/evidence/metrics/04-建图.md)<br>冻结栅格与静止/去程 | `tunnel_1131.pgm` 369 × 228 px @ **0.02 m/px**；名义巷宽 0.60 m | 全图 **7.38 × 4.56 m**；PGM 像素量得壁中心距 **0.61 m**、内净宽 **0.52 m**；`/scan` **6.0 Hz / 667 束·圈**；30 s 静止位姿波动 **±1.5 cm / ±0.6°**；单次去程 **2.94 m**（距车道线约 1 cm） | 建图 **32 s** 按 2.56 m ÷ 0.08 m/s 推算；建图墙钟、动态定位精度与完整自主往返未验收 |
| [05 · 视觉裂缝检测](docs/evidence/metrics/05-视觉.md)<br>抓拍全链路与实时流 | 8003 双摄抓拍；8007 USB 1280×720 实时检测 | TinyU-Net 单图推理 **95 ms**；拍照+检测+入库 **684 ms** / 另一条 capture **1242 ms**；现场单图观测侧壁 **≈1.3 s**、顶板 **≈4.5 s**；8007 实时 **10 FPS** | 2.2 px 细缝原生分块 4/4 vs 缩图 2/4；顶板结构守卫后误报 8–11 → ≤2 条/帧；合成测试 Dice **0.898**；真实标注集 P/R/F1 与 `mm/px` 标定待补 |
| [06 · 自动报告与取证](docs/evidence/metrics/06-报告.md)<br>两站双机位实测 | 4 条记录 / 2 批次；0.3 m 站点分档 / 10 min 切批 | **4/4** 具备原图与标注图；A4 PDF 样例 **1 页 / 2.5 MB**，生成 **2–8 s** | `duration_s` 为批次首末记录时间差，单次处理耗时未入库；现场报告服务 `COUNTS_PER_M` 需用 `8003/health` 确认是否已注入 8860 |

<p align="center">
  <a href="docs/img/fig1-control-odom.png"><img src="docs/img/fig1-control-odom.png" width="820" alt="底盘级联 PI 闭环控制、29.6 s 往返速度与航向漂移、平面轨迹及短距里程/有效轨距标定"></a><br>
  <sub><strong>图 1 · 底盘闭环控制与履带里程计实测分析</strong>（源码：<a href="assets/make_nature_figs.py"><code>make_nature_figs.py</code></a>，矢量版：<a href="docs/img/fig1-control-odom.svg">SVG</a>）。<strong>a</strong> DRIVE21 级联 PI 全速域跟踪（1500 档 8 s 误差 0.15%，全速域 ±3%）；<strong>b</strong> <code>odom_run1.csv</code> 29.6 s 往返线速度与航向漂移（+1.02°，零断流）；<strong>c</strong> 2.004 m 往返平面里程轨迹；<strong>d</strong> 2.03 m 卷尺直线复核（+0.8%）与履带有效轨距标定（0.245 m，+32%）。</sub>
</p>

<p align="center">
  <a href="docs/img/fig2-slam-vision.png"><img src="docs/img/fig2-slam-vision.png" width="820" alt="LD14P 单圈极坐标扫描点云、模拟巷道冻结栅格与视觉裂缝取证耗时及误报守卫"></a><br>
  <sub><strong>图 2 · 二维激光扫描、模拟巷道建图与视觉取证性能</strong>（矢量版：<a href="docs/img/fig2-slam-vision.svg">SVG</a>）。<strong>a</strong> <code>scan_now.csv</code> 单圈 360° 极坐标扫描与 3.0 m Cartographer 匹配边界；<strong>b</strong> <code>tunnel_1131.pgm</code> 紧密裁切 2 cm/px 冻结栅格（壁中心距 0.61 m，内净宽 0.52 m）；<strong>c</strong> 视觉取证全链路耗时分解（对数刻度）与吊顶结构守卫误报抑制。</sub>
</p>

> **部署参数核查提示**：ROS 容器通过 `/ws/odom_env.sh` 加载标定值 `8860 counts/m`，而 [`defect_service.py`](pi/defect_service.py) 缺省回退为 `5000 counts/m`（未注入环境变量时报告里程将放大约 1.77 倍）。现场复核方式见 [指标证据归档 · 现场部署参数待确认](docs/evidence/metrics/README.md#现场部署参数待确认)。

---

## 06 · 建图成果与车载交互实拍

### 二维激光建图与实时点云渲染

| 实时动静分色雷达页（:8002 `/radar`，1024×600） | 模拟巷道冻结栅格与路线标注（`tunnel_1131`，2 cm/px） |
| :---: | :---: |
| [![实时雷达地图](docs/img/map-live.png)](docs/img/map-live.png) | [![模拟巷道冻结栅格地图](docs/img/tunnel_1131-annotated.webp)](docs/img/tunnel_1131-annotated.webp) |
| 自研 Canvas 2D 渲染：静止点蓝 / 移动点红 / 障碍栅格琥珀，支持一键重建地图 | 7.38 × 4.56 m（巷道壁中心距 0.61 m），红线为巡检中心路线、黄线为两侧巷道壁 |

<p align="center">
  <a href="docs/img/map-1128.png"><img src="docs/img/map-1128.png" width="460" alt="P1 阶段 Cartographer 室内大范围探索栅格存档"></a><br>
  <sub>P1 阶段室内大范围探索建图（<code>map_1128</code>，12.45 × 11.52 m @ 3 cm/px，415 × 384 栅格）</sub>
</p>

### 车载五页交互界面与六步演示流程

现场演示约 5 分钟：起点自检 → 遥控进入巷道 → 两处检查点停车并按键触发顶板/侧壁拍照与播报 → 返回起点结束并导出本次报告（操作卡见 [手动巡检演示操作卡](docs/手动巡检-演示操作卡.md)）。

<p align="center">
  <a href="docs/img/screen-flow.png"><img src="docs/img/screen-flow.png" width="680" alt="车载六步手动巡检流程引导页"></a><br>
  <sub>六步手动巡检流程引导页（<code>:8010</code>）：大按钮防误触 + 3 s 冷却锁 + 急停按钮，语音统一经车端 HDMI PipeWire 输出</sub>
</p>

| 环境传感器遥测页（10 Hz） | 双摄实时预览页（USB + IMX219） |
| :---: | :---: |
| [![传感器遥测页](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![双摄预览页](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **车载雷达地图页** | **缺陷图墙与巡检报告页（:8003）** |
| [![车载雷达地图页](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![缺陷报告页](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

<sub>上述四页车载截图采集自不同现场调试阶段，分别展示 10 Hz 环境传感遥测、双路视频流、实时激光地图与裂缝标注图墙。</sub>

---

## 07 · 项目完成度与验证矩阵

🟢 **已完成**（有实现、实物与对应验证记录） · 🟡 **实验验证**（有局部实测，完整链路待验收） · 🔵 **已实现待验证**（有源码/硬件接线，缺实机联调证据） · ⚪ **计划中**

| 功能模块 | 工程实现概述 | 当前状态 | 证据与代码入口 |
| :--- | :--- | :--- | :--- |
| **底盘遥控、双轮闭环与遥测** | 18 kHz PWM、异构 4 倍频编码器、50 ms PI 速度环、USART1/USART3 双串口与 600 ms 串口超时 | 🟢 已完成（样机遥控与直线工况；Wi-Fi 失联停车未实现） | [主控固件](firmware/stm32/User/main.c) · [电控实现](docs/电控实现.md) |
| **人工巡检、双摄取证与车载 Web** | 六步流程页、双摄到点抓拍、四页暗色 Kiosk、PipeWire HDMI 语音播报与 sink 自愈 | 🟢 已完成（模拟巷道演示范围） | [流程代码](pi/nav/manual_flow.py) · [车屏控制](pi/nav/screen_ctl.py) · [操作卡](docs/手动巡检-演示操作卡.md) |
| **SQLite 记录与 HTML/PDF 报告** | 11 字段缺陷库、图墙管理、批次/站点去重汇总与无头 Chromium A4 PDF 导出 | 🟢 已完成（现场实测 4 条 / 2 批，1 页 2.5 MB） | [缺陷服务](pi/defect_service.py) · [报告模块](pi/report_page.py) |
| **履带里程计与图形化标定** | 时间戳去重积分、有效轨距 `0.245 m`、Web 五步标定面板与合成遥测单元测试 | 🟢 已完成（2 m 短距直线复核误差 0.8%） | [里程计](pi/wheel_odom.py) · [标定面板](pi/nav/calib_server.py) · [标定卡](docs/里程计标定操作卡.md) |
| **离线中文语音关键词交互** | Vosk 中文小模型、长轮询事件流、PipeWire 播报回声抑制与急停触发 | 🟡 实验验证（95 条离线合成语料 94/95，待补真麦实测） | [语音服务](pi/voice_service.py) |
| **裂缝分割、宽度估计与误报守卫** | TinyU-Net ONNX 95 ms 推理、分块/形态学对比与吊顶结构守卫 | 🟡 实验验证（样图与巷道抓拍，尺度标定与真值集待补） | [视觉指标](docs/evidence/metrics/05-视觉.md) · [演示计划](docs/巷道巡检-演示计划.md) |
| **LD14P 二维建图与坐标闭环** | Docker ROS 2 Cartographer 2 cm 建图、纯定位与点停转正坐标闭环脚本 | 🟡 实验验证（静止位姿 ±1.5 cm 与单次去程 2.94 m） | [建图计划](docs/巷道建图-场景与计划.md) · [闭环脚本](pi/nav/lap4.py) |
| **K210 边缘视觉与避障分支** | CanMV K210 图像采集/模型测试脚本与 STM32 UART4 `avoid.c` 避障逻辑 | 🔵 已实现待验证（当前 `REMOTE_DRIVE=1` 下分支关闭） | [K210 源码](firmware/k210/) · [避障模块](firmware/stm32/User/Modules/avoid.c) |
| **完整自主往返巡检** | 自动任务编排、运动中稳定定位、全自主往返取证与自动回充/归位 | ⚪ 计划中 | [自主导航实施计划](docs/自主导航-点哪跑哪-实施计划.md) |

---

## 08 · 快速验证、部署运维手册与仓库全景目录

### 零硬件本地可复现验证

在任意装有 Python 3 的主机上，无需连接小车即可直接复现两项核心验证：

```bash
# 1. 运行合成遥测单元测试，校验轮速采样、时间戳去重与里程积分（预期差值 0.00%）
python3 pi/nav/selftest_calib.py

# 2. 纯标准库复核原始数据（odom_run1.csv / tunnel_1131.pgm / scan_now.csv 与地图元数据）
python3 docs/evidence/metrics/原始数据/复核.py
```

### 树莓派 5 部署与现场运维常用命令

```bash
# 1. 启动/检查核心微服务与音频自愈单元
sudo systemctl enable --now calib-web mjpeg-relay kiosk-ctl manual-flow hdmi-audio-fix
sudo systemctl status sensor-reader cam-stream defect-service voice-service lidar-stack

# 2. 现场链路一键健康巡检（供电欠压、串口遥测、相机帧龄、缺陷服务、HDMI 音频）
vcgencmd get_throttled                               # 期望 0x0（非 0 说明 5V/5A 欠压）
curl -s http://127.0.0.1:8002/data                   # 检查 10 Hz 遥测与 age_ms
curl -s http://127.0.0.1:8001/stats.json             # 检查顶板相机帧率与掉帧 age
curl -s http://127.0.0.1:8003/health                 # 确认 COUNTS_PER_M=8860 与数据库状态
XDG_RUNTIME_DIR=/run/user/1000 wpctl status | sed -n '/Sinks:/,+3p'

# 3. 里程计标定、建图导出与纯定位闭环实验
python3 ~/nav/calib_server.py                        # 打开 http://<pi>:8005 五步标定
python3 ~/ros2_ws/map_to_pgm.py /maps/tunnel_1131 25 # 导出 Cartographer /map -> PGM+JSON
bash ~/ros2_ws/localize.sh /maps/tunnel_1131.pbstream
python3 ~/lap4.py lane 2.45                          # 短距离点停转正坐标闭环测试
```

### 仓库全景目录树

```text
xunjianending/
├── README.md                              # 项目总览与全栈工程文档
├── 开发者说明-代码目录.md                    # 开发者速查与现场硬事实清单
├── firmware/
│   ├── stm32/User/                        # STM32F103 裸机 C 固件（45 文件 / 6,878 行）
│   │   ├── main.c · Interrupt.c           #   主循环、50ms 级联 PI、Wi-Fi 桥接与中断路由
│   │   └── Modules/                       #   Encoder/Motor/Timer/Sensor/Sonar/avoid/usart1/SysTick 等
│   └── k210/                              # CanMV K210 边缘视觉与串口 JSON 实验（6 文件 / 712 行）
├── pi/                                    # 树莓派 5 边缘微服务集群（36 文件 / 7,010 行）
│   ├── sensor_reader.py                   #   :8002 STM32 双向串口桥 + HTTP/1.1 Keep-Alive
│   ├── cam_stream.py                      #   :8001 IMX219 CSI 流 + 数字变焦 + 全幅抓拍 + 看门狗
│   ├── defect_service.py · report_page.py #   :8003 双摄取证 + 裂缝检测 + SQLite + A4 PDF + 播报
│   ├── voice_service.py                   #   :8009 Vosk 离线中文语音 + PipeWire 回声抑制
│   ├── wheel_odom.py · stack_inner.sh     #   ROS 2 轮速里程计（去重积分）与建图容器启动脚本
│   ├── nav/                               #   标定/定位/闭环/交互工具链（16 文件 / 3,322 行）
│   │   ├── calib.py · calib_server.py     #     CLI 与 :8005 五步图形化里程计标定面板
│   │   ├── selftest_calib.py · fake_data.py #   无实车合成遥测单元测试
│   │   ├── localize.sh · pose_log.py      #     Cartographer 纯定位启动与 10 Hz 位姿记录
│   │   ├── lap4.py · mapwatch.py          #     点停转正短程闭环与地图漂移监控
│   │   ├── map_to_pgm.py · scan_dump.py   #     栅格导出与原始激光扫描核对
│   │   ├── manual_flow.py · screen_ctl.py #     :8010 六步巡检引导页与 :8011 Kiosk 宿主页
│   │   └── mjpeg_relay.py · selfcheck.py  #     :8013 FFmpeg 30fps 直通与 :8014 自愈守护
│   ├── www/                               #   车载 1024x600 暗色四页前端（sensors/cams/defects/map）
│   └── systemd/                           #   6 套生产环境 systemd 单元与排障手册
├── assets/                                # 架构图/指标图生成脚本（make_arch/make_figs/make_metrics）
└── docs/
    ├── architecture/system-overview.svg   # 总体系统架构矢量图
    ├── evidence/metrics/                  # 6 大类 84 项实测指标（CSV/XLSX/分项报告/原始数据/复核.py）
    ├── img/                               # 样机实拍、三图建图、五页车载界面、海报与角色设定
    └── *.md                               # 电控/硬件/建图/导航/操作卡/演示计划与 ADR 决策记录
```

- **未随公开仓库分发的外部依赖**：STM32F10x 标准外设库与 Keil/CubeMX 工程文件、第三方 `crack_detect` 权重文件、板级 Cartographer Lua 配置、大体积图像训练集与现场网络凭据。完整部署步骤见 [开发者说明](开发者说明-代码目录.md) · [systemd 部署说明](pi/systemd/README.md) · [硬件与网络说明](docs/硬件与网络.md)。

---

## 09 · 工程踩坑复盘、关键架构决策与后续规划

### 典型现场故障与工程修复复盘

| 现场现象 | 定位根因 | 已落地的工程修复 |
| :--- | :--- | :--- |
| **里程虚高 100× / 2×** | 固件 `VL/VR` 已是 `counts/s` 却被脚本再乘 100；20 Hz 轮询 10 Hz 遥测导致同一帧重复积分 | 统一采用 `counts/s` 口径，[`wheel_odom.py`](pi/wheel_odom.py) 与 [`calib.py`](pi/nav/calib.py) 改为按遥测 `ts` 去重积分并配套合成自测 |
| **履带原地转向航向严重偏小** | 履带接地刮擦使实际等效轮距远大于机械几何间距（0.185 m） | 原地转圈反推**有效轨距 0.245 m**，导航改为点停 + 原地转正 + 分段直行 |
| **长直巷道建图轨迹飞出千米** | `max_range=6.0 m` 在长直墙 + 玻璃反射环境下产生错误扫描匹配 | 匹配量程收紧至 **3.0 m**、分辨率设为 **0.02 m**，保留端墙约束后建图收敛 |
| **纯定位报 topic 已被占用** | Cartographer `-load_frozen_state true` 后再调 `/start_trajectory` 触发冲突 | [`localize.sh`](pi/nav/localize.sh) 改为 `-load_frozen_state false` 直接续用已有轨迹 |
| **开机黑屏 / 多个服务静默不启动** | `After=graphical.target` 与 `WantedBy=multi-user.target` 形成 systemd 排序环，且幽灵 `HDMI-2` 撑乱分辨率 | 拆环改为 `After=multi-user.target` / `lightdm`、内核 cmdline 锁 `1024x600@60` 并关闭 `HDMI-2` |
| **HDMI 播报无声 / 雷达 USB 重枚举** | RP1 ALSA `aplay` 不认 IEC958、systemd 缺 `XDG_RUNTIME_DIR`；5V 欠压致 CH9102 反复重枚举 | 播报改走 PipeWire `pw-play` + 自动 `hdmi-audio-fix.sh` 自愈；udev 按序列号锁定雷达并要求 5V/5A 独立供电 |

### 关键架构决策（ADR）摘要

完整工程权衡记录见 [决策记录（ADR）](docs/决策记录.md)，以下摘录影响系统架构最深的 8 项关键决策：

| 决策主题 | 最终选型 | 放弃方案与工程权衡原因 |
| :--- | :--- | :--- |
| **三路串口分工** | `USART1`=Pi / `USART3`=Wi-Fi / `UART4`=K210 | 板载 CH340 空闲持续拉高会与外部 TX 抢线；舵机占 PA2/PA3；拆分三口实现零冲突并发 |
| **系统节拍周期** | `SysTick` 1 ms | 72 MHz 下 1 µs 中断仅有 72 时钟预算极易过载；1 ms 兼顾 CPU 余量与毫秒级超时语义 |
| **安全与语义解耦** | 本地 STM32 管安全、边缘视觉只出语义 | 视觉与网络链路存在延迟/掉线风险，安全停车必须留在本地 MCU 毫秒级闭环内 |
| **双轮速度环结构** | 真实 `dt` + 级联（`base + trim`） | 写死 50 ms 周期产生 14% 偏差；两轮独立 PI 会互相打架导致倒车差速高达 700 counts/s |
| **遥测 HTTP 协议** | HTTP/1.1 Keep-Alive + 30 min 时间窗 | HTTP/1.0 每 200 ms 建短连接导致 1,300+ `TIME_WAIT` 拖垮 Pi；按时间裁剪保证内存恒定 |
| **车载雷达前端** | 自写 Canvas 2D 直连 rosbridge | 第三方前端 `parseCloud()` 静默吞异常致永远 0 点；自研页直绘 `/scan` 更锐且可控 |
| **Kiosk 浏览器选型** | 回退 Chromium + 宿主页 iframe 切页 | WebKitGTK (`surf`) 虽省 270 MB 内存但在 X11 Kiosk 下收不到键鼠事件，可用性优先 |
| **云台架构止损** | 拆除故障云台、保留顶板+侧壁固定双摄 | 俯仰舵机硬件损坏无响应，拆除释放 GPIO12/13 并移出 `pwm-pio` overlay，保障演示稳定 |

### 已知局限与后续规划

- **已知代码与实验局限**：
  - 短程闭环脚本 [`lap4.py`](pi/nav/lap4.py) 中 `pose()` 未检查位姿日志时间戳新鲜度，且 `goto()` 大偏航分支引用了未定义变量 `spd`，完整路线复验前需先修补这两条分支。
  - 多服务满载并发（双摄 + 推理 + PDF + ROS 2 + 遥控）下的 CPU/内存峰值、端到端串口延迟/丢包率与整机续航尚缺联合压力测试。
  - 缺陷识别 `mm/px` 尺度（当前界面标称 `0.28 mm/px`）尚未按实拍标靶标定，且缺真实裂缝标注真值集计算 P/R/F1。

| 阶段 | 拟推进工作与验收方式 |
| :--- | :--- |
| **短期** | 统一底盘、ROS 里程与报告服务的 `COUNTS_PER_M=8860` 部署配置；修复 `lap4.py` 位姿时效校验与 `spd` 分支；补测串口延迟/丢包、双机位尺度标定与 5V/5A 满载供电稳定性（`throttled=0x0`）。 |
| **中期** | 引入带时间戳新鲜度校验的 TF 位姿闭环，完成 5–10 m 重复往返定位误差评测，闭环稳定后接入自动到点双摄取证与语音联动。 |
| **长期** | 探索轮速 + IMU + 2D LiDAR 多源融合以抑制长直巷道退化与车身俯仰，在纯二维基线上定量对比动态误差与边缘计算资源占用。 |

---

## 10 · 项目海报、角色设定与文档归档

<p align="center">
  <a href="docs/img/project-poster-preview.jpg"><img src="docs/img/project-poster-preview.jpg" width="760" alt="项目展示海报预览"></a><br>
  <sub>项目概念与成果展示海报（海报涵盖整机与长远规划设想，当前缩比样机实际验收边界以正文为准）</sub>
</p>

<details>
<summary>展开「巡巡」项目角色设定四联图（视觉与汇报素材）</summary>

[![巡巡角色总览](docs/img/xunxun-sheet-01.webp)](docs/img/xunxun-sheet-01.webp)

| 表情与动作 | 任务与装备 | Q 版与图标 |
| :---: | :---: | :---: |
| [![巡巡表情与动作](docs/img/xunxun-sheet-02.webp)](docs/img/xunxun-sheet-02.webp) | [![巡巡任务与装备](docs/img/xunxun-sheet-03.webp)](docs/img/xunxun-sheet-03.webp) | [![巡巡 Q 版与图标](docs/img/xunxun-sheet-04.webp)](docs/img/xunxun-sheet-04.webp) |

</details>

<details>
<summary>展开其他归档图纸与全套技术文档索引</summary>

- **图纸与历史记录**：[系统分层架构图（已修正排版）](docs/img/arch.svg) · [另一轮巷道建图](docs/img/map-demo2.png) · [双摄调试预览](docs/img/screen-cams.png) · [历史缺陷图墙](docs/img/screen-defects.png)
- **项目设计文档**：[开发者说明](开发者说明-代码目录.md) · [巡检车电控实现](docs/电控实现.md) · [硬件与网络说明](docs/硬件与网络.md) · [手动巡检演示操作卡](docs/手动巡检-演示操作卡.md) · [里程计标定操作卡](docs/里程计标定操作卡.md) · [巷道建图场景与计划](docs/巷道建图-场景与计划.md) · [自主导航实施计划](docs/自主导航-点哪跑哪-实施计划.md) · [巷道巡检演示计划](docs/巷道巡检-演示计划.md) · [决策记录（ADR）](docs/决策记录.md)

</details>

> **仓库范围与致谢**：本仓库仅收录可公开的自研源码、配置、前端页面与测评证据，未提供统一开源许可证，第三方库、模型与工具按各自授权使用。感谢 ROS 2、Cartographer、OpenCV、Picamera2 与 Vosk 项目提供建图、视觉及离线语音基础组件。
