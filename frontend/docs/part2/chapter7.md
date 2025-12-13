---
sidebar_position: 3
title: Chapter 7 - Building ROS 2 Packages with Python
---

# Chapter 7: Building ROS 2 Packages with Python

## Introduction to ROS 2 Packages

ROS 2 packages are the fundamental organizational units for code and resources in the ROS 2 ecosystem. A package typically contains nodes, libraries, configuration files, and other resources needed for a specific functionality. Understanding how to create, structure, and maintain ROS 2 packages is essential for effective robotic development.

### Package Structure and Organization

A well-structured ROS 2 package follows a standardized layout:

```
my_robot_package/
├── CMakeLists.txt          # Build configuration for C++
├── package.xml             # Package metadata and dependencies
├── setup.py                # Python package configuration
├── setup.cfg               # Installation configuration
├── my_robot_package/       # Python module directory
│   ├── __init__.py         # Python package initialization
│   ├── main.py             # Main application code
│   ├── nodes/              # Node implementations
│   │   ├── __init__.py
│   │   └── sensor_node.py
│   ├── utils/              # Utility functions
│   │   ├── __init__.py
│   │   └── data_processing.py
│   └── interfaces/         # Custom message/service/action definitions
│       ├── msg/
│       ├── srv/
│       └── action/
├── launch/                 # Launch files
│   ├── robot.launch.py
│   └── simulation.launch.py
├── config/                 # Configuration files
│   └── parameters.yaml
├── test/                   # Test files
│   └── test_nodes.py
└── scripts/                # Executable scripts
```

### Package Metadata with package.xml

The `package.xml` file contains essential metadata about the package:

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>my_robot_package</name>
  <version>0.0.1</version>
  <description>My robot package for educational purposes</description>
  <maintainer email="user@example.com">Your Name</maintainer>
  <license>Apache License 2.0</license>

  <depend>rclpy</depend>
  <depend>std_msgs</depend>
  <depend>sensor_msgs</depend>

  <exec_depend>python3</exec_depend>
  <exec_depend>rosidl_default_runtime</exec_depend>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

## Creating Python Nodes

### Basic Node Structure

A basic ROS 2 Python node follows this pattern:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello World: {self.i}'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalPublisher()
    rclpy.spin(minimal_publisher)
    minimal_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Advanced Node Patterns

#### Lifecycle Nodes

Lifecycle nodes provide better control over the node's state:

```python
from rclpy.lifecycle import LifecycleNode, LifecycleState, TransitionCallbackReturn
from rclpy.lifecycle import Publisher

class LifecyclePublisher(LifecycleNode):
    def __init__(self):
        super().__init__('lifecycle_publisher')
        self.pub = None

    def on_configure(self, state: LifecycleState) -> TransitionCallbackReturn:
        self.pub = self.create_publisher(String, 'lifecycle_chatter', 10)
        self.get_logger().info(f'Configured node: {self.get_name()}')
        return TransitionCallbackReturn.SUCCESS

    def on_activate(self, state: LifecycleState) -> TransitionCallbackReturn:
        self.pub.on_activate()
        self.get_logger().info(f'Activated node: {self.get_name()}')
        return TransitionCallbackReturn.SUCCESS

    def on_deactivate(self, state: LifecycleState) -> TransitionCallbackReturn:
        self.pub.on_deactivate()
        self.get_logger().info(f'Deactivated node: {self.get_name()}')
        return TransitionCallbackReturn.SUCCESS

    def on_cleanup(self, state: LifecycleState) -> TransitionCallbackReturn:
        self.destroy_publisher(self.pub)
        self.get_logger().info(f'Cleaned up node: {self.get_name()}')
        return TransitionCallbackReturn.SUCCESS
```

## Publishers and Subscribers

### Publisher Implementation

Publishers send messages to topics and require careful consideration of QoS settings:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, QoSDurabilityPolicy, QoSHistoryPolicy

class SensorPublisher(Node):
    def __init__(self):
        super().__init__('sensor_publisher')

        # Define QoS profile for sensor data (best-effort, volatile)
        sensor_qos = QoSProfile(
            history=QoSHistoryPolicy.RMW_QOS_POLICY_HISTORY_KEEP_LAST,
            depth=10,
            durability=QoSDurabilityPolicy.RMW_QOS_POLICY_DURABILITY_VOLATILE,
            reliability=rclpy.qos.ReliabilityPolicy.BEST_EFFORT
        )

        self.publisher_ = self.create_publisher(LaserScan, 'scan', sensor_qos)
        self.timer = self.create_timer(0.1, self.publish_scan_data)  # 10Hz

    def publish_scan_data(self):
        msg = LaserScan()
        # Populate message with sensor data
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'laser_frame'
        msg.angle_min = -1.57  # -90 degrees
        msg.angle_max = 1.57   # 90 degrees
        msg.angle_increment = 0.01
        msg.range_min = 0.1
        msg.range_max = 10.0
        msg.ranges = [2.0] * 314  # 314 range values

        self.publisher_.publish(msg)
