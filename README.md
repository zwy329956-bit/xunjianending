# 轮曲 · 煤矿巷道巡检原型

面向**模拟煤矿巷道**的履带巡检小车：采集环境数据，拍摄顶板与侧壁，生成裂缝标注和巡检报告。

**现场演示：人工遥控，到点停车后按键触发双摄拍照与语音播报。** 雷达建图、地图定位和短距离坐标闭环是独立验证项，不依赖全自主往返完成演示。

[项目海报](#poster) · [项目亮点](#highlights) · [电控实现](#control) · [程序架构图](#program-architecture) · [现场演示](#demo) · [实测结果](#results) · [系统架构](#architecture) · [技术栈](#tech-stack) · [代码目录](#code-layout) · [开发与部署](#development)

<a id="poster"></a>

## 项目海报

[![轮曲井巷巡航者项目海报预览：整机、雷达、双摄与任务链](docs/img/project-poster-preview.jpg)](docs/img/project-poster.png)

[直接打开完整海报](docs/img/project-poster.png)

*海报展示的是项目总体方案与样机形态。自主巡检、辅助清障和 Agent 集群等描述属于总体设计；当前缩比车的现场演示与已验证功能以本 README 的[现场演示](#demo)和[实测结果](#results)为准。*

<a id="evidence"></a>

![车载裂缝报告界面：标注图与测宽结果](docs/img/screen-defects.png)

*车载裂缝报告界面，画面为历史调试记录，用于展示标注图和测宽字段，不是单次演示成绩。*

<p align="center">
  <a href="docs/img/xunxun.png"><img src="docs/img/xunxun.png" alt="煤矿巡检车看板娘巡巡的角色设定集，包含全身造型、表情和服装细节" width="360"></a>
  <br>
  <em>巡巡 · 煤矿巡检车看板娘设定集</em>
</p>

<a id="highlights"></a>

## 项目亮点

| 亮点 | 实现与验证 |
| --- | --- |
| 双视角巡检取证 | 同一个检查点记录顶板和侧壁，区分两路图像来源。现场演示在停车后按键抓拍，识别集中在取证阶段，实时预览单独运行。 |
| 缺陷结果可回看 | 缺陷服务将原图、标注图、宽度估计和置信度关联到检测记录。巡检结束后可按批次或时间范围查询，并导出 PDF 报告。 |
| 履带里程计有现场标定 | 用 66.5 cm 和 203 cm 两段卷尺距离复核每米计数，并用原地转圈标定有效轨距。一次 2.03 m 的直线复核中，里程计读数为 2.047 m。 |
| 导航能力可分项验证 | 雷达建图、地图定位和短距离坐标闭环分别验证。一次坐标闭环去程实验到达约 2.94 m，终点距拟合车道线约 1 cm。 |
| 无实车也能验证采样和积分 | `fake_data.py` 提供合成遥测，`selftest_calib.py` 用已知轮速检查积分结果。车载端还提供六步操作页和语音提示，便于按同一流程重复演示。 |

<a id="demo"></a>

## 现场演示 · 约 5 分钟

1. **开始巡检**：车置于起点，展示温度、光照、气敏及前方距离；按下「开始巡检」，车载屏语音提示。
2. **两处取证**：人工遥控到检查点并停车，每处按一次拍照键，系统分别采集顶板与侧壁图像、生成标注并播报。识别在拍照后执行，不占用实时预览链路。
3. **回程与报告**：人工遥控返回；结束流程后打开本次报告，查看标注、宽度估计和置信度，或导出 PDF。

### 车载 HDMI 界面

| 传感器遥测 | 双摄实时预览 |
| --- | --- |
| [![HDMI 传感器页：温度、光照、气敏与前方距离](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![HDMI 双摄页：侧视 USB 与顶板 IMX219](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **雷达地图** | **裂缝记录** |
| [![HDMI 雷达地图页：LD14P 点云与栅格地图](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![HDMI 裂缝报告页：标注图、置信度与里程](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

*以上为车载屏调试画面。雷达图展示建图结果，不代表完整自主往返已验收；裂缝图中的毫米数依赖现场比例标定，不能作为未标定条件下的测量精度。*

### 模拟巷道建图

以下画面记录了不同轮次的雷达扫描、栅格建图和路线标注，便于对照建图过程；它们不代表同一次连续自主行驶。

| 实时雷达画面 | 11 月 28 日建图存档 |
| --- | --- |
| [![雷达实时点云与地图调试画面](docs/img/map-live.png)](docs/img/map-live.png) | [![11 月 28 日 Cartographer 栅格地图](docs/img/map-1128.png)](docs/img/map-1128.png) |
| **模拟巷道另一轮栅格图** | **巷道路线标注图** |
| [![模拟巷道另一轮栅格建图](docs/img/map-demo2.png)](docs/img/map-demo2.png) | [![模拟巷道原始标注图，保留红线和黄色标记](docs/img/tunnel_1131-annotated.webp)](docs/img/tunnel_1131-annotated.webp) |

*浅色为已扫描可通行区域，深色为障碍或未观测区域；标注图保留原图朝向及路线标记，不推断起点坐标。玻璃、长直墙和反光会影响匹配，完整自主往返仍需单独验收。*

<a id="results"></a>

## 实测结果

**一次直线复核：卷尺 2.03 m，里程计 2.047 m，相差 1.7 cm，本次误差约 0.8%。** 这是短距离实测，不能外推为长距离精度。

![短距离里程复核：卷尺 2.03 米，里程计 2.047 米](docs/img/metrics.svg)

| 验证项 | 现场记录 | 适用范围 |
|---|---|---|
| 里程标定 | 采用 **8860 counts/m**；卷尺测量 66.5 cm 与 203 cm 两段，换算差约 0.6% | 两段短距离直线试验 |
| 地图定位 | 约 30 秒内取 4 次静止位姿，变化约 **±1.5 cm / ±0.6°** | 静止观测，不代表运动精度 |
| 坐标闭环 | 一次去程到达约 **2.94 m**，距拟合车道线约 **1 cm** | 单次去程终点；未验收完整往返 |
| 图像处理 | 侧壁约 **1.3 s**、顶板约 **4.5 s** | 两次单图抓拍处理观测，非延迟保证 |

两个现场改进：履带转向以实测**有效轨距 0.245 m**建模，而不是直接套几何间距 **0.185 m**；在模拟巷道的玻璃和长直墙环境中，将匹配量程从 **6 m** 恢复到 **3 m** 后重新建图，地图不再出现该次长距离发散。

<a id="control"></a>

## 电控实现：从方案到实车

海报中的巡检车将建图、定点取证、裂缝识别与报告串成一条任务链。当前缩比车已把底盘控制、传感器遥测和巡检取证接到同一系统；现场演示采用人工遥控到点停车，地图定位和坐标闭环作为独立实验。

- **底盘执行：** STM32F103RCT6 采集左右轮编码器，以 50 ms 周期进行轮速闭环控制，输出 PWM 与方向信号驱动双履带。树莓派通过 CH340 串口下发左右轮目标速度（counts/s），固件在 600 ms 无新指令时清零目标。
- **环境感知：** 固件上报温度、光照、气敏、超声距离和两轮速度；树莓派将遥测提供给车载传感器页、里程计与巡检服务。LD14P 的雷达数据进入 ROS 2 / Cartographer，用于二维建图与定位实验。
- **控制边界：** WiFi 遥控和 K210 视觉通道保留在固件中。K210 的超时停车与手动优先逻辑属于源码机制，当前演示不将它表述为已验收的自主避障。实测里程与定位结果见下方表格。

[查看电控实现、引脚与串口协议](docs/电控实现.md)

<a id="architecture"></a>

## 系统架构

![系统架构：STM32 控制底盘，树莓派负责建图定位、识别与交互](docs/img/arch.svg)

系统分为底盘控制、树莓派应用、ROS 2 建图定位和车载网页四部分。STM32 负责实时控制，树莓派负责串口桥接、取证、报告和语音，ROS 2 节点运行在树莓派的雷达容器中，Chromium 在车载屏上展示各服务提供的网页。

<a id="program-architecture"></a>

### 程序模块与数据流

[![程序模块与数据流：底盘经串口提供遥测，巡检服务触发双摄取证并生成报告，ROS 2 使用雷达和里程计建图定位](docs/img/program-data-flow-desktop.png)](docs/img/program-data-flow-desktop.png)

[查看电脑横版原图](docs/img/program-data-flow-desktop.png) · [查看手机竖版](docs/img/program-data-flow.png)

<a id="tech-stack"></a>

## 技术栈

| 层级 | 使用的技术 | 在项目中的用途 |
| --- | --- | --- |
| 底盘固件 | C、STM32F103RCT6、STM32F10x 标准外设库接口 | PWM 电机控制、编码器计数、传感器采集、UART 通信和超时停车 |
| K210 视觉实验 | CanMV/MicroPython、Maix KPU、UART JSON、pySerial | 板端人脸检测或色块检测实验，树莓派接收检测结果 |
| 树莓派应用 | Python 3、`http.server`、`threading`、`termios` | 提供 HTTP/JSON 接口，读取串口，协调巡检步骤和设备服务 |
| 建图与导航 | ROS 2 Jazzy、`rclpy`、Cartographer、TF2、rosbridge | 雷达扫描、里程计、2D 栅格地图和地图坐标定位，供网页或导航实验使用 |
| 相机与图像分析 | Picamera2、libcamera、FFmpeg、OpenCV、NumPy | 双摄预览与快照、图像处理和裂缝后处理，推理由现场的 `crack_detect` 模块提供 |
| 数据与报告 | SQLite、JPEG、HTML、Chromium 无头 PDF | 记录检测批次、置信度和宽度估计，展示证据图和生成巡检报告 |
| 网页与车载显示 | HTML、CSS、原生 JavaScript、Chromium kiosk | 展示传感器、相机、报告、地图和巡检操作页 |
| 音频与运维 | Vosk、PipeWire、Shell、systemd、ROS 2 容器 | 离线关键词识别、音频播放、服务启动和运行状态检查 |

<a id="code-layout"></a>

## 代码目录与模块分工

| 位置 | 职责 |
| --- | --- |
| [`firmware/stm32/User/`](firmware/stm32/User/) | `main.c` 负责底盘主循环与控制，`Modules/` 包含电机、编码器、串口、超声、蜂鸣器等驱动 |
| [`firmware/k210/`](firmware/k210/) | K210 摄像头和模型调试、KPU 人脸检测、色块检测及树莓派串口接收实验 |
| [`pi/sensor_reader.py`](pi/sensor_reader.py) | STM32 串口桥接，默认端口 `8002`，提供遥测和控制接口 |
| [`pi/cam_stream.py`](pi/cam_stream.py) 和 [`pi/nav/mjpeg_relay.py`](pi/nav/mjpeg_relay.py) | 顶板相机推流与抓拍（`8001`），侧壁 USB 相机流转发（`8013`） |
| [`pi/defect_service.py`](pi/defect_service.py) 和 [`pi/report_page.py`](pi/report_page.py) | 缺陷服务（`8003`）、图片存储、批次查询、HTML 报告和 PDF 导出 |
| [`pi/nav/manual_flow.py`](pi/nav/manual_flow.py) 和 [`pi/voice_service.py`](pi/voice_service.py) | 巡检步骤操作页（`8010`）及独立的语音关键词服务（`8009`） |
| [`pi/nav/calib.py`](pi/nav/calib.py) 和 [`pi/nav/calib_server.py`](pi/nav/calib_server.py) | 里程计标定、参数输出及标定 HTTP API（`8005`） |
| [`pi/wheel_odom.py`](pi/wheel_odom.py) 和 [`pi/nav/`](pi/nav/) | 轮速里程计、定位启动、TF 位姿日志、地图和雷达数据导出、坐标闭环实验，以及合成数据自测 |
| [`pi/stack_inner.sh`](pi/stack_inner.sh) | 容器内启动雷达驱动、轮速里程计、Cartographer、rosbridge 和静态页面服务（`8000`） |
| [`pi/www/`](pi/www/) 和 [`pi/systemd/`](pi/systemd/) | 传感器、相机、缺陷、地图页面，以及巡检、车屏控制、相机转发等服务单元 |
| [`docs/`](docs/) 和 [`assets/`](assets/) | 现场演示操作卡、硬件与网络说明、导航实施记录、地图和文档制图脚本 |

<a id="development"></a>

## 开发与部署

**无实车自测。** 在仓库根目录运行以下命令。测试启动合成遥测服务，用已知的左右轮速验证里程计采样与积分，可在普通 Python 3 环境运行。

```bash
python3 pi/nav/selftest_calib.py
```

**现场部署。** 树莓派宿主机运行串口、相机、巡检、缺陷报告及车屏服务，ROS 2 Jazzy 容器运行雷达驱动和建图定位节点。双摄抓拍、音频播报和实车控制需要现场设备。固件编译需要对应的 STM32 库和工程配置，K210 模型实验需要板载运行环境和模型文件。

公开仓库提供应用源码和部署示例。标定 API 可配合合成遥测使用，浏览器标定面板还需要 `pi/nav/web/calib.html`。完整裂缝取证还需要现场的 `crack_detect` 模块及模型。具体部署和操作见 [开发者说明](开发者说明-代码目录.md)、[systemd 部署说明](pi/systemd/README.md)和[硬件与网络说明](docs/硬件与网络.md)。

## 当前边界

这是**模拟巷道原型**，不是已经可以入井的装备。全自主往返未验收；反光、长直墙及车身俯仰会影响 2D 激光定位。后续优先验证供电稳定性、运动中定位与完整往返，再扩大测试范围。

[开发者说明](开发者说明-代码目录.md) · [技术文档](docs/) · [树莓派代码](pi/) · [固件](firmware/)
