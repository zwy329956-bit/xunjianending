<div align="center">
  <h1>轮曲 · 井巷巡航系统</h1>
  <p><strong>面向模拟煤矿井巷的多模态移动巡检、二维激光建图与视觉取证机器人系统</strong></p>
  <p>
    <img alt="MCU · STM32F103" src="https://img.shields.io/badge/MCU-STM32F103-2563A8?style=flat-square">
    <img alt="Edge · Raspberry Pi 5" src="https://img.shields.io/badge/Edge-Raspberry%20Pi%205-C51A4A?style=flat-square">
    <img alt="Firmware · Embedded C" src="https://img.shields.io/badge/Firmware-Embedded%20C-00599C?style=flat-square">
    <img alt="Services · Python 3" src="https://img.shields.io/badge/Services-Python%203-3776AB?style=flat-square">
    <br>
    <img alt="SLAM · ROS 2 Jazzy + Cartographer" src="https://img.shields.io/badge/SLAM-ROS%202%20Jazzy%20%2B%20Cartographer-22314E?style=flat-square">
    <img alt="Vision · OpenCV + ONNX" src="https://img.shields.io/badge/Vision-OpenCV%20%2B%20ONNX-5C3EE8?style=flat-square">
    <img alt="Voice · Vosk + PipeWire" src="https://img.shields.io/badge/Voice-Vosk%20%2B%20PipeWire-0F766E?style=flat-square">
    <img alt="UI · Web Kiosk + PDF" src="https://img.shields.io/badge/UI-Web%20Kiosk%20%2B%20PDF-438A65?style=flat-square">
  </p>
  <p>
    <a href="#01--系统架构与数据流">系统架构</a> · <a href="#02--树莓派微服务拓扑与通信协议">服务与协议</a> · <a href="#03--核心子系统工程实现">核心实现</a> · <a href="#04--核心性能指标与六类测评证据">实测指标</a> · <a href="#05--建图成果与车载交互实拍">建图与界面</a> · <a href="#06--项目完成度与验证矩阵">完成度</a> · <a href="#07--快速验证部署与目录索引">部署与目录</a> · <a href="#08--工程踩坑复盘与后续规划">工程复盘</a>
  </p>
</div>

---

**轮曲**是一套以 **STM32F103 实时电控底层** 与 **Raspberry Pi 5 边缘计算平台** 为双核心的模拟煤矿巷道履带巡检原型系统，横跨**嵌入式裸机 C、双向串口通信、Docker 化 ROS 2 SLAM、双摄视觉裂缝取证、离线中文语音交互、车载 HDMI Kiosk 界面与自动化 PDF 报告**全栈链路。

> **演示与验证口径**：现场演示采用**人工遥控 + 到点双摄取证 + 车载语音播报 + 自动巡检报告生成**；二维激光建图、Cartographer 纯定位与短距离坐标闭环作为独立实验模块分别验证，完整自主往返巡检仍在分段联调阶段。

<p align="center">
  <a href="docs/img/robot-prototype.jpg"><img src="docs/img/robot-prototype.jpg" width="660" alt="模拟巷道中的履带样机，装有雷达、双摄和车载屏"></a><br>
  <sub>模拟煤矿巷道中的履带巡检样机实拍（集成 LD14P 激光雷达、顶板 CSI / 侧壁 USB 双摄、环境传感器阵列与车载 HDMI 屏）</sub>
</p>

### 工程规模与系统总览

| 维度 | 实装内容与仓库量化统计 |
| :--- | :--- |
| **自研代码规模** | 公开仓库共收录 **90+ 个源码与配置文件、约 14,500+ 行自研代码**：STM32 嵌入式 C 固件 **45 文件（6,878 行）** + 树莓派服务/导航/前端 **35 文件（6,957 行）** + K210 边缘视觉实验 **6 文件（712 行）** + 绘图与复核脚本 **4 文件（457 行）** |
| **边缘微服务编排** | 树莓派 5 宿主机部署 **9 个独立 Python/HTTP 守护服务** + **1 个 ROS 2 Jazzy Docker 容器** + **6 套 systemd 自启单元** + **4 页自研深色车载 Web UI** |
| **硬件与传感总线** | **3 路独立串口**（USART1 树莓派双向遥测 / USART3 Wi-Fi 遥控 / UART4 K210 扩展）、**2 路 4 倍频正交编码器**、**4 类环境与测距传感器**（温度 / 光照 / MQ-2 / 超声波）、**2 路异构相机**（IMX219 CSI + USB 侧视）与 **LD14P 2D 激光雷达** |
| **验证与证据资产** | **19 份工程与测评文档（2,000+ 行）**、**6 大类 84 项结构化实测指标表**（CSV / XLSX）、**6 份原始可复核数据文件**及零第三方依赖的 Python 复核脚本 |

---

## 01 · 系统架构与数据流

### 总体系统架构

![轮曲井巷巡航系统系统架构图](docs/architecture/system-overview.svg)

