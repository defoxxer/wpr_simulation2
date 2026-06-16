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

# os 模块用于拼接路径，例如把包路径、launch 目录、rviz 文件名组合成完整路径。
import os
# get_package_share_directory 用于根据 ROS2 包名找到安装后的 share 目录。
from ament_index_python.packages import get_package_share_directory
# LaunchDescription 是 ROS2 launch 文件最终返回的“启动清单”。
from launch import LaunchDescription
# IncludeLaunchDescription 用于在当前 launch 文件中嵌套启动另一个 launch 文件。
from launch.actions import IncludeLaunchDescription
# PythonLaunchDescriptionSource 表示被包含的 launch 文件是 Python 格式。
from launch.launch_description_sources import PythonLaunchDescriptionSource
# Node 用于在 launch 文件中启动一个 ROS2 节点。
from launch_ros.actions import Node

# ROS2 launch 系统会调用这个函数，并使用它返回的 LaunchDescription 来启动所有动作。
def generate_launch_description():
    # 找到 wpr_simulation2 包安装后的 share 目录，再拼接 launch 子目录。
    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')

    # 创建一个“包含其他 launch 文件”的动作，用来启动 Gazebo 仿真环境。
    # robocup_home.launch.py 会启动 Gazebo、机器人模型和家居场景物体。
    gazebo_cmd = IncludeLaunchDescription(
        # 指定被包含的 launch 文件来源是 Python launch 文件。
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'robocup_home.launch.py')
        )
    )

    # 创建 SLAM Toolbox 节点，用于根据 /scan、/odom、TF 等信息实时建图。
    slam_cmd = Node(
        # package 指定节点来自 slam_toolbox 包。
        package="slam_toolbox",
        # executable 指定要运行同步模式的 SLAM Toolbox 节点。
        executable="sync_slam_toolbox_node",
        # parameters 用来给 SLAM 节点传入参数。
        parameters=[{
            # 仿真中必须使用 Gazebo 发布的仿真时间，而不是电脑真实时间。
            "use_sim_time": True,
            # base_frame 是机器人底盘坐标系，代表机器人自身位置。
            "base_frame": "base_footprint",
            # odom_frame 是里程计坐标系，由底盘/仿真插件发布 odom -> base_footprint。
            "odom_frame": "odom",
            # map_frame 是 SLAM 创建的地图坐标系，建图结果会发布在 map 坐标系下。
            "map_frame": "map"
        }]
    )

    # 创建 RViz2 节点，用于可视化地图、激光雷达、机器人模型和 TF。
    rviz_cmd = Node(
        # package 指定节点来自 rviz2 包。
        package='rviz2',
        # executable 指定要启动 rviz2 可执行程序。
        executable='rviz2',
        # name 指定 ROS2 节点名，运行后可以通过 ros2 node list 看到 /rviz2。
        name='rviz2',
        # -d 参数表示让 RViz 启动时加载指定配置文件。
        arguments=[
            '-d',
            [os.path.join(
                # 找到 wpr_simulation2 包的 share 目录。
                get_package_share_directory('wpr_simulation2'),
                # 进入 rviz 配置目录。
                'rviz',
                # 加载专门用于 SLAM 的 RViz 显示配置。
                'slam.rviz'
            )]
        ]
    )

    # 创建 LaunchDescription 对象，用来收集本文件要启动的所有动作。
    ld = LaunchDescription()

    # 添加 Gazebo 场景启动动作：先启动仿真环境和机器人。
    ld.add_action(gazebo_cmd)
    # 添加 SLAM 节点启动动作：开始根据传感器数据创建地图。
    ld.add_action(slam_cmd)
    # 添加 RViz2 启动动作：打开可视化界面观察建图过程。
    ld.add_action(rviz_cmd)

    # 返回完整启动清单，ROS2 launch 系统会按清单启动上面的动作。
    return ld
