#!/usr/bin/env python3
#
# Copyright 2023 6-robot.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Authors: Zhang Wanjie

# os 模块用于拼接文件路径，例如把包路径、launch 目录和 world 文件名组合起来。
import os

# get_package_share_directory 用于根据 ROS2 包名找到安装后的 share 目录。
from ament_index_python.packages import get_package_share_directory

# LaunchDescription 是 ROS2 launch 文件最终返回的启动动作集合。
from launch import LaunchDescription

# IncludeLaunchDescription 用于在当前 launch 文件中包含并启动另一个 launch 文件。
from launch.actions import IncludeLaunchDescription

# PythonLaunchDescriptionSource 表示被包含的 launch 文件是 Python 格式。
from launch.launch_description_sources import PythonLaunchDescriptionSource

# LaunchConfiguration 用于读取 launch 参数，这里创建了 use_sim_time 参数。
from launch.substitutions import LaunchConfiguration

# Node 用于直接启动 ROS2 节点；本文件当前没有直接使用 Node。
from launch_ros.actions import Node

# OpaqueFunction 可用于在 launch 执行时运行自定义 Python 函数；本文件当前没有使用。
from launch.actions import OpaqueFunction

# time 模块可用于延时或时间相关逻辑；本文件当前没有使用。
import time


# ROS2 launch 系统会调用这个函数，并使用返回的 LaunchDescription 启动所有动作。
def generate_launch_description():
    # 找到 wpr_simulation2 包安装后的 share 目录，再拼接 launch 子目录。
    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')
    # 找到 gazebo_ros 包安装后的 share 目录，后面要从这里加载 gzserver/gzclient 的 launch 文件。
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    # 创建 use_sim_time 这个 launch 配置项，默认值为 true，表示使用 Gazebo 仿真时间。
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    # 拼接 RoboCup Home 仿真世界文件的完整路径。
    world = os.path.join(
        # 找到 wpr_simulation2 包安装后的 share 目录。
        get_package_share_directory('wpr_simulation2'),
        # 进入 worlds 目录，里面存放 Gazebo 世界文件。
        'worlds',
        # 指定要加载的 Gazebo 世界文件。
        'robocup_home.world'
    )

    # 创建 gzserver 启动动作，gzserver 是 Gazebo 的仿真服务器，负责物理计算和插件运行。
    gzserver_cmd = IncludeLaunchDescription(
        # 指定要包含的 gzserver.launch.py 文件。
        PythonLaunchDescriptionSource(
            # 拼接 gazebo_ros 包中 gzserver.launch.py 的完整路径。
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        # 把上面拼好的 world 文件路径传给 gzserver，让 Gazebo 加载 RoboCup Home 场景。
        launch_arguments={'world': world}.items()
    )

    # 创建 gzclient 启动动作，gzclient 是 Gazebo 的图形界面客户端。
    gzclient_cmd = IncludeLaunchDescription(
        # 指定要包含的 gzclient.launch.py 文件。
        PythonLaunchDescriptionSource(
            # 拼接 gazebo_ros 包中 gzclient.launch.py 的完整路径。
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    # 创建机器人生成动作，通过包含 spawn_wpb_lidar.launch.py 把机器人放进 Gazebo。
    spawn_robot_cmd = IncludeLaunchDescription(
        # 指定用于生成带激光雷达 WPB 机器人的 launch 文件。
        PythonLaunchDescriptionSource(
            # 拼接当前包中 spawn_wpb_lidar.launch.py 的完整路径。
            os.path.join(launch_file_dir, 'spawn_wpb_lidar.launch.py')
        ),
        # 给机器人生成 launch 文件传入初始位姿参数。
        launch_arguments={
            # 机器人初始 x 坐标，单位通常是米。
            'pose_x': '-6.0',
            # 机器人初始 y 坐标，单位通常是米。
            'pose_y': '-0.5',
            # 机器人初始朝向角，单位通常是弧度。
            'pose_theta': '0.0'
        }.items()
    )

    # 创建家具/物体生成动作，通过包含 spawn_objects.launch.py 把场景物体放进 Gazebo。
    spawn_objects = IncludeLaunchDescription(
        # 指定用于生成床、沙发、桌子、柜子等物体的 launch 文件。
        PythonLaunchDescriptionSource(
            # 拼接当前包中 spawn_objects.launch.py 的完整路径。
            os.path.join(launch_file_dir, 'spawn_objects.launch.py')
        )
    )

    # 创建 LaunchDescription 对象，用来收集本文件要启动的所有动作。
    ld = LaunchDescription()

    # 添加 gzserver 动作：先启动 Gazebo 仿真服务器并加载 world。
    ld.add_action(gzserver_cmd)
    # 添加 gzclient 动作：打开 Gazebo 图形界面。
    ld.add_action(gzclient_cmd)
    # 添加机器人生成动作：把 WPB 机器人放到指定初始位置。
    ld.add_action(spawn_robot_cmd)
    # 添加场景物体生成动作：把 RoboCup Home 家居物体放入仿真世界。
    ld.add_action(spawn_objects)

    # 返回完整启动清单，ROS2 launch 系统会按清单启动上面的动作。
    return ld