<sub>阅读说明：节点标签标明模块当前状态；实线表示已有实现链路，琥珀色虚线表示实验或条件链路，灰色点线表示规划方向。具体验收边界见「项目完成度与验证矩阵」。</sub>

### 程序模块与三条核心数据流

系统按「**底盘控制与遥测**」「**双摄取证与报告**」「**ROS 2 建图与定位**」三条独立链路解耦，任一模块可单独启动、联调与回归测试：

![程序模块与数据流：底盘控制与遥测、双摄取证与报告、ROS 2 建图与定位](docs/img/program-data-flow-desktop.png)

### 硬件外设与三路串口总线分配

| 外设 / 总线 | 硬件接口与引脚 | 速率 / 参数 | 职责与实现状态 |
| :--- | :--- | ---: | :--- |
| **STM32 ↔ 树莓派主链路** | USART1（`PA9/PA10`，板载 CH340 或 GPIO UART 择一） | 115200 8N1 | 双向通信：下发 `$C/$P/$M/$B` 控制与调参指令，10 Hz 上报 `#TH=...` 传感器与轮速遥测 |
| **Wi-Fi 无线遥控链路** | USART3（`PB10/PB11`，MT7620N 模块） | 9600 8N1 | 与 USART1 物理隔离互不冲突，接收 `FF ... FF` 遥控帧并接入底盘速度环 |
| **K210 边缘视觉扩展口** | UART4（`PC10/PC11`，CanMV K210） | 115200 8N1 | 预留 `AV,<左>,<中>,<右>,<动作>,<强度>` 避障帧协议（当前 `REMOTE_DRIVE=1` 下未启用） |
| **履带双路电机与编码器** | PWM：`TIM5_CH1/2 (PA0/PA1)`；方向：`PC6–PC9`；左编码器 `TIM3 (PA6/PA7)`；右编码器 `EXTI0/1 (PB0/PB1)` | 18 kHz PWM / 4 倍频 1804 counts/圈 | 级联 PI 闭环调速（700–4300 counts/s），`TIM_SetCompare` 消除重初始化毛刺 |
| **环境与测距传感阵列** | ADC1 12 位：热敏 `PA4`、光敏 `PA5`、MQ-2 `PA2`；超声 `TIM4 (PC4/PC5)`；蜂鸣器 `PA3` | 10 Hz 打包上报 | 温度、光照强度、气敏相对基线、前方超声测距与蜂鸣器上电自检 |
| **感知与显示终端** | LD14P（USB CH9102 udev 绑定 `/dev/ldlidar`）、IMX219（CAM0）、USB 侧视相机、7 寸 1024×600 HDMI 屏 | 雷达 6 Hz / 双摄 30 fps 预览 | 2D 扫描建图、顶板全幅抓拍（3280×2464）、侧壁裂缝监测、车载 Kiosk 显示与 HDMI 语音播报 |

详细引脚排布、编码器线序坑点与 Pi 5 外设配置见 [硬件与网络说明](docs/硬件与网络.md) · [巡检车电控实现](docs/电控实现.md)。

---

## 02 · 树莓派微服务拓扑与通信协议

树莓派 5 宿主机采用轻量 Python 标准库 + OpenCV/FFmpeg 构建松耦合微服务集群，避免单一进程崩溃拖垮整车；ROS 2 Jazzy 运行在 `--network host` Docker 容器内，通过本地 HTTP/TF 接口与宿主机互通：

