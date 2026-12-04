<div align="center">
  <h1>轮曲 · 井巷巡航系统</h1>
  <p><strong>面向模拟井巷的移动巡检与视觉取证机器人</strong></p>
  <p>
    <img alt="MCU · STM32F103" src="https://img.shields.io/badge/MCU-STM32F103-2563A8?style=flat-square">
    <img alt="Edge · Raspberry Pi 5" src="https://img.shields.io/badge/Edge-Raspberry%20Pi%205-C51A4A?style=flat-square">
    <img alt="Language · Python" src="https://img.shields.io/badge/Language-Python-3776AB?style=flat-square">
    <img alt="Middleware · ROS 2" src="https://img.shields.io/badge/Middleware-ROS%202-22314E?style=flat-square">
    <br>
    <img alt="Vision · OpenCV" src="https://img.shields.io/badge/Vision-OpenCV-5C3EE8?style=flat-square">
    <img alt="Database · SQLite" src="https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square">
    <img alt="LiDAR · LD14P" src="https://img.shields.io/badge/LiDAR-LD14P-8A5CF6?style=flat-square">
    <img alt="Interface · Web Kiosk" src="https://img.shields.io/badge/Interface-Web%20Kiosk-438A65?style=flat-square">
  </p>
  <p>
    <a href="#系统架构">系统架构</a> · <a href="#项目完成度与验证状态">完成度</a> · <a href="#编译烧录与部署">部署说明</a> · <a href="#工程难点与解决方案">工程复盘</a> · <a href="#未来发展与研究展望">未来展望</a>
  </p>
</div>

---

项目以 STM32F103 与 Raspberry Pi 5 为核心。缩比样机支持人工遥控、到点双摄取证和巡检报告生成，二维激光建图、地图定位与短程闭环分别验证。完整自主巡检仍在规划和分段验证阶段。 徽章用于标识项目涉及的技术，验证状态见正文。

<p align="center">
  <a href="docs/img/robot-prototype.jpg"><img src="docs/img/robot-prototype.jpg" width="580" alt="模拟巷道中的履带样机，装有雷达、双摄和车载屏"></a>
</p>

## 核心技术亮点

- STM32 主循环的轮速 PI 更新门槛为 50 ms，处理待处理 USART1 行时会重置 PI 计时。当前来源为串口（`s_src == 1`）、至少一侧轮速目标非零，且 `now - s_rd_last` 超过 600 ms 时清零两个目标。`$P`、`$M`、`$B` 和 `$C` 都会刷新时间戳。手机 Wi‑Fi 断链后若仍为当前来源（`s_src == 2`），固件保留上一轮速目标。
- 顶板 CSI 相机和侧壁 USB 相机分别取图，缺陷服务将检测结果和证据图路径关联到一条 SQLite 记录。
- ROS 2 容器处理扫描、里程和地图。车载 Chromium 读取地图和巡检服务，现场可独立切换页面。

## 系统架构

