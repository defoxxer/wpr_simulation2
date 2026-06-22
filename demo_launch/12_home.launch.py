import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def merge_dict(base, override):
    # 递归合并两个字典：普通键直接覆盖，子字典继续向下合并。
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge_dict(base[key], value)
        else:
            base[key] = value
    return base

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    local_planner = LaunchConfiguration('local_planner')

    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')
    home_mani_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'robocup_home_mani.launch.py')
        )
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

        # 读取启动参数 local_planner，用于选择 MPPI 或 DWB 局部控制器。
        selected_planner = local_planner.perform(context).lower()

        # 限制只能使用当前项目中已经准备好的控制器覆盖文件。
        if selected_planner not in ('mppi', 'dwb'):
            raise RuntimeError(
                'Unsupported local_planner: {}. Use local_planner:=mppi or local_planner:=dwb'.format(
                    selected_planner
                )
            )

        # 根据局部控制器名称找到对应覆盖参数文件。
        controller_param_file = os.path.join(
            get_package_share_directory('wpr_simulation2'),
            'config',
            'nav2_controller_{}.yaml'.format(selected_planner)
        )

        # 读取通用 Nav2 参数，例如 AMCL、planner、costmap、behavior tree 等。
        with open(nav_param_file, 'r') as base_file:
            base_params = yaml.safe_load(base_file)

        # 读取局部控制器专用参数，例如 MPPI 或 DWB 的 FollowPath 配置。
        with open(controller_param_file, 'r') as override_file:
            override_params = yaml.safe_load(override_file)

        # 把局部控制器参数合并到通用 Nav2 参数中。
        merged_params = merge_dict(base_params, override_params)

        # 写到临时文件，再交给 nav2_bringup；这样不用维护多份完整 nav2_params.yaml。
        generated_param_file = os.path.join(
            '/tmp',
            'wpr_simulation2_12_home_nav2_params_{}_{}.yaml'.format(
                selected_planner,
                os.getpid()
            )
        )

        with open(generated_param_file, 'w') as output_file:
            yaml.safe_dump(merged_params, output_file, sort_keys=False)

        navigation_cmd = IncludeLaunchDescription(
            PythonLaunchDescriptionSource([nav2_launch_dir, '/bringup_launch.py']),
            launch_arguments={
                'map': map_file,
                'use_sim_time': use_sim_time,
                'params_file': generated_param_file
            }.items(),
        )

        return [
            LogInfo(msg='Using Nav2 local planner/controller: {}'.format(selected_planner)),
            navigation_cmd
        ]

    navigation_cmd = OpaqueFunction(function=launch_nav2_with_selected_controller)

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

    objects_publisher_cmd = Node(
        package='wpr_simulation2',
        executable='objects_publisher',
        name='objects_publisher',
        parameters=[
            {"auto_start": False}
        ]
    )

    grab_object_cmd = Node(
        package='wpr_simulation2',
        executable='grab_object_sim',
        name='grab_object_sim'
    )

    rviz_file = os.path.join(get_package_share_directory('wpr_simulation2'), 'rviz', 'fetch.rviz')

    rviz_cmd = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_file]
    )

    ld = LaunchDescription()
    ld.add_action(local_planner_arg)
    ld.add_action(home_mani_cmd)
    ld.add_action(navigation_cmd)
    ld.add_action(wp_edit_cmd)
    ld.add_action(wp_navi_server_cmd)
    ld.add_action(objects_publisher_cmd)
    ld.add_action(grab_object_cmd)
    ld.add_action(rviz_cmd)
    
    return ld