| 端口 | 服务脚本 / systemd 单元 | 核心接口与功能 |
| ---: | :--- | :--- |
| `:8000` | [`pi/stack_inner.sh`](pi/stack_inner.sh)（Docker `lidar-stack`） | 启动 LD14P 驱动、[`wheel_odom.py`](pi/wheel_odom.py)、Cartographer、栅格节点自动重启环与 rosbridge（`:9090`） |
| `:8001` | [`pi/cam_stream.py`](pi/cam_stream.py) | IMX219 CSI 顶板相机 Picamera2 服务：MJPEG 预览、传感器级数字变焦 `/zoom?z=1..8`、`/snap_full` 全幅抓拍与 6 s 掉帧看门狗 |
| `:8002` | [`pi/sensor_reader.py`](pi/sensor_reader.py) | STM32 串口桥接：`/data` 10 Hz JSON 遥测、`/cmd?l=&r=` 速度控制、`/tune` 在线 PI 调参、30 分钟滚动历史 JSONL |
| `:8003` | [`pi/defect_service.py`](pi/defect_service.py) + [`pi/report_page.py`](pi/report_page.py) | 双摄拍照取证 `/capture?cam=top\|side`、SQLite 缺陷库、`/gallery` 图墙、`/report` & `/report.pdf` 批次报告、`/speak` HDMI 播报自愈 |
| `:8005` | [`pi/nav/calib_server.py`](pi/nav/calib_server.py)（`calib-web.service`） | 五步图形化里程计标定面板：链路自检 / 原地转圈求轨距 / 推车或自动直行求 CPM / 写入配置 / `/odom` 复核 |
| `:8009` | [`pi/voice_service.py`](pi/voice_service.py) | Vosk 中文离线关键词识别（开始巡检/停/拍照/继续/返回）、长轮询 `/events`、PipeWire 播报回声抑制与急停直连 |
| `:8010` | [`pi/nav/manual_flow.py`](pi/nav/manual_flow.py)（`manual-flow.service`） | 车载/手机六步巡检大按钮引导页（含防连点 3 s 冷却锁、`/api/estop` 急停、单趟报告 `since=` 过滤） |
| `:8011` | [`pi/nav/screen_ctl.py`](pi/nav/screen_ctl.py)（`kiosk-ctl.service`） | 车载 1024×600 屏幕宿主页 `/host` + iframe 秒级无白屏切页（`/go?url=`）、远程截图 `/shot.png` 与进程看守 |
| `:8013` | [`pi/nav/mjpeg_relay.py`](pi/nav/mjpeg_relay.py)（`mjpeg-relay.service`） | USB 侧视相机 FFmpeg 30 fps 原样直通转发 + 4 s 无数据强杀拉起看门狗 |
| `:8014` | [`pi/nav/selfcheck.py`](pi/nav/selfcheck.py)（`selfcheck.service`） | 整机服务自检与自愈守护进程（默认 disabled，按需启用） |
| — | [`pi/systemd/hdmi-audio-fix.service`](pi/systemd/hdmi-audio-fix.service) | 开机重探 HDMI EDID 音频通道，解决树莓派 RP1 PipeWire 音频 sink 丢失问题 |

### 关键通信帧与数据契约

```text
# 1. STM32 -> 树莓派 10 Hz 遥测帧（USART1, 115200 8N1, VL/VR 单位已为 counts/s）
#TH=236,LIG=19,MQ2=273,MQR=100,DIST=853,VL=1500,VR=1500\r\n

# 2. 树莓派 -> STM32 控制与在线调参指令
$C,1500,1500\n            # 双轮目标速度（counts/s，范围 ±4300）
$P,4,40,30,300\n          # 在线修改速度环参数（kp_div, ki_div, ff_pct, trim_lim）

# 3. 缺陷记录 SQLite 核心字段（pi/defect_service.py, ~/defects.db）
defects(id, ts, mileage_m, width_mm, conf, pixels, dist_mm, raw, annot, note, acked)
```

---

## 03 · 核心子系统工程实现

### ① STM32 底层电控与双轮速度闭环

- **高频无啸叫驱动**：将 TIM5 电机 PWM 载波从 1 kHz 抬升至 **18 kHz**（消除人耳敏感频段啸叫），改用单条 `TIM_SetCompare` 更新占空比消除 20 Hz 重初始化毛刺，并修复旧驱动 `v=0` 下溢满速隐患。
- **异构双路 4 倍频测速**：受限于定时器资源，左轮使用 **TIM3 硬件正交解码**（`PA6/PA7`），右轮实现 **EXTI0/EXTI1 软件 4 倍频正交解码**（`PB0/PB1`，同抢占优先级防丢脉冲），通过 `ENC_LEFT_INVERT` 软件校正两轮极性。
- **真实 `dt` 级联 PI 与超时边界**：主循环以 **50 ms** 为 PI 更新门槛按真实间隔计算 `counts/s`（`dt > 400 ms` 保护置零），支持前馈 + PI 微调 + 左右轮同步补偿。串口来源（`s_src == 1`）下至少一轮目标非零且 `now - s_rd_last > 600 ms` 时清零轮速目标；`$C/$P/$M/$B` 与 Wi-Fi 帧均会刷新 `s_rd_last`，主循环先处理 Wi-Fi 帧（`s_src = 2`）再处理 USART1 行（`s_src = 1` 并重置 PI 基准）。若当前控制源为 Wi-Fi（`s_src == 2`），断链后固件保留上一目标，现场仍需以人工接管/断电为最终安全兜底。
- **源码入口**：[主循环 `main.c`](firmware/stm32/User/main.c) · [编码器 `Encoder.c`](firmware/stm32/User/Modules/Encoder.c) · [电机驱动 `Motor.c`](firmware/stm32/User/Modules/Motor.c) · [传感器 `Sensor.c`](firmware/stm32/User/Modules/Sensor.c) · [超声波 `Sonar.c`](firmware/stm32/User/Modules/Sonar.c)

### ② 履带里程计标定、去重积分与合成自测