```mermaid
flowchart TB
    handset["操作员手机遥控"]
    wifi["Wi-Fi 遥控模块"]
    env["热敏、光敏、MQ-2"]
    sonar["超声波"]
    enc["左右履带编码器"]
    tracks["左右履带电机"]
    k210["K210 摄像头与视觉实验"]
    topcam["顶板 IMX219"]
    sidecam["侧壁 USB 相机"]
    lidar["LD14P 激光雷达"]
    screen["车载 HDMI 屏和扬声器"]

    subgraph chassis["STM32F103RCT6 底盘"]
        serial["USART1 命令解析与遥测<br/>$C / $P / $M / $B 刷新 s_rd_last"]
        pi_target["串口来源 · s_src = 1<br/>非零目标且 now - s_rd_last 超过 600 ms 时清零"]
        wifi_target["手机遥控 · s_src = 2<br/>仍是当前来源时，失联保持上一目标"]
        drive["双轮前馈 / PI<br/>主循环更新门槛 50 ms"]
        motor["板载电机驱动"]
        guard["K210 避障分支<br/>当前远程驱动配置关闭"]
    end

    subgraph pi["Raspberry Pi 5"]
        uart["sensor_reader · HTTP :8002"]
        capture["相机服务 · 顶板抓拍 / 侧壁 MJPEG"]
        defect["defect_service · OpenCV 图像处理<br/>外部 crack_detect 与模型"]
        db[("SQLite 缺陷记录<br/>图像另存文件")]
        report["HTML 报告 / Chromium A4 PDF"]
        flow["人工停车取证 Web 流程与播报"]
        kiosk["Chromium kiosk · 视频 / 遥测 / 地图 / 报告"]
        subgraph ros["ROS 2 Jazzy 容器"]
            scan["LD14P 驱动"]
            odom["wheel_odom"]
            slam["Cartographer · 二维建图"]
            locate["载入地图 · 定位实验"]
            lap["位姿日志与短距离闭环脚本"]
        end
        auto["完整自主巡检<br/>路线、到点取证、回程"]
    end

    handset -->|Wi-Fi| wifi
    wifi -->|USART3 9600 · FF 帧| wifi_target
    env -->|ADC| serial
    sonar <-->|GPIO TRIG / ECHO| serial
    enc -->|左 TIM3 正交 / 右 EXTI| drive
    serial -->|处理待处理行 · 置来源为 1| pi_target
    serial -->|每行重置 PI 计时与编码器基准| drive
    pi_target -->|左右轮目标| drive
    wifi_target -->|左右轮目标| drive
    drive -->|轮速 counts/s| serial
    drive -->|PWM 与方向| motor
    motor -->|电机功率| tracks
    tracks -->|轴转动| enc
    k210 -.->|UART4 115200 · AV 帧| guard
    guard -.->|独立构建条件| drive
    uart -->|USART1 115200 · CH340 或 GPIO UART| serial
    serial -->|USART1 115200 · 遥测帧| uart
    topcam -->|MIPI CSI-2| capture
    sidecam -->|USB V4L2| capture
    flow -->|HTTP /capture| defect
    defect <-->|HTTP /snap_full 或 MJPEG| capture
    defect -->|结构化字段与图像路径| db
    db -->|SQLite 查询| report
    report -->|HTTP /report 与 /report.pdf| kiosk
    capture -->|HTTP MJPEG| kiosk
    uart -->|HTTP /data| kiosk
    kiosk <-->|HTTP 操作与状态| flow
    kiosk -->|HDMI| screen
    flow -->|PipeWire / HDMI 音频| screen
    lidar -->|UART 经 USB 转接| scan
    scan -->|ROS 2 /scan| slam
    scan -->|ROS 2 /scan| locate
    uart -->|HTTP /data · VL / VR| odom
    odom -->|ROS 2 /odom · 由配置启用| slam
    slam -->|ROS 2 /map 经 rosbridge WebSocket| kiosk
    slam -->|pbstream 存档| locate
    locate -->|ROS 2 TF 与位姿日志| lap
    lap -->|HTTP /cmd| uart
    locate -.->|拟用地图位姿| auto

    class k210,slam,locate,lap,defect experiment
    class guard pending
    class auto planned
    classDef experiment stroke:#b17700,stroke-width:2px,stroke-dasharray:5 3
    classDef pending stroke:#1d75bd,stroke-width:2px,stroke-dasharray:2 2
    classDef planned stroke:#777,stroke-width:2px,stroke-dasharray:8 4
```

**图例**　普通实线框表示在所述范围内有实物及验证记录。琥珀色短虚线框表示实验验证，蓝色点线框表示已实现待验证，灰色长虚线框表示计划中。虚线箭头表示条件启用、外部依赖或规划中的连线，具体条件见连线标签。

## 硬件组成

| 部件 | 接入与用途 |
| --- | --- |
| STM32F103RCT6、履带及两路编码器 | 差速驱动。左 TIM3 正交、右 EXTI 双边沿。热敏、光敏、MQ-2 经 ADC 输入，超声使用 TRIG/ECHO。 |
| Raspberry Pi 5 | 宿主机承载串口、双摄、Web 和报告服务，ROS 2 Jazzy 容器处理雷达。调试使用 CH340，也有 GPIO UART 直连记录，两种接法择一。 |
| IMX219、USB 摄像头、LD14P | 分别观察顶板、侧壁和周边二维轮廓。 |
| K210、Wi-Fi 模块、HDMI 屏 | 分别用于独立视觉实验、人工遥控和现场查看。 |

