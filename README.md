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
    <a href="#系统架构">系统架构</a> · <a href="#核心性能指标与实验验证">核心指标</a> · <a href="#现场演示与车载界面">车载界面</a> · <a href="#项目完成度与验证状态">完成度</a> · <a href="#编译烧录与部署">部署说明</a> · <a href="#工程复盘与局限">工程复盘</a>
  </p>
</div>

---

项目以 **STM32F103** 与 **Raspberry Pi 5** 为核心构建缩比履带样机。现场演示采用**人工遥控 + 到点双摄取证 + 巡检报告生成**；二维激光建图、地图纯定位与短程坐标闭环作为独立实验项分别验证，完整自主往返巡检仍在分段验证阶段。

<p align="center">
  <a href="docs/img/robot-prototype.jpg"><img src="docs/img/robot-prototype.jpg" width="580" alt="模拟巷道中的履带样机，装有雷达、双摄和车载屏"></a><br>
  <sub>模拟巷道中的履带样机实拍（装有 LD14P 激光雷达、双摄像头与车载 HDMI 屏）</sub>
</p>

## 核心特点

- **双主控周期解耦**：STM32F103 负责双轮编码器测速、PI 速度闭环与环境传感器遥测；Raspberry Pi 5 宿主机承载双摄取证、SQLite 入库、PDF 报告与 Web 交互，ROS 2 Jazzy 容器独立处理激光扫描与建图定位。
- **预览与取证分离**：顶板 CSI（IMX219）与侧壁 USB 相机分别提供低延迟 MJPEG 预览与到点抓拍；拍照触发后执行裂缝识别并关联原图、标注图与里程记录入库，不拖慢实时预览链路。
- **可独立验证的分层架构**：里程计时间戳去重、履带有效轨距标定、Cartographer 2 cm 建图定位与车载屏多页 Kiosk 均拆分为独立服务，支持单模块复现与排障。

## 系统架构

![轮曲井巷巡航系统系统架构图](docs/architecture/system-overview.svg)

<sub>阅读说明：节点标签标明模块状态；实线表示已有实现链路，琥珀色虚线表示实验或条件链路，灰色点线表示规划方向。细节与验收边界见「项目完成度与验证状态」。</sub>

### 硬件与核心模块

| 子系统 | 硬件 / 运行环境 | 核心职责与源码入口 |
| --- | --- | --- |
| **底盘控制与遥测** | STM32F103RCT6、履带双编码器（左 TIM3 正交 / 右 EXTI 双边沿）、温/光/MQ-2/超声 | 50 ms 更新门槛的轮速 PI 闭环、10 Hz 遥测与双向串口协议（CH340 或 GPIO UART 择一）。[主循环](firmware/stm32/User/main.c) · [串口服务](pi/sensor_reader.py) · [电控实现](docs/电控实现.md) |
| **建图与定位** | Raspberry Pi 5（ROS 2 Jazzy 容器）+ LD14P 激光雷达 | 轮速里程计时间戳去重积分、Cartographer 2 cm 栅格建图、纯定位与短程坐标闭环脚本。[建图入口](pi/stack_inner.sh) · [里程计](pi/wheel_odom.py) · [定位脚本](pi/nav/localize.sh) · [闭环脚本](pi/nav/lap4.py) |
| **双摄取证与报告** | IMX219（顶板）+ USB 相机（侧壁）、SQLite、OpenCV | 顶板 `/snap_full` 全幅抓拍与侧壁流取帧、裂缝标注与宽度估计、图墙与无头 Chromium A4 PDF 导出。[相机服务](pi/cam_stream.py) · [缺陷服务](pi/defect_service.py) · [报告模块](pi/report_page.py) |
| **现场交互与扩展** | 车载 HDMI 屏（Web Kiosk）、Wi-Fi 模块、K210（独立实验） | 六步手动巡检流程页、HDMI 语音播报与四页状态看板；固件保留 K210 UART4 避障分支（当前 `REMOTE_DRIVE=1` 关闭）。[巡检流程](pi/nav/manual_flow.py) · [语音服务](pi/voice_service.py) · [硬件与接线](docs/硬件与网络.md) |

## 核心性能指标与实验验证

2026-12-04 证据快照。下表合并了六类模块设定值、实测/推算结果与现场标定口径，完整数据与原始文件见 [指标证据归档](docs/evidence/metrics/README.md) · [CSV 总表](docs/evidence/metrics/指标数据总表.csv) · [复核脚本](docs/evidence/metrics/原始数据/复核.py)。