- **消除 100× 单位错与 2× 重复积分**：排查发现 STM32 上报的 `VL/VR` 已换算为 `counts/s`（早期再乘 100 导致里程虚高 100 倍）；同时 ROS 里程计节点 20 Hz 轮询 10 Hz 遥测会把同一帧积分两遍，改为**按 `/data` 的 `ts` 时间戳去重积分**后与理论值完全对齐。
- **履带有效轨距建模**：履带原地转向存在明显接地刮擦，直接套用几何轮距 `0.185 m` 会导致航向严重偏低；经原地转圈标定反推**有效轨距 `0.245 m`**（较几何值 +32%），直线两段卷尺互证定出 **`8860 counts/m`**（与理论 `1804 / 0.204 = 8843` 相差 0.19%）。
- **无实车单元测试**：配套 [`selftest_calib.py`](pi/nav/selftest_calib.py) 与 [`fake_data.py`](pi/nav/fake_data.py)，可在主机端注入合成遥测帧独立校验采样、去重与积分逻辑（偏差 0.00%）。
- **源码入口**：[轮速里程计 `wheel_odom.py`](pi/wheel_odom.py) · [标定 CLI `calib.py`](pi/nav/calib.py) · [标定面板 `calib_server.py`](pi/nav/calib_server.py) · [标定操作卡](docs/里程计标定操作卡.md)

### ③ Docker ROS 2 Jazzy 建图、纯定位与短程闭环

- **Pi 5 + Debian 13 容器化部署**：因系统源无原生 ROS 1 / ROS 2 运行时，基于 `ros:jazzy-ros-base` 构建轻量化 2D SLAM 镜像，结合 udev 序列号锁定 LD14P 串口，并在 [`stack_inner.sh`](pi/stack_inner.sh) 内为 `cartographer_occupancy_grid_node` 加入自动重启看守，防止 4 GB 内存环境下栅格节点静默退出导致地图空白。
- **长直巷道防发散调参**：模拟巷道含平行长直墙与玻璃反射面，将 Cartographer 匹配量程从 6.0 m 回调至 **3.0 m**、分辨率收细至 **0.02 m/px** 后成功保留端墙约束并消除扫描发散；另编写 [`map_to_pgm.py`](pi/nav/map_to_pgm.py)、[`scan_dump.py`](pi/nav/scan_dump.py) 与 [`mapwatch.py`](pi/nav/mapwatch.py) 辅助地图导出、原始扫描核对与漂移监控。
- **纯定位与点停转正闭环**：[`localize.sh`](pi/nav/localize.sh) 采用 `load_frozen_state=false` 加载 `.pbstream` 续用轨迹规避 topic 占用报错；[`pose_log.py`](pi/nav/pose_log.py) 以 10 Hz 拼出 `map→base_link` 位姿日志；针对履带连续差速转向权限弱（≈0.5°/s），[`lap4.py`](pi/nav/lap4.py) 拆分为**点停 + 原地转正 + 分段直行**并叠加越界停车护栏。

### ④ 双摄视觉裂缝取证、结构守卫与报告自动化

- **异步抓拍不拖慢预览**：顶板 IMX219 与侧壁 USB 相机各自独立推流预览；停车按键触发后由 `:8003` 分别拉取顶板 `/snap_full`（3280×2464）与侧壁帧执行裂缝分割、画框与宽度估计，保存原图/标注图并写入 SQLite。
- **轻量化推理与结构场景误报抑制**：TinyU-Net（0.49 M 参数 / 1.95 MB ONNX）在树莓派 CPU 上单张推理 **95 ms**（合成数据测试 Dice **0.898**）；实验对比了原生分块推理（2.2 px 细缝检出 4/4 vs 缩图 2/4）与 4 方向线状黑帽 + PCA 形状分析，并针对仰视吊顶误报引入 **Canny + 霍夫长直线结构场景守卫**，使吊顶误报从 8–11 条/帧压降至 ≤2 条/帧（结构场景整帧静默）。
- **批次化巡检报告与 A4 PDF**：[`report_page.py`](pi/report_page.py) 按相邻记录 >10 min 自动切分巡检批次、按 0.3 m 里程分档去重统计检查站数，支持网页回看、打印及无头 Chromium 一键导出 A4 PDF。

### ⑤ 车载 HDMI Kiosk、音频自愈与离线语音控制

- **无白屏四页 Kiosk**：车载 7 寸 1024×600 屏通过内核 cmdline 固定分辨率并关闭幽灵 `HDMI-2` 输出；[`screen_ctl.py`](pi/nav/screen_ctl.py) 维持常驻宿主页 + iframe 切页（约 1 s 切换、不重启 Chromium、不闪白屏），[`pi/www/`](pi/www/) 统一采用暖灰暗底 + 琥珀高亮（`#f5bd59`）深色仪表视觉语言。
- **PipeWire 音频自愈与 systemd 排障**：树莓派 RP1 HDMI 音频走 `pw-play`（`aplay` 静默无效），通过显式配置 `XDG_RUNTIME_DIR=/run/user/1000` 并在每次播报前检测/触发 `hdmi-audio-fix.sh` 实现掉声自愈；同时根治了 `After=graphical.target` + `WantedBy=multi-user.target` 造成的 systemd 排序环服务丢失问题（详见 [`pi/systemd/README.md`](pi/systemd/README.md)）。
- **离线中文语音与回声抑制**：[`voice_service.py`](pi/voice_service.py) 集成 Vosk 中文小模型（95 条多音色合成语料离线命中 **94/95 = 98.9%**、20 条负样本零误触发），通过监听 `pw-dump -m` 在自身/车端播报期间自动静音防回声触发。