```

### Subscriber Implementation

Subscribers process incoming messages and must handle various data types efficiently:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import numpy as np

class ObstacleDetector(Node):
    def __init__(self):
        super().__init__('obstacle_detector')
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.laser_callback,
            10)  # QoS depth
        self.subscription  # prevent unused variable warning

        self.cmd_publisher = self.create_publisher(Twist, 'cmd_vel', 10)

    def laser_callback(self, msg):
        # Process laser scan data
        ranges = np.array(msg.ranges)

        # Filter out invalid ranges (inf, nan)
        valid_ranges = ranges[np.isfinite(ranges)]

        if len(valid_ranges) > 0:
            min_distance = np.min(valid_ranges)

            # Simple obstacle avoidance
            cmd_msg = Twist()
            if min_distance < 0.5:  # Obstacle within 50cm
                cmd_msg.linear.x = 0.0
                cmd_msg.angular.z = 0.5  # Turn right
            else:
                cmd_msg.linear.x = 0.2  # Move forward slowly
                cmd_msg.angular.z = 0.0

            self.cmd_publisher.publish(cmd_msg)
```

## Services and Actions

### Service Implementation

Services provide synchronous request-response communication:

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MinimalService(Node):
    def __init__(self):
        super().__init__('minimal_service')
        self.srv = self.create_service(AddTwoInts, 'add_two_ints', self.add_two_ints_callback)

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Returning {request.a} + {request.b} = {response.sum}')
        return response

def main(args=None):
    rclpy.init(args=args)
    minimal_service = MinimalService()
    rclpy.spin(minimal_service)
    minimal_service.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Action Implementation

Actions handle long-running operations with feedback:

```python
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor

from example_interfaces.action import Fibonacci

class FibonacciActionServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            execute_callback=self.execute_callback,
            callback_group=ReentrantCallbackGroup(),
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback)

    def goal_callback(self, goal_request):
        self.get_logger().info('Received goal request')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()

            feedback_msg.sequence.append(
                feedback_msg.sequence[i] + feedback_msg.sequence[i-1])

            goal_handle.publish_feedback(feedback_msg)
            self.get_logger().info(f'Publishing feedback: {feedback_msg.sequence}')

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Returning result: {result.sequence}')

        return result
```

## Parameter Management

### Declaring and Using Parameters

Parameters provide runtime configuration for nodes:

```python
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

class ParameterNode(Node):
    def __init__(self):
        super().__init__('parameter_node')

        # Declare parameters with default values and descriptions
        self.declare_parameter('robot_name', 'my_robot',
                              ParameterDescriptor(description='Name of the robot'))
        self.declare_parameter('max_velocity', 1.0,
                              ParameterDescriptor(type_=ParameterType.PARAMETER_DOUBLE,
                                                description='Maximum linear velocity'))
        self.declare_parameter('safety_distance', 0.5,
                              ParameterDescriptor(type_=ParameterType.PARAMETER_DOUBLE,
                                                description='Minimum safety distance'))

        # Get parameter values
        self.robot_name = self.get_parameter('robot_name').value
        self.max_velocity = self.get_parameter('max_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value

        # Set parameter callback for dynamic updates
        self.add_on_set_parameters_callback(self.parameter_callback)

    def parameter_callback(self, params):
        for param in params:
            if param.name == 'max_velocity' and param.type_ == Parameter.Type.DOUBLE:
                if param.value > 0.0 and param.value <= 5.0:
                    self.max_velocity = param.value
                    self.get_logger().info(f'Updated max_velocity to {param.value}')
                    return SetParametersResult(successful=True)
                else:
                    return SetParametersResult(successful=False, reason='Invalid velocity value')
        return SetParametersResult(successful=True)
```

### Parameter Files

YAML files can store parameter configurations:

```yaml
# config/robot_params.yaml
/**:
  ros__parameters:
    robot_name: "turtlebot4"
    max_velocity: 0.5
    safety_distance: 0.8
    sensor_ranges:
      - 0.1
      - 10.0
    debug_mode: false
```