[硬件与接线](docs/硬件与网络.md) · [电控实现](docs/电控实现.md)

## 软件架构与核心模块

- **底盘控制与遥测。** `$C` 和遥测中的 `VL/VR` 都使用 counts/s。`$C` 写入轮速目标，`$C`、`$P`、`$M`、`$B` 都刷新 `s_rd_last`，Wi‑Fi 帧也刷新同一时间戳。主循环先处理 Wi‑Fi 帧，再处理 `g_rd_ready` 标记的 USART1 待处理行。处理该行后将 `s_src` 置为 1，并重置 PI 计时与编码器计数基准；即使解析器未识别命令，仍会切换来源和重置基准。超时分支只在 `s_src == 1`、至少一侧目标非零且 `(u32)(now - s_rd_last) > 600` 时清零两个目标。停发 `$C` 后，其他刷新时间戳的命令仍可推迟超时。Wi‑Fi 帧将来源设为 `s_src == 2`；断链后若它仍是当前来源，固件会保留上一目标。PI 在主循环内以 `now - t_pi >= 50` 为更新门槛。固件保留 K210 驱动分支，当前 `REMOTE_DRIVE=1` 使 UART4 避障帧处理分支失效。[主循环](firmware/stm32/User/main.c) · [串口服务](pi/sensor_reader.py)
- **建图与定位。** `stack_inner.sh` 启动雷达、轮速里程计、Cartographer、栅格节点与 rosbridge。定位脚本另载入 `pbstream`，短程闭环读取位姿日志经 HTTP 向底盘发送轮速。是否订阅里程计取决于现场 Lua 配置。[建图入口](pi/stack_inner.sh) · [定位入口](pi/nav/localize.sh) · [闭环脚本](pi/nav/lap4.py)
- **取证与报告。** 顶板从 `/snap_full` 取图，侧壁从独立服务的 MJPEG 流取帧。OpenCV 负责图像处理和标注，`crack_detect` 提供推理与分析。数据库保存检测字段和图像路径，`/report.pdf` 由无头 Chromium 打印报告。[缺陷服务](pi/defect_service.py) · [报告模块](pi/report_page.py)
- **现场操作。** 遥控到点、停车后在网页触发两路拍照并听取播报，再打开报告。车载屏提供遥测、视频、地图与缺陷页。[操作卡](docs/手动巡检-演示操作卡.md) · [巡检流程代码](pi/nav/manual_flow.py)

## 核心性能指标与实验验证

2026-12-04 证据快照。下表按测试对象列出设定值、观测值与计算结果。完整测试条件与原始文件见[指标归档](docs/evidence/metrics/README.md)。

| 模块与测试条件 | 设计或参照 | 已实测与推算 | 验证边界 |
| --- | --- | --- | --- |
| [底盘运动控制](docs/evidence/metrics/01-轮速控制.md) · 架空前进 8 s | 目标 1500 counts/s；主循环以 50 ms 为 PI 更新门槛 | 左右轮累计 12018、12019 counts，推算实际均速 **1502.31 counts/s**，单次稳态误差 **0.15%** | 速度按实际 dt 换算，dt 超过 400 ms 时本次测速置零。1000–4300 counts/s 全速域误差 ≤3% 为历史实测汇总，缺逐档原始表 |
| [里程计与标定](docs/evidence/metrics/02-里程标定.md) · 单次直线 | 现场标定 **8860 counts/m**；卷尺 **2.03 m** | 里程计 **2.047 m**，多计 1.7 cm，推算误差约 **0.8%** | 5 m、10 m 往返未测；报告服务实际标定值待确认 |
| [通信性能](docs/evidence/metrics/03-通信.md) · USART1，115200 bps，8N1 | 遥测周期 100 ms，即 10 Hz | 整理表记为已实测：5 s 窗口 **9.8 Hz**，最大帧间隔 **100 ms**；未附该次串口逐帧记录 | 端到端延迟、丢包率未测。600 ms 是有条件的停车设计阈值，见下文 |
| [SLAM 建图与定位](docs/evidence/metrics/04-建图.md) · 冻结栅格 | 369 × 228 px，分辨率 **0.02 m/px** | 推算地图 **7.38 × 4.56 m**；按地图像素量得壁中心距 **0.61 m**、净宽 **0.52 m**。静止约 30 s 的 4 次位姿变化 **±1.5 cm / ±0.6°** | **32 s** 按规划路长 2.56 m 和速度 0.08 m/s 推算；建图墙钟时间、运动定位误差未测 |
| [视觉检测](docs/evidence/metrics/05-视觉.md) · Pi 抓拍与实时流 | 8003 抓拍；8007 USB 侧视 1280 × 720 | 单张推理 **95 ms**；一次拍照、检测、入库 **684 ms**；另一条 8003 capture **1242 ms**。8007 实时处理 **10 FPS** | 三个耗时来自不同计时范围或记录，单次 capture P50/P95 未测 |
| [自动报告与数据取证](docs/evidence/metrics/06-报告.md) · 两站、双机位 | 4 条记录、2 批次 | **4/4** 条具备原图及标注图；历史 PDF 样例 **1 页、2.5 MB**，生成耗时记录 **2–8 s** | 批次 `duration_s` 为最晚与最早记录的时间差，单次处理耗时未入库 |

