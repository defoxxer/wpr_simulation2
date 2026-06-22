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

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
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


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    local_planner = LaunchConfiguration('local_planner')
    
    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')

    home_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'robocup_home.launch.py')
        )
    )

    behavior_tree = os.path.join(
        get_package_share_directory('wpr_simulation2'),
        'config',
        'behavior_tree.xml'
    )

    map_file = os.path.join(
        get_package_share_directory('wpr_simulation2'),
        'maps',
        'map.yaml'
    )
    
    nav_param_file = os.path.join(
        get_package_share_directory('wpr_simulation2'),
        'config',
        'nav2_params.yaml'
    )

    local_planner_arg = DeclareLaunchArgument(
        'local_planner',
        default_value='mppi',
        description='Choose Nav2 local planner/controller: mppi or dwb'
    )

    nav2_launch_dir = os.path.join(
        get_package_share_directory('nav2_bringup'), 
        'launch'
    )

    def launch_nav2_with_selected_controller(context):
        # 导入 yaml 放在函数内部，只有真正启动 Nav2 时才读取和合并参数文件。
        import yaml

        # 读取命令行传入的局部控制器名称，并统一转成小写。
        selected_planner = local_planner.perform(context).lower()

        # 只允许当前项目已经准备好的两个局部控制器配置。
        if selected_planner not in ('mppi', 'dwb'):
            raise RuntimeError(
                'Unsupported local_planner: {}. Use local_planner:=mppi or local_planner:=dwb'.format(
                    selected_planner
                )
            )

        # 根据选择拼出局部控制器覆盖参数文件路径。
        controller_param_file = os.path.join(
            get_package_share_directory('wpr_simulation2'),
            'config',
            'nav2_controller_{}.yaml'.format(selected_planner)
        )

        # 读取通用 Nav2 参数文件，里面放 AMCL、规划器、代价地图等公共配置。
        with open(nav_param_file, 'r') as base_file:
            base_params = yaml.safe_load(base_file)

        # 读取具体局部控制器参数文件，里面放 FollowPath 的 MPPI 或 DWB 配置。
        with open(controller_param_file, 'r') as override_file:
            override_params = yaml.safe_load(override_file)

        # 把局部控制器参数合并到通用 Nav2 参数中。
        merged_params = merge_dict(base_params, override_params)

        # 生成临时参数文件交给 nav2_bringup，避免维护多份完整 nav2_params.yaml。
        generated_param_file = os.path.join(
            '/tmp',
            'wpr_simulation2_map_tools_nav2_params_{}_{}.yaml'.format(
                selected_planner,
                os.getpid()
            )
        )

        # 写出合并后的 YAML 参数文件。
        with open(generated_param_file, 'w') as output_file:
            yaml.safe_dump(merged_params, output_file, sort_keys=False)

        # 启动 Nav2 官方 bringup 文件，加载地图和合并后的参数。
        navigation_cmd = IncludeLaunchDescription(
            PythonLaunchDescriptionSource([nav2_launch_dir, '/bringup_launch.py']),
            launch_arguments={
                'map': map_file,
                'use_sim_time': use_sim_time,
                'params_file': generated_param_file
            }.items(),
        )

        # 先打印当前使用的局部控制器，再启动 Nav2。
        return [
            LogInfo(msg='Using Nav2 local planner/controller: {}'.format(selected_planner)),
            navigation_cmd
        ]

    navigation_cmd = OpaqueFunction(function=launch_nav2_with_selected_controller)

    rviz_cmd = Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', [os.path.join(get_package_share_directory('wp_map_tools'), 'rviz', 'navi.rviz')]]
        )

    wp_edit_cmd = Node(
            package='wp_map_tools',
            executable='wp_edit_node',
            name='wp_edit_node'
        )
    
    wp_navi_server_cmd = Node(
            package='wp_map_tools',
            executable='wp_navi_server',
            name='wp_navi_server'
        )

    ld = LaunchDescription()

    # Add the commands to the launch description
    ld.add_action(local_planner_arg)
    ld.add_action(home_cmd)
    ld.add_action(navigation_cmd)
    ld.add_action(rviz_cmd)

    ld.add_action(wp_edit_cmd)
    ld.add_action(wp_navi_server_cmd)

    return ld
