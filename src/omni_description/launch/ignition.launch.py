import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, SetUseSimTime
import xacro

def generate_launch_description():

    pkg_share = get_package_share_directory('omni_description')
    
    xacro_file = os.path.join(pkg_share, 'urdf', 'omni.urdf.xacro')
    robot_desc = xacro.process_file(xacro_file,mappings={'is_ignition': 'true','meshes_prefix': 'meshes'}).toxml()
    
    set_use_sim_time=SetUseSimTime(value=True)
    

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_desc, 'use_sim_time': True}]
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')]),
        launch_arguments={'gz_args': '-v 4 empty.sdf'}.items()
    )


    spawn_entity_node = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', 'robot_description',
                   '-name', 'omni',
                   ] 
    )

    return LaunchDescription([
        set_use_sim_time,
        gazebo,
        robot_state_publisher_node,
        spawn_entity_node
    ])
