# Nav2 参数配置学习笔记

## 0. 用 `rqt_reconfigure` 实时调参

学习 Nav2 时，强烈建议配合 `rqt_reconfigure` 使用。它可以在导航运行过程中直接修改一部分动态参数，然后你在 RViz2 里立刻观察效果，比每次改 YAML、重新 build、重新 launch 快很多。

启动导航后，另开一个终端：

```bash
cd ~/WorkSpace/ros2/ros2_ws
source install/setup.bash
ros2 run rqt_reconfigure rqt_reconfigure
```

如果系统提示找不到包，可以先安装：

```bash
sudo apt install ros-humble-rqt-reconfigure
```

打开后，可以重点看这些节点：

```text
/controller_server
/local_costmap/local_costmap
/global_costmap/global_costmap
/velocity_smoother
/planner_server
/behavior_server
```

适合实时尝试的参数包括：

```text
DWB 局部规划器速度：max_vel_x、max_vel_theta、min_speed_theta
DWB 轨迹评分权重：PathDist.scale、GoalDist.scale、RotateToGoal.scale
目标容差：xy_goal_tolerance、yaw_goal_tolerance
进度检查：required_movement_radius、movement_time_allowance
代价地图频率：update_frequency、publish_frequency
膨胀层：inflation_radius、cost_scaling_factor
速度平滑器：max_velocity、max_accel、max_decel
```

推荐调参流程：

1. 启动 `navigation.launch.py`。
2. 在 RViz2 里用 `2D Pose Estimate` 给机器人设置初始位姿。
3. 用 `Nav2 Goal` 给一个目标点。
4. 打开 `rqt_reconfigure`，边调参数边观察机器人速度、路径、局部代价地图和是否触发恢复行为。
5. 找到合适参数后，再把它们写回 `config/nav2_params.yaml`。

注意：`rqt_reconfigure` 改的是当前运行中的参数，**不会自动保存到 YAML 文件**。所以它更适合用来试参数；真正想长期保留，还是要手动同步到 `nav2_params.yaml`。

## 0.1 用启动参数切换局部控制器

当前项目已经把局部控制器做成了启动参数开关。默认使用 MPPI：

```bash
ros2 launch wpr_simulation2 navigation.launch.py
```

等价于：

```bash
ros2 launch wpr_simulation2 navigation.launch.py local_planner:=mppi
```

如果想切回 DWB：

```bash
ros2 launch wpr_simulation2 navigation.launch.py local_planner:=dwb
```

相关配置文件：

```text
config/nav2_params.yaml              通用 Nav2 参数
config/nav2_controller_mppi.yaml     MPPI 局部控制器覆盖参数
config/nav2_controller_dwb.yaml      DWB 局部控制器覆盖参数
```

`navigation.launch.py` 会在启动时读取 `local_planner`，然后把通用参数和对应的控制器覆盖参数合并成一个临时 YAML 文件传给 Nav2。这样你就不用每次在同一个大 YAML 文件里手动复制/删除 DWB 或 MPPI 参数块。

这份文档专门解释 `wpr_simulation2` 项目里的导航配置文件：

```text
config/nav2_params.yaml
```

它会被下面这个 launch 文件加载：

```text
launch/navigation.launch.py
```

你运行：

```bash
ros2 launch wpr_simulation2 navigation.launch.py
```

本质上做了三件事：

1. 启动 Gazebo 场景和机器人。
2. 启动 Nav2 导航系统。
3. 打开 RViz2，用来设置初始位姿和导航目标。

其中 Nav2 的很多行为，例如定位、规划、避障、速度控制、代价地图显示，都是通过 `nav2_params.yaml` 配置出来的。

## 1. 为什么加载一个 YAML 就能启动这么多功能

ROS2 里的参数文件通常长这样：

```yaml
node_name:
  ros__parameters:
    param_a: value_a
    param_b: value_b
```

第一层名字一般对应节点名，例如：

```yaml
amcl:
  ros__parameters:
    use_sim_time: True
```

意思是：

```text
把 use_sim_time 这个参数传给 amcl 节点
```

在 `navigation.launch.py` 里，项目把参数文件传给了 Nav2 官方的 bringup 启动文件：

```python
launch_arguments={
    'map': map_file,
    'use_sim_time': use_sim_time,
    'params_file': nav_param_file
}.items()
```

这里的 `params_file` 就是：

```text
config/nav2_params.yaml
```

所以你可以理解为：

```text
navigation.launch.py 负责启动 Nav2
nav2_params.yaml 负责告诉 Nav2 每个节点怎么工作
```

