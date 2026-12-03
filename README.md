<h1 align="center">轮曲 · 井巷巡航者</h1>
<p align="center"><strong>面向模拟煤矿巷道的履带巡检原型</strong><br>环境遥测 · 双摄取证 · 雷达建图 · 裂缝记录与报告</p>

<p align="center">
  <img alt="STM32F103" src="https://img.shields.io/badge/Control-STM32F103-2456A6?style=flat-square">
  <img alt="Raspberry Pi 5" src="https://img.shields.io/badge/Edge-Raspberry%20Pi%205-BB234A?style=flat-square">
  <img alt="ROS 2 Jazzy" src="https://img.shields.io/badge/Mapping-ROS%202%20Jazzy-087E73?style=flat-square">
  <img alt="LD14P" src="https://img.shields.io/badge/LiDAR-LD14P-6849A8?style=flat-square">
</p>

<p align="center">
  <a href="#highlights">项目亮点</a> · <a href="#architecture">01 系统架构</a> · <a href="#stack">02 技术与目录</a> · <a href="#flow">03 模块与数据流</a> · <a href="#development">04 开发与部署</a> · <a href="#demo">05 现场演示</a> · <a href="#evidence">06 验证与资料</a>
</p>

<p align="center">
  <a href="docs/img/robot-prototype.jpg"><img src="docs/img/robot-prototype.jpg" width="430" alt="模拟巷道中的履带巡检车实拍，车上安装雷达、双摄和显示屏"></a><br>
  <sub>缩比样机实拍 · 履带底盘、LD14P 雷达、双摄像头与车载显示屏</sub>
</p>

**演示边界：** 人工遥控到检查点、停车后触发双摄拍照和播报，再查看缺陷记录与报告。雷达建图、地图定位和短距离坐标闭环是独立验证项；完整自主往返尚未验收。

| 卷尺距离 | 里程计读数 | 单次差值 |
| :---: | :---: | :---: |
| **2.03 m** | **2.047 m** | **约 0.8%** |
| 现场直线复核 | 同一趟里程计记录 | 仅适用于本次短距离测量 |

<a id="highlights"></a>

### 项目亮点