---

## 04 · 核心性能指标与六类测评证据

2026-12-04 证据快照。下表汇总六大类 84 项测评记录中的关键指标、标定口径与实测边界，全部原始数据、分项说明与可复现脚本均已归档在 [指标证据归档](docs/evidence/metrics/README.md) · [CSV 总表](docs/evidence/metrics/指标数据总表.csv) · [Excel 总表](docs/evidence/metrics/指标数据总表.xlsx) · [复核脚本](docs/evidence/metrics/原始数据/复核.py)。

| 测评模块与测试条件 | 设定 / 参照基准 | 已实测与推算结果 | 口径说明与验证边界 |
| :--- | :--- | :--- | :--- |
| [01 · 底盘运动控制](docs/evidence/metrics/01-轮速控制.md)<br>架空前进 8 s / 全速域 | 目标 1500 counts/s；PI 更新门槛 50 ms；调速范围 700–4300 | 左右轮累计 12018 / 12019 counts，均速 **1502.31 counts/s**，单次误差 **0.15%**；1000–4300 全速域误差 **≤3%**，左右轮差 **≤3%** | 倒车左右差修复前最差 700 → 修复后 <100 counts/s；全速域 ≤3% 为历史汇总，缺逐档原始表 |
| [02 · 里程计与标定](docs/evidence/metrics/02-里程标定.md)<br>短距离直线与往返 | 实测标定 **8860 counts/m**、有效轨距 **0.245 m**；卷尺 **2.03 m** | 里程计 **2.047 m**，差 +1.7 cm（约 **0.8%**）；66.5 cm 与 203 cm 两段互差 0.6%；29.6 s 往返 `/odom` 航向净漂 **1.02°** | 代码默认回退值：`wheel_odom.py` 为 `5000 / 0.16 m`，`defect_service.py` 为 `5000`；5–10 m 长距离往返未测 |
| [03 · 串口通信性能](docs/evidence/metrics/03-通信.md)<br>USART1 115200 8N1 | 遥测周期 100 ms（10 Hz，带宽占用 ~5.2%）；超时阈值 600 ms | 5 s 检查窗口记录 **9.8 Hz**，最大帧间隔 **100 ms**；29.6 s odom 采样无 >100 ms 断流 | 未附串口逐帧时间戳日志；**端到端延迟与丢包率未测**；断链至停稳耗时待实测 |
| [04 · SLAM 建图与定位](docs/evidence/metrics/04-建图.md)<br>冻结栅格与静止/去程 | `tunnel_1131.pgm` 369 × 228 px @ **0.02 m/px**；名义巷宽 0.60 m | 全图 **7.38 × 4.56 m**；PGM 像素量得壁中心距 **0.61 m**、内净宽 **0.52 m**；`/scan` **6.0 Hz / 667 束·圈**；30 s 静止位姿波动 **±1.5 cm / ±0.6°**；单次去程 **2.94 m**（距车道线约 1 cm） | 建图 **32 s** 按 2.56 m ÷ 0.08 m/s 推算；建图墙钟、动态定位精度与完整自主往返未验收 |
| [05 · 视觉裂缝检测](docs/evidence/metrics/05-视觉.md)<br>抓拍全链路与实时流 | 8003 双摄抓拍；8007 USB 1280×720 实时检测 | TinyU-Net 单图推理 **95 ms**；拍照+检测+入库 **684 ms** / 另一条 capture **1242 ms**；现场单图观测侧壁 **≈1.3 s**、顶板 **≈4.5 s**；8007 实时 **10 FPS** | 2.2 px 细缝原生分块 4/4 vs 缩图 2/4；顶板结构守卫后误报 8–11 → ≤2 条/帧；合成测试 Dice **0.898**；真实标注集 P/R/F1 与 `mm/px` 标定待补 |
| [06 · 自动报告与取证](docs/evidence/metrics/06-报告.md)<br>两站双机位实测 | 4 条记录 / 2 批次；0.3 m 站点分档 / 10 min 切批 | **4/4** 具备原图与标注图；A4 PDF 样例 **1 页 / 2.5 MB**，生成 **2–8 s** | `duration_s` 为批次首末记录时间差，单次处理耗时未入库；现场报告服务 `COUNTS_PER_M` 需用 `8003/health` 确认是否已注入 8860 |

<p align="center">
  <img src="docs/img/metrics.svg" width="460" alt="短距离直线里程复核：卷尺 2.03 米，里程计 2.047 米，误差约 0.8%">
</p>