| 模块与测试条件 | 设定 / 基准 | 已实测与推算 | 口径与验证边界 |
| --- | --- | --- | --- |
| [底盘运动控制](docs/evidence/metrics/01-轮速控制.md) · 架空前进 8 s | 目标 1500 counts/s；PI 更新门槛 50 ms | 左右轮累计 12018 / 12019 counts，均速 **1502.31 counts/s**，单次误差 **0.15%**；1000–4300 全速域误差 **≤3%** | 按实际 `dt` 测速（`dt > 400 ms` 置零）；全速域 ≤3% 为历史汇总，缺逐档原始表 |
| [里程计与标定](docs/evidence/metrics/02-里程标定.md) · 短距直线 | 标定 **8860 counts/m**、有效轨距 **0.245 m**（几何 0.185 m）；卷尺 **2.03 m** | 里程计 **2.047 m**，差 +1.7 cm（约 **0.8%**）；66.5 cm / 203 cm 两段标定互差 0.6% | 代码回退值：`wheel_odom.py` 为 `5000 / 0.16 m`，`defect_service.py` 为 `5000`；5–10 m 往返未测 |
| [通信性能](docs/evidence/metrics/03-通信.md) · USART1 115200 8N1 | 遥测周期 100 ms（10 Hz）；串口超时阈值 600 ms | 5 s 检查窗口记录 **9.8 Hz**，最大间隔 **100 ms** | 未附串口逐帧日志；**端到端延迟与丢包率未测**，停车条件见下 |
| [SLAM 建图与定位](docs/evidence/metrics/04-建图.md) · 冻结栅格 | 369 × 228 px，分辨率 **0.02 m/px** | 地图 **7.38 × 4.56 m**；像素量得壁中心距 **0.61 m**、净宽 **0.52 m**；30 s 内 4 次静止位姿波动 **±1.5 cm / ±0.6°**；单次去程 **2.94 m** | 建图 **32 s** 为按 2.56 m / 0.08 m/s 推算；建图墙钟、动态定位与完整往返未验收 |
| [视觉检测](docs/evidence/metrics/05-视觉.md) · 抓拍与实时流 | 8003 双摄抓拍；8007 USB 1280×720 实时流 | 单图推理 **95 ms**；单次抓拍+检测+入库 **684 ms** / 另一条 capture **1242 ms**；现场单图观测侧壁 **≈1.3 s**、顶板 **≈4.5 s**；8007 实时 **10 FPS** | 2.2 px 细缝分块 4/4 vs 缩图 2/4；顶板加结构过滤后误报 8–11 → ≤2 条/帧；合成测试 Dice **0.898**；真实标注集 P/R/F1 与 `mm/px` 标定待补 |
| [自动报告与取证](docs/evidence/metrics/06-报告.md) · 两站双机位 | 4 条记录、2 批次 | **4/4** 含原图与标注图；A4 PDF 样例 **1 页 / 2.5 MB**，生成 **2–8 s** | `duration_s` 为首末记录时间差，单次处理耗时未入库；现场报告里程的 `COUNTS_PER_M` 需核对 |

**关键控制与部署边界：**
- **超时停车逻辑**（[`main.c`](firmware/stm32/User/main.c)）：主循环先处理 Wi-Fi 帧（设为 `s_src = 2`），再处理 `g_rd_ready` 标记的 USART1 待处理行（设为 `s_src = 1` 并重置 PI 计时与编码器基准）。仅当 `s_src == 1`、至少一侧目标非零且 `now - s_rd_last > 600 ms` 时清零轮速目标；`$C/$P/$M/$B` 与 Wi-Fi 帧均会刷新 `s_rd_last`。若当前控制来源仍为手机 Wi-Fi（`s_src == 2`），断链后固件会保留上一轮速目标；断链至完全停稳的实测时间待补。
- **报告里程标定一致性**（[`docs/evidence/metrics/README.md`](docs/evidence/metrics/README.md)）：ROS 容器读取 `/ws/odom_env.sh`（8860 counts/m），而 `defect_service.py` 缺省回退为 **5000 counts/m**，现场需通过 `8003/health` 确认实际生效参数。

## 现场演示与车载界面

现场操作由遥控开至检查点，停车后在网页流程页触发顶板与侧壁拍照、听取 HDMI 语音播报，结束行程后查看图墙或导出 A4 PDF 报告（步骤见 [手动巡检操作卡](docs/手动巡检-演示操作卡.md)）。

