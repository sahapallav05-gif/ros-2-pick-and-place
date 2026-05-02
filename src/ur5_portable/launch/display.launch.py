import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():
    # 1. Find the path to your robot file (The URDF)
    # We assume the file is always in the folder above the 'launch' folder
    pkg_share = os.getcwd() # This gets the current folder where you run the command
    # NOTE: For now, we will hardcode the path to be safe since we haven't 'installed' the package yet.
    # This makes it work on your specific computer immediately.
    urdf_file = os.path.join(os.environ['HOME'], 'ur5', 'src', 'ur5_portable', 'my_robot.urdf')

    # 2. Setup the Robot State Publisher
    # This node reads your robot file and tells RViz where the parts are.
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        arguments=[urdf_file],
        parameters=[{'robot_description': Command(['cat ', urdf_file])}]
    )

    # 3. Setup RViz (The Visualizer)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen'
    )

    # 4. Create the Launch Description
    return LaunchDescription([
        robot_state_publisher_node,
        rviz_node
    ])
