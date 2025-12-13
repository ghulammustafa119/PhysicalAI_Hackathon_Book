---
sidebar_position: 5
title: Chapter 9 - Motion Planning and Navigation
---

# Chapter 9: Motion Planning and Navigation

## Introduction to Robotic Navigation

Robotic navigation is the process by which robots plan and execute paths to move from one location to another while avoiding obstacles and achieving specific goals. This chapter explores the integration of motion planning algorithms with ROS 2's Navigation2 framework, covering both global path planning and local trajectory execution.

### The Navigation Stack

Modern robotic navigation typically involves multiple layers working together:

```
Task Planning → Global Path Planning → Local Path Planning → Trajectory Execution → Robot Control
```

Each layer operates at different time scales and with different levels of detail, from high-level mission planning down to low-level motor control.

### Navigation Challenges

Robotic navigation faces several key challenges:

- **Dynamic Environments**: Moving obstacles and changing conditions
- **Uncertainty**: Sensor noise, localization errors, and model inaccuracies
- **Real-time Requirements**: Planning and execution must occur within time constraints
- **Safety**: Ensuring collision-free and predictable behavior
- **Optimality**: Finding efficient paths while considering multiple objectives

## Navigation2 Framework

### Overview of Navigation2

Navigation2 (Nav2) is the state-of-the-art navigation framework for ROS 2, replacing the older navigation stack. It provides:

- **Modular Architecture**: Pluggable components for different algorithms
- **Behavior Trees**: Flexible control flow for navigation behaviors
- **Lifecycle Management**: Proper state management for navigation components
- **Plugin Interface**: Support for custom algorithms and components

### Core Navigation Components

The Navigation2 system consists of several key components:

```python
import rclpy
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
from action_msgs.msg import GoalStatus
import math

class NavigationManager(Node):
    def __init__(self):
        super().__init__('navigation_manager')

        # Create action client for navigation
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        # Publishers for visualization
        self.goal_pub = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.path_pub = self.create_publisher(Path, '/plan', 10)

        # Wait for navigation server
        self.nav_client.wait_for_server()

    def navigate_to_pose(self, x, y, theta):
        """Send navigation goal to Navigation2"""
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = float(x)
        goal_msg.pose.pose.position.y = float(y)
        goal_msg.pose.pose.position.z = 0.0

        # Convert angle to quaternion
        goal_msg.pose.pose.orientation.z = math.sin(theta / 2.0)
        goal_msg.pose.pose.orientation.w = math.cos(theta / 2.0)

        # Send navigation goal
        self.get_logger().info(f'Sending navigation goal to ({x}, {y}, {theta})')
        future = self.nav_client.send_goal_async(goal_msg)
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """Handle navigation goal response"""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        self.get_logger().info('Goal accepted')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """Handle navigation result"""
        result = future.result().result
        status = future.result().status

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Navigation succeeded')
        else:
            self.get_logger().info(f'Navigation failed with status: {status}')
```

### Costmap Integration

Costmaps represent the environment with different cost values for navigation:

```python
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Point
import numpy as np

class CostmapProcessor(Node):
    def __init__(self):
        super().__init__('costmap_processor')

        # Subscribe to costmap
        self.costmap_sub = self.create_subscription(
            OccupancyGrid, '/global_costmap/costmap', self.costmap_callback, 10)

        # Store costmap data
        self.costmap_data = None
        self.costmap_resolution = 0.0
        self.costmap_width = 0
        self.costmap_height = 0
        self.costmap_origin = None

    def costmap_callback(self, msg):
        """Process incoming costmap data"""
        self.costmap_resolution = msg.info.resolution
        self.costmap_width = msg.info.width
        self.costmap_height = msg.info.height
        self.costmap_origin = msg.info.origin

        # Convert to 2D array
        self.costmap_data = np.array(msg.data).reshape(
            (self.costmap_height, self.costmap_width))

    def is_valid_path(self, path):
        """Check if a path is valid based on costmap"""
        if self.costmap_data is None:
            return False

        for pose in path.poses:
            # Convert world coordinates to costmap indices
            map_x = int((pose.position.x - self.costmap_origin.position.x) / self.costmap_resolution)
            map_y = int((pose.position.y - self.costmap_origin.position.y) / self.costmap_resolution)

            # Check bounds
            if (0 <= map_x < self.costmap_width and 0 <= map_y < self.costmap_height):
                cost = self.costmap_data[map_y, map_x]

                # Check if cell is in lethal obstacle (cost = 254) or unknown (cost = -1)
                if cost >= 253:  # lethal obstacle or inscribed obstacle
                    return False
            else:
                return False  # Path goes outside costmap

        return True

    def get_cost_at_position(self, x, y):
        """Get cost at specific world coordinates"""
        if self.costmap_data is None:
            return -1

        map_x = int((x - self.costmap_origin.position.x) / self.costmap_resolution)
        map_y = int((y - self.costmap_origin.position.y) / self.costmap_resolution)

        if (0 <= map_x < self.costmap_width and 0 <= map_y < self.costmap_height):
            return self.costmap_data[map_y, map_x]

        return -1  # Outside map
```