注意：`navigation.launch.py` 里用的是 `get_package_share_directory()`，它读取的是安装空间里的文件。也就是说，如果你改了源码目录下的 `config/nav2_params.yaml`，通常需要重新编译并重新 source：

```bash
cd ~/WorkSpace/ros2/ros2_ws
colcon build --packages-select wpr_simulation2
source install/setup.bash
```

如果你是用 `colcon build --symlink-install` 构建的，配置文件可能会以软链接形式安装，改源码后不一定每次都要重新 build，但重新 source 仍然是个好习惯。

## 2. Nav2 的整体工作流程

ROS1 里常见的是 `move_base`。ROS2 里对应的是 Nav2，也就是 Navigation2。

Nav2 不是一个单独节点，而是一组节点协作：

```text
RViz Nav2 Goal
    |
    v
bt_navigator
    |
    v
planner_server  生成全局路径
    |
    v
controller_server  跟踪路径并输出速度
    |
    v
/cmd_vel
    |
    v
Gazebo 底盘插件
    |
    v
机器人运动
```

同时，定位这条链路也一直在运行：

```text
/map + /scan + /odom + TF
    |
    v
amcl
    |
    v
发布 map -> odom
```

机器人模型和里程计相关的 TF 链大概是：

```text
map
  |
  | 由 AMCL 发布
  v
odom
  |
  | 由 Gazebo 底盘插件发布
  v
base_footprint
  |
  | 由 robot_state_publisher 发布
  v
base_link
  |
  v
laser_link / body_link / head_link ...
```

这就是为什么你启动导航后，需要先在 RViz 里点击 `2D Pose Estimate`。因为 AMCL 一开始不知道机器人在地图里的位置，你点初始位姿后，AMCL 才能根据激光雷达和地图匹配，开始发布 `map -> odom`。

## 3. `amcl`：机器人在地图里定位

配置块：

```yaml
amcl:
  ros__parameters:
```

AMCL 是自适应蒙特卡洛定位算法。简单说，它会撒很多“粒子”，每个粒子代表一种机器人可能的位置，然后根据激光雷达和地图匹配结果不断筛选。

常见相关参数：

```yaml
use_sim_time: True
```

使用 Gazebo 仿真时间。只要系统里有 Gazebo，导航、SLAM、RViz 这类节点通常都要统一使用仿真时间。

```yaml
base_frame_id: "base_footprint"
odom_frame_id: "odom"
global_frame_id: "map"
```

这三个参数定义了 AMCL 参与的坐标系：

```text
map -> odom -> base_footprint
```

AMCL 的核心职责就是根据定位结果发布：

```text
map -> odom
```

```yaml
scan_topic: "/scan"
```

AMCL 使用 `/scan` 激光雷达数据和地图进行匹配。

```yaml
robot_model_type: "nav2_amcl::OmniMotionModel"
```

这里使用的是全向运动模型。当前项目的控制器配置里 `max_vel_y: 0.0`，实际导航表现更接近普通差速/非全向底盘，但 AMCL 这里允许按全向模型估计运动误差。

```yaml
min_particles: 500
max_particles: 2000
```

粒子数量范围。粒子越多，定位可能更稳，但计算量更大。

```yaml
update_min_d: 0.25
update_min_a: 0.2
```

机器人移动超过一定距离或旋转超过一定角度后，AMCL 才更新一次定位。

```yaml
tf_broadcast: true
```

允许 AMCL 发布 TF。这个非常关键，因为 `map -> odom` 就靠它。

如果没有设置初始位姿，或者 AMCL 没定位成功，RViz 里就容易看到：

```text
No transform from base_link to map
```

## 4. `bt_navigator`：导航任务调度器

配置块：

```yaml
bt_navigator:
  ros__parameters:
```

`bt_navigator` 是 Nav2 的高层导航调度器。你在 RViz 里点 `Nav2 Goal` 后，目标会发送给它。

它不会直接控制电机，而是通过行为树组织流程：

```text
收到目标
规划路径
跟踪路径
判断是否到达
遇到问题时执行恢复行为
```

常见参数：

```yaml
global_frame: "map"
robot_base_frame: "base_link"
odom_topic: "/odom"
```

这些告诉导航器使用哪个全局坐标系、哪个机器人底盘坐标系，以及从哪个话题读取里程计。

```yaml
plugin_lib_names:
```

这里列出行为树可以使用的插件，例如：

```text
计算路径
跟踪路径
旋转
等待
后退
清除代价地图
判断目标是否到达
```