> **部署参数核查提示**：ROS 容器通过 `/ws/odom_env.sh` 加载标定值 `8860 counts/m`，而 [`defect_service.py`](pi/defect_service.py) 缺省回退为 `5000 counts/m`（未注入环境变量时报告里程将放大约 1.77 倍）。现场复核方式见 [指标证据归档 · 现场部署参数待确认](docs/evidence/metrics/README.md#现场部署参数待确认)。

---

## 05 · 建图成果与车载交互实拍

### 二维激光建图与实时点云渲染

| 实时动静分色雷达页（:8002 `/radar`） | 室内探索建图（`map_1128`，12.45×11.52 m @ 3 cm） |
| :---: | :---: |
| [![实时雷达地图](docs/img/map-live.png)](docs/img/map-live.png) | [![室内探索建图](docs/img/map-1128.png)](docs/img/map-1128.png) |
| 自研 Canvas 渲染：静止点蓝 / 移动点红 / 障碍栅格琥珀，支持一键重建地图 | P1 阶段 Cartographer 室内大范围探索栅格存档（415 × 384 px） |

<p align="center">
  <a href="docs/img/tunnel_1131-annotated.webp"><img src="docs/img/tunnel_1131-annotated.webp" width="560" alt="模拟巷道冻结栅格地图与巡检路线标注"></a><br>
  <sub>模拟巷道冻结栅格地图（<code>tunnel_1131.pgm</code>，7.38 × 4.56 m @ 2 cm/px，巷道壁中心距实测 0.61 m）。红线为巡检中心路线示意，两条黄线标示模拟巷道两侧壁；保留原始朝向。</sub>
</p>

### 车载五页交互界面与六步演示流程

现场演示约 5 分钟：起点自检 → 遥控进入巷道 → 两处检查点停车并按键触发顶板/侧壁拍照与播报 → 返回起点结束并导出本次报告（操作卡见 [手动巡检演示操作卡](docs/手动巡检-演示操作卡.md)）。

<p align="center">
  <a href="docs/img/screen-flow.png"><img src="docs/img/screen-flow.png" width="660" alt="车载六步手动巡检流程引导页"></a><br>
  <sub>六步手动巡检流程引导页（<code>:8010</code>）：大按钮防误触 + 3 s 冷却锁 + 急停按钮，语音统一经车端 HDMI PipeWire 输出</sub>
</p>

| 环境传感器遥测页（10 Hz） | 双摄实时预览页（USB + IMX219） |
| :---: | :---: |
| [![传感器遥测页](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![双摄预览页](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **车载雷达地图页** | **缺陷图墙与巡检报告页（:8003）** |
| [![车载雷达地图页](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![缺陷报告页](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

<sub>上述四页车载截图采集自不同现场调试阶段，分别展示 10 Hz 环境传感遥测、双路视频流、实时激光地图与裂缝标注图墙。</sub>

---

## 06 · 项目完成度与验证矩阵

🟢 **已完成**（有实现、实物与对应验证记录） · 🟡 **实验验证**（有局部实测，完整链路待验收） · 🔵 **已实现待验证**（有源码/硬件接线，缺实机联调证据） · ⚪ **计划中**

| 功能模块 | 工程实现概述 | 当前状态 | 证据与代码入口 |
| :--- | :--- | :--- | :--- |
| **底盘遥控、双轮闭环与遥测** | 18 kHz PWM、异构 4 倍频编码器、50 ms PI 速度环、USART1/USART3 双串口与 600 ms 串口超时 | 🟢 已完成（样机遥控与直线工况；Wi-Fi 失联停车未实现） | [主控固件](firmware/stm32/User/main.c) · [电控实现](docs/电控实现.md) |
| **人工巡检、双摄取证与车载 Web** | 六步流程页、双摄到点抓拍、四页暗色 Kiosk、PipeWire HDMI 语音播报与 sink 自愈 | 🟢 已完成（模拟巷道演示范围） | [流程代码](pi/nav/manual_flow.py) · [车屏控制](pi/nav/screen_ctl.py) · [操作卡](docs/手动巡检-演示操作卡.md) |
| **SQLite 记录与 HTML/PDF 报告** | 10 字段缺陷库、图墙管理、批次/站点去重汇总与无头 Chromium A4 PDF 导出 | 🟢 已完成（现场实测 4 条 / 2 批，1 页 2.5 MB） | [缺陷服务](pi/defect_service.py) · [报告模块](pi/report_page.py) |
| **履带里程计与图形化标定** | 时间戳去重积分、有效轨距 `0.245 m`、Web 五步标定面板与合成遥测单元测试 | 🟢 已完成（2 m 短距直线复核误差 0.8%） | [里程计](pi/wheel_odom.py) · [标定面板](pi/nav/calib_server.py) · [标定卡](docs/里程计标定操作卡.md) |
| **离线中文语音关键词交互** | Vosk 中文小模型、长轮询事件流、PipeWire 播报回声抑制与急停触发 | 🟡 实验验证（95 条离线合成语料 94/95，待补真麦实测） | [语音服务](pi/voice_service.py) |
| **裂缝分割、宽度估计与误报守卫** | TinyU-Net ONNX 95 ms 推理、分块/形态学对比与吊顶结构守卫 | 🟡 实验验证（样图与巷道抓拍，尺度标定与真值集待补） | [视觉指标](docs/evidence/metrics/05-视觉.md) · [演示计划](docs/巷道巡检-演示计划.md) |
| **LD14P 二维建图与坐标闭环** | Docker ROS 2 Cartographer 2 cm 建图、纯定位与点停转正坐标闭环脚本 | 🟡 实验验证（静止位姿 ±1.5 cm 与单次去程 2.94 m） | [建图计划](docs/巷道建图-场景与计划.md) · [闭环脚本](pi/nav/lap4.py) |
| **K210 边缘视觉与避障分支** | CanMV K210 图像采集/模型测试脚本与 STM32 UART4 `avoid.c` 避障逻辑 | 🔵 已实现待验证（当前 `REMOTE_DRIVE=1` 下分支关闭） | [K210 源码](firmware/k210/) · [避障模块](firmware/stm32/User/Modules/avoid.c) |
| **完整自主往返巡检** | 自动任务编排、运动中稳定定位、全自主往返取证与自动回充/归位 | ⚪ 计划中 | [自主导航实施计划](docs/自主导航-点哪跑哪-实施计划.md) |

---

## 07 · 快速验证、部署与目录索引

### 零硬件本地可复现验证

在任意装有 Python 3 的主机上，无需连接小车即可直接复现两项核心验证：

```bash
# 1. 运行合成遥测单元测试，校验轮速采样、时间戳去重与里程积分（预期差值 0.00%）
python3 pi/nav/selftest_calib.py

# 2. 纯标准库复核原始数据（odom_run1.csv / tunnel_1131.pgm / scan_now.csv 与地图元数据）
python3 docs/evidence/metrics/原始数据/复核.py
```

### 现场部署与核心依赖边界

- **树莓派 5 端**：宿主机部署 `pi/` 下各 Python 服务及 `pi/systemd/*.service` 单元；ROS 2 Jazzy 容器内执行 `pi/stack_inner.sh`（建图）或 `pi/nav/localize.sh`（纯定位）。部署前务必确认 5V/5A 独立供电、`XDG_RUNTIME_DIR=/run/user/1000` 环境变量以及 `COUNTS_PER_M=8860` 注入。
- **未随公开仓库分发的外部依赖**：STM32F10x 标准外设库与 Keil/CubeMX 工程文件、第三方 `crack_detect` 权重文件、板级 Cartographer Lua 配置、大体积图像训练集与现场网络凭据。完整部署步骤见 [开发者说明](开发者说明-代码目录.md) · [systemd 部署说明](pi/systemd/README.md) · [硬件与网络说明](docs/硬件与网络.md)。

### 仓库目录结构

| 路径 | 文件构成与主要内容 |
| :--- | :--- |
| [`firmware/stm32/User/`](firmware/stm32/User/) | STM32 主循环、中断及 20+ 驱动模块（电机 PWM、编码器、PID、ADC 传感器、超声波、蜂鸣器、串口、EEPROM、12864、K210 避障） |
| [`firmware/k210/`](firmware/k210/) | CanMV K210 视觉与串口通信实验脚本（`cam_view.py`、`check_model.py`、`k210_ai_json.py`、`pi_ai_recv.py` 等） |
| [`pi/`](pi/) | 树莓派核心常驻服务：`sensor_reader.py`、`cam_stream.py`、`defect_service.py`、`report_page.py`、`voice_service.py`、`wheel_odom.py`、`stack_inner.sh` |
| [`pi/nav/`](pi/nav/) | 导航标定与交互工具链：`calib.py`、`calib_server.py`、`selftest_calib.py`、`localize.sh`、`pose_log.py`、`lap4.py`、`map_to_pgm.py`、`scan_dump.py`、`mapwatch.py`、`manual_flow.py`、`screen_ctl.py`、`mjpeg_relay.py`、`selfcheck.py` |
| [`pi/www/`](pi/www/) | 车载 1024×600 暗色主题四页前端（`sensors.html`、`cams.html`、`defects.html`、`map.html`）与构建脚本 |
| [`pi/systemd/`](pi/systemd/) | 6 个生产环境 systemd 单元副本与排序环/音频/黑屏排障说明 |
| [`docs/evidence/metrics/`](docs/evidence/metrics/) | 六类 84 项指标总表（CSV / XLSX）、6 份分项测评说明、6 份原始数据与 `复核.py` |
| [`docs/`](docs/) · [`assets/`](assets/) | 架构图（SVG）、操作卡、电控/建图/导航/硬件技术文档、现场实拍图、海报、角色设定及矢量图生成脚本 |

---

## 08 · 工程踩坑复盘与后续规划

### 典型现场故障与工程修复复盘

| 现场现象 | 定位根因 | 已落地的工程修复 |
| :--- | :--- | :--- |
| **里程虚高 100× / 2×** | 固件 `VL/VR` 已是 `counts/s` 却被脚本再乘 100；20 Hz 轮询 10 Hz 遥测导致同一帧重复积分 | 统一采用 `counts/s` 口径，[`wheel_odom.py`](pi/wheel_odom.py) 与 [`calib.py`](pi/nav/calib.py) 改为按遥测 `ts` 去重积分并配套合成自测 |
| **履带原地转向航向严重偏小** | 履带接地刮擦使实际等效轮距远大于机械几何间距（0.185 m） | 原地转圈反推**有效轨距 0.245 m**，导航改为点停 + 原地转正 + 分段直行 |
| **长直巷道建图轨迹飞出千米** | `max_range=6.0 m` 在长直墙 + 玻璃反射环境下产生错误扫描匹配 | 匹配量程收紧至 **3.0 m**、分辨率设为 **0.02 m**，保留端墙约束后建图收敛 |
| **纯定位报 topic 已被占用** | Cartographer `-load_frozen_state true` 后再调 `/start_trajectory` 触发冲突 | [`localize.sh`](pi/nav/localize.sh) 改为 `-load_frozen_state false` 直接续用已有轨迹 |
| **开机黑屏 / 多个服务静默不启动** | `After=graphical.target` 与 `WantedBy=multi-user.target` 形成 systemd 排序环，且幽灵 `HDMI-2` 撑乱分辨率 | 拆环改为 `After=multi-user.target` / `lightdm`、内核 cmdline 锁 `1024x600@60` 并关闭 `HDMI-2` |
| **HDMI 播报无声 / 雷达 USB 重枚举** | RP1 ALSA `aplay` 不认 IEC958、systemd 缺 `XDG_RUNTIME_DIR`；5V 欠压致 CH9102 反复重枚举 | 播报改走 PipeWire `pw-play` + 自动 `hdmi-audio-fix.sh` 自愈；udev 按序列号锁定雷达并要求 5V/5A 独立供电 |

### 已知局限与后续规划

- **已知代码与实验局限**：
  - 短程闭环脚本 [`lap4.py`](pi/nav/lap4.py) 中 `pose()` 未检查位姿日志时间戳新鲜度，且 `goto()` 大偏航分支引用了未定义变量 `spd`，完整路线复验前需先修补这两条分支。
  - 多服务满载并发（双摄 + 推理 + PDF + ROS 2 + 遥控）下的 CPU/内存峰值、端到端串口延迟/丢包率与整机续航尚缺联合压力测试。
  - 缺陷识别 `mm/px` 尺度（当前界面标称 `0.28 mm/px`）尚未按实拍标靶标定，且缺真实裂缝标注真值集计算 P/R/F1。

| 阶段 | 拟推进工作与验收方式 |
| :--- | :--- |
| **短期** | 统一底盘、ROS 里程与报告服务的 `COUNTS_PER_M=8860` 部署配置；修复 `lap4.py` 位姿时效校验与 `spd` 分支；补测串口延迟/丢包、双机位尺度标定与 5V/5A 满载供电稳定性（`throttled=0x0`）。 |
| **中期** | 引入带时间戳新鲜度校验的 TF 位姿闭环，完成 5–10 m 重复往返定位误差评测，闭环稳定后接入自动到点双摄取证。 |
| **长期** | 探索轮速 + IMU + 2D LiDAR 融合以抑制长直巷道退化与车身俯仰，在纯二维基线上定量对比动态误差与边缘计算资源占用。 |

---

## 09 · 项目海报、角色设定与归档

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
<summary>展开其他归档图纸与技术文档索引</summary>

- **图纸与历史记录**：[系统分层架构图（已修正排版）](docs/img/arch.svg) · [另一轮巷道建图](docs/img/map-demo2.png) · [双摄调试预览](docs/img/screen-cams.png) · [历史缺陷图墙](docs/img/screen-defects.png)
- **项目设计文档**：[开发者说明](开发者说明-代码目录.md) · [巡检车电控实现](docs/电控实现.md) · [硬件与网络说明](docs/硬件与网络.md) · [手动巡检演示操作卡](docs/手动巡检-演示操作卡.md) · [里程计标定操作卡](docs/里程计标定操作卡.md) · [巷道建图场景与计划](docs/巷道建图-场景与计划.md) · [自主导航实施计划](docs/自主导航-点哪跑哪-实施计划.md) · [巷道巡检演示计划](docs/巷道巡检-演示计划.md) · [决策记录](docs/决策记录.md)

</details>

> **仓库范围与致谢**：本仓库仅收录可公开的自研源码、配置、前端页面与测评证据，未提供统一开源许可证，第三方库、模型与工具按各自授权使用。感谢 ROS 2、Cartographer、OpenCV、Picamera2 与 Vosk 项目提供建图、视觉及离线语音基础组件。
