# 巷道巡检小车 —— 代码整理

轮曲（V25 履带底盘 + STM32F103 + 树莓派 5 + LD14P 雷达 + 双摄像头）的导航与巡检代码。
本目录是**从主仓库抽出来的可公开部分**：只含自己写的源码、配置、页面和文档，不含第三方库、IDE 工程、二进制与截图。

## 目录

```
pi/                       树莓派端（Python 3 标准库 + ROS2 Jazzy 容器）
  nav/  calib.py            里程计标定（推车 / 自动直行 / 原地转圈 / 写环境变量）
        calib_server.py     标定网页面板 :8005
        wheel_odom.py       轮速里程计 → /odom + odom→base_link TF
        pose_log.py         订阅 /tf 自己拼 map→base_link，10 Hz 写位姿日志
        localize.sh         纯定位一键启动（加载 pbstream、续用轨迹、拉起雷达/位姿记录）
        lap4.py             地图坐标闭环跑巷道（分段直行 / 原地转正 / 位姿护栏）
        map_to_pgm.py       cartographer /map → PGM+JSON（容器里没有 map_saver）
        scan_dump.py        抓一帧 /scan 存 CSV，用来核对地图与实际场景
        mapwatch.py         每 5 s 记录地图尺寸与位姿，盯漂移
        mjpeg_relay.py      USB 摄像头 ffmpeg 直通 30 fps + 卡死看守
        screen_ctl.py       车屏幕控制 :8011（换页 / 截图 / 崩溃看守）
        manual_flow.py      六步手动巡检流程页 :8010（按钮 + 语音播报）
        selfcheck.py        自检自愈守护 :8014（默认 disabled）
        selftest_calib.py / fake_data.py   标定链路自测（合成数据，可无车上跑）
  www/                    车屏幕四页：sensors / cams / defects / map2（+ make_map2.sh）
  systemd/                部署到 /etc/systemd/system/ 的单元副本与说明
  stack_inner.sh          雷达容器内的启动脚本（含栅格节点自动重启环）
firmware/                 主控与视觉的固件（仅源码，不含 Keil 工程/库）
docs/                     方案、操作卡、协作说明（共享黑板）
```

## 一分钟跑起来（树莓派上）

```bash
# 1) 里程计标定：把 Python 文件放到 ~/nav，起面板
python3 ~/nav/calib_server.py            # 浏览器打开 http://<pi>:8005
# 2) 建图：容器里跑 cartographer（见 docs/），跑完存 pbstream 并转 PGM
python3 ~/ros2_ws/map_to_pgm.py /maps/map_1202 25
# 3) 纯定位 + 闭环跑点
bash ~/ros2_ws/localize.sh /maps/map_1202.pbstream
python3 ~/lap4.py lane 2.45              # 沿线直行到 (2.45, 车道)
```

## 这台车的几个硬事实（踩出来的，别当配置随便改）

| 项 | 值 | 怎么来的 |
|---|---|---|
| `counts_per_m` | 8860 | 卷尺 66.5 cm / 203 cm 两趟互证，差 0.6%；理论 1804 counts/圈 ÷ 0.204 m = 8843 |
| `wheel_base`（有效轨距） | 0.245 m | 原地转圈反推；几何卷尺 0.185 m，履带接地刮擦使其偏大 32% |
| 固件遥测单位 | counts/s | `VL=(int)(Encoder_Left_Speed()*100)`，`Encoder_Left_Speed()` 是 10 ms 计数差 ×100 —— 再乘 100 就是 100 倍虚高 |
| 遥测频率 / 积分 | 10 Hz / 按 `ts` 去重 | 20 Hz 积分 10 Hz 的快照会把同一帧积两遍（2× 里程） |
| 连续差速转向权限 | ≈0.5°/s（差速 500） | 靠它修航向要 12 s、前进 0.9 m → 必须**点停 + 原地转** |
| cartographer `max_range` | 3.0 m | 改成 6.0 后长直墙 + 玻璃场景匹配发散，轨迹飞到 1244 m |
| 纯定位启动 | `-load_frozen_state false` | `true` + `/start_trajectory` 永远报 `Topics are already used by another trajectory.` |
| 系统级服务播报 | 必须给 `XDG_RUNTIME_DIR=/run/user/1000` | 否则 `pw-play` 静默失败，"没声音" |
| systemd 单元 | 禁止 `After=graphical.target` + `WantedBy=multi-user.target` | 与 `graphical.target` 成排序环，systemd 静默删任务（黑屏排查两小时的元凶） |

全部条目及复现过程见 `docs/自主导航-点哪跑哪-实施计划.md` 与 `docs/巷道建图-场景与计划.md`。

## 未包含

- 第三方库、Keil/STM32CubeMX 工程文件、编译产物（`.hex/.bin/.o/.d`）
- 图片、模型、地图栅格与截图（体积大，且含现场信息）
- 凭据：WiFi 密码、SSH 私钥、任何 token

## 许可

仅用于课程/竞赛项目，未授权公开分发第三方组件。
