# WPR 系列机器人 ROS2 仿真学习包

这个仓库提供了一套面向 ROS2 初学者的移动机器人仿真环境，主要包含：

- Gazebo 中的 WPR/WPB 机器人模型、房间场景和物体模型。
- ROS2 C++ 示例节点：发布/订阅、速度控制、雷达、IMU、视觉、点云、导航、机械臂。
- SLAM Toolbox 建图示例和 Nav2 导航示例。
- RViz 配置、Nav2 参数、课程配套 launch 文件。

如果你正在学习 ROS2，可以把这个包当成一个“可操作的机器人实验台”：先启动仿真，再观察话题，然后运行/修改 demo 节点，逐步理解 ROS2 的通信、传感器、控制和导航。

## 配套课程

Bilibili: [机器人操作系统 ROS2 入门教材](https://www.bilibili.com/video/BV1oz421v7tB)  
Youtube: [机器人操作系统 ROS2 入门教材](https://www.youtube.com/watch?v=j0foOvBqQTc)

配套教材：《机器人操作系统（ROS2）入门与实践》

淘宝链接：[《机器人操作系统（ROS2）入门与实践》](https://world.taobao.com/item/820988259242.htm)

![视频课程](./media/book_1.jpg)

## 适用环境

- Ubuntu 22.04
- ROS2 Humble
- Gazebo Classic

每次打开新终端，建议先执行：

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws
source install/setup.bash
```

## 安装和编译

如果你还没有源码：

```bash
cd ~/ros2_ws/src
git clone https://github.com/6-robot/wpr_simulation2.git
```

安装依赖：

```bash
cd ~/ros2_ws/src/wpr_simulation2/scripts
./install_for_humble.sh
```

编译当前包：

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select wpr_simulation2
source install/setup.bash
```

确认包和可执行程序是否可见：

```bash
ros2 pkg list | grep wpr_simulation2
ros2 pkg executables wpr_simulation2
```

## 先跑起来：最小体验流程

终端 1：启动简单场景。

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 launch wpr_simulation2 wpb_simple.launch.py
```

你应该能看到 Gazebo 打开，场景中有机器人和书架。

![wpb_simple pic](./media/wpb_simple.png)

终端 2：查看 ROS2 话题。

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws
source install/setup.bash

ros2 topic list
ros2 topic hz /scan
ros2 topic echo /cmd_vel
```

终端 3：用键盘控制机器人。

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws
source install/setup.bash
ros2 run wpr_simulation2 keyboard_vel_cmd
```

按键说明：

| 按键 | 作用 |
|---|---|
| `w` / `s` | 前进 / 后退 |
| `a` / `d` | 左移 / 右移 |
| `q` / `e` | 左转 / 右转 |
| `space` | 刹车 |
| `x` | 退出 |

## 你应该按什么顺序学习

建议不要一上来直接做导航。先把 ROS2 的基本通信和机器人常用话题跑通，再进入 SLAM/Nav2。

| 阶段 | 目标 | 推荐文件 | 推荐命令 |
|---|---|---|---|
| 1 | 认识节点、日志、构建方式 | `demo_cpp/3_my_node.cpp` | 主要阅读代码 |
| 2 | 学习 topic 发布/订阅 | `demo_cpp/3_publisher_node.cpp`、`demo_cpp/3_subscriber_node.cpp` | `ros2 run wpr_simulation2 3_publisher_node` / `3_subscriber_node` |
| 3 | 控制机器人底盘 | `demo_cpp/4_velocity_command.cpp` | `ros2 run wpr_simulation2 4_velocity_command` |
| 4 | 读取激光雷达 | `demo_cpp/5_lidar_data.cpp` | `ros2 run wpr_simulation2 5_lidar_data` |
| 5 | 雷达避障行为 | `demo_cpp/5_lidar_behavior.cpp` | `ros2 run wpr_simulation2 5_lidar_behavior` |
| 6 | 读取 IMU 姿态 | `demo_cpp/6_imu_data.cpp` | `ros2 run wpr_simulation2 6_imu_data` |
| 7 | IMU 控制行为 | `demo_cpp/6_imu_behavior.cpp` | `ros2 run wpr_simulation2 6_imu_behavior` |
| 8 | SLAM 建图 | `launch/slam.launch.py` | `ros2 launch wpr_simulation2 slam.launch.py` |
| 9 | Nav2 导航 | `launch/navigation.launch.py`、`demo_cpp/demo_nav2_client.cpp` | `ros2 launch wpr_simulation2 navigation.launch.py` |
| 10 | 图像处理 | `demo_cpp/9_cv_image.cpp`、`9_cv_hsv.cpp`、`9_cv_follow.cpp` | 先启动视觉场景，再运行对应节点 |
| 11 | 点云和物体检测 | `demo_cpp/10_pc_data.cpp`、`10_pc_objects.cpp` | 先启动桌面/物体场景 |
| 12 | 机械臂和抓取 | `demo_cpp/11_mani_ctrl.cpp`、`11_grab_object.cpp`、`12_fetch.cpp` | 先启动机械臂场景 |

## 项目目录怎么读

| 目录/文件 | 作用 |
|---|---|
| `launch/` | 完整仿真场景，例如简单场景、SLAM、导航、桌面物体、机械臂 |
| `demo_launch/` | 课程章节用的 launch 示例，部分依赖课程中的其他包 |
| `demo_cpp/` | 主要学习代码，按章节编号 |
| `src/` | 仿真辅助节点，例如键盘控制、物体发布、抓取模拟、人脸检测 |
| `config/` | Nav2、控制器等配置文件 |
| `worlds/` | Gazebo 世界文件 |
| `models/`、`meshes/` | Gazebo 模型和三维网格 |
| `rviz/` | RViz 显示配置 |
| `maps/` | 导航地图保存目录，默认仓库中没有地图文件 |
| `msg/Object.msg` | 自定义消息，用于发布识别到的物体位置 |

## 常用场景启动命令

简单场景，适合学习 `/cmd_vel`、`/scan`、`/imu/data`：

```bash
ros2 launch wpr_simulation2 wpb_simple.launch.py
```

RoboCup Home 场景，适合 SLAM 和导航：

```bash
ros2 launch wpr_simulation2 robocup_home.launch.py
```

SLAM 建图，自动启动 Gazebo、SLAM Toolbox 和 RViz：

```bash
ros2 launch wpr_simulation2 slam.launch.py
```

Nav2 导航，要求已经有 `maps/map.yaml`：

```bash
ros2 launch wpr_simulation2 navigation.launch.py
```

桌面物体/点云场景：

```bash
ros2 launch wpr_simulation2 wpb_table.launch.py
```

带物体检测发布的场景：

```bash
ros2 launch wpr_simulation2 wpb_objects.launch.py
```

彩球视觉跟踪场景：

```bash
ros2 launch wpr_simulation2 wpb_balls.launch.py
```

人脸视觉场景：

```bash
ros2 launch wpr_simulation2 wpb_face.launch.py
```

机械臂场景：

```bash
ros2 launch wpr_simulation2 wpb_mani.launch.py
```

## 基础 topic 示例

先分别打开两个终端。

终端 1：订阅 `/my_topic`。

```bash
ros2 run wpr_simulation2 3_subscriber_node
```

终端 2：发布 `/my_topic`。

```bash
ros2 run wpr_simulation2 3_publisher_node
```

你会看到 subscriber 终端持续打印 `Hello World!`。这就是 ROS2 最基础的 topic 通信模型：

```text
publisher_node --/my_topic--> subscriber_node
```

注意：`demo_launch/3_pub_sub.launch.py` 中写的是课程里的 `topic_pkg`，不是当前包 `wpr_simulation2`。如果你没有 `topic_pkg`，不要直接运行这个 launch。

## 机器人速度控制

先启动仿真：

```bash
ros2 launch wpr_simulation2 wpb_simple.launch.py
```

再运行速度发布节点：

```bash
ros2 run wpr_simulation2 4_velocity_command
```

这个节点会持续向 `/cmd_vel` 发布 `geometry_msgs/msg/Twist`，机器人会按照消息中的线速度和角速度运动。

你也可以手动发布一次速度指令：

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.3}}" -r 10
```

停止机器人：

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}" --once
```

## 传感器学习

启动简单场景：

```bash
ros2 launch wpr_simulation2 wpb_simple.launch.py
```

观察激光雷达：

```bash
ros2 topic hz /scan
ros2 run wpr_simulation2 5_lidar_data
```

运行简单避障：

```bash
ros2 run wpr_simulation2 5_lidar_behavior
```

观察 IMU：

```bash
ros2 topic hz /imu/data
ros2 run wpr_simulation2 6_imu_data
```

运行 IMU 行为示例：

```bash
ros2 run wpr_simulation2 6_imu_behavior
```

## SLAM 建图

启动 SLAM：

```bash
ros2 launch wpr_simulation2 slam.launch.py
```

另开终端控制机器人走完整个房间：

```bash
ros2 run wpr_simulation2 keyboard_vel_cmd
```

地图较完整后保存地图。`navigation.launch.py` 默认会从包的安装目录读取 `maps/map.yaml`，所以可以直接保存到安装目录：

```bash
cd ~/ros2_ws
source install/setup.bash
MAP_DIR=$(ros2 pkg prefix wpr_simulation2)/share/wpr_simulation2/maps
mkdir -p "$MAP_DIR"
ros2 run nav2_map_server map_saver_cli -f "$MAP_DIR/map"
```

保存后应该能看到：

```text
map.yaml
map.pgm
```

如果你希望把地图也保存到源码目录，方便以后提交或备份，可以复制一份：

```bash
cp "$MAP_DIR"/map.* ~/ros2_ws/src/wpr_simulation2/maps/
```

![wpb_gmapping pic](./media/wpb_gmapping.png)

## Nav2 导航

先确认地图存在：

```bash
ls $(ros2 pkg prefix wpr_simulation2)/share/wpr_simulation2/maps
```

启动导航：

```bash
ros2 launch wpr_simulation2 navigation.launch.py
```

在 RViz 中一般按这个顺序操作：

1. 等 Nav2 节点启动完成。
2. 使用 `2D Pose Estimate` 给机器人设置初始位姿。
3. 使用 `Nav2 Goal` 指定目标点。
4. 观察全局路径、局部路径和机器人运动。

也可以用代码发送 Nav2 action 目标：

```bash
ros2 run wpr_simulation2 demo_nav2_client
```

![wpb_navigation pic](./media/wpb_navigation.png)

## 视觉和点云

图像话题常用：

```bash
ros2 topic hz /kinect2/qhd/image_raw
```

查看原始图像：

```bash
ros2 launch wpr_simulation2 wpb_face.launch.py
ros2 run wpr_simulation2 9_cv_image
```

HSV 颜色分割：

```bash
ros2 launch wpr_simulation2 wpb_balls.launch.py
ros2 run wpr_simulation2 9_cv_hsv
```

颜色目标跟随：

```bash
ros2 launch wpr_simulation2 wpb_balls.launch.py
ros2 run wpr_simulation2 9_cv_follow
```

人脸检测示例需要两个节点配合：

```bash
ros2 launch wpr_simulation2 wpb_face.launch.py
ros2 run wpr_simulation2 face_detector.py
ros2 run wpr_simulation2 9_cv_face_detect
```

点云话题常用：

```bash
ros2 topic hz /kinect2/sd/points
```

读取点云：

```bash
ros2 launch wpr_simulation2 wpb_table.launch.py
ros2 run wpr_simulation2 10_pc_data
```

识别桌面物体：

```bash
ros2 launch wpr_simulation2 wpb_objects.launch.py
ros2 run wpr_simulation2 10_pc_objects
```

注意：视觉 demo 会打开 OpenCV 窗口，需要桌面图形环境。

## 机械臂和抓取

启动机械臂场景：

```bash
ros2 launch wpr_simulation2 wpb_mani.launch.py
```

运行机械臂控制示例：

```bash
ros2 run wpr_simulation2 11_mani_ctrl
```

这个节点会向 `/wpb_home/mani_ctrl` 发布 `sensor_msgs/msg/JointState`，控制升降和夹爪。

桌面物体检测和抓取相关话题：

| 话题 | 类型/作用 |
|---|---|
| `/wpb_home/mani_ctrl` | 机械臂控制 |
| `/wpb_home/objects_3d` | 识别到的物体 |
| `/wpb_home/behavior` | 行为指令，例如开始抓取 |
| `/wpb_home/grab_result` | 抓取结果 |

如果要跑完整 fetch 示例，需要导航地图、`wp_map_tools` 点位工具、物体检测和抓取模拟都准备好：

```bash
ros2 launch wpr_simulation2 demo_launch/12_home.launch.py
ros2 run wpr_simulation2 12_fetch
```

## 常用 ROS2 调试命令

查看节点：

```bash
ros2 node list
ros2 node info /节点名
```

查看话题：

```bash
ros2 topic list
ros2 topic info /cmd_vel
ros2 topic echo /cmd_vel
ros2 topic hz /scan
```

查看消息类型：

```bash
ros2 interface show geometry_msgs/msg/Twist
ros2 interface show sensor_msgs/msg/LaserScan
ros2 interface show sensor_msgs/msg/Imu
ros2 interface show wpr_simulation2/msg/Object
```

查看 TF：

```bash
ros2 run tf2_tools view_frames
```

查看 Nav2 action：

```bash
ros2 action list
ros2 action info /navigate_to_pose
ros2 interface show nav2_msgs/action/NavigateToPose
```

## 关键话题速查

| 话题 | 消息类型 | 用途 |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 底盘速度控制 |
| `/scan` | `sensor_msgs/msg/LaserScan` | 激光雷达 |
| `/imu/data` | `sensor_msgs/msg/Imu` | IMU 姿态和角速度 |
| `/odom` | `nav_msgs/msg/Odometry` | 里程计 |
| `/tf`、`/tf_static` | `tf2_msgs/msg/TFMessage` | 坐标变换 |
| `/kinect2/qhd/image_raw` | `sensor_msgs/msg/Image` | RGB 图像 |
| `/kinect2/sd/points` | `sensor_msgs/msg/PointCloud2` | 深度点云 |
| `/wpb_home/objects_3d` | `wpr_simulation2/msg/Object` | 物体检测结果 |
| `/wpb_home/mani_ctrl` | `sensor_msgs/msg/JointState` | 机械臂控制 |
| `/waterplus/navi_waypoint` | `std_msgs/msg/String` | 课程点位导航指令，需要 `wp_map_tools` |
| `/waterplus/navi_result` | `std_msgs/msg/String` | 课程点位导航结果，需要 `wp_map_tools` |

## 修改代码后怎么重新运行

例如你修改了 `demo_cpp/4_velocity_command.cpp`：

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select wpr_simulation2
source install/setup.bash
ros2 run wpr_simulation2 4_velocity_command
```

如果你新增了 `.cpp` 文件，需要同时修改 `CMakeLists.txt`：

1. `add_executable(...)` 添加目标。
2. `ament_target_dependencies(...)` 添加依赖。
3. `install(TARGETS ... DESTINATION lib/${PROJECT_NAME})` 安装目标。

## 容易踩的坑

| 现象 | 可能原因 | 处理方式 |
|---|---|---|
| `Package 'wpr_simulation2' not found` | 当前终端没有 source 工作空间 | `cd ~/ros2_ws && source install/setup.bash` |
| `navigation.launch.py` 找不到 `map.yaml` | 还没有保存地图 | 先运行 SLAM，并用 `map_saver_cli` 保存地图 |
| Gazebo 里模型显示异常 | Gazebo 模型资源没有安装到 `~/.gazebo` | 重新运行 `scripts/install_for_humble.sh` |
| `wp_map_tools` 找不到 | 这是课程配套的额外包，不在本仓库里 | 先跳过点位导航示例，或安装课程配套包 |
| `demo_launch/3_pub_sub.launch.py` 启动失败 | 该 launch 使用的是 `topic_pkg` | 当前包内请手动运行 `3_publisher_node` 和 `3_subscriber_node` |
| `ros2 run wpr_simulation2 3_my_node` 找不到 | 该目标在当前 `CMakeLists.txt` 中没有安装 | 作为代码阅读，或把 `3_my_node` 加入 install targets |
| OpenCV 窗口打不开 | 没有桌面图形环境或远程终端不支持显示 | 在本机桌面运行，或配置 X11/显示转发 |

## 学习时的核心理解

这个包的重点不是“背命令”，而是理解机器人系统里每一层在干什么：

```text
Gazebo 仿真世界
    |
    | 传感器数据：/scan、/imu/data、/kinect2/qhd/image_raw、/kinect2/sd/points
    v
ROS2 节点
    |
    | 控制指令：/cmd_vel、/wpb_home/mani_ctrl、Nav2 action
    v
机器人模型运动、建图、导航、识别和抓取
```

从最简单的 topic 开始，把每个示例都和 `ros2 topic list`、`ros2 topic echo`、`ros2 node list` 对照起来看，会比单独看代码更容易建立直觉。
