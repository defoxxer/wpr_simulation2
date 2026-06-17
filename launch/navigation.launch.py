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

# os 模块用于拼接文件路径，例如组合包路径、config 目录和地图文件名。
import os

# get_package_share_directory 用于根据 ROS2 包名找到安装后的 share 目录。
from ament_index_python.packages import get_package_share_directory

# LaunchDescription 是 ROS2 launch 文件最终返回的启动动作集合。
from launch import LaunchDescription

# DeclareLaunchArgument 用于声明命令行 launch 参数，例如 local_planner:=mppi。
# IncludeLaunchDescription 用于在当前 launch 文件中包含并启动另一个 launch 文件。
# LogInfo 用于在 launch 输出中打印当前选择了哪个局部控制器配置。
# OpaqueFunction 用于在 launch 执行时读取参数、合并 YAML，并动态返回启动动作。
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction

# PythonLaunchDescriptionSource 表示被包含的 launch 文件是 Python 格式。
from launch.launch_description_sources import PythonLaunchDescriptionSource

# LaunchConfiguration 用于读取 launch 参数，例如 use_sim_time。
from launch.substitutions import LaunchConfiguration

# Node 用于在 launch 文件中启动一个 ROS2 节点，例如 RViz2。
from launch_ros.actions import Node


def merge_dict(base, override):
    # 递归合并两个字典：普通键直接覆盖，子字典继续向下合并。
    for key, value in override.items():
        # 如果 base 和 override 的同一个键都是字典，就继续合并里面的内容。
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge_dict(base[key], value)
        # 否则直接使用 override 的值覆盖 base 的值。
        else:
            base[key] = value
    # 返回合并后的 base 字典。
    return base


