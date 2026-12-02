# 轮曲 · 煤矿巷道巡检原型

面向**模拟煤矿巷道**的履带巡检小车：采集环境数据，拍摄顶板与侧壁，生成裂缝标注和巡检报告。

**现场演示：人工遥控，到点停车后按键触发双摄拍照与语音播报。** 雷达建图、地图定位和短距离坐标闭环是独立验证项，不依赖全自主往返完成演示。

[项目亮点](#highlights) · [程序架构图](#program-architecture) · [现场演示](#demo) · [实测结果](#results) · [系统架构](#architecture) · [技术栈](#tech-stack) · [代码目录](#code-layout) · [开发与部署](#development)

<a id="evidence"></a>

![车载裂缝报告界面：标注图与测宽结果](docs/img/screen-defects.png)

*车载裂缝报告界面，画面为历史调试记录，用于展示标注图和测宽字段，不是单次演示成绩。*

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

![车载巡检流程页：开始、进巷、两处拍照、到达尽头、结束](docs/img/screen-flow.png)

*流程页引导演示人员逐步操作；[首图](#evidence)展示标注和测宽如何进入车载图墙。*

### 模拟巷道建图

![模拟巷道原始标注图，保留红线和黄色标记](docs/img/tunnel_1131-annotated.webp)

*Cartographer 栅格地图与路线示意。保留原图朝向及标注，不推断起点坐标。*

<details>
<summary>更多现场画面：传感器与双摄预览</summary>

![传感器读数](docs/img/screen-sensors.png)

![侧视与顶板双摄预览](docs/img/screen-cams.png)

</details>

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

<a id="architecture"></a>

## 系统架构

![系统架构：STM32 控制底盘，树莓派负责建图定位、识别与交互](docs/img/arch.svg)

系统分为底盘控制、树莓派应用、ROS 2 建图定位和车载网页四部分。STM32 负责实时控制，树莓派负责串口桥接、取证、报告和语音，ROS 2 节点运行在树莓派的雷达容器中，Chromium 在车载屏上展示各服务提供的网页。

<a id="program-architecture"></a>

### 程序架构图

图中用源码文件标出各服务的入口，箭头标注模块之间传递的数据或调用的接口。

```mermaid
flowchart TD
    subgraph UI["车载交互"]
        Browser["Chromium · pi/www/"]
    end
    subgraph APP["树莓派宿主机 · Python 服务"]
        Flow["manual_flow.py · 巡检步骤"]
        Sensor["sensor_reader.py · 串口桥接"]
        Camera["cam_stream.py · 顶板相机"]
        Relay["mjpeg_relay.py · 侧壁预览"]
        Defect["defect_service.py · 缺陷检测"]
        Report["report_page.py · 报告生成"]
        Store[("SQLite 记录与本地图像")]
        Calib["calib.py / calib_server.py · 里程计标定"]
    end
    subgraph ROS["ROS 2 Jazzy 容器 · stack_inner.sh"]
        Odom["wheel_odom.py · 轮速里程计"]
        Carto["Cartographer · 建图与定位"]
        Export["map_to_pgm.py · 栅格地图导出"]
        Pose["pose_log.py · 位姿日志"]
    end
    subgraph HW["设备与固件"]
        STM["STM32 · main.c / Modules"]
        Lidar["LD14P 激光雷达"]
        TopCam["IMX219 顶板相机"]
        SideCam["USB 侧壁相机"]
    end

    Browser -->|"巡检操作"| Flow
    Flow -->|"/capture 与 /speak"| Defect
    Browser -->|"查询 HTML / PDF"| Defect
    Defect -->|"渲染 HTML"| Report
    Defect -->|"写入检测记录和图片"| Store
    Store -->|"读取检测记录"| Report
    TopCam --> Camera
    Camera -->|"顶板抓拍"| Defect
    SideCam --> Relay
    Relay -->|"MJPEG 预览"| Browser
    SideCam -.->|"部署时指定 MJPEG 取证源"| Defect
    STM <-->|"UART 遥测与指令"| Sensor
    Sensor -->|"/data"| Browser
    Sensor -->|"/data"| Calib
    Sensor -->|"/data"| Odom
    Odom -->|"/odom 与 TF"| Carto
    Lidar -->|"驱动发布 /scan"| Carto
    Carto -->|"/map"| Export
    Carto -->|"TF"| Pose
```

### 主要数据链路

1. **底盘控制与遥测**
   STM32 读取编码器和温度、光照、气敏、距离传感器，执行左右履带速度控制，并通过串口上报数据。树莓派的 `sensor_reader.py` 将遥测转换成 `/data` JSON，也能通过 `/cmd` 向底盘转发速度指令。底盘的遥控指令超时保护约为 600 ms。

2. **里程计、建图与定位**
   `wheel_odom.py` 从 `/data` 读取左右轮速，使用标定后的每米计数和有效轨距积分位姿，发布 ROS 2 `/odom`，并可广播 `odom → base_link` TF。Cartographer 使用 LD14P 的 `/scan` 进行 2D 建图与定位。地图通过 `/map` 发布为 2 cm 分辨率的栅格，建图状态可保存为 `.pbstream`，栅格可导出为 PGM 和 JSON。定位与短距离坐标闭环也可单独验证。

3. **相机预览与裂缝取证**
   顶板 IMX219 通过 Picamera2 提供 MJPEG 和 JPEG 快照，侧壁 USB 摄像头通过 FFmpeg 提供 MJPEG。两路预览供车载界面查看。侧壁取证流由缺陷服务的 `USB_STREAM_URL` 指定，默认使用 `8007/stream`。若使用仓库中的 MJPEG 转发服务作为取证源，需将其指向 `8013/stream`。到点按下拍照按钮后，巡检流程服务请求缺陷服务取图，随后执行裂缝推理、图像标注和宽度估计。缺陷服务把结构化记录写入 SQLite，把原图和标注图保存在本地。

4. **巡检交互与报告**
   `manual_flow.py` 组织开始巡检、进巷、两处拍照、抵达尽头和结束六个步骤，并触发对应的语音提示。`report_page.py` 使用缺陷记录生成 HTML 报告，`defect_service.py` 提供报告查询和 PDF 导出，PDF 由 Chromium 无头打印生成。仓库还包含使用 Vosk 的离线关键词识别服务，可独立测试语音事件。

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
