from ament_index_python.packages import get_package_share_directory
import os
import xacro
from launch_ros.actions import Node,SetUseSimTime
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch import LaunchDescription


def generate_launch_description():
    pkg_share=get_package_share_directory("omni_description")
    
    xacro_file=os.path.join(pkg_share,"urdf","omni.urdf.xacro")
    robot_desc=xacro.process_file(
            xacro_file,
            mappings={'is_ignition': 'false'}
        ).toxml()
    
    set_use_sim_time=SetUseSimTime(value=True)
    
    robot_state_publisher_node=Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{
            'robot_description':robot_desc
        }]
    )
    
    gazebo=IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('gazebo_ros'),'launch'),'/gazebo.launch.py']),
    )
    
    spawn_entity=Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=['-topic','robot_description','-entity','omni'],
        output="screen"
    )
    
    return LaunchDescription({
        set_use_sim_time,
        gazebo,
        robot_state_publisher_node,
        spawn_entity
    })