| 传感器遥测 | 双摄预览 |
| :---: | :---: |
| [![传感器页](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![双摄页](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **雷达地图** | **缺陷报告** |
| [![雷达地图](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![缺陷报告](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

<sub>车载界面截图采集自不同调试阶段，展示遥测、双摄预览、实时地图与缺陷图墙布局。</sub>

## 项目完成度与验证状态

🟢 **已完成**（有实现、实物与验证记录） · 🟡 **实验验证**（局部验证，完整链路待验收） · 🔵 **已实现待验证**（已有代码/接线，缺实机联调证据） · ⚪ **计划中**

| 功能模块 | 当前状态 | 证据入口 |
| --- | --- | --- |
| 底盘遥控、双轮闭环与遥测 | 🟢 已完成（样机遥控与直线工况；Wi-Fi 失联停车未实现） | [固件](firmware/stm32/User/main.c) · [电控实现](docs/电控实现.md) |
| 人工巡检、双摄取证与车载 Web | 🟢 已完成（模拟巷道演示范围） | [流程源码](pi/nav/manual_flow.py) · [操作卡](docs/手动巡检-演示操作卡.md) |
| SQLite 记录、HTML 与 PDF 报告 | 🟢 已完成（现场验证 4 条 / 2 批） | [报告源码](pi/report_page.py) · [演示计划](docs/巷道巡检-演示计划.md) |
| 履带里程计与现场标定 | 🟢 已完成（短距离直线标定与复核） | [里程计](pi/wheel_odom.py) · [标定操作卡](docs/里程计标定操作卡.md) |
| 裂缝推理与宽度估计 | 🟡 实验验证（样图与巷道抓拍，尺度与泛化待实测标定） | [缺陷服务](pi/defect_service.py) · [视觉指标](docs/evidence/metrics/05-视觉.md) |
| LD14P 二维建图与定位闭环 | 🟡 实验验证（模拟巷道建图、静止位姿与单次去程） | [建图计划](docs/巷道建图-场景与计划.md) · [闭环脚本](pi/nav/lap4.py) |
| K210 视觉与底盘避障接入 | 🔵 已实现待验证（当前固件开关关闭，缺整车联调） | [K210 源码](firmware/k210/) · [电控实现](docs/电控实现.md) |
| 完整自主巡检往返 | ⚪ 计划中（自动编排、动态闭环与往返取证待落地） | [自主导航计划](docs/自主导航-点哪跑哪-实施计划.md) |

## 编译、烧录与部署

**合成遥测自测（无车可跑）：**

```bash
python3 pi/nav/selftest_calib.py
```

使用已知合成轮速校验采样、时间戳去重与积分逻辑（主机端实测偏差 0.00%，仅覆盖软件积分链路）。

**现场部署说明：** 树莓派宿主机运行串口、双摄、缺陷报告、巡检流程与车屏服务，ROS 2 Jazzy 容器运行雷达驱动与 Cartographer。仓库不含 STM32F10x 标准库/IDE 工程、外部 `crack_detect` 模型权重及板级 Cartographer Lua 配置，部署前需按现场环境补齐并核对供电、串口与 `COUNTS_PER_M` 标定值。详见 [开发者说明](开发者说明-代码目录.md) · [systemd 部署说明](pi/systemd/README.md) · [硬件与网络说明](docs/硬件与网络.md)。

<details>
<summary>展开项目目录结构</summary>

| 路径 | 主要内容 |
| :--- | :--- |
| [`firmware/stm32/User/`](firmware/stm32/User/) | STM32 主循环与电机、编码器、串口、超声等驱动源码 |
| [`firmware/k210/`](firmware/k210/) | K210 摄像头、KPU 与串口通信实验 |
| [`pi/sensor_reader.py`](pi/sensor_reader.py) | STM32 遥测和控制桥接（默认 `:8002/data`） |
| [`pi/nav/`](pi/nav/) · [`pi/wheel_odom.py`](pi/wheel_odom.py) | 标定、地图导出、定位启动、轮速里程计及短程闭环脚本 |
| [`pi/cam_stream.py`](pi/cam_stream.py) · [`pi/nav/mjpeg_relay.py`](pi/nav/mjpeg_relay.py) | 顶板与侧壁相机预览、转发与抓拍 |
| [`pi/defect_service.py`](pi/defect_service.py) · [`pi/report_page.py`](pi/report_page.py) | 缺陷记录、图墙、批次查询与 HTML/PDF 报告 |
| [`pi/nav/manual_flow.py`](pi/nav/manual_flow.py) · [`pi/voice_service.py`](pi/voice_service.py) | 六步巡检流程页与语音关键词服务 |
| [`pi/www/`](pi/www/) · [`pi/systemd/`](pi/systemd/) | 车载 HDMI 页面与 systemd 部署副本 |
| [`docs/`](docs/) · [`assets/`](assets/) | 操作卡、技术记录、架构图、指标证据与脚本 |

</details>

## 工程复盘与局限

- **里程去重与履带有效轨距**：早期 `VL/VR` 重复乘 100 且 20 Hz 轮询 10 Hz 遥测导致里程 2× 虚高，改为按遥测 `ts` 去重积分；履带原地转向存在接地刮擦，经转圈标定采用 **0.245 m** 有效轨距（几何间距 0.185 m）。[标定操作卡](docs/里程计标定操作卡.md) · [里程计](pi/wheel_odom.py)
- **长直墙扫描约束与纯定位启动**：模拟巷道平行墙与玻璃易导致长距扫描发散，匹配量程收紧至 **3.0 m** 保留端墙约束；纯定位改用 `load_frozen_state=false` 续用轨迹以规避 topic 占用报错。[建图计划](docs/巷道建图-场景与计划.md) · [定位脚本](pi/nav/localize.sh)
- **已知代码与系统局限**：
  - 短程脚本 [`lap4.py`](pi/nav/lap4.py) 中 `pose()` 未校验位姿日志时间戳新鲜度，且 `goto()` 大偏航分支引用了未定义变量 `spd`，完整路线复验前需先修复。
  - Pi 供电欠压曾导致雷达 USB 重枚举与扫描断流；多服务并发（双摄 + 推理 + PDF + ROS 2 + 遥控）下的 CPU/内存峰值、端到端时延与续航尚缺联合压力测试。
  - 缺陷识别 `capture()` 对整图缩放后推理，固定距离与经验视场下的 `mm/px` 尺度尚未做真实标定，且缺实拍裂缝真值集。

## 后续规划

| 阶段 | 重点工作与验收方式 |
| --- | --- |
| **短期** | 统一底盘、ROS 里程与报告服务的 `COUNTS_PER_M` 标定配置；修复 `lap4.py` 位姿时效校验与 `spd` 分支；补测串口延迟/丢包、双机位尺度标定与 5V/5A 供电稳定性。 |
| **中期** | 引入带时间戳校验的 TF 闭环与 5–10 m 重复往返测试，实测动态定位误差后再串联自动到点取证。 |
| **长期** | 探索轮速 + IMU + LiDAR 融合以改善长直巷道退化与车身俯仰，在纯二维基线上定量对比误差与资源占用。 |

## 归档资料与许可

<details>
<summary>历史架构图、建图存档与里程复核图</summary>

[系统分层架构图（旧版已修正排版）](docs/img/arch.svg) · [模块数据流](docs/img/program-data-flow-desktop.png) · [地图实时画面](docs/img/map-live.png) · [另一轮巷道建图](docs/img/map-demo2.png) · [标注路线](docs/img/tunnel_1131-annotated.webp) · [单次里程复核图](docs/img/metrics.svg)

</details>

<details>
<summary>项目海报与「巡巡」角色设定</summary>

[项目海报预览](docs/img/project-poster-preview.jpg)

[![巡巡角色总览](docs/img/xunxun-sheet-01.webp)](docs/img/xunxun-sheet-01.webp)

| 表情与动作 | 任务与装备 | Q 版与图标 |
| :---: | :---: | :---: |
| [![巡巡表情与动作](docs/img/xunxun-sheet-02.webp)](docs/img/xunxun-sheet-02.webp) | [![巡巡任务与装备](docs/img/xunxun-sheet-03.webp)](docs/img/xunxun-sheet-03.webp) | [![巡巡 Q 版与图标](docs/img/xunxun-sheet-04.webp)](docs/img/xunxun-sheet-04.webp) |

</details>

> **仓库范围与致谢**：本仓库未提供统一开源许可证，第三方库、模型与工具按各自授权使用。感谢 ROS 2、Cartographer、OpenCV 与 Picamera2 项目提供建图及视觉基础组件。