# ROS2 launch 系统会调用这个函数，并使用返回的 LaunchDescription 启动所有动作。
def generate_launch_description():
    # 创建 use_sim_time 这个 launch 配置项，默认值为 true，表示使用 Gazebo 仿真时间。
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    # 创建 local_planner 这个 launch 配置项，用于选择局部控制器：mppi 或 dwb。
    local_planner = LaunchConfiguration('local_planner')

    # 找到 wpr_simulation2 包安装后的 share 目录，再拼接 launch 子目录。
    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')

    # 创建 RoboCup Home 仿真场景启动动作。
    home_cmd = IncludeLaunchDescription(
        # 指定要包含的 robocup_home.launch.py 文件。
        PythonLaunchDescriptionSource(
            # robocup_home.launch.py 会启动 Gazebo、机器人和家居物体。
            os.path.join(launch_file_dir, 'robocup_home.launch.py')
        )
    )

    # 拼接行为树 XML 文件路径；当前变量没有传给 bringup_launch.py，保留为后续扩展参考。
    behavior_tree = os.path.join(
        # 找到 wpr_simulation2 包安装后的 share 目录。
        get_package_share_directory('wpr_simulation2'),
        # 进入 config 目录。
        'config',
        # 行为树文件通常用于配置 Nav2 的导航行为流程。
        'behavior_tree.xml'
    )

    # 拼接地图文件路径，Nav2 会读取这个 map.yaml 作为已知地图。
    map_file = os.path.join(
        # 找到 wpr_simulation2 包安装后的 share 目录。
        get_package_share_directory('wpr_simulation2'),
        # 进入 maps 目录。
        'maps',
        # 导航需要的地图描述文件；通常由 SLAM 建图后保存得到。
        'map.yaml'
    )

    # 拼接 Nav2 参数文件路径，里面配置 AMCL、planner、controller、costmap 等参数。
    nav_param_file = os.path.join(
        # 找到 wpr_simulation2 包安装后的 share 目录。
        get_package_share_directory('wpr_simulation2'),
        # 进入 config 目录。
        'config',
        # 该 YAML 文件保存 Nav2 各个节点的参数。
        'nav2_params.yaml'
    )

    # 创建局部控制器选择参数，默认使用 MPPI。
    local_planner_arg = DeclareLaunchArgument(
        # 参数名，启动时可写 local_planner:=dwb 或 local_planner:=mppi。
        'local_planner',
        # 默认局部控制器选择为 mppi。
        default_value='mppi',
        # 说明文字会显示在 ros2 launch 的参数帮助信息中。
        description='Choose Nav2 local planner/controller: mppi or dwb'
    )

    # 找到 nav2_bringup 包安装后的 share 目录，再拼接 launch 子目录。
    nav2_launch_dir = os.path.join(
        # nav2_bringup 提供官方的 Nav2 启动文件。
        get_package_share_directory('nav2_bringup'),
        # 进入 nav2_bringup 的 launch 目录。
        'launch'
    )

    # 这个函数会在 launch 真正执行时运行，因此可以读取 local_planner 的实际取值。
    def launch_nav2_with_selected_controller(context):
        # 导入 yaml 放在函数内部，只有需要合并参数时才加载。
        import yaml

        # 读取命令行传入的 local_planner 值，并统一转成小写。
        selected_planner = local_planner.perform(context).lower()

        # 只允许这两个局部控制器名称，避免拼错后生成错误参数。
        if selected_planner not in ('mppi', 'dwb'):
            raise RuntimeError(
                'Unsupported local_planner: {}. Use local_planner:=mppi or local_planner:=dwb'.format(
                    selected_planner
                )
            )

        # 根据选择拼出局部控制器覆盖文件路径。
        controller_param_file = os.path.join(
            get_package_share_directory('wpr_simulation2'),
            'config',
            'nav2_controller_{}.yaml'.format(selected_planner)
        )

        # 读取通用 Nav2 参数文件。
        with open(nav_param_file, 'r') as base_file:
            base_params = yaml.safe_load(base_file)

        # 读取局部控制器专用覆盖参数文件。
        with open(controller_param_file, 'r') as override_file:
            override_params = yaml.safe_load(override_file)

        # 把控制器覆盖参数合并到通用参数里。
        merged_params = merge_dict(base_params, override_params)

        # 生成临时参数文件，传给 nav2_bringup；这样不用手动维护多份完整 nav2_params.yaml。
        generated_param_file = os.path.join(
            '/tmp',
            'wpr_simulation2_nav2_params_{}_{}.yaml'.format(selected_planner, os.getpid())
        )

        # 写出合并后的临时 YAML 文件。
        with open(generated_param_file, 'w') as output_file:
            yaml.safe_dump(merged_params, output_file, sort_keys=False)

        # 创建 Nav2 官方 bringup 启动动作，用来启动导航所需的一整套节点。
        navigation_cmd = IncludeLaunchDescription(
            # 指定要包含 nav2_bringup 里的 bringup_launch.py。
            PythonLaunchDescriptionSource([nav2_launch_dir, '/bringup_launch.py']),
            # 给 Nav2 bringup_launch.py 传入地图、仿真时间和合并后的参数文件。
            launch_arguments={
                # map 参数指定 Nav2 要加载的静态地图。
                'map': map_file,
                # use_sim_time 参数让 Nav2 使用 Gazebo 仿真时间。
                'use_sim_time': use_sim_time,
                # params_file 参数指定合并后的 Nav2 参数文件。
                'params_file': generated_param_file
            }.items(),
        )

        # 返回一组动作：先打印选择结果，再启动 Nav2。
        return [
            LogInfo(msg='Using Nav2 local planner/controller: {}'.format(selected_planner)),
            navigation_cmd
        ]

    # 创建动态 Nav2 启动动作，执行时会根据 local_planner 合并对应控制器配置。
    navigation_cmd = OpaqueFunction(function=launch_nav2_with_selected_controller)

    # 创建 RViz2 启动动作，用于可视化地图、路径、代价地图、机器人模型等导航信息。
    rviz_cmd = Node(
        # rviz2 包提供 RViz2 可视化工具。
        package='rviz2',
        # 启动 rviz2 可执行程序。
        executable='rviz2',
        # 设置节点名为 rviz2。
        name='rviz2',
        # 传入 RViz2 启动参数。
        arguments=[
            # -d 表示启动时加载指定 RViz 配置文件。
            '-d',
            # 拼接本包中 navi.rviz 配置文件路径。
            [os.path.join(
                # 找到 wpr_simulation2 包安装后的 share 目录。
                get_package_share_directory('wpr_simulation2'),
                # 进入 rviz 配置目录。
                'rviz',
                # 加载导航专用 RViz 配置。
                'navi.rviz'
            )]
        ]
    )

    # 创建 LaunchDescription 对象，用来收集本文件要启动的所有动作。
    ld = LaunchDescription()

    # 添加局部控制器选择参数，支持 local_planner:=mppi 或 local_planner:=dwb。
    ld.add_action(local_planner_arg)
    # 添加 RoboCup Home 场景动作：先启动 Gazebo 仿真和机器人。
    ld.add_action(home_cmd)
    # 添加 Nav2 启动动作：加载地图和导航参数，启动导航系统。
    ld.add_action(navigation_cmd)
    # 添加 RViz2 启动动作：打开导航可视化界面。
    ld.add_action(rviz_cmd)

    # 返回完整启动清单，ROS2 launch 系统会按清单启动上面的动作。
    return ld