## Launch Files with Python

### Python Launch Files

Python launch files provide more flexibility than XML:

```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Declare launch arguments
    robot_name_launch_arg = DeclareLaunchArgument(
        'robot_name',
        default_value='my_robot',
        description='Name of the robot'
    )

    # Get launch configuration
    robot_name = LaunchConfiguration('robot_name')

    # Create nodes
    sensor_publisher_node = Node(
        package='my_robot_package',
        executable='sensor_publisher',
        name='sensor_publisher',
        parameters=[
            {'robot_name': robot_name},
            'config/robot_params.yaml'
        ],
        output='screen'
    )

    obstacle_detector_node = Node(
        package='my_robot_package',
        executable='obstacle_detector',
        name='obstacle_detector',
        parameters=[
            {'robot_name': robot_name}
        ],
        output='screen'
    )

    return LaunchDescription([
        robot_name_launch_arg,
        LogInfo(msg=['Launching robot: ', robot_name]),
        sensor_publisher_node,
        obstacle_detector_node
    ])
```

## Building and Installing Python Packages

### setup.py Configuration

The `setup.py` file defines how Python packages are installed:

```python
from setuptools import setup
import os
from glob import glob

package_name = 'my_robot_package'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Include launch files
        (os.path.join('share', package_name, 'launch'),
         glob('launch/*.py')),
        # Include config files
        (os.path.join('share', package_name, 'config'),
         glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='My robot package',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'sensor_publisher = my_robot_package.nodes.sensor_publisher:main',
            'obstacle_detector = my_robot_package.nodes.obstacle_detector:main',
            'fibonacci_action_server = my_robot_package.nodes.fibonacci_action_server:main',
        ],
    },
)
```

## Best Practices for Python ROS 2 Development

### Code Organization

- **Modular Design**: Separate concerns into different modules
- **Consistent Naming**: Follow ROS naming conventions
- **Documentation**: Include docstrings and comments
- **Type Hints**: Use type hints for better code clarity

### Error Handling

```python
import rclpy
from rclpy.exceptions import ParameterException

class RobustNode(Node):
    def __init__(self):
        super().__init__('robust_node')
        try:
            self.declare_parameter('critical_param', 'default_value')
        except ParameterException as e:
            self.get_logger().error(f'Parameter declaration failed: {e}')
            raise

    def safe_publish(self, publisher, msg):
        try:
            publisher.publish(msg)
        except Exception as e:
            self.get_logger().error(f'Publish failed: {e}')
```

### Resource Management

```python
def destroy_node(self):
    # Clean up resources before destroying node
    if hasattr(self, 'timer') and self.timer is not None:
        self.timer.destroy()
    if hasattr(self, 'publisher') and self.publisher is not None:
        self.publisher.destroy()
    if hasattr(self, 'subscription') and self.subscription is not None:
        self.subscription.destroy()
    super().destroy_node()
```

## Testing ROS 2 Nodes

### Unit Testing

```python
import unittest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from my_robot_package.nodes.obstacle_detector import ObstacleDetector

class TestObstacleDetector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = ObstacleDetector()
        self.executor = SingleThreadedExecutor()
        self.executor.add_node(self.node)

    def tearDown(self):
        self.node.destroy_node()

    def test_laser_callback(self):
        # Test the laser callback functionality
        from sensor_msgs.msg import LaserScan
        msg = LaserScan()
        msg.ranges = [1.0, 2.0, 3.0]

        # Call the callback directly for testing
        self.node.laser_callback(msg)

        # Assert expected behavior
        self.assertIsNotNone(self.node.cmd_publisher)
```

### Integration Testing

```python
import unittest
import rclpy
from rclpy.action import ActionClient
from example_interfaces.action import Fibonacci

class TestFibonacciAction(unittest.TestCase):
    def test_fibonacci_action(self):
        rclpy.init()

        try:
            node = rclpy.create_node('test_fibonacci_client')
            action_client = ActionClient(node, Fibonacci, 'fibonacci')

            # Wait for action server
            self.assertTrue(action_client.wait_for_server(timeout_sec=5.0))

            # Send goal
            goal_msg = Fibonacci.Goal()
            goal_msg.order = 10

            future = action_client.send_goal_async(goal_msg)

            # Wait for result
            rclpy.spin_until_future_complete(node, future)
            goal_handle = future.result()

            self.assertTrue(goal_handle.accepted)

            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(node, result_future)
            result = result_future.result().result

            # Verify result
            expected_sequence = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
            self.assertEqual(result.sequence, expected_sequence)

        finally:
            node.destroy_node()
            rclpy.shutdown()
```