## Global Path Planning

### A* Path Planning Algorithm

A* is a popular algorithm for global path planning:

```python
import heapq
import numpy as np

class AStarPlanner:
    def __init__(self, costmap):
        self.costmap = costmap
        self.map_height, self.map_width = costmap.shape

    def plan_path(self, start, goal):
        """Plan path using A* algorithm"""
        # Convert world coordinates to map indices
        start_x = int((start[0] - self.map_origin_x) / self.map_resolution)
        start_y = int((start[1] - self.map_origin_y) / self.map_resolution)
        goal_x = int((goal[0] - self.map_origin_x) / self.map_resolution)
        goal_y = int((goal[1] - self.map_origin_y) / self.map_resolution)

        # Check if start and goal are valid
        if not self.is_valid_cell(start_x, start_y) or not self.is_valid_cell(goal_x, goal_y):
            return None

        # A* algorithm implementation
        open_set = [(0, (start_x, start_y))]
        came_from = {}
        g_score = {(start_x, start_y): 0}
        f_score = {(start_x, start_y): self.heuristic((start_x, start_y), (goal_x, goal_y))}

        while open_set:
            current = heapq.heappop(open_set)[1]

            if current == (goal_x, goal_y):
                # Reconstruct path
                return self.reconstruct_path(came_from, current)

            for neighbor in self.get_neighbors(current):
                tentative_g_score = g_score[current] + self.distance(current, neighbor)

                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + self.heuristic(neighbor, (goal_x, goal_y))
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))

        return None  # No path found

    def is_valid_cell(self, x, y):
        """Check if cell is valid (not an obstacle)"""
        if 0 <= x < self.map_width and 0 <= y < self.map_height:
            cost = self.costmap[y, x]
            return cost < 253  # Not a lethal obstacle
        return False

    def get_neighbors(self, pos):
        """Get valid neighbors of a position"""
        x, y = pos
        neighbors = []

        # 8-connected neighborhood
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue  # Skip current cell
                nx, ny = x + dx, y + dy
                if self.is_valid_cell(nx, ny):
                    neighbors.append((nx, ny))

        return neighbors

    def heuristic(self, pos1, pos2):
        """Calculate heuristic distance (Euclidean)"""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def distance(self, pos1, pos2):
        """Calculate distance between two positions"""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def reconstruct_path(self, came_from, current):
        """Reconstruct path from came_from dictionary"""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path
```

### Dijkstra's Algorithm for Global Planning

```python
import heapq
import numpy as np

class DijkstraPlanner:
    def __init__(self, costmap):
        self.costmap = costmap
        self.map_height, self.map_width = costmap.shape

    def plan_path(self, start, goal):
        """Plan path using Dijkstra's algorithm"""
        start_x = int((start[0] - self.map_origin_x) / self.map_resolution)
        start_y = int((start[1] - self.map_origin_y) / self.map_resolution)
        goal_x = int((goal[0] - self.map_origin_x) / self.map_resolution)
        goal_y = int((goal[1] - self.map_origin_y) / self.map_resolution)

        # Priority queue: (distance, (x, y))
        pq = [(0, (start_x, start_y))]
        distances = {(start_x, start_y): 0}
        previous = {}

        while pq:
            current_dist, current = heapq.heappop(pq)

            if current == (goal_x, goal_y):
                return self.reconstruct_path(previous, (goal_x, goal_y))

            if current_dist > distances.get(current, float('inf')):
                continue

            for neighbor in self.get_neighbors(current):
                # Calculate cost to move to neighbor
                move_cost = self.get_move_cost(current, neighbor)
                new_dist = current_dist + move_cost

                if new_dist < distances.get(neighbor, float('inf')):
                    distances[neighbor] = new_dist
                    previous[neighbor] = current
                    heapq.heappush(pq, (new_dist, neighbor))

        return None  # No path found

    def get_move_cost(self, pos1, pos2):
        """Get cost of moving from pos1 to pos2"""
        x1, y1 = pos1
        x2, y2 = pos2

        # Base cost based on Euclidean distance
        base_cost = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

        # Add costmap penalty
        avg_cost = (self.costmap[y1, x1] + self.costmap[y2, x2]) / 2.0
        penalty = avg_cost / 255.0  # Normalize costmap value

        return base_cost * (1 + penalty)

    def get_neighbors(self, pos):
        """Get valid neighbors (same as A* implementation)"""
        x, y = pos
        neighbors = []

        # 4-connected neighborhood (simpler than 8-connected)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if self.is_valid_cell(nx, ny):
                neighbors.append((nx, ny))

        return neighbors

    def is_valid_cell(self, x, y):
        """Check if cell is valid"""
        if 0 <= x < self.map_width and 0 <= y < self.map_height:
            cost = self.costmap[y, x]
            return cost < 253  # Not a lethal obstacle
        return False

    def reconstruct_path(self, previous, goal):
        """Reconstruct path from previous dictionary"""
        path = []
        current = goal
        while current in previous:
            path.append(current)
            current = previous[current]
        path.append(current)  # Add start
        path.reverse()
        return path
```