初学阶段不需要逐个改这些插件。你先知道它们是“导航行为积木”就够了。

## 5. `controller_server`：局部路径跟踪和速度输出

配置块：

```yaml
controller_server:
  ros__parameters:
```

`controller_server` 负责让机器人沿着规划路径走。它会持续输出速度指令：

```text
/cmd_vel
```

当前项目使用的局部控制器是：

```yaml
FollowPath:
  plugin: "dwb_core::DWBLocalPlanner"
```

DWB 可以理解为：在当前机器人附近采样很多可能的速度轨迹，然后根据评分规则选一个最合适的速度。

### 速度限制

```yaml
max_vel_x: 0.26
max_vel_y: 0.0
max_vel_theta: 1.0
```

含义：

```text
max_vel_x      最大前进速度
max_vel_y      最大横向速度
max_vel_theta  最大旋转角速度
```

当前 `max_vel_y: 0.0`，说明导航控制时不允许机器人横向平移。

```yaml
acc_lim_x: 2.5
acc_lim_y: 0.0
acc_lim_theta: 3.2
```

这是加速度限制，影响机器人速度变化快慢。

如果机器人走得太慢，可以优先看：

```yaml
max_vel_x
max_vel_theta
max_speed_xy
```

如果机器人转得太猛，可以看：

```yaml
max_vel_theta
acc_lim_theta
RotateToGoal.scale
```

### 采样参数

```yaml
vx_samples: 20
vy_samples: 5
vtheta_samples: 20
sim_time: 1.7
```

含义：

```text
vx_samples      前进速度采样数量
vy_samples      横向速度采样数量
vtheta_samples  角速度采样数量
sim_time        每条候选轨迹向前模拟多久
```

采样越多，选择可能越细，但计算量越大。

### 评分器 critics

```yaml
critics: ["RotateToGoal", "Oscillation", "BaseObstacle", "GoalAlign", "PathAlign", "PathDist", "GoalDist"]
```

这些是 DWB 的评分规则：

```text
BaseObstacle   避开障碍物
PathAlign      尽量朝向路径方向
PathDist       尽量靠近全局路径
GoalAlign      接近目标时朝向目标方向
GoalDist       尽量靠近目标点
RotateToGoal   到达目标附近后调整最终朝向
Oscillation    避免来回抖动
```

后面的 `.scale` 是权重：

```yaml
PathAlign.scale: 32.0
GoalDist.scale: 24.0
RotateToGoal.scale: 32.0
```

权重越大，说明这项评分越重要。

## 6. `local_costmap`：机器人附近的局部代价地图

配置块：

```yaml
local_costmap:
  local_costmap:
    ros__parameters:
```

局部代价地图是机器人附近的一小块地图，跟着机器人移动。

当前配置：

```yaml
global_frame: "odom"
robot_base_frame: "base_link"
rolling_window: true
width: 3
height: 3
resolution: 0.05
```

含义：

```text
global_frame: odom       局部地图使用 odom 坐标系
rolling_window: true     地图窗口跟着机器人移动
width/height: 3          局部地图大小为 3m x 3m
resolution: 0.05         每个栅格 5cm
```

局部代价地图主要用于实时避障。你在 RViz 里看到机器人附近不断抖动、更新的彩色块，通常就是局部代价地图。

### voxel_layer

```yaml
voxel_layer:
  plugin: "nav2_costmap_2d::VoxelLayer"
  observation_sources: scan
```

这个层从传感器读取障碍物信息。当前来源是：

```yaml
scan:
  topic: "/scan"
  data_type: "LaserScan"
```

也就是使用激光雷达 `/scan` 更新障碍物。

```yaml
clearing: True
marking: True
```

含义：

```text
marking   把扫描到的障碍物标记到代价地图里
clearing  如果激光穿过去没有打到障碍物，就清除那条射线上的旧障碍物
```

### inflation_layer

```yaml
inflation_layer:
  plugin: "nav2_costmap_2d::InflationLayer"
  cost_scaling_factor: 3.0
  inflation_radius: 0.55
```

膨胀层会把障碍物向外扩一圈安全区域。

你在 RViz 里看到墙边和障碍物周围有浅蓝色、红紫色区域，就是膨胀层的效果。

```text
障碍物本体附近：代价高
离障碍物稍远：代价逐渐降低
空白区域：更适合通行
```

如果机器人离墙太近，可以增大：

```yaml
inflation_radius
```

如果机器人过于保守、不敢走窄路，可以适当减小：

```yaml
inflation_radius
robot_radius
```