**识别效果。** 同图 2.2 px 细缝样例中，原生分块检出 4/4，整图缩至 320 后检出 2/4。顶板同场景加入结构过滤后，误报从 8–11 条/帧降至 ≤2 条/帧。Dice **0.898** 来自合成数据测试；真实裂缝标注集的 Precision、Recall、F1 待补测。

**停车触发条件。** 当前来源为 Pi（`s_src == 1`）、至少一轮目标非零且距上次刷新严格超过 600 ms 时，固件才清零目标。除 `$C` 外，`$P`、`$M`、`$B` 等也会刷新计时；串口待处理行可切换来源并重置 PI 计时。手机 Wi-Fi 仍为当前来源时会保留上一目标。断链至实际停车的时间未测。[STM32 主循环](firmware/stm32/User/main.c)

**报告里程。** 现场部署参数待确认。报告服务按进程环境中的 `COUNTS_PER_M` 积分，默认 **5000 counts/m**。现场应读取 8003 的 `/health` 并与 **8860 counts/m** 核对。ROS 标定文件和历史报告记录需分别核查。[标定链路核查](docs/evidence/metrics/README.md)

## 项目完成度与验证状态

- 🟢 **已完成**：有实现、实物证据和对应验证记录。
- 🟡 **实验验证**：有局部实验记录，完整链路尚待验收。仿真和主机测试单独标明。
- 🔵 **已实现待验证**：有代码或硬件设计，实机或目标版本的验证证据不足。
- ⚪ **计划中**：处于方案或功能尚未落地阶段。

| 功能模块 | 实现情况 | 验证状态 | 证据 |
| --- | --- | --- | --- |
| 底盘遥控、双轮闭环与遥测 | 已实现 PWM、方向、编码器反馈和串口桥。`s_src == 1`、目标非零且距 `s_rd_last` 超过 600 ms 时清零；`$C`、`$P`、`$M`、`$B` 都刷新时间戳。Wi‑Fi 失联且仍为当前来源时保持上一目标 | 🟢 已完成（样机遥控与直线工况，Wi‑Fi 失联停车未实现） | [固件](firmware/stm32/User/main.c) · [样机与现场记录](docs/电控实现.md) |
| 人工巡检、双摄取证与车载 Web | 已实现到点停车抓拍、看板与记录回看 | 🟢 已完成（模拟巷道演示范围） | [流程源码](pi/nav/manual_flow.py) · [操作与现场记录](docs/手动巡检-演示操作卡.md) · [车载截图](docs/img/hdmi-cameras.png) |
| 裂缝推理与宽度估计 | 已接入外部检测器，提供标注和宽度估计 | 🟡 实验验证（样图和巷道抓拍，宽度比例与泛化待验证） | [调用源码](pi/defect_service.py) · [检测记录](docs/巷道巡检-演示计划.md) |
| SQLite 记录、HTML 与 PDF 报告 | 已实现图墙、批次/时间查询与 A4 导出 | 🟢 已完成（Pi 现场报告记录为 4 条、2 批） | [报告源码](pi/report_page.py) · [报告验证记录](docs/巷道巡检-演示计划.md) · [报告页](docs/img/hdmi-defects.png) |
| 履带里程计与现场标定 | 已实现时间戳去重和差速轮速积分 | 🟢 已完成（短距离直线标定与复核） | [里程计](pi/wheel_odom.py) · [实测参数](docs/电控实现.md) |
| LD14P 二维建图 | 已运行栅格输出及车屏展示 | 🟡 实验验证（模拟巷道建图） | [建图记录](docs/巷道建图-场景与计划.md) · [地图存档](docs/img/map-1128.png) |
| 地图定位与坐标闭环 | 位置日志及单段控制脚本可用 | 🟡 实验验证（静止位姿与一次去程） | [定位和导航试验](docs/自主导航-点哪跑哪-实施计划.md) · [闭环脚本](pi/nav/lap4.py) |
| K210 视觉与底盘避障接入 | 保留视觉实验和 UART4 控制分支 | 🔵 已实现待验证（当前固件分支关闭，缺整车避障联调证据） | [K210 源码](firmware/k210/) · [编译开关和接线](docs/电控实现.md) |
| 完整自主巡检 | 分段实验已有，自动任务编排、取证及稳定往返待落地 | ⚪ 计划中 | [自主导航实施计划](docs/自主导航-点哪跑哪-实施计划.md) |