## Local Path Planning and Trajectory Generation

### Dynamic Window Approach (DWA)

DWA is a popular local planning algorithm that considers robot dynamics:

```python
import numpy as np

class DWAPlanner:
    def __init__(self):
        # Robot parameters
        self.max_speed = 0.5  # m/s
        self.min_speed = -0.2  # m/s (allow reverse)
        self.max_yaw_rate = 1.0  # rad/s
        self.max_accel = 0.2  # m/s^2
        self.max_delta_yaw_rate = 1.2  # rad/s^2

        # Goal and obstacle cost weights
        self.to_goal_cost_gain = 0.15
        self.speed_cost_gain = 1.0
        self.obstacle_cost_gain = 1.0

        # Simulation parameters
        self.predict_time = 3.0  # seconds
        self.dt = 0.1  # time delta
        self.goal_threshold = 0.5  # meters

    def plan_trajectory(self, x, y, yaw, v, omega, goal, obstacles):
        """Plan local trajectory using Dynamic Window Approach"""
        # Calculate dynamic window
        vs = self.calculate_dynamic_window(v, omega)

        # Simulate trajectories for each velocity pair
        trajectories = []
        best_traj = None
        min_cost = float('inf')

        for v_samp in np.arange(vs[0], vs[1], 0.1):
            for omega_samp in np.arange(vs[2], vs[3], 0.05):
                traj = self.predict_trajectory(x, y, yaw, v, omega, v_samp, omega_samp)

                # Calculate costs
                to_goal_cost = self.calc_to_goal_cost(traj, goal)
                speed_cost = self.calc_speed_cost(traj)
                obstacle_cost = self.calc_obstacle_cost(traj, obstacles)

                # Total cost
                final_cost = (self.to_goal_cost_gain * to_goal_cost +
                             self.speed_cost_gain * speed_cost +
                             self.obstacle_cost_gain * obstacle_cost)

                trajectories.append((traj, final_cost))

                if final_cost < min_cost:
                    min_cost = final_cost
                    best_traj = (v_samp, omega_samp)

        return best_traj, trajectories

    def calculate_dynamic_window(self, v, omega):
        """Calculate dynamic window based on robot constraints"""
        # Dynamic window
        vs = [self.min_speed, self.max_speed,
              -self.max_yaw_rate, self.max_yaw_rate]

        # Velocity window
        vd = [v - self.max_accel * self.dt,
              v + self.max_accel * self.dt,
              omega - self.max_delta_yaw_rate * self.dt,
              omega + self.max_delta_yaw_rate * self.dt]

        # Clip velocity window to dynamic window
        dw = [max(vs[0], vd[0]), min(vs[1], vd[1]),
              max(vs[2], vd[2]), min(vs[3], vd[3])]

        return dw

    def predict_trajectory(self, x, y, yaw, v, omega, v_samp, omega_samp):
        """Predict trajectory for given velocity commands"""
        traj = []
        x_pred, y_pred, yaw_pred = x, y, yaw
        time = 0

        while time < self.predict_time:
            x_pred += v_samp * np.cos(yaw_pred) * self.dt
            y_pred += v_samp * np.sin(yaw_pred) * self.dt
            yaw_pred += omega_samp * self.dt
            traj.append([x_pred, y_pred, yaw_pred, v_samp, omega_samp])
            time += self.dt

        return np.array(traj)

    def calc_to_goal_cost(self, traj, goal):
        """Calculate cost to goal"""
        dx = goal[0] - traj[-1, 0]
        dy = goal[1] - traj[-1, 1]
        error_angle = np.arctan2(dy, dx)
        cost_angle = error_angle - traj[-1, 2]
        cost = abs(np.arctan2(np.sin(cost_angle), np.cos(cost_angle)))
        return cost

    def calc_speed_cost(self, traj):
        """Calculate speed cost (prefer higher speeds)"""
        return -traj[-1, 3]  # Negative velocity to prefer higher speeds

    def calc_obstacle_cost(self, traj, obstacles):
        """Calculate obstacle cost"""
        min_dist = float('inf')
        for point in traj:
            for obs in obstacles:
                dist = np.sqrt((point[0] - obs[0])**2 + (point[1] - obs[1])**2)
                if dist < min_dist:
                    min_dist = dist

        # If trajectory is very close to obstacle, return high cost
        if min_dist < 0.1:
            return float('inf')
        return 1.0 / min_dist if min_dist != 0 else float('inf')
```