但不要把 `robot_radius` 设置得比真实机器人小太多，否则容易碰撞。

## 7. `global_costmap`：全局代价地图

配置块：

```yaml
global_costmap:
  global_costmap:
    ros__parameters:
```

全局代价地图覆盖整张导航地图，主要用于全局路径规划。

当前配置：

```yaml
global_frame: "map"
robot_base_frame: "base_link"
track_unknown_space: true
plugins: ["static_layer", "obstacle_layer", "inflation_layer"]
```

含义：

```text
static_layer     使用 map_server 发布的静态地图
obstacle_layer   根据激光雷达加入动态障碍物
inflation_layer  给障碍物加安全膨胀区
```

全局代价地图和局部代价地图的区别：

```text
global_costmap  管整张地图，给 planner_server 规划大路线
local_costmap   管机器人附近，给 controller_server 实时避障
```

## 8. `map_server` 和 `map_saver`

`map_server` 负责加载已有地图：

```yaml
map_server:
  ros__parameters:
    yaml_filename: ""
```

这里虽然是空字符串，但 `navigation.launch.py` 运行时会把地图路径通过 launch 参数传进来：

```python
'map': map_file
```

当前项目使用的是：

```text
maps/map.yaml
```

`map_saver` 负责保存地图。它常用于 SLAM 建图之后，把 `/map` 保存成 `.yaml + .pgm` 文件。

```yaml
free_thresh_default: 0.25
occupied_thresh_default: 0.65
```

这些阈值决定保存地图时，哪些像素算空闲、哪些算障碍物。

## 9. `planner_server`：全局路径规划器

配置块：

```yaml
planner_server:
  ros__parameters:
```

当前使用的规划器是：

```yaml
GridBased:
  plugin: "nav2_navfn_planner/NavfnPlanner"
```

`NavfnPlanner` 是经典的栅格地图路径规划器。

```yaml
use_astar: false
```

表示不使用 A*，而是使用类似 Dijkstra 的方式规划。

```yaml
allow_unknown: true
```

允许规划器穿过未知区域。对于已经完整建好的室内地图，也可以根据需要改成 `false`，让机器人更保守。

```yaml
tolerance: 0.5
```

如果目标点刚好不可达，允许在目标附近一定范围内找可达点。

## 10. `smoother_server`：路径平滑

配置块：

```yaml
smoother_server:
  ros__parameters:
```

规划器生成的路径可能有折线和尖角，路径平滑器会尝试让路径更顺。

当前使用：

```yaml
simple_smoother:
  plugin: "nav2_smoother::SimpleSmoother"
```

初学阶段一般不用优先调整这里。等你发现路径明显生硬、转角不自然时，再回来看这部分。

## 11. `behavior_server`：恢复行为

配置块：

```yaml
behavior_server:
  ros__parameters:
```

当机器人卡住、规划失败、局部避障失败时，Nav2 可以执行恢复行为。

当前配置：

```yaml
behavior_plugins: ["spin", "backup", "drive_on_heading", "assisted_teleop", "wait"]
```

含义：

```text
spin             原地旋转
backup           后退
drive_on_heading 按某个方向移动
assisted_teleop  辅助遥控
wait             等待
```

这些行为通常由 `bt_navigator` 的行为树在合适时机调用。

## 12. `waypoint_follower`：多航点导航

配置块：

```yaml
waypoint_follower:
  ros__parameters:
```

这个节点负责按顺序执行多个导航点。

```yaml
loop_rate: 20
stop_on_failure: false
```

含义：

```text
loop_rate         航点执行循环频率
stop_on_failure   某个航点失败时是否停止整个任务
```

```yaml
waypoint_pause_duration: 200
```

表示到达航点后等待一小段时间，单位通常按插件实现解释。

## 13. `velocity_smoother`：速度平滑

配置块：

```yaml
velocity_smoother:
  ros__parameters:
```

控制器输出的速度可能变化比较快，速度平滑器可以让速度命令更连续。

```yaml
max_velocity: [0.26, 0.0, 1.0]
min_velocity: [-0.26, 0.0, -1.0]
max_accel: [2.5, 0.0, 3.2]
max_decel: [-2.5, 0.0, -3.2]
```

这几组参数分别限制：

```text
x 方向速度
y 方向速度
角速度
```

当前 `y` 方向都是 `0.0`，说明不允许横向移动。

```yaml
velocity_timeout: 1.0
```

如果超过一定时间没有收到新的速度指令，就停止输出，避免机器人继续沿着旧命令运动。

## 14. `robot_state_publisher`

配置块：

