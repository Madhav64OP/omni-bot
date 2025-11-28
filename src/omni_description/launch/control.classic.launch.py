from ament_index_python.packages import get_package_share_directory
import os
import xacro
from launch_ros.actions import Node,SetUseSimTime
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch import LaunchDescription
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration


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
            'robot_description':robot_desc,
            'use_sim_time': True
        }]
    )
    # cafe world for our bot
    # world_file=DeclareLaunchArgument(
    #     name="world_file",
    #     default_value=os.path.join('/usr/share/gazebo-11/worlds',"cafe.world"),
    #     description="World File For our testing"
    # )
    
    gazebo_params=os.path.join(get_package_share_directory('omni_description'),'config','gazebo_params.yaml')
    
    gazebo=IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('gazebo_ros'),'launch'),'/gazebo.launch.py']),
        # launch_arguments={
        #     'extra_gazebo_args': '--ros-args --params-file ' + '"' + gazebo_params + '"'
        #     # 'world':LaunchConfiguration('world_file')
        # }.items()
    )
    
    spawn_entity=Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=['-topic','robot_description','-entity','omni'],
        output="screen"
    )
    
    mecanum_controller=Node(
        package="controller_manager",
        executable="spawner",
        arguments=["mecanum_controller"],
        output="screen"
    )
    
    joint_broad=Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_broad"],
        output="screen"
    )
    
    teleop=Node(
        package="teleop_twist_keyboard",
        executable="teleop_twist_keyboard",
        output="screen",
        prefix="gnome-terminal --",
        remappings=[
            ('/cmd_vel','/mecanum_controller/cmd_vel_unstamped')
        ]
    )
    
    # This below is to make sure that robot is spawned before starting the controllers
    # spawn_controllers_event_handler=RegisterEventHandler(
    #     event_handler=OnProcessExit(
    #         target_action=spawn_entity,
    #         on_exit=[
    #             joint_broad,
    #             diff_controller
    #         ]
    #     )
    # )
    

    
    return LaunchDescription([
        set_use_sim_time,
        # world_file,
        gazebo,
        robot_state_publisher_node,
        spawn_entity,
        mecanum_controller,
        joint_broad,
        # spawn_controllers_event_handler,
        teleop
    ])