### Trajectory Smoothing

Trajectory smoothing improves the quality of planned paths:

```python
import numpy as np

class TrajectorySmoother:
    def __init__(self):
        self.smoothing_weight = 0.9
        self.smoothing_iterations = 50
        self.obstacle_cost_threshold = 0.8

    def smooth_trajectory(self, path, costmap, iterations=None):
        """Smooth trajectory using optimization approach"""
        if len(path) < 3:
            return path

        if iterations is None:
            iterations = self.smoothing_iterations

        # Convert path to numpy array
        smoothed_path = np.array(path, dtype=float)

        for _ in range(iterations):
            improved_path = smoothed_path.copy()

            for i in range(1, len(smoothed_path) - 1):
                # Get current point and neighbors
                prev_point = smoothed_path[i - 1]
                curr_point = smoothed_path[i]
                next_point = smoothed_path[i + 1]

                # Calculate new position as weighted average
                new_x = (1 - self.smoothing_weight) * curr_point[0] + \
                        (self.smoothing_weight / 2) * (prev_point[0] + next_point[0])
                new_y = (1 - self.smoothing_weight) * curr_point[1] + \
                        (self.smoothing_weight / 2) * (prev_point[1] + next_point[1])

                improved_path[i] = [new_x, new_y]

            # Check if smoothing improved path (e.g., by checking obstacle costs)
            smoothed_path = improved_path

        return smoothed_path.tolist()

    def optimize_trajectory(self, path, costmap, robot_radius=0.3):
        """Optimize trajectory to minimize cost while maintaining safety"""
        if len(path) < 2:
            return path

        optimized_path = [path[0]]  # Start with first point

        i = 0
        while i < len(path) - 1:
            # Try to connect current point to future points directly
            j = len(path) - 1

            # Find the furthest point that can be connected safely
            while j > i:
                if self.is_line_safe(path[i], path[j], costmap, robot_radius):
                    optimized_path.append(path[j])
                    i = j
                    break
                j -= 1

            if j == i:  # No safe connection found, advance by one
                i += 1
                if i < len(path):
                    optimized_path.append(path[i])

        return optimized_path

    def is_line_safe(self, start, end, costmap, robot_radius):
        """Check if a straight line between two points is safe"""
        # Calculate points along the line
        dist = np.sqrt((end[0] - start[0])**2 + (end[1] - start[1])**2)
        if dist < 0.01:  # Points are very close
            return True

        steps = int(dist / 0.1)  # Check every 10cm
        for t in np.linspace(0, 1, steps):
            x = start[0] + t * (end[0] - start[0])
            y = start[1] + t * (end[1] - start[1])

            # Check cost at this point
            cost = self.get_cost_at_position(x, y, costmap)
            if cost > 200:  # High cost area
                return False

        return True

    def get_cost_at_position(self, x, y, costmap):
        """Get cost at specific position"""
        # This would typically convert world coordinates to costmap indices
        # and return the cost value
        pass
```

## Behavior Trees for Navigation

### Introduction to Behavior Trees

Behavior trees provide a flexible way to structure navigation logic:

```python
import py_trees
import py_trees_ros
from geometry_msgs.msg import PoseStamped

class NavigateToPoseBehavior(py_trees.behaviour.Behaviour):
    def __init__(self, name, target_pose):
        super(NavigateToPoseBehavior, self).__init__(name)
        self.target_pose = target_pose
        self.action_client = None
        self.feedback = None

    def setup(self, **kwargs):
        """Setup the action client"""
        try:
            self.action_client = py_trees_ros.actions.ActionClient(
                self,
                NavigateToPose,
                "navigate_to_pose",
                namespace="",
                timeout=2.0
            )
        except KeyError:
            error_message = "didn't find 'node' in setup's kwargs [{}][{}]".format(self.name, self.action_client.node.get_fully_qualified_name())
            raise KeyError(error_message)

    def initialise(self):
        """Initialise the action client"""
        self.action_client.send_goal(self.target_pose)

    def update(self):
        """Update the behavior"""
        if not self.action_client.goal_exists():
            self.feedback = None
            return py_trees.common.Status.FAILURE

        self.feedback = self.action_client.get_feedback()

        if self.action_client.is_active():
            return py_trees.common.Status.RUNNING

        result = self.action_client.get_result()
        if result.status == GoalStatus.STATUS_SUCCEEDED:
            return py_trees.common.Status.SUCCESS
        else:
            return py_trees.common.Status.FAILURE

    def terminate(self, new_status):
        """Clean up when terminating"""
        if self.action_client is not None and self.action_client.goal_exists():
            self.action_client.cancel_goal()
```