## 其他现场观测与标定依据

| 指标 | 参数或观测 | 口径 |
| --- | --- | --- |
| 里程标定值 | 8860 counts/m，有效轨距 0.245 m，左右符号均为 +1 | 66.5 cm 和 203 cm 两次换算相差约 0.6%；轴间几何间距约 0.185 m |
| 代码回退值 | `wheel_odom.py` 为 5000 counts/m 和 0.16 m；`defect_service.py` 的里程另默认 5000 counts/m | ROS 容器读取 `/ws/odom_env.sh`，报告服务需单独核对环境变量；`VL/VR` 已是 counts/s |
| 单次直线复核 | 卷尺 2.03 m，里程计 2.047 m，差约 0.8% | 单次现场复核 |
| 地图定位与去程 | 约 30 秒内 4 次静止位姿变化约 ±1.5 cm / ±0.6°；一次去程约 2.94 m | 分开的局部实验，动态精度与完整往返待验收 |
| 抓拍处理 | 侧壁约 1.3 s、顶板约 4.5 s | 两次单图观测，宽度值仍依赖现场比例标定 |

[标定操作卡](docs/里程计标定操作卡.md) · [里程计默认值](pi/wheel_odom.py) · [报告里程默认值](pi/defect_service.py) · [验证记录](docs/电控实现.md)

## 编译、烧录与部署

**合成遥测自测。** 在仓库根目录运行合成遥测自检，用已知轮速检查采样、去重和积分：

```bash
python3 pi/nav/selftest_calib.py
```

本轮在主机运行此脚本，合成轮速积分与期望值一致，脚本报告 0.00% 差值。该结果对应合成输入。

**现场部署。** 树莓派宿主机运行串口、相机、缺陷报告、巡检和车屏服务；ROS 2 Jazzy 容器运行雷达驱动与 Cartographer。双摄抓拍、音频和电机控制需要现场设备。STM32 编译需要 STM32F10x 库和独立 IDE 工程；完整裂缝取证需要现场 `crack_detect` 模块及模型文件。Cartographer 的板级 Lua 和雷达驱动也需按现场环境准备。部署时先核对供电、串口、传感器方向与标定值，再按[手动巡检操作卡](docs/手动巡检-演示操作卡.md)演示。

[开发者说明](开发者说明-代码目录.md) · [systemd 部署说明](pi/systemd/README.md) · [硬件与网络说明](docs/硬件与网络.md)

## 项目目录