```yaml
robot_state_publisher:
  ros__parameters:
    use_sim_time: True
```

`robot_state_publisher` 根据机器人模型发布机器人内部 TF，例如：

```text
base_footprint -> base_link
base_link -> laser_link
base_link -> body_link
```

在这个项目里，真正启动 `robot_state_publisher` 的地方是：

```text
launch/spawn_wpb_lidar.launch.py
```

`nav2_params.yaml` 里这段主要是给同名节点提供参数。

## 15. RViz 里常见图层怎么对应这些节点

你在 RViz 里看到的内容，大多能对应到 Nav2 的某个节点或话题：

```text
地图 /map
  来自 map_server

绿色粒子云 /particle_cloud
  来自 amcl

全局路径 /plan
  来自 planner_server

局部路径 /local_plan
  来自 controller_server

全局代价地图 /global_costmap/costmap
  来自 global_costmap

局部代价地图 /local_costmap/costmap
  来自 local_costmap

速度指令 /cmd_vel
  来自 controller_server 或 velocity_smoother
```

颜色大致可以这样理解：

```text
黑色/深色       障碍物或墙
红紫色          高代价区域，离障碍物近
浅蓝色/浅色     膨胀区域，属于安全缓冲区
白色            可通行区域
绿色小点        AMCL 粒子云，表示机器人可能位置
紫色曲线        规划出的导航路径
```

## 16. 常用排查命令

查看 Nav2 节点：

```bash
ros2 node list
```

查看话题：

```bash
ros2 topic list
```

查看机器人是否在输出速度：

```bash
ros2 topic echo /cmd_vel
```

查看激光雷达是否有数据：

```bash
ros2 topic hz /scan
```

查看里程计：

```bash
ros2 topic echo /odom
```

检查 `odom -> base_footprint`：

```bash
ros2 run tf2_ros tf2_echo odom base_footprint
```

检查 `map -> odom`：

```bash
ros2 run tf2_ros tf2_echo map odom
```

如果 `odom -> base_footprint` 有，但 `map -> odom` 没有，通常说明 AMCL 还没有定位成功，需要在 RViz 里设置 `2D Pose Estimate`。

查看某个节点的参数：

```bash
ros2 param list /amcl
ros2 param get /amcl base_frame_id
```

查看生命周期节点状态：

```bash
ros2 lifecycle nodes
ros2 lifecycle get /amcl
```

## 17. 初学阶段最值得改的参数

建议你每次只改一两个参数，然后重新启动观察变化。

### 机器人走得太慢

可以看：

```yaml
controller_server:
  FollowPath:
    max_vel_x
    max_vel_theta
    max_speed_xy

velocity_smoother:
  max_velocity
```

### 机器人离墙太近

可以看：

```yaml
local_costmap:
  inflation_layer:
    inflation_radius

global_costmap:
  inflation_layer:
    inflation_radius

robot_radius
```

### 机器人太保守，不敢过窄路

可以适当减小：

```yaml
inflation_radius
cost_scaling_factor
robot_radius
```

但要注意真实机器人尺寸，不能只为了能走过去就把安全半径调得很小。

### 路径贴墙或绕路奇怪

可以看：

```yaml
global_costmap
local_costmap
planner_server
controller_server FollowPath critics
```

其中最常见的是代价地图膨胀参数和 DWB critic 权重影响路径选择。

### 到目标点后朝向调整很慢或抖动

可以看：

```yaml
general_goal_checker:
  yaw_goal_tolerance

FollowPath:
  RotateToGoal.scale
  max_vel_theta
  min_speed_theta
  acc_lim_theta
```

### 初始启动 RViz 报 TF 错误

优先检查：

```text
有没有点 2D Pose Estimate
map -> odom 是否存在
odom -> base_footprint 是否存在
base_footprint -> base_link 是否存在
```

## 18. 推荐学习顺序

你可以按这个顺序理解 Nav2：

1. 先理解 TF：`map -> odom -> base_footprint -> base_link`。
2. 再理解 AMCL：为什么要设置初始位姿，粒子云是什么。
3. 再理解 Costmap：为什么地图上有浅蓝色和红紫色区域。
4. 再理解 Planner：全局路径是怎么来的。
5. 再理解 Controller：机器人为什么沿路径走，为什么会避障。
6. 最后再看 Behavior Tree：导航失败时为什么会旋转、后退、清地图。

如果只记一句话：

```text
Nav2 = 定位 AMCL + 地图 Costmap + 路径规划 Planner + 路径跟踪 Controller + 行为树 Navigator
```