### Navigation Behavior Tree

```python
import py_trees

class NavigationBehaviorTree:
    def __init__(self):
        self.root = self.create_tree()

    def create_tree(self):
        """Create the navigation behavior tree"""
        # Main sequence
        root = py_trees.composites.Sequence(name="NavigationRoot")

        # Selector for different navigation modes
        navigation_modes = py_trees.composites.Selector(name="NavigationModes")

        # Navigate to goal
        navigate_to_goal = NavigateToPoseBehavior(
            name="NavigateToGoal",
            target_pose=self.get_target_pose()
        )

        # Recover from failure
        recovery_sequence = py_trees.composites.Sequence(name="Recovery")
        clear_costmap = ClearCostmapBehavior(name="ClearCostmap")
        rotate_recovery = RotateRecoveryBehavior(name="RotateRecovery")

        recovery_sequence.add_child(clear_costmap)
        recovery_sequence.add_child(rotate_recovery)

        # Add behaviors to selector
        navigation_modes.add_child(navigate_to_goal)
        navigation_modes.add_child(recovery_sequence)

        # Add to root
        root.add_child(navigation_modes)

        return root

    def get_target_pose(self):
        """Get target pose for navigation"""
        # This would typically come from a higher-level task planner
        # or be set by a user command
        pass

    def tick(self):
        """Tick the behavior tree"""
        return self.root.tick_once()
```

## Local Obstacle Avoidance

### Vector Field Histogram

The Vector Field Histogram (VFH) is a local obstacle avoidance method:

```python
import numpy as np

class VFHPlanner:
    def __init__(self):
        self.sector_angle = np.pi / 180 * 5  # 5 degrees per sector
        self.n_sectors = int(2 * np.pi / self.sector_angle)
        self.min_radius = 0.3  # minimum radius to consider
        self.max_radius = 2.0  # maximum radius to consider
        self.robot_radius = 0.4  # robot size

    def plan_with_vfh(self, laser_scan, goal, robot_pose):
        """Plan using Vector Field Histogram"""
        # Convert laser scan to polar histogram
        histogram = self.create_polar_histogram(laser_scan)

        # Create navigation field based on goal
        navigation_field = self.create_navigation_field(goal, robot_pose)

        # Combine fields
        combined_field = self.combine_fields(histogram, navigation_field)

        # Find best direction
        best_direction = self.find_best_direction(combined_field, robot_pose, goal)

        return best_direction

    def create_polar_histogram(self, laser_scan):
        """Create polar histogram from laser scan data"""
        # Initialize histogram
        histogram = np.zeros(self.n_sectors)

        # Convert scan data to histogram
        for i, range_val in enumerate(laser_scan.ranges):
            if np.isfinite(range_val) and self.min_radius <= range_val <= self.max_radius:
                # Calculate angle of this laser beam
                angle = laser_scan.angle_min + i * laser_scan.angle_increment

                # Determine which sector this beam belongs to
                sector = int((angle + np.pi) / self.sector_angle) % self.n_sectors

                # Mark sector as occupied (inverse - closer obstacles get higher values)
                histogram[sector] += (self.max_radius - range_val) / self.max_radius

        return histogram

    def create_navigation_field(self, goal, robot_pose):
        """Create navigation field pointing toward goal"""
        # Calculate direction to goal
        dx = goal.x - robot_pose.position.x
        dy = goal.y - robot_pose.position.y
        goal_angle = np.arctan2(dy, dx)

        # Create field that favors direction toward goal
        navigation_field = np.zeros(self.n_sectors)

        for i in range(self.n_sectors):
            sector_angle = i * self.sector_angle - np.pi
            angle_diff = abs(self.normalize_angle(sector_angle - goal_angle))

            # Prefer directions closer to goal direction
            navigation_field[i] = np.cos(angle_diff) if angle_diff < np.pi/2 else 0

        return navigation_field

    def combine_fields(self, obstacle_field, navigation_field):
        """Combine obstacle and navigation fields"""
        # Invert obstacle field (lower values = less obstacles)
        inverted_obstacle = 1.0 - np.clip(obstacle_field, 0, 1)

        # Combine fields with weights
        combined = 0.3 * inverted_obstacle + 0.7 * navigation_field

        return combined

    def find_best_direction(self, combined_field, robot_pose, goal):
        """Find best navigation direction"""
        best_sector = np.argmax(combined_field)
        best_angle = best_sector * self.sector_angle - np.pi

        # Convert to world frame
        robot_yaw = self.get_robot_yaw(robot_pose)
        world_angle = self.normalize_angle(robot_yaw + best_angle)

        return world_angle

    def normalize_angle(self, angle):
        """Normalize angle to [-π, π]"""
        while angle > np.pi:
            angle -= 2 * np.pi
        while angle < -np.pi:
            angle += 2 * np.pi
        return angle

    def get_robot_yaw(self, pose):
        """Extract yaw from robot pose quaternion"""
        quat = pose.orientation
        siny_cosp = 2 * (quat.w * quat.z + quat.x * quat.y)
        cosy_cosp = 1 - 2 * (quat.y * quat.y + quat.z * quat.z)
        return np.arctan2(siny_cosp, cosy_cosp)
```