| 路径 | 主要内容 |
| :--- | :--- |
| [`firmware/stm32/User/`](firmware/stm32/User/) | STM32 主循环与电机、编码器、串口、超声等驱动源码 |
| [`firmware/k210/`](firmware/k210/) | K210 摄像头、KPU 和串口通信实验 |
| [`pi/sensor_reader.py`](pi/sensor_reader.py) | STM32 遥测和控制桥接，默认提供 `:8002/data` 等接口 |
| [`pi/nav/`](pi/nav/) · [`pi/wheel_odom.py`](pi/wheel_odom.py) | 标定、地图导出、定位启动、轮速里程计及短距离闭环实验 |
| [`pi/cam_stream.py`](pi/cam_stream.py) · [`pi/nav/mjpeg_relay.py`](pi/nav/mjpeg_relay.py) | 顶板与侧壁相机预览、转发和抓拍 |
| [`pi/defect_service.py`](pi/defect_service.py) · [`pi/report_page.py`](pi/report_page.py) | 缺陷记录、图墙、批次查询、HTML/PDF 报告 |
| [`pi/nav/manual_flow.py`](pi/nav/manual_flow.py) · [`pi/voice_service.py`](pi/voice_service.py) | 手动巡检流程页和语音命令服务 |
| [`pi/www/`](pi/www/) · [`pi/systemd/`](pi/systemd/) | HDMI 页面与部署示例 |
| [`docs/`](docs/) · [`assets/`](assets/) | 操作卡、技术记录、架构图和现场画面 |

## 设计思路与技术选型

- **控制与应用按周期分工。** STM32 主循环按 50 ms 更新门槛执行轮速 PI，USART1 待处理行会重置其计时与编码器基准。串口来源下的 600 ms 超时以共享时间戳 `s_rd_last` 为基准。Pi 5 宿主机负责相机、SQLite、Web 与 PDF，ROS 2 Jazzy 容器负责雷达。轮速计算在底盘侧执行，节拍受 STM32 主循环负载和命令处理影响。现场硬件选型时的替代器件、成本和功耗对比，待作者补充。[电控实现](docs/电控实现.md) · [部署入口](pi/stack_inner.sh)
- **用二维雷达解决平面地图任务。** 模拟巷道的主要地图约束来自墙线和端墙，Cartographer 管理扫描匹配和地图，履带编码器提供独立的短时运动参考。导航计划选择轻量路径控制方案，依据是演示路线范围和 Pi 的资源预算，完整路线控制器仍属后续工作。[场景与参数](docs/巷道建图-场景与计划.md) · [自主导航计划](docs/自主导航-点哪跑哪-实施计划.md)
- **将取证与实时预览分开。** 操作员停车后独立触发两视角取图，识别链保留原图、标注和对应记录。这个设计使复核能回到具体图像，同时允许低带宽 MJPEG 预览独立刷新。[相机服务](pi/cam_stream.py) · [缺陷服务](pi/defect_service.py)

## 工程难点与解决方案

<details>
<summary>展开里程口径、定位启动、裂缝取证和供电复盘</summary>

| 现象或约束 | 工程处理与验证边界 |
| --- | --- |
| 里程重复积分与单位不一致 | 现场记录发现轮速已经是 counts/s，历史脚本再乘 100 会放大里程；轮询频率高于遥测更新时还会重复积分。新版积分按遥测时间戳去重，分别做合成信号检查和卷尺复核。 [标定操作卡](docs/里程计标定操作卡.md) · [里程计](pi/wheel_odom.py) |
| 旋转打滑与扫描约束弱 | 转圈反推约 0.245 m 的有效轨距，几何间距约 0.185 m。建图记录选择约 3 m 的量程使端墙仍可见，并保留地图基线；该设置需要按场景复核。 [电控实现](docs/电控实现.md) · [建图记录](docs/巷道建图-场景与计划.md) |
| 定位启动步骤存在版本差异 | 计划文档描述冻结地图后新建轨迹；公开脚本注释记录该做法遇到 topic 占用，脚本改为加载存档并继续已有轨迹（`load_frozen_state=false`）。两种步骤需要绑定配置与地图记录。 [导航计划](docs/自主导航-点哪跑哪-实施计划.md) · [定位脚本](pi/nav/localize.sh) |
| 同一场景的裂缝标注受尺度和处理方式影响 | 实验文档有分块推理的样图对照，公开 `capture()` 仍对整幅灰度图缩放后调用外部推理。源码通过距离和视场估计 mm/px，双机位应分别用目标尺寸验证。 [实验记录](docs/巷道巡检-演示计划.md) · [入库与检测代码](pi/defect_service.py) |
| Pi 欠压导致雷达 USB 重枚举 | 硬件记录观察到欠压后端口重枚举、扫描断流和位姿异常。部署记录强调供电和按设备身份绑定；整机实际电流、连续运行与复位恢复待实测。 [硬件与网络记录](docs/硬件与网络.md) |