## Debugging and Profiling

### Logging Best Practices

```python
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

class LoggingNode(Node):
    def __init__(self):
        super().__init__('logging_node')

        # Set log level
        self.get_logger().set_level(rclpy.logging.LoggingSeverity.INFO)

        # Use different log levels appropriately
        self.get_logger().debug('Debug information for development')
        self.get_logger().info('Normal operational information')
        self.get_logger().warn('Warning about potential issues')
        self.get_logger().error('Error occurred but node can continue')
        self.get_logger().fatal('Fatal error - node should shut down')

        # Include context in log messages
        robot_id = 1
        self.get_logger().info(f'Robot {robot_id} initialized successfully')
```

### Performance Monitoring

```python
import time
from collections import deque

class PerformanceNode(Node):
    def __init__(self):
        super().__init__('performance_node')
        self.processing_times = deque(maxlen=100)  # Keep last 100 measurements

    def time_critical_callback(self, msg):
        start_time = time.time()

        # Process message
        result = self.process_message(msg)

        end_time = time.time()
        processing_time = (end_time - start_time) * 1000  # Convert to milliseconds

        self.processing_times.append(processing_time)

        # Log performance if it exceeds threshold
        if processing_time > 100:  # 100ms threshold
            self.get_logger().warn(f'Processing took {processing_time:.2f}ms')

        # Periodically report average performance
        if len(self.processing_times) == 100:
            avg_time = sum(self.processing_times) / len(self.processing_times)
            self.get_logger().info(f'Average processing time: {avg_time:.2f}ms')
            self.processing_times.clear()
```

## Advanced Topics

### Async/Await Integration

```python
import asyncio
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor

class AsyncNode(Node):
    def __init__(self):
        super().__init__('async_node')

    async def async_service_call(self, client, request):
        future = client.call_async(request)
        try:
            result = await future
            return result
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')
            return None

def main(args=None):
    rclpy.init(args=args)
    node = AsyncNode()

    # Create executor
    executor = SingleThreadedExecutor()
    executor.add_node(node)

    # Run async operations
    try:
        while rclpy.ok():
            executor.spin_once(timeout_sec=0.1)
            # Perform other async operations here
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

### Custom Message Types

```python
# Custom message definition in msg/RobotStatus.msg
# string robot_name
# float64 battery_level
# bool is_charging
# int32[] sensor_values

# Usage in Python
from my_robot_package.msg import RobotStatus

class StatusPublisher(Node):
    def __init__(self):
        super().__init__('status_publisher')
        self.publisher = self.create_publisher(RobotStatus, 'robot_status', 10)

    def publish_status(self):
        msg = RobotStatus()
        msg.robot_name = self.get_parameter('robot_name').value
        msg.battery_level = 85.5
        msg.is_charging = False
        msg.sensor_values = [100, 200, 150, 180]  # Example sensor values

        self.publisher.publish(msg)
```

## Deployment Considerations

### Containerization

For deployment, consider containerizing ROS 2 applications:

```dockerfile
# Dockerfile
FROM ros:humble-ros-base

# Install dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Set ROS environment
ENV ROS_DISTRO=humble
ENV COLCON_PREFIX_PATH=/opt/ros/humble
ENV AMENT_PREFIX_PATH=/opt/ros/humble
ENV PYTHONPATH=/opt/ros/humble/lib/python3.10/site-packages:$PYTHONPATH

# Copy package
COPY . /ros_ws/src/my_robot_package
WORKDIR /ros_ws

# Build package
RUN . /opt/ros/humble/setup.sh && \
    apt-get update && rosdep install -y --from-paths src --ignore-src && \
    colcon build --packages-select my_robot_package

# Source the workspace
SHELL ["/bin/bash", "-c"]
RUN echo "source /ros_ws/install/setup.bash" >> ~/.bashrc

CMD ["bash", "-c", "source /ros_ws/install/setup.bash && ros2 run my_robot_package sensor_publisher"]
```

## Summary

Building ROS 2 packages with Python requires understanding of the package structure, node implementation patterns, communication mechanisms, and best practices for development and deployment. By following the patterns and practices outlined in this chapter, you can create robust, maintainable, and efficient ROS 2 applications that integrate seamlessly with the broader ROS 2 ecosystem.

The next chapter will explore sensor integration and perception systems, building on these foundational concepts to create intelligent systems that can understand and interact with their environment.