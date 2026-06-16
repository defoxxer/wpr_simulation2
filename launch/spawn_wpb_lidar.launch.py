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

# os 模块用于拼接文件路径，例如组合包目录、models 目录和模型文件名。
import os

# xacro 用于解析带 xacro 语法的机器人描述文件，并生成最终 XML/URDF 内容。
import xacro

# get_package_share_directory 用于根据 ROS2 包名找到安装后的 share 目录。
from ament_index_python.packages import get_package_share_directory

# LaunchDescription 是 ROS2 launch 文件最终返回的启动动作集合。
from launch import LaunchDescription

# DeclareLaunchArgument 用于声明 launch 参数；本文件保留了相关示例代码但当前未启用。
from launch.actions import DeclareLaunchArgument

# LaunchConfiguration 用于读取 launch 参数值，例如机器人初始 x/y/theta。
from launch.substitutions import LaunchConfiguration

# Node 用于在 launch 文件中启动一个 ROS2 节点。
from launch_ros.actions import Node


# ROS2 launch 系统会调用这个函数，并使用返回的 LaunchDescription 启动所有动作。
def generate_launch_description():
    # 拼接机器人模型文件的完整路径。
    urdf_path = os.path.join(
        # 找到 wpr_simulation2 包安装后的 share 目录。
        get_package_share_directory('wpr_simulation2'),
        # 进入 models 目录，里面保存 Gazebo/URDF 机器人模型。
        'models',
        # 选择带激光雷达版本的 WPB 机器人模型文件。
        'wpb_home_lidar.model'
    )

    # 打开机器人描述文件，准备读取其中的 XML/URDF 内容。
    with open(urdf_path, 'r') as infp:
        # 把模型文件内容读取成字符串。
        robot_desc = infp.read()
        # 使用 xacro 解析机器人描述字符串，得到可处理的 XML 文档对象。
        doc = xacro.parse(robot_desc)
        # 处理 xacro 文档，把宏、属性等内容展开成普通 XML。
        xacro.process_doc(doc)
        # 把处理后的 XML 文档转换成字符串，供 robot_state_publisher 和 Gazebo 使用。
        robot_description = doc.toxml()

    # 创建 robot_state_publisher 节点，用于发布机器人各个 link 之间的 TF 关系。
    robot_state_publisher_cmd = Node(
        # robot_state_publisher 包负责根据 robot_description 发布机器人状态。
        package='robot_state_publisher',
        # 启动 robot_state_publisher 可执行程序。
        executable='robot_state_publisher',
        # 设置节点名，运行后可通过 ros2 node list 看到 /robot_state_publisher。
        name='robot_state_publisher',
        # 把节点日志输出到终端，方便观察是否成功读取机器人模型。
        output='screen',
        # 给节点传入参数。
        parameters=[{
            # robot_description 参数保存完整机器人模型 XML，是 RobotModel 和 TF 发布的重要来源。
            'robot_description': robot_description
        }],
    )

    # 读取机器人初始 x 坐标，如果外部 launch 没传入则默认 0.0。
    pose_x = LaunchConfiguration('pose_x', default='0.0')
    # 读取机器人初始 y 坐标，如果外部 launch 没传入则默认 0.0。
    pose_y = LaunchConfiguration('pose_y', default='0.0')
    # 读取机器人初始朝向角 theta，如果外部 launch 没传入则默认 0.0。
    pose_theta = LaunchConfiguration('pose_theta', default='0.0')

    # 下面是声明 launch 参数的示例代码，当前被注释掉，没有实际参与启动。
    # declare_x_position_cmd = DeclareLaunchArgument(
    #     'x_pose', default_value='0.0',
    #     description='Specify namespace of the robot')

    # 下面也是声明 launch 参数的示例代码，当前被注释掉，没有实际参与启动。
    # declare_y_position_cmd = DeclareLaunchArgument(
    #     'y_pose', default_value='0.0',
    #     description='Specify namespace of the robot')

    # 创建 Gazebo 模型生成节点，用于把机器人实体放入 Gazebo 世界。
    start_gazebo_ros_spawner_cmd = Node(
        # gazebo_ros 包提供 spawn_entity.py，用于向 Gazebo 插入模型。
        package='gazebo_ros',
        # spawn_entity.py 会调用 Gazebo 的 /spawn_entity 服务生成模型。
        executable='spawn_entity.py',
        # arguments 是传给 spawn_entity.py 的命令行参数。
        arguments=[
            # -topic 表示从某个 ROS2 话题读取实体 XML，而不是直接从文件读取。
            '-topic',
            # robot_description 话题/参数中保存了机器人模型 XML。
            'robot_description',
            # -entity 后面指定 Gazebo 中这个模型实体的名字。
            '-entity',
            # 给生成的机器人实体命名为 wpb_home。
            "wpb_home",
            # -x 后面指定机器人生成时的 x 坐标。
            '-x',
            # 使用 launch 参数 pose_x 作为机器人初始 x 坐标。
            pose_x,
            # -y 后面指定机器人生成时的 y 坐标。
            '-y',
            # 使用 launch 参数 pose_y 作为机器人初始 y 坐标。
            pose_y,
            # -Y 后面指定机器人生成时绕 Z 轴的朝向角。
            '-Y',
            # 使用 launch 参数 pose_theta 作为机器人初始朝向角。
            pose_theta
        ],
        # 把 spawn_entity.py 的日志输出到终端，方便观察是否成功生成机器人。
        output='screen',
    )

    # 创建 LaunchDescription 对象，用来收集本文件要启动的所有动作。
    ld = LaunchDescription()

    # 下面是添加 launch 参数声明动作的示例，当前被注释掉，没有实际参与启动。
    # ld.add_action(declare_x_position_cmd)
    # ld.add_action(declare_y_position_cmd)

    # 添加 robot_state_publisher 动作，先发布机器人模型和 TF。
    ld.add_action(robot_state_publisher_cmd)
    # 添加 Gazebo 生成动作，把 robot_description 中的机器人实体插入仿真世界。
    ld.add_action(start_gazebo_ros_spawner_cmd)

    # 返回完整启动清单，ROS2 launch 系统会按清单启动上面的动作。
    return ld