</details>

## 项目反思与技术局限

- **定位误差具有运动和场景依赖。** 平行墙、玻璃、车身俯仰和履带打滑影响扫描约束；静止位姿波动与单次直行距离不足以给出动态定位置信区间。短程脚本的 `pose()` 从日志末行读坐标，未检查该行时间戳；`goto()` 偏航较大时还会引用未定义的 `spd`。完整路线复验前需先覆盖这两条控制分支。[场景记录](docs/巷道建图-场景与计划.md) · [闭环脚本](pi/nav/lap4.py)
- **实时性、供电与通信需联合测量。** 目前有单图时延与串口超时设定，缺相机、推理、PDF、ROS 2 和无线遥控同时运行下的 CPU/内存峰值、端到端时延、掉线和续航统计。宿主机与容器的现场部署值也应与代码默认值一同归档。[部署说明](pi/systemd/README.md) · [硬件记录](docs/硬件与网络.md)
- **识别数据限于原型演示。** 样图、固定距离和经验视场难覆盖不同表面纹理、视角、光照及真实裂纹宽度。外部模型、ROS 配置和标定数据影响复现，当前缺按版本打包的完整部署清单。[缺陷源码](pi/defect_service.py) · [开发者说明](开发者说明-代码目录.md)

## 未来发展与研究展望

| 时间范围 | 拟开展工作与验证方式 |
| --- | --- |
| 短期 | 将底盘、里程与报告统一到同一份部署标定，补采两视角基准图和已知尺度样本；做串口断流、供电欠压与定位日志停更的联调，记录停车响应。 |
| 中期 | 在现有 ROS 2 TF 链上引入时间戳与位姿新鲜度检查，记录同一段路线的雷达、轮速及参考位姿，对比不同地面和滑移下的重复往返。闭环稳定后再接自动到点取证。 |
| 长期 | 研究轮速、IMU 与 LiDAR 融合对长直巷道退化和俯仰的改善，先建立纯二维 SLAM 基线，再按动态位姿误差、恢复时间和 Pi 资源占用比较。任务规划可探索带人工接管的具身巡检编排。 |

## 项目经验与技术收获

可复用的工程做法是把 MCU 指令单位、服务时间戳、TF 责任方和现场标定值写入各段接口，并分别保存仿真输入与实测参考。现场反复出现的误差首先和部署版本、传感器时序一起核对，再分析算法参数。[标定操作卡](docs/里程计标定操作卡.md) · [电控记录](docs/电控实现.md)

<details>
<summary>原系统架构、地图与现场证据</summary>

[原系统架构图](docs/img/arch.svg) · [原模块数据流](docs/img/program-data-flow-desktop.png) · [地图实时画面](docs/img/map-live.png) · [另一轮巷道建图](docs/img/map-demo2.png) · [标注路线](docs/img/tunnel_1131-annotated.webp) · [里程复核图](docs/img/metrics.svg)

</details>

## 许可证与致谢

仓库根目录未提供统一许可证，第三方库、模型与工具按各自授权使用。感谢 ROS 2、Cartographer、OpenCV 和 Picamera2 项目提供建图及视觉组件。

<details>
<summary>现场截图、项目海报与角色设定</summary>

| 传感器遥测 | 双摄预览 |
| --- | --- |
| [![传感器页](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![双摄页](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **雷达地图** | **缺陷报告** |
| [![雷达地图](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![缺陷报告](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

车载截图来自不同调试阶段。[项目海报预览](docs/img/project-poster-preview.jpg)

[![巡巡角色总览](docs/img/xunxun-sheet-01.webp)](docs/img/xunxun-sheet-01.webp)

| 表情与动作 | 任务与装备 | Q 版与图标 |
| --- | --- | --- |
| [![巡巡表情与动作](docs/img/xunxun-sheet-02.webp)](docs/img/xunxun-sheet-02.webp) | [![巡巡任务与装备](docs/img/xunxun-sheet-03.webp)](docs/img/xunxun-sheet-03.webp) | [![巡巡 Q 版与图标](docs/img/xunxun-sheet-04.webp)](docs/img/xunxun-sheet-04.webp) |

</details>
