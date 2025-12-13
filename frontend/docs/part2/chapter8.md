---
sidebar_position: 4
title: Chapter 8 - Sensor Integration and Perception
---

# Chapter 8: Sensor Integration and Perception

## Introduction to Robotic Perception

Robotic perception is the process by which robots interpret sensory information from their environment to understand and navigate the physical world. This chapter explores how ROS 2 facilitates the integration of various sensors and the processing of their data to create meaningful environmental models that enable intelligent robot behavior.

### The Perception Pipeline

The robotic perception pipeline typically follows this sequence:

```
Raw Sensor Data → Preprocessing → Feature Extraction → Object Recognition → Scene Understanding → Action Planning
```

Each stage transforms raw sensor readings into increasingly abstract representations that support higher-level decision making.

### Types of Robotic Sensors

Robots employ various sensor types to perceive their environment:

- **Proprioceptive Sensors**: Internal sensors measuring robot state (encoders, IMU, joint angles)
- **Exteroceptive Sensors**: External environment sensors (cameras, LIDAR, sonar, GPS)
- **Interoceptive Sensors**: Sensors measuring internal conditions (temperature, power, system health)

## Camera Systems and Computer Vision

### Image Acquisition and Processing

Camera systems provide rich visual information for robotic perception. ROS 2 provides the `image_pipeline` package for handling camera data:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class CameraProcessor(Node):
    def __init__(self):
        super().__init__('camera_processor')

        # Initialize OpenCV bridge
        self.bridge = CvBridge()

        # Subscribe to camera topic
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10)

        # Publisher for processed images
        self.image_pub = self.create_publisher(Image, '/camera/image_processed', 10)

        # Publisher for detection results
        self.detection_pub = self.create_publisher(String, '/detections', 10)

    def image_callback(self, msg):
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Process the image (example: edge detection)
            processed_image = self.process_image(cv_image)

            # Convert back to ROS Image message
            processed_msg = self.bridge.cv2_to_imgmsg(processed_image, "bgr8")

            # Publish processed image
            self.image_pub.publish(processed_msg)

            # Perform object detection
            detections = self.detect_objects(cv_image)

            # Publish detection results
            detection_msg = String()
            detection_msg.data = str(detections)
            self.detection_pub.publish(detection_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing image: {e}')

    def process_image(self, image):
        """Apply basic image processing"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Apply Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)

        # Convert back to 3-channel for visualization
        result = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        return result

    def detect_objects(self, image):
        """Simple object detection example"""
        # Convert to HSV for color-based detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Define range for red color (example)
        lower_red = np.array([0, 50, 50])
        upper_red = np.array([10, 255, 255])
        mask1 = cv2.inRange(hsv, lower_red, upper_red)

        lower_red = np.array([170, 50, 50])
        upper_red = np.array([180, 255, 255])
        mask2 = cv2.inRange(hsv, lower_red, upper_red)

        mask = mask1 + mask2

        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        detections = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # Filter small contours
                x, y, w, h = cv2.boundingRect(contour)
                detections.append({
                    'class': 'red_object',
                    'confidence': 0.8,
                    'bbox': [x, y, w, h]
                })

        return detections
```

### Point Cloud Processing

3D perception often involves processing point cloud data from depth cameras or LIDAR:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
import numpy as np

class PointCloudProcessor(Node):
    def __init__(self):
        super().__init__('point_cloud_processor')

        self.subscription = self.create_subscription(
            PointCloud2,
            '/camera/depth/points',
            self.pointcloud_callback,
            10)

        self.ground_pub = self.create_publisher(PointCloud2, '/ground_points', 10)
        self.obstacle_pub = self.create_publisher(PointCloud2, '/obstacle_points', 10)

    def pointcloud_callback(self, msg):
        """Process point cloud data for ground plane detection and obstacle detection"""
        # Convert PointCloud2 to numpy array
        points_list = []
        for point in point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
            points_list.append([point[0], point[1], point[2]])

        points = np.array(points_list)

        if len(points) == 0:
            return

        # Separate ground and obstacles using height threshold
        ground_threshold = 0.1  # meters above ground
        ground_points = points[points[:, 2] < ground_threshold]
        obstacle_points = points[points[:, 2] >= ground_threshold]

        # Publish separated point clouds
        if len(ground_points) > 0:
            ground_cloud = self.create_pointcloud_msg(ground_points, msg.header)
            self.ground_pub.publish(ground_cloud)

        if len(obstacle_points) > 0:
            obstacle_cloud = self.create_pointcloud_msg(obstacle_points, msg.header)
            self.obstacle_pub.publish(obstacle_cloud)

    def create_pointcloud_msg(self, points, header):
        """Create PointCloud2 message from numpy array"""
        fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1)
        ]

        cloud_msg = PointCloud2()
        cloud_msg.header = header
        cloud_msg.height = 1
        cloud_msg.width = len(points)
        cloud_msg.fields = fields
        cloud_msg.is_bigendian = False
        cloud_msg.is_dense = True
        cloud_msg.point_step = 12  # 3 * 4 bytes (float32)
        cloud_msg.row_step = cloud_msg.point_step * cloud_msg.width

        # Convert points to bytes
        points_array = np.array(points, dtype=np.float32)
        cloud_msg.data = points_array.tobytes()

        return cloud_msg
```

## LIDAR and Range Sensors

### LIDAR Data Processing

LIDAR (Light Detection and Ranging) sensors provide precise distance measurements:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker
import numpy as np

class LIDARProcessor(Node):
    def __init__(self):
        super().__init__('lidar_processor')

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10)

        self.obstacle_pub = self.create_publisher(Bool, '/obstacle_detected', 10)
        self.marker_pub = self.create_publisher(Marker, '/lidar_obstacles', 10)

    def scan_callback(self, msg):
        """Process LIDAR scan data for obstacle detection"""
        # Convert angles and ranges to Cartesian coordinates
        angles = np.linspace(msg.angle_min, msg.angle_max, len(msg.ranges))
        ranges = np.array(msg.ranges)

        # Filter out invalid ranges (inf, nan)
        valid_indices = np.isfinite(ranges) & (ranges > msg.range_min) & (ranges < msg.range_max)
        valid_angles = angles[valid_indices]
        valid_ranges = ranges[valid_indices]

        # Convert to Cartesian coordinates
        x_coords = valid_ranges * np.cos(valid_angles)
        y_coords = valid_ranges * np.sin(valid_angles)

        # Detect obstacles (objects closer than threshold)
        obstacle_threshold = 0.5  # meters
        obstacle_points = np.column_stack((x_coords, y_coords))[valid_ranges < obstacle_threshold]

        # Publish obstacle detection
        obstacle_msg = Bool()
        obstacle_msg.data = len(obstacle_points) > 0
        self.obstacle_pub.publish(obstacle_msg)

        # Visualize obstacles if detected
        if len(obstacle_points) > 0:
            self.publish_obstacle_markers(obstacle_points, msg.header)

    def publish_obstacle_markers(self, points, header):
        """Publish visualization markers for detected obstacles"""
        marker = Marker()
        marker.header = header
        marker.ns = "lidar_obstacles"
        marker.id = 0
        marker.type = Marker.SPHERE_LIST
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.1
        marker.scale.y = 0.1
        marker.scale.z = 0.1
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0

        for point in points:
            p = Point()
            p.x = float(point[0])
            p.y = float(point[1])
            p.z = 0.0  # Ground level
            marker.points.append(p)

        self.marker_pub.publish(marker)
```

### Multi-sensor Fusion

Combining data from multiple sensors improves perception accuracy:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image, PointCloud2
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import Header
import numpy as np
from scipy.spatial.transform import Rotation as R

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion')

        # Subscriptions for different sensors
        self.lidar_sub = self.create_subscription(LaserScan, '/scan', self.lidar_callback, 10)
        self.camera_sub = self.create_subscription(Image, '/camera/image_raw', self.camera_callback, 10)
        self.imu_sub = self.create_subscription(Imu, '/imu/data', self.imu_callback, 10)

        # Publishers for fused data
        self.fused_map_pub = self.create_publisher(OccupancyGrid, '/fused_map', 10)
        self.localized_objects_pub = self.create_publisher(ObjectArray, '/localized_objects', 10)

        # Storage for sensor data
        self.lidar_data = None
        self.camera_data = None
        self.imu_data = None
        self.robot_pose = None

        # Timer for fusion processing
        self.fusion_timer = self.create_timer(0.1, self.fusion_callback)

    def lidar_callback(self, msg):
        """Store LIDAR data"""
        self.lidar_data = msg

    def camera_callback(self, msg):
        """Store camera data"""
        self.camera_data = msg

    def imu_callback(self, msg):
        """Process IMU data for pose estimation"""
        # Convert quaternion to rotation matrix
        quat = [msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w]
        rotation = R.from_quat(quat)

        # Update robot pose
        if self.robot_pose is None:
            self.robot_pose = PoseStamped()
            self.robot_pose.header.frame_id = "map"

        self.robot_pose.pose.orientation = msg.orientation
        # Update position based on velocity integration (simplified)
        # In practice, you'd use a more sophisticated localization approach

    def fusion_callback(self):
        """Fusion processing callback"""
        if self.lidar_data is None or self.camera_data is None:
            return

        # Perform sensor fusion
        fused_map = self.create_fused_map()
        localized_objects = self.localize_camera_objects()

        # Publish fused results
        if fused_map is not None:
            self.fused_map_pub.publish(fused_map)

        if localized_objects is not None:
            self.localized_objects_pub.publish(localized_objects)

    def create_fused_map(self):
        """Create occupancy grid from LIDAR and other sensors"""
        # This is a simplified example
        # In practice, you'd use more sophisticated mapping algorithms

        if self.lidar_data is None:
            return None

        # Create a simple occupancy grid
        resolution = 0.1  # meters per cell
        width = 200  # cells
        height = 200  # cells

        occupancy_grid = OccupancyGrid()
        occupancy_grid.header.stamp = self.get_clock().now().to_msg()
        occupancy_grid.header.frame_id = "map"
        occupancy_grid.info.resolution = resolution
        occupancy_grid.info.width = width
        occupancy_grid.info.height = height
        occupancy_grid.info.origin.position.x = -10.0  # Center the map
        occupancy_grid.info.origin.position.y = -10.0
        occupancy_grid.info.origin.orientation.w = 1.0

        # Initialize with unknown (-1)
        occupancy_grid.data = [-1] * (width * height)

        # Process LIDAR ranges
        angles = np.linspace(self.lidar_data.angle_min, self.lidar_data.angle_max,
                           len(self.lidar_data.ranges))

        for i, (angle, range_val) in enumerate(zip(angles, self.lidar_data.ranges)):
            if not np.isfinite(range_val) or range_val > self.lidar_data.range_max:
                continue

            # Convert polar to Cartesian
            x = range_val * np.cos(angle)
            y = range_val * np.sin(angle)

            # Convert to grid coordinates
            grid_x = int((x - occupancy_grid.info.origin.position.x) / resolution)
            grid_y = int((y - occupancy_grid.info.origin.position.y) / resolution)

            # Mark as occupied if within map bounds
            if 0 <= grid_x < width and 0 <= grid_y < height:
                occupancy_grid.data[grid_y * width + grid_x] = 100  # Occupied

        return occupancy_grid

    def localize_camera_objects(self):
        """Combine camera object detection with robot pose"""
        # This would integrate camera object detection with robot localization
        # to create a world-coordinate list of objects
        pass
```

## SLAM (Simultaneous Localization and Mapping)

### Understanding SLAM

SLAM is a fundamental problem in robotics where a robot builds a map of an unknown environment while simultaneously localizing itself within that map. ROS 2 provides several SLAM implementations:

- **SLAM Toolbox**: Modern, flexible SLAM solution
- **Cartographer**: Google's SLAM system
- **ORB-SLAM**: Visual SLAM using ORB features

### Implementing a Simple SLAM Node

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import PoseWithCovarianceStamped, Twist
from nav_msgs.msg import OccupancyGrid, Odometry
from tf2_ros import TransformBroadcaster
import numpy as np
from scipy.spatial.distance import cdist

class SimpleSLAMNode(Node):
    def __init__(self):
        super().__init__('simple_slam')

        # Subscriptions
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        # Publishers
        self.map_pub = self.create_publisher(OccupancyGrid, '/map', 10)
        self.pose_pub = self.create_publisher(PoseWithCovarianceStamped, '/amcl_pose', 10)

        # Transform broadcaster
        self.tf_broadcaster = TransformBroadcaster(self)

        # SLAM state
        self.map_resolution = 0.05  # meters per cell
        self.map_width = 400  # cells (20m x 20m map)
        self.map_height = 400  # cells
        self.map_origin_x = -10.0  # meters
        self.map_origin_y = -10.0  # meters

        # Initialize map (unknown everywhere)
        self.occupancy_map = np.full((self.map_height, self.map_width), -1, dtype=np.int8)

        # Robot pose tracking
        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_theta = 0.0

        # Feature storage for loop closure
        self.features = []  # Store detected features with their poses

        # Timer for map publishing
        self.map_timer = self.create_timer(1.0, self.publish_map)

    def odom_callback(self, msg):
        """Update robot pose from odometry"""
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y

        # Convert quaternion to angle
        quat = msg.pose.pose.orientation
        self.robot_theta = np.arctan2(
            2 * (quat.w * quat.z + quat.x * quat.y),
            1 - 2 * (quat.y * quat.y + quat.z * quat.z)
        )

    def scan_callback(self, msg):
        """Process laser scan and update map"""
        # Convert scan to world coordinates
        angles = np.linspace(msg.angle_min, msg.angle_max, len(msg.ranges))

        # Robot position in map coordinates
        robot_map_x = int((self.robot_x - self.map_origin_x) / self.map_resolution)
        robot_map_y = int((self.robot_y - self.map_origin_y) / self.map_resolution)

        # Process each range reading
        for i, (angle, range_val) in enumerate(zip(angles, msg.ranges)):
            if not np.isfinite(range_val) or range_val > msg.range_max:
                continue

            # Calculate angle in world frame
            world_angle = angle + self.robot_theta

            # Calculate endpoint of this ray
            end_x = self.robot_x + range_val * np.cos(world_angle)
            end_y = self.robot_y + range_val * np.sin(world_angle)

            # Convert to map coordinates
            end_map_x = int((end_x - self.map_origin_x) / self.map_resolution)
            end_map_y = int((end_y - self.map_origin_y) / self.map_resolution)

            # Ray tracing to update map (Bresenham's algorithm simplified)
            self.update_map_with_ray(robot_map_x, robot_map_y, end_map_x, end_map_y)

            # Mark endpoint as occupied
            if (0 <= end_map_x < self.map_width and 0 <= end_map_y < self.map_height):
                self.occupancy_map[end_map_y, end_map_x] = 100  # Occupied

    def update_map_with_ray(self, start_x, start_y, end_x, end_y):
        """Update map with a ray from start to end (free space)"""
        # Simplified ray tracing - in practice, use Bresenham's algorithm
        dx = end_x - start_x
        dy = end_y - start_y
        steps = max(abs(dx), abs(dy))

        if steps == 0:
            return

        x_step = dx / steps
        y_step = dy / steps

        for i in range(int(steps)):
            x = int(start_x + i * x_step)
            y = int(start_y + i * y_step)

            # Mark as free space if within bounds
            if (0 <= x < self.map_width and 0 <= y < self.map_height):
                if self.occupancy_map[y, x] == -1:  # Unknown
                    self.occupancy_map[y, x] = 0  # Free
                elif self.occupancy_map[y, x] > 0:  # If it was occupied, make it less certain
                    self.occupancy_map[y, x] = max(0, self.occupancy_map[y, x] - 10)

    def publish_map(self):
        """Publish the occupancy grid map"""
        map_msg = OccupancyGrid()
        map_msg.header.stamp = self.get_clock().now().to_msg()
        map_msg.header.frame_id = 'map'
        map_msg.info.resolution = self.map_resolution
        map_msg.info.width = self.map_width
        map_msg.info.height = self.map_height
        map_msg.info.origin.position.x = self.map_origin_x
        map_msg.info.origin.position.y = self.map_origin_y
        map_msg.info.origin.orientation.w = 1.0

        # Flatten the 2D map array for the message
        map_msg.data = self.occupancy_map.flatten().astype(np.int8).tolist()

        self.map_pub.publish(map_msg)

    def detect_features(self, scan_data):
        """Detect distinctive features in the scan for loop closure"""
        # Simple corner detection based on angle changes
        ranges = np.array(scan_data.ranges)
        angles = np.linspace(scan_data.angle_min, scan_data.angle_max, len(ranges))

        # Calculate range differences to find corners
        range_diff = np.diff(ranges)

        # Find significant changes (potential corners)
        corner_indices = np.where(np.abs(range_diff) > 0.3)[0]

        features = []
        for idx in corner_indices:
            if idx < len(angles) - 1:
                angle = angles[idx] + scan_data.angle_increment / 2
                range_val = ranges[idx]

                # Convert to world coordinates
                world_x = self.robot_x + range_val * np.cos(angle + self.robot_theta)
                world_y = self.robot_y + range_val * np.sin(angle + self.robot_theta)

                features.append((world_x, world_y))

        return features
```

## Object Recognition and Tracking

### Deep Learning Integration

Modern robotic perception increasingly relies on deep learning for object recognition:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray, ObjectHypothesisWithPose
from geometry_msgs.msg import Point
from cv_bridge import CvBridge
import torch
import torchvision.transforms as transforms
from torchvision.models.detection import fasterrcnn_resnet50_fpn

class DeepObjectDetector(Node):
    def __init__(self):
        super().__init__('deep_object_detector')

        # Initialize PyTorch model
        self.model = fasterrcnn_resnet50_fpn(pretrained=True)
        self.model.eval()

        # Initialize OpenCV bridge
        self.bridge = CvBridge()

        # Subscribe to camera
        self.image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)

        # Publish detections
        self.detection_pub = self.create_publisher(Detection2DArray, '/detections', 10)

        # Image preprocessing
        self.transform = transforms.Compose([
            transforms.ToTensor(),
        ])

    def image_callback(self, msg):
        """Process image with deep learning model"""
        try:
            # Convert ROS image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Preprocess image
            image_tensor = self.transform(cv_image)
            image_tensor = image_tensor.unsqueeze(0)  # Add batch dimension

            # Run inference
            with torch.no_grad():
                predictions = self.model(image_tensor)

            # Convert predictions to ROS messages
            detections_msg = self.process_predictions(predictions[0], cv_image.shape, msg.header)

            # Publish detections
            self.detection_pub.publish(detections_msg)

        except Exception as e:
            self.get_logger().error(f'Deep learning inference error: {e}')

    def process_predictions(self, prediction, image_shape, header):
        """Convert PyTorch predictions to ROS Detection2DArray"""
        detections_msg = Detection2DArray()
        detections_msg.header = header

        # Get prediction data
        boxes = prediction['boxes'].cpu().numpy()
        labels = prediction['labels'].cpu().numpy()
        scores = prediction['scores'].cpu().numpy()

        # Filter predictions by confidence
        confidence_threshold = 0.5
        valid_indices = scores > confidence_threshold

        for i in valid_indices.nonzero()[0]:
            detection = Detection2D()

            # Set bounding box
            box = boxes[i]
            detection.bbox.center.x = float((box[0] + box[2]) / 2)
            detection.bbox.center.y = float((box[1] + box[3]) / 2)
            detection.bbox.size_x = float(box[2] - box[0])
            detection.bbox.size_y = float(box[3] - box[1])

            # Set classification result
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.hypothesis.class_id = str(labels[i])
            hypothesis.hypothesis.score = float(scores[i])

            detection.results.append(hypothesis)
            detections_msg.detections.append(detection)

        return detections_msg
```

### Object Tracking

Tracking objects across multiple frames:

```python
import rclpy
from rclpy.node import Node
from vision_msgs.msg import Detection2DArray
from std_msgs.msg import Header
import numpy as np
from scipy.optimize import linear_sum_assignment
from filterpy.kalman import KalmanFilter
from filterpy.common import Q_discrete_white_noise

class ObjectTracker(Node):
    def __init__(self):
        super().__init__('object_tracker')

        # Subscribe to detections
        self.detection_sub = self.create_subscription(
            Detection2DArray, '/detections', self.detection_callback, 10)

        # Publish tracked objects
        self.tracked_pub = self.create_publisher(Detection2DArray, '/tracked_objects', 10)

        # Tracker state
        self.trackers = {}  # Dictionary of Kalman filters
        self.next_id = 0
        self.confirmed_tracks = {}  # Confirmed tracks

    def detection_callback(self, msg):
        """Process new detections and update tracks"""
        # Convert detections to format suitable for tracking
        detections = []
        for detection in msg.detections:
            center_x = detection.bbox.center.x
            center_y = detection.bbox.center.y
            width = detection.bbox.size_x
            height = detection.bbox.size_y

            detections.append([center_x, center_y, width, height])

        if len(detections) > 0:
            detections = np.array(detections)

        # Get current tracker predictions
        tracker_predictions = {}
        for track_id, kf in self.trackers.items():
            prediction = kf.predict()
            tracker_predictions[track_id] = prediction[:4]  # x, y, w, h

        # Associate detections with tracks
        if len(tracker_predictions) > 0 and len(detections) > 0:
            # Calculate cost matrix (IoU or distance)
            cost_matrix = self.calculate_cost_matrix(
                list(tracker_predictions.values()), detections)

            # Hungarian algorithm for assignment
            row_indices, col_indices = linear_sum_assignment(cost_matrix)

            # Update matched tracks
            matched_track_ids = []
            for i, j in zip(row_indices, col_indices):
                if cost_matrix[i, j] < 50:  # Threshold for matching
                    track_id = list(tracker_predictions.keys())[i]
                    kf = self.trackers[track_id]

                    # Update Kalman filter with detection
                    kf.update(detections[j])
                    matched_track_ids.append(track_id)
                else:
                    # Mark as unmatched if cost is too high
                    pass

            # Create new tracks for unmatched detections
            unmatched_detections = set(range(len(detections))) - set(col_indices)
            for det_idx in unmatched_detections:
                self.create_new_tracker(detections[det_idx])

            # Delete unmatched tracks (if they've been unmatched for too long)
            unmatched_track_ids = set(self.trackers.keys()) - set(matched_track_ids)
            for track_id in unmatched_track_ids:
                # In a real implementation, you'd have a counter and delete after N frames
                pass
        elif len(detections) > 0:
            # Create new trackers for all detections
            for det in detections:
                self.create_new_tracker(det)

        # Publish tracked objects
        self.publish_tracked_objects(msg.header)

    def calculate_cost_matrix(self, predicted_boxes, detections):
        """Calculate cost matrix for tracking assignment"""
        n_trackers = len(predicted_boxes)
        n_detections = len(detections)

        cost_matrix = np.zeros((n_trackers, n_detections))

        for i in range(n_trackers):
            for j in range(n_detections):
                # Calculate distance between predicted and detected centers
                pred_center = np.array([predicted_boxes[i][0], predicted_boxes[i][1]])
                det_center = np.array([detections[j][0], detections[j][1]])

                distance = np.linalg.norm(pred_center - det_center)
                cost_matrix[i, j] = distance

        return cost_matrix

    def create_new_tracker(self, detection):
        """Create a new Kalman filter tracker"""
        kf = KalmanFilter(dim_x=8, dim_z=4)

        # State: [x, y, w, h, vx, vy, vw, vh]
        kf.x = np.array([detection[0], detection[1], detection[2], detection[3], 0, 0, 0, 0])

        # Transition matrix
        dt = 1.0  # Time step
        kf.F = np.array([
            [1, 0, 0, 0, dt, 0, 0, 0],
            [0, 1, 0, 0, 0, dt, 0, 0],
            [0, 0, 1, 0, 0, 0, dt, 0],
            [0, 0, 0, 1, 0, 0, 0, dt],
            [0, 0, 0, 0, 1, 0, 0, 0],
            [0, 0, 0, 0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 0, 0, 1]
        ])

        # Measurement function
        kf.H = np.array([
            [1, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 0]
        ])

        # Process and measurement noise
        kf.R *= 0.1  # Measurement noise
        kf.Q = Q_discrete_white_noise(dim=2, dt=dt, var=0.1, block_size=4)

        # Initial uncertainty
        kf.P *= 10

        track_id = self.next_id
        self.trackers[track_id] = kf
        self.next_id += 1

    def publish_tracked_objects(self, header):
        """Publish current tracked objects"""
        detections_msg = Detection2DArray()
        detections_msg.header = header

        for track_id, kf in self.trackers.items():
            # Get current state
            state = kf.x

            detection = Detection2D()
            detection.bbox.center.x = float(state[0])
            detection.bbox.center.y = float(state[1])
            detection.bbox.size_x = float(state[2])
            detection.bbox.size_y = float(state[3])

            # Add track ID as classification
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.hypothesis.class_id = f"track_{track_id}"
            hypothesis.hypothesis.score = 0.9  # High confidence for tracked objects

            detection.results.append(hypothesis)
            detections_msg.detections.append(detection)

        self.tracked_pub.publish(detections_msg)
```

## Perception Quality and Validation

### Sensor Calibration

Proper sensor calibration is crucial for accurate perception:

```python
class SensorCalibrator:
    def __init__(self):
        self.camera_matrix = None
        self.dist_coeffs = None
        self.lidar_to_camera_transform = None

    def calibrate_camera(self, calibration_images):
        """Calibrate camera using checkerboard pattern"""
        import cv2
        import numpy as np

        # Prepare object points
        objp = np.zeros((6*9, 3), np.float32)
        objp[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2)

        objpoints = []  # 3d points in real world space
        imgpoints = []  # 2d points in image plane

        for img in calibration_images:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Find chessboard corners
            ret, corners = cv2.findChessboardCorners(gray, (9, 6), None)

            if ret:
                objpoints.append(objp)
                imgpoints.append(corners)

        if len(objpoints) > 0:
            ret, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
                objpoints, imgpoints, gray.shape[::-1], None, None)

            if ret:
                self.camera_matrix = camera_matrix
                self.dist_coeffs = dist_coeffs
                return True

        return False

    def undistort_image(self, img):
        """Undistort image using calibration parameters"""
        if self.camera_matrix is not None and self.dist_coeffs is not None:
            h, w = img.shape[:2]
            new_camera_mtx, roi = cv2.getOptimalNewCameraMatrix(
                self.camera_matrix, self.dist_coeffs, (w, h), 1, (w, h))

            undistorted = cv2.undistort(img, self.camera_matrix, self.dist_coeffs, None, new_camera_mtx)

            # Crop the image
            x, y, w, h = roi
            undistorted = undistorted[y:y+h, x:x+w]
            return undistorted

        return img
```

### Perception Validation

Validating perception results is important for safety-critical applications:

```python
class PerceptionValidator:
    def __init__(self):
        self.confidence_threshold = 0.7
        self.consistency_threshold = 0.8
        self.validation_history = {}

    def validate_detection(self, detection, sensor_data):
        """Validate a single detection"""
        confidence = detection.results[0].hypothesis.score if detection.results else 0

        if confidence < self.confidence_threshold:
            return False, "Low confidence"

        # Check consistency with other sensors
        consistency_score = self.check_sensor_consistency(detection, sensor_data)

        if consistency_score < self.consistency_threshold:
            return False, f"Low consistency ({consistency_score:.2f})"

        return True, "Valid"

    def check_sensor_consistency(self, detection, sensor_data):
        """Check if detection is consistent with other sensor data"""
        # This would check if a visual detection is consistent with LIDAR data
        # For example, if a detected object appears in the right location in LIDAR

        # Simplified example
        if 'lidar_data' in sensor_data:
            lidar_ranges = sensor_data['lidar_data'].ranges
            lidar_angles = np.linspace(
                sensor_data['lidar_data'].angle_min,
                sensor_data['lidar_data'].angle_max,
                len(lidar_ranges))

            # Convert detection to polar coordinates relative to robot
            det_x = detection.bbox.center.x
            det_y = detection.bbox.center.y
            det_range = np.sqrt(det_x**2 + det_y**2)
            det_angle = np.arctan2(det_y, det_x)

            # Find closest LIDAR reading
            angle_diffs = np.abs(lidar_angles - det_angle)
            closest_idx = np.argmin(angle_diffs)

            # Check if range is consistent
            lidar_range = lidar_ranges[closest_idx]
            range_diff = abs(det_range - lidar_range)

            # Consistency score based on range difference
            consistency = max(0, 1 - range_diff / 0.5)  # Assuming 0.5m tolerance
            return consistency

        return 1.0  # If no other sensors, assume consistent
```

## Performance Optimization

### Multi-threading for Perception

Perception pipelines can be computationally intensive:

```python
import threading
from queue import Queue
import time

class MultiThreadedPerception:
    def __init__(self):
        self.input_queue = Queue(maxsize=10)
        self.output_queue = Queue(maxsize=10)

        # Start processing thread
        self.processing_thread = threading.Thread(target=self.process_loop)
        self.processing_thread.daemon = True
        self.processing_thread.start()

    def process_loop(self):
        """Processing loop running in separate thread"""
        while True:
            try:
                # Get input data
                data = self.input_queue.get(timeout=1.0)

                # Process data (this is where heavy computation happens)
                result = self.heavy_computation(data)

                # Put result in output queue
                self.output_queue.put(result)

                self.input_queue.task_done()
            except:
                continue  # Timeout or other exception, continue loop

    def heavy_computation(self, data):
        """Simulate heavy perception computation"""
        # In real implementation, this would be the actual perception algorithm
        time.sleep(0.01)  # Simulate processing time
        return f"Processed: {data}"

    def submit_for_processing(self, data):
        """Submit data for processing"""
        try:
            self.input_queue.put_nowait(data)
            return True
        except:
            return False  # Queue full

    def get_result(self):
        """Get processed result"""
        try:
            return self.output_queue.get_nowait()
        except:
            return None
```

## Integration with Navigation

Perception data feeds into navigation systems:

```python
class PerceptionToNavigationBridge:
    def __init__(self):
        self.obstacle_map = None
        self.dynamic_objects = []

    def update_navigation_map(self, perception_data):
        """Update navigation system with perception results"""
        # Convert perception results to navigation costmap
        if perception_data.get('occupancy_grid'):
            self.obstacle_map = perception_data['occupancy_grid']

        if perception_data.get('tracked_objects'):
            self.dynamic_objects = perception_data['tracked_objects']

        # In a real system, you'd update the costmap used by navigation2
        # This is a simplified representation
        self.update_costmap()

    def update_costmap(self):
        """Update costmap with dynamic obstacles"""
        # This would integrate static map from SLAM with dynamic obstacles
        # from object tracking
        pass
```

## Summary

Sensor integration and perception form the foundation of intelligent robotic behavior. This chapter covered:

- Camera systems and computer vision processing
- LIDAR and range sensor processing
- Multi-sensor fusion techniques
- SLAM for mapping and localization
- Deep learning for object recognition
- Object tracking across frames
- Sensor calibration and validation
- Performance optimization strategies

Effective perception systems require careful integration of multiple sensors, robust algorithms, and proper validation to ensure reliable robot operation in real-world environments. The next chapter will explore motion planning and navigation, building on these perception capabilities to enable robots to move intelligently through their environment.