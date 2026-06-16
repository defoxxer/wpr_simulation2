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

# os 模块用于拼接模型文件路径。
import os

# get_package_share_directory 用于根据 ROS2 包名找到安装后的 share 目录。
from ament_index_python.packages import get_package_share_directory

# LaunchDescription 是 ROS2 launch 文件最终返回的启动动作集合。
from launch import LaunchDescription

# IncludeLaunchDescription 可用于包含其他 launch 文件；本文件当前没有使用。
from launch.actions import IncludeLaunchDescription

# TimerAction 用于延迟启动一组动作，避免所有物体同时生成导致 Gazebo 服务压力过大。
from launch.actions import TimerAction

# PythonLaunchDescriptionSource 表示被包含的 launch 文件是 Python 格式；本文件当前没有使用。
from launch.launch_description_sources import PythonLaunchDescriptionSource

# LaunchConfiguration 用于读取 launch 参数；本文件当前没有使用。
from launch.substitutions import LaunchConfiguration

# Node 用于在 launch 文件中启动一个 ROS2 节点。
from launch_ros.actions import Node


# ROS2 launch 系统会调用这个函数，并使用返回的 LaunchDescription 启动所有动作。
def generate_launch_description():
    # 创建床模型生成节点。
    spawn_bed = Node(
        # gazebo_ros 包提供 spawn_entity.py，用于向 Gazebo 插入模型。
        package='gazebo_ros',
        # spawn_entity.py 会调用 Gazebo 的 /spawn_entity 服务生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # arguments 是传给 spawn_entity.py 的命令行参数。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 bed.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'bed.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给床模型命名为 bed。
            'bed',
            # -x 后面指定床模型的 x 坐标。
            '-x',
            # 床模型放在 x=5.0 米的位置。
            '5.0',
            # -y 后面指定床模型的 y 坐标。
            '-y',
            # 床模型放在 y=-3.9 米的位置。
            '-3.9',
            # -Y 后面指定床模型绕 Z 轴的朝向角。
            '-Y',
            # 3.1415926 约等于 pi，表示朝向旋转 180 度。
            '3.1415926'
        ]
    )

    # 创建沙发模型生成节点。
    spawn_sofa = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入沙发模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 sofa.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'sofa.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给沙发模型命名为 sofa。
            'sofa',
            # 指定沙发 x 坐标参数名。
            '-x',
            # 沙发模型放在 x=-1.0 米的位置。
            '-1.0',
            # 指定沙发 y 坐标参数名。
            '-y',
            # 沙发模型放在 y=-3.9 米的位置。
            '-3.9',
            # 指定沙发朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建茶几模型生成节点。
    spawn_tea_table = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入茶几模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 tea_table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'tea_table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给茶几模型命名为 tea_table。
            'tea_table',
            # 指定茶几 x 坐标参数名。
            '-x',
            # 茶几模型放在 x=-2.1 米的位置。
            '-2.1',
            # 指定茶几 y 坐标参数名。
            '-y',
            # 茶几模型放在 y=-2.2 米的位置。
            '-2.2',
            # 指定茶几朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建书架模型生成节点。
    spawn_bookshelft = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入书架模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 bookshelft.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'bookshelft.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给书架模型命名为 bookshelft。
            'bookshelft',
            # 指定书架 x 坐标参数名。
            '-x',
            # 书架模型放在 x=2.0 米的位置。
            '2.0',
            # 指定书架 y 坐标参数名。
            '-y',
            # 书架模型放在 y=-0.55 米的位置。
            '-0.55',
            # 指定书架朝向角参数名。
            '-Y',
            # -1.57 约等于 -pi/2，表示朝向旋转 -90 度。
            '-1.57'
        ]
    )

    # 创建厨房桌子模型生成节点。
    spawn_kitchen_table = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入厨房桌子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给厨房桌子命名为 kitchen_table。
            'kitchen_table',
            # 指定厨房桌子 x 坐标参数名。
            '-x',
            # 厨房桌子放在 x=-3.5 米的位置。
            '-3.5',
            # 指定厨房桌子 y 坐标参数名。
            '-y',
            # 厨房桌子放在 y=3.7 米的位置。
            '3.7',
            # 指定厨房桌子朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建红色瓶子模型生成节点。
    spawn_red_bottle = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入红色瓶子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 red_bottle.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'bottles', 'red_bottle.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给红色瓶子命名为 red_bottle。
            'red_bottle',
            # 指定红色瓶子 x 坐标参数名。
            '-x',
            # 红色瓶子放在 x=-3.3 米的位置。
            '-3.3',
            # 指定红色瓶子 y 坐标参数名。
            '-y',
            # 红色瓶子放在 y=3.55 米的位置。
            '3.55',
            # -z 后面指定红色瓶子的高度坐标。
            '-z',
            # 红色瓶子放在 z=2 米的位置，用于放到桌面附近。
            '2'
        ]
    )

    # 创建绿色瓶子模型生成节点。
    spawn_green_bottle = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入绿色瓶子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 green_bottle.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'bottles', 'green_bottle.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给绿色瓶子命名为 green_bottle。
            'green_bottle',
            # 指定绿色瓶子 x 坐标参数名。
            '-x',
            # 绿色瓶子放在 x=-3.6 米的位置。
            '-3.6',
            # 指定绿色瓶子 y 坐标参数名。
            '-y',
            # 绿色瓶子放在 y=3.55 米的位置。
            '3.55',
            # -z 后面指定绿色瓶子的高度坐标。
            '-z',
            # 绿色瓶子放在 z=2 米的位置，用于放到桌面附近。
            '2'
        ]
    )

    # 创建第一个柜子模型生成节点。
    spawn_cupboard_0 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入柜子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 cupboard.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'cupboard.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第一个柜子命名为 cupboard_0。
            'cupboard_0',
            # 指定柜子 x 坐标参数名。
            '-x',
            # 第一个柜子放在 x=-2.0 米的位置。
            '-2.0',
            # 指定柜子 y 坐标参数名。
            '-y',
            # 第一个柜子放在 y=0.7 米的位置。
            '0.7',
            # 指定柜子朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第二个柜子模型生成节点。
    spawn_cupboard_1 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入柜子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 cupboard.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'cupboard.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第二个柜子命名为 cupboard_1。
            'cupboard_1',
            # 指定柜子 x 坐标参数名。
            '-x',
            # 第二个柜子放在 x=-1.3 米的位置。
            '-1.3',
            # 指定柜子 y 坐标参数名。
            '-y',
            # 第二个柜子放在 y=3.7 米的位置。
            '3.7',
            # 指定柜子朝向角参数名。
            '-Y',
            # -1.57 约等于 -pi/2，表示朝向旋转 -90 度。
            '-1.57'
        ]
    )

    # 创建第一张餐桌模型生成节点。
    spawn_dinning_table_0 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入餐桌模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第一张餐桌命名为 dinning_table_0。
            'dinning_table_0',
            # 指定餐桌 x 坐标参数名。
            '-x',
            # 第一张餐桌放在 x=1.5 米的位置。
            '1.5',
            # 指定餐桌 y 坐标参数名。
            '-y',
            # 第一张餐桌放在 y=1.5 米的位置。
            '1.5',
            # 指定餐桌朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第二张餐桌模型生成节点。
    spawn_dinning_table_1 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入餐桌模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第二张餐桌命名为 dinning_table_1。
            'dinning_table_1',
            # 指定餐桌 x 坐标参数名。
            '-x',
            # 第二张餐桌放在 x=1.5 米的位置。
            '1.5',
            # 指定餐桌 y 坐标参数名。
            '-y',
            # 第二张餐桌放在 y=2.0 米的位置。
            '2.0',
            # 指定餐桌朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第三张餐桌模型生成节点。
    spawn_dinning_table_2 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入餐桌模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第三张餐桌命名为 dinning_table_2。
            'dinning_table_2',
            # 指定餐桌 x 坐标参数名。
            '-x',
            # 第三张餐桌放在 x=2.7 米的位置。
            '2.7',
            # 指定餐桌 y 坐标参数名。
            '-y',
            # 第三张餐桌放在 y=1.5 米的位置。
            '1.5',
            # 指定餐桌朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第四张餐桌模型生成节点。
    spawn_dinning_table_3 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入餐桌模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 table.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'table.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第四张餐桌命名为 dinning_table_3。
            'dinning_table_3',
            # 指定餐桌 x 坐标参数名。
            '-x',
            # 第四张餐桌放在 x=2.7 米的位置。
            '2.7',
            # 指定餐桌 y 坐标参数名。
            '-y',
            # 第四张餐桌放在 y=2.0 米的位置。
            '2.0',
            # 指定餐桌朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第一把椅子模型生成节点。
    spawn_chair_0 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入椅子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 chair.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'chair.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第一把椅子命名为 chair_0。
            'chair_0',
            # 指定椅子 x 坐标参数名。
            '-x',
            # 第一把椅子放在 x=1.5 米的位置。
            '1.5',
            # 指定椅子 y 坐标参数名。
            '-y',
            # 第一把椅子放在 y=1.2 米的位置。
            '1.2',
            # 指定椅子朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第二把椅子模型生成节点。
    spawn_chair_1 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入椅子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 chair.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'chair.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第二把椅子命名为 chair_1。
            'chair_1',
            # 指定椅子 x 坐标参数名。
            '-x',
            # 第二把椅子放在 x=1.5 米的位置。
            '1.5',
            # 指定椅子 y 坐标参数名。
            '-y',
            # 第二把椅子放在 y=2.3 米的位置。
            '2.3',
            # 指定椅子朝向角参数名。
            '-Y',
            # -1.57 约等于 -pi/2，表示朝向旋转 -90 度。
            '-1.57'
        ]
    )

    # 创建第三把椅子模型生成节点。
    spawn_chair_2 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入椅子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 chair.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'chair.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第三把椅子命名为 chair_2。
            'chair_2',
            # 指定椅子 x 坐标参数名。
            '-x',
            # 第三把椅子放在 x=2.7 米的位置。
            '2.7',
            # 指定椅子 y 坐标参数名。
            '-y',
            # 第三把椅子放在 y=1.2 米的位置。
            '1.2',
            # 指定椅子朝向角参数名。
            '-Y',
            # 1.57 约等于 pi/2，表示朝向旋转 90 度。
            '1.57'
        ]
    )

    # 创建第四把椅子模型生成节点。
    spawn_chair_3 = Node(
        # 使用 gazebo_ros 包中的模型生成工具。
        package='gazebo_ros',
        # 启动 spawn_entity.py 生成实体。
        executable='spawn_entity.py',
        # 设置节点名为 spawn_entity。
        name='spawn_entity',
        # 传入椅子模型文件、实体名和初始位姿。
        arguments=[
            # -file 表示从模型文件加载实体 XML。
            '-file',
            # 拼接 chair.model 的完整路径。
            [os.path.join(get_package_share_directory('wpr_simulation2'), 'models', 'chair.model')],
            # -entity 后面指定 Gazebo 中实体的名字。
            '-entity',
            # 给第四把椅子命名为 chair_3。
            'chair_3',
            # 指定椅子 x 坐标参数名。
            '-x',
            # 第四把椅子放在 x=2.7 米的位置。
            '2.7',
            # 指定椅子 y 坐标参数名。
            '-y',
            # 第四把椅子放在 y=2.3 米的位置。
            '2.3',
            # 指定椅子朝向角参数名。
            '-Y',
            # -1.57 约等于 -pi/2，表示朝向旋转 -90 度。
            '-1.57'
        ]
    )

    # 创建 LaunchDescription 对象，用来收集本文件要启动的所有动作。
    ld = LaunchDescription()

    # 延迟 1 秒生成卧室/客厅区域物体，避免 Gazebo 刚启动时同时塞入过多模型。
    ld.add_action(TimerAction(period=1.0, actions=[spawn_bed, spawn_sofa, spawn_tea_table, spawn_bookshelft]))
    # 下面是不用 TimerAction、直接逐个添加动作的旧写法，当前保留为参考。
    # ld.add_action(spawn_bed)
    # ld.add_action(spawn_sofa)
    # ld.add_action(spawn_tea_table)
    # ld.add_action(spawn_bookshelft)

    # 延迟 2 秒生成厨房区域的桌子和柜子。
    ld.add_action(TimerAction(period=2.0, actions=[spawn_kitchen_table, spawn_cupboard_0, spawn_cupboard_1]))
    # 下面是不用 TimerAction、直接逐个添加动作的旧写法，当前保留为参考。
    # ld.add_action(spawn_kitchen_table)
    # ld.add_action(spawn_cupboard_0)
    # ld.add_action(spawn_cupboard_1)

    # 延迟 3 秒生成四张餐桌。
    ld.add_action(TimerAction(period=3.0, actions=[spawn_dinning_table_0, spawn_dinning_table_1, spawn_dinning_table_2, spawn_dinning_table_3]))
    # 下面是不用 TimerAction、直接逐个添加动作的旧写法，当前保留为参考。
    # ld.add_action(spawn_dinning_table_0)
    # ld.add_action(spawn_dinning_table_1)
    # ld.add_action(spawn_dinning_table_2)
    # ld.add_action(spawn_dinning_table_3)

    # 延迟 4 秒生成四把椅子。
    ld.add_action(TimerAction(period=4.0, actions=[spawn_chair_0, spawn_chair_1, spawn_chair_2, spawn_chair_3]))
    # 下面是不用 TimerAction、直接逐个添加动作的旧写法，当前保留为参考。
    # ld.add_action(spawn_chair_0)
    # ld.add_action(spawn_chair_1)
    # ld.add_action(spawn_chair_2)
    # ld.add_action(spawn_chair_3)

    # 延迟 5 秒生成桌面上的两个瓶子，让桌子等支撑物先进入 Gazebo。
    ld.add_action(TimerAction(period=5.0, actions=[spawn_red_bottle, spawn_green_bottle]))

    # 返回完整启动清单，ROS2 launch 系统会按清单启动上面的动作。
    return ld