| 亮点 | 实现与验证 |
| :--- | :--- |
| **电控闭环已上车** | STM32 采集双轮编码器，按 50 ms 周期调节轮速，负责 PWM、方向与超时停车。树莓派经串口下发 counts/s 目标并读取环境遥测。[电控实现](docs/电控实现.md) |
| **双视角取证与报告** | 顶板 IMX219 和侧壁 USB 摄像头在停车后抓拍；缺陷服务关联原图、标注图、置信度与宽度估计，支持图墙回看和 PDF 报告。[缺陷服务](pi/defect_service.py) · [报告页](pi/report_page.py) |
| **里程与定位分别验证** | 66.5 cm、203 cm 两段卷尺用于里程标定；地图定位做静止重复性观察，坐标闭环记录一次约 2.94 m 的去程实验。各结果的范围见[验证表](#evidence)。 |
| **车载界面可现场展示** | 1024×600 HDMI 屏显示传感器、双摄、地图和缺陷记录；六步操作页引导演示，语音服务与按钮提供交互。[车载页面](pi/www/) · [语音服务](pi/voice_service.py) |

<a id="architecture"></a>

## 01 · 系统架构

![系统架构：STM32 控制底盘，树莓派负责取证与交互，ROS 2 处理雷达建图定位](docs/img/arch.svg)

系统按职责分为四层，便于单独验证每一段链路：

| 层级 | 当前职责 | 主要入口 |
| :--- | :--- | :--- |
| **STM32 底盘控制** | 编码器、两路履带电机、温度/光照/气敏/超声采集，接收轮速目标并处理失联停车。 | [主循环](firmware/stm32/User/main.c) · [电控说明](docs/电控实现.md) |
| **树莓派 5 应用** | 串口桥接、双摄预览和抓拍、缺陷记录、巡检流程、语音与报告。 | [树莓派代码](pi/) |
| **ROS 2 建图定位** | LD14P 扫描、轮速里程计、Cartographer 二维栅格图与地图坐标定位实验。 | [导航代码](pi/nav/) · [建图记录](docs/巷道建图-场景与计划.md) |
| **车载 HDMI 网页** | 展示环境、相机、地图、缺陷与操作状态，由 Chromium kiosk 打开。 | [页面](pi/www/) · [服务单元](pi/systemd/) |

这是一台**模拟巷道缩比原型**，不是可直接入井的装备。海报描述的自主巡检、辅助清障和 Agent 集群属于项目总体方案；当前已验证内容以本仓库的现场记录为准。

<a id="stack"></a>

## 02 · 技术栈与目录结构

| 层级 | 技术 | 用途 |
| :--- | :--- | :--- |
| 底盘固件 | C、STM32F103RCT6、STM32F10x 外设接口 | PWM、编码器、传感器、UART 与失联停车 |
| K210 视觉实验 | CanMV/MicroPython、Maix KPU、UART | 人脸或色块检测实验与串口接收；当前演示不以此宣称自主避障 |
| 树莓派应用 | Python 3、`http.server`、`threading`、`termios` | 设备服务、HTTP/JSON 接口与巡检流程 |
| 雷达建图 | ROS 2 Jazzy、Cartographer、TF2、rosbridge | 二维建图、轮速里程计和定位实验 |
| 双摄与识别 | Picamera2、libcamera、FFmpeg、OpenCV、NumPy | 预览、抓拍、裂缝处理及标注 |
| 数据、显示与音频 | SQLite、HTML/CSS/JavaScript、Chromium、Vosk、PipeWire、systemd | 记录、报告、车屏交互、语音和服务管理 |

### 仓库导航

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

[开发者说明](开发者说明-代码目录.md)列出部署前提和仓库未包含的依赖。

<a id="flow"></a>

## 03 · 模块结构与数据流

[![模块数据流：STM32 遥测进入树莓派，雷达建图和双摄取证分别提供地图与缺陷记录](docs/img/program-data-flow-desktop.png)](docs/img/program-data-flow-desktop.png)

[查看横版原图](docs/img/program-data-flow-desktop.png) · [查看手机竖版](docs/img/program-data-flow.png)

### 3.1 底盘控制与遥测

树莓派通过板载 CH340 对 STM32 发送左右轮速度目标 `$C,<左>,<右>`，单位是 counts/s。固件读取两路编码器，以真实采样间隔换算轮速，再用前馈和 PI 微调输出 PWM。收到树莓派指令后若 600 ms 内没有新指令，目标轮速归零。固件上行 `#TH=...,LIG=...,MQ2=...,DIST=...,VL=...,VR=...`；`VL/VR` 已是 counts/s，不能再次乘以 100。

WiFi 和 K210 通道保留在固件里。K210 代码包含 1500 ms 数据超时、手动指令后 2000 ms 静默等保护，但当前公开固件的远程驱动模式与现场演示流程不能据此推断已完成自主避障验收。[串口和接线细节](docs/电控实现.md)

### 3.2 雷达建图、里程计与定位

LD14P 扫描进入 ROS 2；树莓派根据 STM32 遥测生成轮速里程计，Cartographer 输出二维栅格图和定位信息。标定采用 `counts_per_m=8860` 与有效轨距 `0.245 m`；后者由原地转圈反推，与几何间距 `0.185 m` 不同。现场曾将雷达匹配量程由 6 m 恢复到 3 m，避免该轮玻璃与长直墙场景的地图发散。[标定操作卡](docs/里程计标定操作卡.md) · [导航实验记录](docs/自主导航-点哪跑哪-实施计划.md)

### 3.3 双摄取证、缺陷记录与报告

操作员停车后触发抓拍。侧壁 USB 相机和顶板 IMX219 分别提供图像；检测链把原图、标注图、置信度和宽度估计写入 SQLite，车屏可回看图墙并导出单趟报告。宽度值需要现场比例标定，历史截图中的数值不作为未经标定的测量精度。[抓拍](pi/cam_stream.py) · [缺陷服务](pi/defect_service.py) · [报告](pi/report_page.py)

### 3.4 车屏与语音

Chromium kiosk 在 1024×600 HDMI 屏打开四个页面。六步操作页按“开始—进巷—两处拍照—尽头—结束”引导演示；语音服务发布关键词事件，网页按钮提供同样的操作入口。语音服务不直接驱动电机。[车屏页面](pi/www/) · [操作页](pi/nav/manual_flow.py) · [语音服务](pi/voice_service.py)

<a id="development"></a>

## 04 · 本地自测与现场部署

**无实车自测。** 在仓库根目录运行合成遥测自检，用已知轮速检查采样、去重和积分：

```bash
python3 pi/nav/selftest_calib.py
```

**现场部署。** 树莓派宿主机运行串口、相机、缺陷报告、巡检和车屏服务；ROS 2 Jazzy 容器运行雷达驱动与 Cartographer。双摄抓拍、音频和电机控制需要现场设备。STM32 编译需要对应库与工程配置；完整裂缝取证需要现场 `crack_detect` 模块及模型文件。部署时先核对供电、串口、传感器方向与标定值，再按[手动巡检操作卡](docs/手动巡检-演示操作卡.md)演示。

[开发者说明](开发者说明-代码目录.md) · [systemd 部署说明](pi/systemd/README.md) · [硬件与网络说明](docs/硬件与网络.md)

<a id="demo"></a>

## 05 · 现场演示

1. **开始巡检：** 在起点展示温度、光照、气敏和前方距离，按下开始按钮并听取车载提示。
2. **两处取证：** 人工遥控到检查点并停车，每处按键采集顶板和侧壁图像，生成标注与播报。识别在抓拍后进行，实时预览独立运行。
3. **回程与报告：** 人工遥控返回，结束流程后查看本次报告、标注图和置信度，或导出 PDF。

### 车载 HDMI 界面

| 传感器遥测 | 双摄实时预览 |
| :---: | :---: |
| [![HDMI 传感器页：温度、光照、气敏和前方距离](docs/img/hdmi-sensors.png)](docs/img/hdmi-sensors.png) | [![HDMI 双摄页：侧壁 USB 与顶板 IMX219](docs/img/hdmi-cameras.png)](docs/img/hdmi-cameras.png) |
| **雷达地图** | **裂缝记录** |
| [![HDMI 雷达地图页](docs/img/hdmi-map.png)](docs/img/hdmi-map.png) | [![HDMI 裂缝报告页](docs/img/hdmi-defects.png)](docs/img/hdmi-defects.png) |

*以上为不同阶段的车载屏调试画面。雷达图展示建图，不代表完整自主往返；裂缝毫米值依赖现场比例标定。*

### 模拟巷道建图画面

这些图片来自不同轮次，用于展示点云、栅格地图和路线标注的关系，并非同一次连续自主行驶。

| 实时雷达画面 | 11 月 28 日建图存档 |
| :---: | :---: |
| [![雷达点云与地图调试画面](docs/img/map-live.png)](docs/img/map-live.png) | [![Cartographer 栅格地图存档](docs/img/map-1128.png)](docs/img/map-1128.png) |
| **另一轮巷道栅格图** | **巷道路线标注图** |
| [![模拟巷道栅格建图](docs/img/map-demo2.png)](docs/img/map-demo2.png) | [![模拟巷道原始路线标注图](docs/img/tunnel_1131-annotated.webp)](docs/img/tunnel_1131-annotated.webp) |

<a id="evidence"></a>

## 06 · 验证结果与项目资料

![短距离里程复核：卷尺 2.03 米，里程计 2.047 米](docs/img/metrics.svg)

| 验证项 | 现场记录 | 适用范围 |
| :--- | :--- | :--- |
| **里程标定** | `8860 counts/m`；66.5 cm 和 203 cm 两段换算差约 0.6% | 两段短距离直线试验 |
| **直线复核** | 卷尺 2.03 m，里程计 2.047 m，相差 1.7 cm，约 0.8% | 单次短距离试验 |
| **地图定位** | 约 30 秒内 4 次静止位姿变化约 ±1.5 cm / ±0.6° | 静止观测，非运动精度 |
| **坐标闭环** | 一次去程到达约 2.94 m，距拟合车道线约 1 cm | 单次去程终点；完整往返未验收 |
| **图像处理** | 侧壁约 1.3 s，顶板约 4.5 s | 两次单图抓拍观测，非时延保证 |

### 项目海报

[![轮曲井巷巡航者项目海报预览](docs/img/project-poster-preview.jpg)](docs/img/project-poster.png)

[打开完整海报](docs/img/project-poster.png) · [电控实现](docs/电控实现.md) · [操作卡](docs/手动巡检-演示操作卡.md) · [建图记录](docs/巷道建图-场景与计划.md)

海报展示项目总体方案与样机形态。自主巡检、辅助清障和 Agent 集群等描述属于总体设计；当前缩比车的实测与演示边界以上表和[现场演示](#demo)为准。

### 项目看板娘 · 巡巡

巡巡的项目版设定集沿用**矿业安全、智能巡检、环境监测、安全守护**四项任务，把同一个银发蓝眼角色扩展为四页：主设定、表情与动作、任务与装备、Q 版与图标素材。画面中的履带车参考[样机实拍](docs/img/robot-prototype.jpg)，加入雷达、双摄、环境遥测、前置滚筒和车载屏等项目元素。

| 01 · 主设定 | 02 · 表情与动作 |
| :---: | :---: |
| [<img src="docs/img/xunxun-sheet-01.webp" width="320" alt="巡巡主设定：主立绘、表情、三视图、配色和装备细节">](docs/img/xunxun-sheet-01.webp) | [<img src="docs/img/xunxun-sheet-02.webp" width="320" alt="巡巡表情与动作：十二种表情、六个巡检动作和道具互动">](docs/img/xunxun-sheet-02.webp) |
| **03 · 任务与装备** | **04 · Q 版与图标** |
| [<img src="docs/img/xunxun-sheet-03.webp" width="320" alt="巡巡任务与装备：四项任务、雷达、双摄、传感器、车屏和履带车">](docs/img/xunxun-sheet-03.webp) | [<img src="docs/img/xunxun-sheet-04.webp" width="320" alt="巡巡 Q 版素材：十二个动作、头像、贴纸和项目图标">](docs/img/xunxun-sheet-04.webp) |

[单独查看主设定](docs/img/xunxun-sheet-01.webp) · [表情与动作](docs/img/xunxun-sheet-02.webp) · [任务与装备](docs/img/xunxun-sheet-03.webp) · [Q 版与图标](docs/img/xunxun-sheet-04.webp)

*这是角色与项目道具的艺术化设定，包含概念化的设备外观和动作；硬件接线、功能状态与实测结果以本仓库的源码和验证记录为准。*

> **仓库范围：** 展示自写固件、树莓派应用、部署示例与现场记录。第三方库、IDE 工程、模型权重和现场凭据不在仓库内。原型尚未完成入井适应性、长时稳定性与完整自主往返验收；反光、长直墙和车身俯仰会影响二维激光定位。