## Recovery Behaviors

### Rotation Recovery

When the robot gets stuck, rotation recovery can help:

```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import numpy as np

class RotationRecovery(Node):
    def __init__(self):
        super().__init__('rotation_recovery')

        # Publishers and subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        # Recovery state
        self.is_recovering = False
        self.recovery_start_time = None
        self.rotation_speed = 0.5  # rad/s
        self.recovery_duration = 5.0  # seconds

        # Scan data
        self.last_scan = None

    def scan_callback(self, msg):
        """Store latest scan data"""
        self.last_scan = msg

    def start_recovery(self):
        """Start rotation recovery behavior"""
        if self.last_scan is None:
            return False

        # Check if recovery is needed (e.g., very close obstacles in front)
        if self.is_stuck():
            self.get_logger().info('Starting rotation recovery')
            self.is_recovering = True
            self.recovery_start_time = self.get_clock().now()

            # Start timer for recovery
            self.recovery_timer = self.create_timer(0.1, self.recovery_callback)
            return True

        return False

    def is_stuck(self):
        """Check if robot is stuck based on sensor data"""
        if self.last_scan is None:
            return False

        # Check for obstacles in front of robot (e.g., ±30 degrees)
        front_indices = []
        for i, angle in enumerate(np.linspace(self.last_scan.angle_min,
                                            self.last_scan.angle_max,
                                            len(self.last_scan.ranges))):
            if -np.pi/6 <= angle <= np.pi/6:  # Front 60 degrees
                if np.isfinite(self.last_scan.ranges[i]) and self.last_scan.ranges[i] < 0.5:
                    front_indices.append(i)

        # If many close obstacles in front, robot might be stuck
        return len(front_indices) > len(self.last_scan.ranges) * 0.1  # 10% of rays

    def recovery_callback(self):
        """Recovery behavior callback"""
        if not self.is_recovering:
            return

        # Calculate elapsed time
        current_time = self.get_clock().now()
        elapsed = (current_time - self.recovery_start_time).nanoseconds / 1e9

        if elapsed > self.recovery_duration:
            # Stop recovery
            self.stop_recovery()
            return

        # Send rotation command
        cmd_vel = Twist()
        cmd_vel.angular.z = self.rotation_speed  # Rotate in place
        self.cmd_vel_pub.publish(cmd_vel)

    def stop_recovery(self):
        """Stop recovery behavior"""
        self.is_recovering = False

        # Stop the robot
        stop_cmd = Twist()
        self.cmd_vel_pub.publish(stop_cmd)

        # Cancel timer
        if hasattr(self, 'recovery_timer'):
            self.recovery_timer.cancel()

        self.get_logger().info('Rotation recovery completed')
```

### Clear Costmap Recovery

Sometimes clearing the costmap helps when the robot thinks it's surrounded by obstacles:

```python
import rclpy
from rclpy.node import Node
from std_srvs.srv import Empty

class ClearCostmapRecovery(Node):
    def __init__(self):
        super().__init__('clear_costmap_recovery')

        # Create clients for clearing costmaps
        self.clear_global_client = self.create_client(
            Empty, '/global_costmap/clear_entirely_global_costmap')
        self.clear_local_client = self.create_client(
            Empty, '/local_costmap/clear_entirely_local_costmap')

    def clear_costmaps(self):
        """Clear both global and local costmaps"""
        success = True

        # Clear global costmap
        if self.clear_global_client.wait_for_service(timeout_sec=1.0):
            future = self.clear_global_client.call_async(Empty.Request())
            rclpy.spin_until_future_complete(self, future)
        else:
            self.get_logger().warn('Global costmap clear service not available')
            success = False

        # Clear local costmap
        if self.clear_local_client.wait_for_service(timeout_sec=1.0):
            future = self.clear_local_client.call_async(Empty.Request())
            rclpy.spin_until_future_complete(self, future)
        else:
            self.get_logger().warn('Local costmap clear service not available')
            success = False

        return success
```

## Navigation Safety and Validation

### Safety Checkers

Before executing navigation commands, safety checks are essential:

```python
class NavigationSafetyChecker:
    def __init__(self):
        self.safety_distance = 0.5  # meters
        self.max_linear_speed = 0.5  # m/s
        self.max_angular_speed = 1.0  # rad/s

    def is_goal_safe(self, goal, costmap):
        """Check if navigation goal is in a safe location"""
        # Convert goal to costmap coordinates
        map_x = int((goal.position.x - costmap.info.origin.position.x) / costmap.info.resolution)
        map_y = int((goal.position.y - costmap.info.origin.position.y) / costmap.info.resolution)

        # Check if goal is within map bounds
        if (map_x < 0 or map_x >= costmap.info.width or
            map_y < 0 or map_y >= costmap.info.height):
            return False, "Goal outside map bounds"

        # Check cost at goal location
        cost_index = map_y * costmap.info.width + map_x
        if cost_index < len(costmap.data):
            cost = costmap.data[cost_index]
            if cost >= 253:  # Lethal obstacle
                return False, "Goal in lethal obstacle area"
        else:
            return False, "Invalid costmap index"

        return True, "Goal is safe"

    def is_path_safe(self, path, costmap, robot_radius):
        """Check if a planned path is safe"""
        for pose in path.poses:
            # Check robot-sized area around each pose
            if not self.is_pose_safe(pose, costmap, robot_radius):
                return False

        return True

    def is_pose_safe(self, pose, costmap, robot_radius):
        """Check if a single pose is safe considering robot size"""
        # Convert pose to costmap coordinates
        map_x = int((pose.position.x - costmap.info.origin.position.x) / costmap.info.resolution)
        map_y = int((pose.position.y - costmap.info.origin.position.y) / costmap.info.resolution)

        # Check area around the pose (considering robot radius)
        robot_cells = int(robot_radius / costmap.info.resolution)

        for dx in range(-robot_cells, robot_cells + 1):
            for dy in range(-robot_cells, robot_cells + 1):
                check_x = map_x + dx
                check_y = map_y + dy

                # Check bounds
                if (0 <= check_x < costmap.info.width and
                    0 <= check_y < costmap.info.height):
                    cost_index = check_y * costmap.info.width + check_x
                    if cost_index < len(costmap.data):
                        cost = costmap.data[cost_index]
                        if cost >= 253:  # Lethal obstacle
                            return False

        return True
```

## Advanced Navigation Features

### Multi-Goal Navigation

Navigating to multiple goals efficiently:

```python
import itertools

class MultiGoalNavigator:
    def __init__(self):
        self.planner = AStarPlanner()  # or another planner
        self.current_goal_index = 0

    def plan_multi_goal_path(self, start, goals):
        """Plan path visiting multiple goals in optimal order"""
        if len(goals) == 0:
            return []

        # For small number of goals, try all permutations
        if len(goals) <= 8:
            return self.find_optimal_goal_order(start, goals)
        else:
            # For larger number of goals, use greedy approach
            return self.find_greedy_goal_order(start, goals)

    def find_optimal_goal_order(self, start, goals):
        """Find optimal order to visit goals (exhaustive search for small sets)"""
        min_cost = float('inf')
        best_order = None

        for perm in itertools.permutations(goals):
            # Calculate total path cost for this permutation
            total_cost = 0
            current_pos = start

            for goal in perm:
                path = self.planner.plan_path(current_pos, goal)
                if path is None:
                    total_cost = float('inf')  # Invalid path
                    break
                total_cost += len(path)  # Simple cost metric
                current_pos = goal

            if total_cost < min_cost:
                min_cost = total_cost
                best_order = list(perm)

        return best_order if best_order is not None else goals

    def find_greedy_goal_order(self, start, goals):
        """Find goal order using greedy nearest neighbor approach"""
        remaining_goals = goals.copy()
        ordered_goals = []
        current_pos = start

        while remaining_goals:
            # Find nearest goal
            nearest_goal = min(remaining_goals,
                             key=lambda g: self.distance(current_pos, g))

            ordered_goals.append(nearest_goal)
            remaining_goals.remove(nearest_goal)
            current_pos = nearest_goal

        return ordered_goals

    def distance(self, pos1, pos2):
        """Calculate distance between two positions"""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
```

### Dynamic Obstacle Avoidance

Handling moving obstacles during navigation:

```python
class DynamicObstacleAvoider:
    def __init__(self):
        self.tracked_objects = []
        self.prediction_horizon = 3.0  # seconds
        self.safety_buffer = 0.3  # meters

    def update_tracked_objects(self, objects):
        """Update list of tracked moving objects"""
        self.tracked_objects = objects

    def predict_object_trajectories(self):
        """Predict future positions of moving objects"""
        predictions = []

        for obj in self.tracked_objects:
            predicted_path = []
            dt = 0.1  # prediction time step

            for t in np.arange(0, self.prediction_horizon, dt):
                # Predict position based on current velocity
                pred_x = obj.position.x + obj.linear_velocity.x * t
                pred_y = obj.position.y + obj.linear_velocity.y * t
                pred_z = obj.position.z + obj.linear_velocity.z * t

                predicted_path.append((pred_x, pred_y, pred_z))

            predictions.append(predicted_path)

        return predictions

    def check_dynamic_collision(self, trajectory):
        """Check if trajectory collides with predicted moving object paths"""
        predicted_paths = self.predict_object_trajectories()

        for obj_path in predicted_paths:
            for i, (traj_pos, pred_pos) in enumerate(zip(trajectory, obj_path)):
                if i < len(obj_path):  # Make sure we don't go out of bounds
                    dist = np.sqrt((traj_pos[0] - pred_pos[0])**2 +
                                 (traj_pos[1] - pred_pos[1])**2)

                    if dist < self.safety_buffer:
                        return True, i  # Collision detected at time step i

        return False, -1  # No collision
```

## Performance Optimization

### Path Planning Optimization

Optimizing path planning for real-time performance:

```python
class OptimizedPathPlanner:
    def __init__(self):
        self.cache = {}  # Cache for previously computed paths
        self.cache_size_limit = 100
        self.use_cache = True

    def plan_path_with_cache(self, start, goal):
        """Plan path with caching to improve performance"""
        cache_key = self.hash_position_pair(start, goal)

        if self.use_cache and cache_key in self.cache:
            self.get_logger().debug('Path found in cache')
            return self.cache[cache_key]

        # Plan new path
        path = self.plan_path(start, goal)

        # Add to cache
        if self.use_cache:
            if len(self.cache) >= self.cache_size_limit:
                # Remove oldest entry (simple FIFO)
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]

            self.cache[cache_key] = path

        return path

    def hash_position_pair(self, pos1, pos2):
        """Create hash key for position pair"""
        # Round to grid resolution to handle floating point precision
        grid_res = 0.1
        key1 = (round(pos1[0] / grid_res), round(pos1[1] / grid_res))
        key2 = (round(pos2[0] / grid_res), round(pos2[1] / grid_res))
        return (key1, key2)

    def plan_path(self, start, goal):
        """Actual path planning implementation"""
        # This would call the main planning algorithm
        pass
```

## Integration with Higher-Level Systems

### Task-Level Navigation

Integrating navigation with task planning:

```python
class TaskLevelNavigator:
    def __init__(self):
        self.navigation_manager = NavigationManager()
        self.task_queue = []
        self.current_task = None

    def add_navigation_task(self, task):
        """Add a navigation-related task to the queue"""
        self.task_queue.append(task)

    def execute_next_task(self):
        """Execute the next navigation task"""
        if not self.task_queue:
            return False

        self.current_task = self.task_queue.pop(0)

        if self.current_task.type == 'navigate_to_pose':
            self.navigation_manager.navigate_to_pose(
                self.current_task.target_x,
                self.current_task.target_y,
                self.current_task.target_theta
            )
        elif self.current_task.type == 'explore_area':
            self.explore_area(self.current_task.area)
        elif self.current_task.type == 'follow_path':
            self.follow_path(self.current_task.path)

        return True

    def explore_area(self, area):
        """Explore a given area systematically"""
        # Generate coverage path for the area
        coverage_path = self.generate_coverage_path(area)

        # Navigate along the coverage path
        for waypoint in coverage_path:
            self.navigation_manager.navigate_to_pose(
                waypoint.x, waypoint.y, waypoint.theta
            )

    def generate_coverage_path(self, area):
        """Generate systematic coverage path for area exploration"""
        # Implement boustrophedon or other coverage pattern
        path = []
        resolution = 0.5  # meters between passes

        for y in np.arange(area.min_y, area.max_y, resolution):
            # Alternate direction for each pass
            if int((y - area.min_y) / resolution) % 2 == 0:
                x_range = np.arange(area.min_x, area.max_x, resolution)
            else:
                x_range = np.arange(area.max_x, area.min_x, -resolution)

            for x in x_range:
                path.append(Pose(x=x, y=y, theta=0))

        return path
```

## Summary

Motion planning and navigation form the core of autonomous mobile robotics. This chapter covered:

- The Navigation2 framework and its modular architecture
- Global path planning algorithms (A*, Dijkstra)
- Local path planning and trajectory generation (DWA)
- Behavior trees for flexible navigation logic
- Local obstacle avoidance techniques (VFH)
- Recovery behaviors for handling failures
- Safety validation and multi-goal navigation
- Dynamic obstacle handling
- Performance optimization strategies

Effective navigation systems must balance optimality, safety, and real-time performance while handling the uncertainties inherent in real-world environments. The integration of perception, planning, and control systems enables robots to navigate intelligently and safely through complex environments.

The next chapter will explore human-robot interaction, building on these navigation capabilities to create systems that can work effectively alongside humans.