import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('my_robot_kinematics')
    urdf_path = os.path.join(pkg_share, 'urdf', 'humanoid_arm.urdf')
    controllers_yaml = os.path.join(pkg_share, 'config', 'controllers.yaml')

    with open(urdf_path, 'r') as infp:
        robot_desc = infp.read().replace('$(find my_robot_kinematics)', pkg_share)

    # 1. Start Gazebo Sim server unpaused (-r) and headless (-s)
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py',
            )
        ),
        launch_arguments={'gz_args': '-r -s empty.sdf'}.items(),
    )

    # 2. Bridge Gazebo simulation /clock to ROS 2
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )

    # 3. Publish /robot_description and /tf using simulation time
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_desc, 'use_sim_time': True}],
    )

    # 4. Spawn the 7-DOF arm into Gazebo from /robot_description
    spawn_arm = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'humanoid_arm',
            '-allow_renaming', 'true',
        ],
        output='screen',
    )

    # 5. Spawn ros2_control controllers after the entity finishes spawning
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    arm_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'arm_controller',
            '--controller-manager', '/controller_manager',
            '--param-file', controllers_yaml,
        ],
        output='screen',
    )

    load_controllers = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_arm,
            on_exit=[joint_state_broadcaster_spawner, arm_controller_spawner],
        )
    )

    return LaunchDescription([
        gz_sim,
        clock_bridge,
        robot_state_publisher,
        spawn_arm,
        load_controllers,
    ])
