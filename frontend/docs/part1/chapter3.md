---
sidebar_position: 3
title: Chapter 3 - Perception and Understanding in Physical AI
---

# Chapter 3: Perception and Understanding in Physical AI

## Introduction to Perception in Physical AI

Perception is the cornerstone of Physical AI, enabling robots to transform raw sensory data into meaningful understanding of their environment. Unlike traditional computing systems that process symbolic data, Physical AI systems must interpret continuous, noisy, and multimodal sensory inputs to form coherent representations of the physical world. This chapter explores the sophisticated perception systems that allow robots to see, hear, feel, and understand their surroundings.

### The Perception-Action Loop

Physical AI systems operate within a continuous perception-action loop where sensory input drives decision-making, which in turn generates actions that affect both the environment and future sensory input. This closed-loop system distinguishes Physical AI from purely computational AI:

- **Perception**: Sensory data → Environmental understanding
- **Cognition**: Understanding + Goals → Action selection
- **Action**: Selected actions → Environmental changes
- **Feedback**: Environmental changes → New sensory data

This loop enables robots to adapt their behavior based on real-time environmental feedback, creating truly interactive and responsive systems.

### Challenges in Physical Perception

Physical perception faces unique challenges that computational systems typically don't encounter:

- **Sensor Noise**: Real sensors provide noisy, incomplete data that must be filtered and interpreted
- **Real-Time Constraints**: Perception must occur within strict timing constraints for responsive behavior
- **Environmental Variability**: Lighting, weather, and other environmental factors constantly change
- **Embodied Interaction**: Robot actions affect its sensory inputs, creating complex feedback loops
- **Scale and Complexity**: Physical environments contain vast amounts of information that must be selectively processed

## Computer Vision and Visual Perception

Computer vision enables robots to interpret visual information from cameras and other optical sensors, forming the basis for navigation, manipulation, and interaction.

### Semantic Scene Understanding

Semantic scene understanding goes beyond object detection to provide rich, contextual interpretation of visual scenes:

```python
import cv2
import numpy as np
import torch
import torchvision.transforms as transforms
from PIL import Image
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image as ImageMsg
from cv_bridge import CvBridge
from std_msgs.msg import String
import json

class SemanticSceneUnderstandingNode(Node):
    def __init__(self):
        super().__init__('semantic_scene_understanding_node')

        # Initialize computer vision components
        self.bridge = CvBridge()

        # Subscribers
        self.image_sub = self.create_subscription(
            ImageMsg, 'camera/image_raw', self.image_callback, 10)

        # Publishers
        self.scene_description_pub = self.create_publisher(
            String, 'scene_description', 10)
        self.semantic_map_pub = self.create_publisher(
            ImageMsg, 'semantic_map', 10)

        # Pre-trained segmentation model (using a simplified example)
        # In practice, you would load a model like DeepLab, PSPNet, or SegFormer
        self.segmentation_model = self.load_segmentation_model()

        # Scene understanding components
        self.scene_analyzer = SceneAnalyzer()

        self.get_logger().info('Semantic Scene Understanding Node initialized')

    def load_segmentation_model(self):
        """Load pre-trained semantic segmentation model"""
        # In practice, this would load a model like:
        # model = torch.hub.load('pytorch/vision:v0.10.0', 'deeplabv3_resnet101', pretrained=True)
        # model.eval()
        # return model
        return None  # Placeholder

    def image_callback(self, msg):
        """Process incoming camera image for semantic understanding"""
        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Perform semantic segmentation
            segmentation_result = self.perform_semantic_segmentation(cv_image)

            # Analyze scene context
            scene_description = self.scene_analyzer.analyze_scene(
                cv_image, segmentation_result)

            # Publish scene description
            description_msg = String()
            description_msg.data = json.dumps(scene_description)
            self.scene_description_pub.publish(description_msg)

            # Publish semantic map visualization
            semantic_map = self.create_semantic_map_visualization(
                cv_image, segmentation_result)
            semantic_map_msg = self.bridge.cv2_to_imgmsg(semantic_map, "bgr8")
            self.semantic_map_pub.publish(semantic_map_msg)

        except Exception as e:
            self.get_logger().error(f'Error in image processing: {str(e)}')

    def perform_semantic_segmentation(self, image):
        """Perform semantic segmentation on image"""
        # Convert image for model input
        input_tensor = self.preprocess_image(image)

        # Run segmentation (placeholder - in practice, use actual model)
        # with torch.no_grad():
        #     output = self.segmentation_model(input_tensor)
        #     segmentation_map = torch.argmax(output, dim=1).squeeze().cpu().numpy()

        # For this example, return a simplified segmentation
        # In practice, this would be the actual segmentation result
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        segmentation_map = binary // 255  # Convert to 0/1

        return segmentation_map

    def preprocess_image(self, image):
        """Preprocess image for neural network input"""
        # Resize and normalize image
        resized = cv2.resize(image, (512, 512))
        normalized = resized.astype(np.float32) / 255.0
        # Transpose to (C, H, W) format
        tensor = np.transpose(normalized, (2, 0, 1))
        return np.expand_dims(tensor, axis=0)

    def create_semantic_map_visualization(self, original_image, segmentation_result):
        """Create colorized visualization of semantic segmentation"""
        # Create a color map for different semantic classes
        color_map = {
            0: [0, 0, 0],      # Background - black
            1: [255, 0, 0],    # Objects - red
            2: [0, 255, 0],    # People - green
            3: [0, 0, 255],    # Walls - blue
            # Add more classes as needed
        }

        # Create colorized segmentation map
        height, width = segmentation_result.shape
        colorized = np.zeros((height, width, 3), dtype=np.uint8)

        for class_id, color in color_map.items():
            mask = segmentation_result == class_id
            colorized[mask] = color

        # Blend with original image
        alpha = 0.6
        blended = cv2.addWeighted(original_image, 1-alpha, colorized, alpha, 0)

        return blended

class SceneAnalyzer:
    def __init__(self):
        self.object_relationships = {}
        self.spatial_context = {}
        self.activity_patterns = {}

    def analyze_scene(self, image, segmentation_result):
        """Analyze scene context from image and segmentation"""
        scene_description = {
            'objects': self.identify_objects(segmentation_result),
            'spatial_relationships': self.analyze_spatial_relationships(segmentation_result),
            'activity_context': self.infer_activity_context(image, segmentation_result),
            'safety_considerations': self.assess_safety(image, segmentation_result),
            'interaction_opportunities': self.identify_interaction_opportunities(segmentation_result)
        }

        return scene_description

    def identify_objects(self, segmentation_result):
        """Identify and count objects in the scene"""
        # Analyze segmentation result to identify objects
        unique_labels = np.unique(segmentation_result)
        objects = []

        for label in unique_labels:
            if label == 0:  # Skip background
                continue

            # Count pixels for this label
            mask = segmentation_result == label
            pixel_count = np.sum(mask)

            # Calculate bounding box
            y_coords, x_coords = np.where(mask)
            if len(y_coords) > 0 and len(x_coords) > 0:
                bbox = {
                    'x_min': int(np.min(x_coords)),
                    'y_min': int(np.min(y_coords)),
                    'x_max': int(np.max(x_coords)),
                    'y_max': int(np.max(y_coords)),
                    'area': int(pixel_count)
                }

                objects.append({
                    'class_id': int(label),
                    'pixel_count': int(pixel_count),
                    'bbox': bbox
                })

        return objects

    def analyze_spatial_relationships(self, segmentation_result):
        """Analyze spatial relationships between objects"""
        relationships = []

        # Identify spatial relationships like "left of", "above", "next to"
        # This is a simplified example - real implementation would be more sophisticated
        objects = self.identify_objects(segmentation_result)

        for i, obj1 in enumerate(objects):
            for j, obj2 in enumerate(objects):
                if i != j:
                    # Calculate spatial relationship
                    center1_x = (obj1['bbox']['x_min'] + obj1['bbox']['x_max']) // 2
                    center1_y = (obj1['bbox']['y_min'] + obj1['bbox']['y_max']) // 2
                    center2_x = (obj2['bbox']['x_min'] + obj2['bbox']['x_max']) // 2
                    center2_y = (obj2['bbox']['y_min'] + obj2['bbox']['y_max']) // 2

                    dx = center2_x - center1_x
                    dy = center2_y - center1_y

                    relationship = {
                        'from_object': obj1['class_id'],
                        'to_object': obj2['class_id'],
                        'horizontal_relationship': 'right' if dx > 0 else 'left',
                        'vertical_relationship': 'below' if dy > 0 else 'above',
                        'distance': int(np.sqrt(dx*dx + dy*dy))
                    }

                    relationships.append(relationship)

        return relationships

    def infer_activity_context(self, image, segmentation_result):
        """Infer what activities might be happening in the scene"""
        # Analyze the scene to infer potential activities
        # This could involve recognizing patterns of object arrangement
        # and human poses/activities

        activity_context = {
            'likely_activities': [],
            'activity_confidence': 0.0
        }

        # Example: if we see a table with objects, might be "eating" or "working"
        objects = self.identify_objects(segmentation_result)
        object_classes = [obj['class_id'] for obj in objects]

        # Simple activity inference based on object co-occurrence
        if 1 in object_classes and 2 in object_classes:  # Assuming these are relevant classes
            activity_context['likely_activities'].append('social_interaction')
            activity_context['activity_confidence'] = 0.7

        return activity_context

    def assess_safety(self, image, segmentation_result):
        """Assess safety considerations in the scene"""
        safety_considerations = {
            'obstacles': [],
            'hazards': [],
            'navigation_clearance': 1.0  # 1.0 = safe, 0.0 = unsafe
        }

        # Identify potential obstacles and hazards
        objects = self.identify_objects(segmentation_result)

        for obj in objects:
            # Classify objects as obstacles or hazards based on size, location, etc.
            if obj['bbox']['area'] > 10000:  # Large objects might be obstacles
                safety_considerations['obstacles'].append(obj)

        return safety_considerations

    def identify_interaction_opportunities(self, segmentation_result):
        """Identify opportunities for robot interaction"""
        interaction_opportunities = {
            'manipulable_objects': [],
            'navigation_targets': [],
            'social_interaction_points': []
        }

        # Identify objects that could be manipulated or interacted with
        objects = self.identify_objects(segmentation_result)

        for obj in objects:
            # Determine if object is suitable for manipulation
            # This would involve checking size, location, stability, etc.
            if obj['bbox']['area'] > 500 and obj['bbox']['area'] < 10000:
                interaction_opportunities['manipulable_objects'].append(obj)

        return interaction_opportunities
```

### 3D Reconstruction and Depth Perception

3D reconstruction enables robots to understand spatial relationships and navigate complex environments:

```python
import open3d as o3d
import numpy as np
from scipy.spatial.transform import Rotation as R
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, Image
from geometry_msgs.msg import PointStamped
from std_msgs.msg import String
import sensor_msgs.point_cloud2 as pc2

class DepthPerceptionNode(Node):
    def __init__(self):
        super().__init__('depth_perception_node')

        # Subscribers for stereo or depth camera
        self.depth_image_sub = self.create_subscription(
            Image, 'camera/depth/image_raw', self.depth_callback, 10)
        self.pointcloud_sub = self.create_subscription(
            PointCloud2, 'camera/depth/points', self.pointcloud_callback, 10)

        # Publishers
        self.surface_normals_pub = self.create_publisher(
            PointCloud2, 'surface_normals', 10)
        self.obstacle_map_pub = self.create_publisher(
            String, 'obstacle_map', 10)
        self.spatial_map_pub = self.create_publisher(
            String, 'spatial_map', 10)

        # 3D reconstruction components
        self.mesh_reconstructor = MeshReconstructor()
        self.obstacle_detector = ObstacleDetector()

        self.get_logger().info('Depth Perception Node initialized')

    def depth_callback(self, msg):
        """Process depth image for 3D reconstruction"""
        try:
            # Convert ROS Image to depth array
            depth_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')

            # Generate point cloud from depth image
            point_cloud = self.depth_to_pointcloud(depth_image, msg.header)

            # Process point cloud for obstacles and surfaces
            obstacle_map = self.obstacle_detector.detect_obstacles(point_cloud)
            spatial_map = self.create_spatial_map(point_cloud)

            # Publish results
            obstacle_msg = String()
            obstacle_msg.data = json.dumps(obstacle_map)
            self.obstacle_map_pub.publish(obstacle_msg)

            spatial_msg = String()
            spatial_msg.data = json.dumps(spatial_map)
            self.spatial_map_pub.publish(spatial_msg)

        except Exception as e:
            self.get_logger().error(f'Error in depth processing: {str(e)}')

    def pointcloud_callback(self, msg):
        """Process point cloud data directly"""
        try:
            # Convert PointCloud2 to numpy array
            points = np.array(list(pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)))

            # Perform surface normal estimation
            surface_normals = self.estimate_surface_normals(points)

            # Create PointCloud2 message with normals
            normals_msg = self.create_normal_pointcloud(surface_normals, msg.header)
            self.surface_normals_pub.publish(normals_msg)

        except Exception as e:
            self.get_logger().error(f'Error in point cloud processing: {str(e)}')

    def depth_to_pointcloud(self, depth_image, header):
        """Convert depth image to point cloud"""
        # This would use camera intrinsic parameters
        # For simplicity, return a placeholder
        height, width = depth_image.shape
        points = []

        # Assuming we have camera intrinsic parameters
        # fx, fy, cx, cy = self.get_camera_intrinsics()

        for v in range(height):
            for u in range(width):
                z = depth_image[v, u]
                if z > 0 and z < 10:  # Valid depth range
                    # Convert pixel coordinates to 3D world coordinates
                    # x = (u - cx) * z / fx
                    # y = (v - cy) * z / fy
                    # points.append([x, y, z])
                    points.append([u, v, z])  # Placeholder

        return np.array(points)

    def estimate_surface_normals(self, points):
        """Estimate surface normals from point cloud"""
        if len(points) < 3:
            return np.array([])

        # Use Open3D for surface normal estimation
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)

        # Estimate normals
        pcd.estimate_normals(
            search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30)
        )

        normals = np.asarray(pcd.normals)
        return normals

    def create_normal_pointcloud(self, normals, header):
        """Create PointCloud2 message with normal information"""
        # This would create a PointCloud2 with normal fields
        # For now, return a placeholder
        return PointCloud2()

    def create_spatial_map(self, point_cloud):
        """Create spatial map from point cloud data"""
        # Analyze point cloud to create spatial understanding
        spatial_map = {
            'ground_plane': self.extract_ground_plane(point_cloud),
            'vertical_surfaces': self.extract_vertical_surfaces(point_cloud),
            'free_space': self.estimate_free_space(point_cloud),
            'object_surfaces': self.extract_object_surfaces(point_cloud)
        }

        return spatial_map

    def extract_ground_plane(self, points):
        """Extract ground plane from point cloud using RANSAC"""
        if len(points) < 100:
            return None

        # Use RANSAC to find ground plane
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)

        plane_model, inliers = pcd.segment_plane(
            distance_threshold=0.01,
            ransac_n=3,
            num_iterations=1000
        )

        [a, b, c, d] = plane_model
        ground_plane = {
            'equation': [a, b, c, d],
            'inlier_points': len(inliers),
            'center': np.mean(points[inliers], axis=0).tolist() if len(inliers) > 0 else [0, 0, 0]
        }

        return ground_plane

    def extract_vertical_surfaces(self, points):
        """Extract vertical surfaces (walls, etc.)"""
        # Filter for points that are likely on vertical surfaces
        # This is a simplified approach - real implementation would be more sophisticated
        vertical_surfaces = []

        # For example, look for surfaces with normal vectors close to vertical
        # This would require surface normal estimation first

        return vertical_surfaces

    def estimate_free_space(self, points):
        """Estimate free navigable space"""
        # Create occupancy grid or voxel representation
        # This would identify free space vs occupied space
        free_space = {
            'occupied_cells': [],
            'free_cells': [],
            'navigation_map': []
        }

        return free_space

class MeshReconstructor:
    def __init__(self):
        self.reconstruction_method = 'poisson'
        self.resolution = 0.01  # 1cm resolution

    def reconstruct_mesh(self, point_cloud):
        """Reconstruct 3D mesh from point cloud"""
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(point_cloud)

        # Estimate normals if not already present
        if not pcd.has_normals():
            pcd.estimate_normals()

        # Create mesh using Poisson reconstruction
        mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
            pcd, depth=8
        )

        # Filter mesh based on density to remove noise
        vertices_to_remove = densities < np.quantile(densities, 0.01)
        mesh.remove_vertices_by_mask(vertices_to_remove)

        return mesh

class ObstacleDetector:
    def __init__(self):
        self.min_obstacle_height = 0.1  # 10cm minimum to be considered obstacle
        self.max_obstacle_height = 2.0  # 2m maximum for indoor environments

    def detect_obstacles(self, point_cloud):
        """Detect obstacles in the environment"""
        obstacles = []

        # Group points by proximity to identify distinct obstacles
        # This is a simplified approach - real implementation would use clustering
        for point in point_cloud:
            x, y, z = point
            if self.min_obstacle_height <= z <= self.max_obstacle_height:
                obstacles.append({
                    'position': [float(x), float(y), float(z)],
                    'height': float(z),
                    'type': 'ground_obstacle'
                })

        return obstacles
```

### Human Pose and Gesture Recognition

Human pose and gesture recognition enable robots to understand human body language and intentions:

```python
import mediapipe as mp
import cv2
import numpy as np
from collections import deque
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from geometry_msgs.msg import Point
import json

class HumanPoseGestureNode(Node):
    def __init__(self):
        super().__init__('human_pose_gesture_node')

        # Initialize MediaPipe components
        self.mp_pose = mp.solutions.pose
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils

        # Pose and hand detection models
        self.pose_detector = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5
        )

        self.hand_detector = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5
        )

        # Subscribers
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_callback, 10)

        # Publishers
        self.pose_pub = self.create_publisher(String, 'human_pose', 10)
        self.gesture_pub = self.create_publisher(String, 'hand_gesture', 10)
        self.intent_pub = self.create_publisher(String, 'human_intent', 10)

        # Gesture recognition components
        self.gesture_analyzer = GestureAnalyzer()
        self.intent_predictor = IntentPredictor()

        # History for temporal analysis
        self.pose_history = deque(maxlen=10)
        self.gesture_history = deque(maxlen=10)

        self.get_logger().info('Human Pose and Gesture Recognition Node initialized')

    def image_callback(self, msg):
        """Process image for human pose and gesture recognition"""
        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Process for pose detection
            pose_results = self.pose_detector.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
            hand_results = self.hand_detector.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))

            # Analyze pose
            if pose_results.pose_landmarks:
                pose_data = self.extract_pose_data(pose_results.pose_landmarks)
                self.pose_history.append(pose_data)

                # Publish pose data
                pose_msg = String()
                pose_msg.data = json.dumps(pose_data)
                self.pose_pub.publish(pose_msg)

            # Analyze gestures
            if hand_results.multi_hand_landmarks:
                for hand_landmarks in hand_results.multi_hand_landmarks:
                    gesture_data = self.extract_gesture_data(hand_landmarks)
                    self.gesture_history.append(gesture_data)

                    # Analyze gesture
                    gesture_analysis = self.gesture_analyzer.analyze_gesture(gesture_data)

                    # Publish gesture data
                    gesture_msg = String()
                    gesture_msg.data = json.dumps(gesture_analysis)
                    self.gesture_pub.publish(gesture_msg)

                    # Predict intent based on gesture
                    intent_prediction = self.intent_predictor.predict_intent(gesture_analysis)

                    # Publish intent prediction
                    intent_msg = String()
                    intent_msg.data = json.dumps(intent_prediction)
                    self.intent_pub.publish(intent_msg)

            # Draw landmarks on image (for visualization)
            if pose_results.pose_landmarks:
                self.mp_drawing.draw_landmarks(
                    cv_image,
                    pose_results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS
                )

            if hand_results.multi_hand_landmarks:
                for hand_landmarks in hand_results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(
                        cv_image,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS
                    )

        except Exception as e:
            self.get_logger().error(f'Error in pose/gesture processing: {str(e)}')

    def extract_pose_data(self, pose_landmarks):
        """Extract pose data from MediaPipe landmarks"""
        pose_data = {
            'landmarks': {},
            'body_parts': {},
            'posture': 'unknown',
            'movement_direction': 'stationary',
            'activity': 'unknown'
        }

        # Extract all pose landmarks
        for idx, landmark in enumerate(pose_landmarks.landmark):
            pose_data['landmarks'][idx] = {
                'x': landmark.x,
                'y': landmark.y,
                'z': landmark.z,
                'visibility': landmark.visibility
            }

        # Calculate body part positions
        pose_data['body_parts'] = self.calculate_body_parts(pose_landmarks)

        # Determine posture and activity
        pose_data['posture'] = self.determine_posture(pose_data['body_parts'])
        pose_data['activity'] = self.determine_activity(pose_data['body_parts'])

        return pose_data

    def calculate_body_parts(self, pose_landmarks):
        """Calculate positions of key body parts"""
        # Get specific landmarks
        nose = pose_landmarks.landmark[self.mp_pose.PoseLandmark.NOSE]
        left_shoulder = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_elbow = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_ELBOW]
        right_elbow = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_ELBOW]
        left_wrist = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_WRIST]
        right_wrist = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_WRIST]
        left_hip = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_HIP]
        left_knee = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_KNEE]
        left_ankle = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_ANKLE]

        return {
            'head': {'x': nose.x, 'y': nose.y, 'z': nose.z},
            'left_shoulder': {'x': left_shoulder.x, 'y': left_shoulder.y, 'z': left_shoulder.z},
            'right_shoulder': {'x': right_shoulder.x, 'y': right_shoulder.y, 'z': right_shoulder.z},
            'left_elbow': {'x': left_elbow.x, 'y': left_elbow.y, 'z': left_elbow.z},
            'right_elbow': {'x': right_elbow.x, 'y': right_elbow.y, 'z': right_elbow.z},
            'left_wrist': {'x': left_wrist.x, 'y': left_wrist.y, 'z': left_wrist.z},
            'right_wrist': {'x': right_wrist.x, 'y': right_wrist.y, 'z': right_wrist.z},
            'left_hip': {'x': left_hip.x, 'y': left_hip.y, 'z': left_hip.z},
            'right_hip': {'x': right_hip.x, 'y': right_hip.y, 'z': right_hip.z},
            'left_knee': {'x': left_knee.x, 'y': left_knee.y, 'z': left_knee.z},
            'right_knee': {'x': right_knee.x, 'y': right_knee.y, 'z': right_knee.z},
            'left_ankle': {'x': left_ankle.x, 'y': left_ankle.y, 'z': left_ankle.z},
            'right_ankle': {'x': right_ankle.x, 'y': right_ankle.y, 'z': right_ankle.z}
        }

    def determine_posture(self, body_parts):
        """Determine human posture from body part positions"""
        # Calculate angles and positions to determine posture
        # This is a simplified example - real implementation would be more sophisticated

        # Check if person is standing (hips and shoulders roughly aligned vertically)
        shoulder_height_diff = abs(body_parts['left_shoulder']['y'] - body_parts['right_shoulder']['y'])
        hip_height_diff = abs(body_parts['left_hip']['y'] - body_parts['right_hip']['y'])

        if shoulder_height_diff < 0.1 and hip_height_diff < 0.1:
            return 'standing'
        elif body_parts['head']['y'] > 0.8:  # Head is low (person sitting or lying)
            return 'sitting'
        else:
            return 'unknown'

    def determine_activity(self, body_parts):
        """Determine human activity from body part movements"""
        # Analyze temporal changes in body part positions
        if len(self.pose_history) > 1:
            prev_pose = self.pose_history[-2]['body_parts']
            curr_pose = body_parts

            # Calculate movement of key points
            head_movement = np.sqrt(
                (curr_pose['head']['x'] - prev_pose['head']['x'])**2 +
                (curr_pose['head']['y'] - prev_pose['head']['y'])**2
            )

            if head_movement > 0.05:  # Threshold for movement
                return 'walking'

        return 'stationary'

    def extract_gesture_data(self, hand_landmarks):
        """Extract gesture data from hand landmarks"""
        gesture_data = {
            'landmarks': {},
            'finger_positions': {},
            'hand_orientation': {},
            'gesture_type': 'unknown'
        }

        # Extract all hand landmarks
        for idx, landmark in enumerate(hand_landmarks.landmark):
            gesture_data['landmarks'][idx] = {
                'x': landmark.x,
                'y': landmark.y,
                'z': landmark.z
            }

        # Calculate finger positions
        gesture_data['finger_positions'] = self.calculate_finger_positions(hand_landmarks)

        # Determine hand orientation
        gesture_data['hand_orientation'] = self.calculate_hand_orientation(hand_landmarks)

        return gesture_data

    def calculate_finger_positions(self, hand_landmarks):
        """Calculate positions of key fingers"""
        # Get finger tip landmarks
        thumb_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        index_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
        middle_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        ring_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.RING_FINGER_TIP]
        pinky_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.PINKY_TIP]

        return {
            'thumb': {'x': thumb_tip.x, 'y': thumb_tip.y, 'z': thumb_tip.z},
            'index': {'x': index_tip.x, 'y': index_tip.y, 'z': index_tip.z},
            'middle': {'x': middle_tip.x, 'y': middle_tip.y, 'z': middle_tip.z},
            'ring': {'x': ring_tip.x, 'y': ring_tip.y, 'z': ring_tip.z},
            'pinky': {'x': pinky_tip.x, 'y': pinky_tip.y, 'z': pinky_tip.z}
        }

    def calculate_hand_orientation(self, hand_landmarks):
        """Calculate hand orientation from landmark positions"""
        # Calculate orientation based on finger positions relative to wrist
        wrist = hand_landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
        index_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]

        # Calculate direction vector from wrist to index finger
        direction = {
            'x': index_tip.x - wrist.x,
            'y': index_tip.y - wrist.y,
            'z': index_tip.z - wrist.z
        }

        # Normalize
        magnitude = np.sqrt(direction['x']**2 + direction['y']**2 + direction['z']**2)
        if magnitude > 0:
            direction['x'] /= magnitude
            direction['y'] /= magnitude
            direction['z'] /= magnitude

        return direction

class GestureAnalyzer:
    def __init__(self):
        self.gesture_templates = {
            'pointing': self.is_pointing_gesture,
            'grabbing': self.is_grabbing_gesture,
            'waving': self.is_waving_gesture,
            'stop': self.is_stop_gesture,
            'thumbs_up': self.is_thumbs_up_gesture
        }

    def analyze_gesture(self, gesture_data):
        """Analyze gesture and determine type"""
        analysis = {
            'gesture_type': 'unknown',
            'confidence': 0.0,
            'parameters': {},
            'context': {}
        }

        # Check against gesture templates
        for gesture_name, gesture_check_func in self.gesture_templates.items():
            if gesture_check_func(gesture_data):
                analysis['gesture_type'] = gesture_name
                analysis['confidence'] = 0.9  # High confidence for template matches
                break

        # If no template matches, use more sophisticated analysis
        if analysis['gesture_type'] == 'unknown':
            analysis = self.analyze_unknown_gesture(gesture_data)

        return analysis

    def is_pointing_gesture(self, gesture_data):
        """Check if gesture is pointing"""
        # Pointing: index finger extended, other fingers curled
        finger_pos = gesture_data['finger_positions']

        # Check if index finger is significantly higher (more extended) than others
        index_height = finger_pos['index']['y']
        middle_height = finger_pos['middle']['y']
        ring_height = finger_pos['ring']['y']
        pinky_height = finger_pos['pinky']['y']

        # Index finger should be more extended (lower y value in image coordinates)
        return (index_height < middle_height and
                index_height < ring_height and
                index_height < pinky_height)

    def is_grabbing_gesture(self, gesture_data):
        """Check if gesture is grabbing"""
        # Grabbing: fingers curled toward palm
        finger_pos = gesture_data['finger_positions']

        # Calculate distances from finger tips to wrist (simplified)
        # In grabbing, finger tips are closer to palm/wrist
        distances = []
        for finger_name in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            pos = finger_pos[finger_name]
            # Simplified distance calculation (would use wrist position in real implementation)
            dist = np.sqrt(pos['x']**2 + pos['y']**2 + pos['z']**2)
            distances.append(dist)

        # Check if distances are relatively small and similar (fingers curled)
        return np.std(distances) < 0.1  # Threshold for similarity

    def is_waving_gesture(self, gesture_data):
        """Check if gesture is waving"""
        # Waving involves movement - would need temporal information
        # This is a simplified check based on finger positions
        finger_pos = gesture_data['finger_positions']

        # Waving: all fingers extended, hand moving
        # For static analysis, check if all fingers are relatively extended
        return True  # Placeholder - would need temporal analysis

    def is_stop_gesture(self, gesture_data):
        """Check if gesture is stop (palm facing forward)"""
        # Stop: palm facing forward, all fingers extended
        # Would need orientation information
        orientation = gesture_data['hand_orientation']

        # Check if hand is oriented appropriately (facing robot)
        return abs(orientation['z']) > 0.5  # Hand facing forward

    def is_thumbs_up_gesture(self, gesture_data):
        """Check if gesture is thumbs up"""
        # Thumbs up: thumb extended, other fingers curled
        finger_pos = gesture_data['finger_positions']

        # Thumb extended, other fingers lower (more curled)
        thumb_height = finger_pos['thumb']['y']
        other_fingers_avg_height = (finger_pos['index']['y'] + finger_pos['middle']['y'] +
                                   finger_pos['ring']['y'] + finger_pos['pinky']['y']) / 4

        return thumb_height < other_fingers_avg_height

    def analyze_unknown_gesture(self, gesture_data):
        """Analyze gesture that doesn't match templates"""
        # More sophisticated analysis for unknown gestures
        analysis = {
            'gesture_type': 'custom',
            'confidence': 0.5,
            'parameters': self.extract_gesture_parameters(gesture_data),
            'context': {}
        }

        return analysis

    def extract_gesture_parameters(self, gesture_data):
        """Extract parameters from gesture data"""
        # Calculate various geometric and positional parameters
        finger_pos = gesture_data['finger_positions']

        parameters = {
            'hand_openness': self.calculate_hand_openness(finger_pos),
            'finger_spread': self.calculate_finger_spread(finger_pos),
            'center_of_palm': self.calculate_palm_center(gesture_data['landmarks'])
        }

        return parameters

    def calculate_hand_openness(self, finger_pos):
        """Calculate how open the hand is"""
        # Measure distances between finger tips
        distances = []
        finger_names = list(finger_pos.keys())

        for i in range(len(finger_names)):
            for j in range(i+1, len(finger_names)):
                pos1 = finger_pos[finger_names[i]]
                pos2 = finger_pos[finger_names[j]]

                dist = np.sqrt(
                    (pos1['x'] - pos2['x'])**2 +
                    (pos1['y'] - pos2['y'])**2 +
                    (pos1['z'] - pos2['z'])**2
                )
                distances.append(dist)

        return float(np.mean(distances)) if distances else 0.0

    def calculate_finger_spread(self, finger_pos):
        """Calculate how spread the fingers are"""
        # Calculate area covered by finger tips
        points = np.array([[f['x'], f['y']] for f in finger_pos.values()])

        if len(points) >= 3:
            # Calculate convex hull area as a measure of spread
            from scipy.spatial import ConvexHull
            try:
                hull = ConvexHull(points)
                return float(hull.volume)  # In 2D, volume is area
            except:
                return 0.0
        return 0.0

    def calculate_palm_center(self, landmarks):
        """Calculate approximate palm center from landmarks"""
        # Use wrist and MCP (metacarpophalangeal) joints
        wrist = landmarks[0]  # Wrist
        mcps = [landmarks[i] for i in [5, 9, 13, 17]]  # MCP joints

        # Average position of wrist and MCP joints
        all_points = [wrist] + mcps
        center_x = np.mean([p['x'] for p in all_points])
        center_y = np.mean([p['y'] for p in all_points])
        center_z = np.mean([p['z'] for p in all_points])

        return {'x': float(center_x), 'y': float(center_y), 'z': float(center_z)}

class IntentPredictor:
    def __init__(self):
        self.intent_mapping = {
            'pointing': 'direct_attention',
            'waving': 'greeting_request',
            'stop': 'halt_action',
            'grabbing': 'object_interaction',
            'thumbs_up': 'approval_confirmation'
        }

    def predict_intent(self, gesture_analysis):
        """Predict human intent from gesture analysis"""
        gesture_type = gesture_analysis['gesture_type']

        intent_prediction = {
            'predicted_intent': 'unknown',
            'confidence': gesture_analysis['confidence'],
            'gesture_context': gesture_analysis,
            'suggested_robot_response': 'wait_for_clarification'
        }

        if gesture_type in self.intent_mapping:
            intent_prediction['predicted_intent'] = self.intent_mapping[gesture_type]

            # Suggest appropriate robot response
            intent_prediction['suggested_robot_response'] = self.get_robot_response(gesture_type)

        return intent_prediction

    def get_robot_response(self, gesture_type):
        """Get suggested robot response for gesture type"""
        responses = {
            'pointing': 'follow_gaze_direction',
            'waving': 'acknowledge_and_greet',
            'stop': 'halt_current_action',
            'grabbing': 'offer_object_interaction',
            'thumbs_up': 'confirm_understanding'
        }

        return responses.get(gesture_type, 'wait_for_clarification')
```

## Auditory Perception and Sound Processing

Auditory perception enables robots to understand spoken language, locate sound sources, and interpret environmental audio cues.

### Speech Recognition and Natural Language Understanding

```python
import speech_recognition as sr
import pyaudio
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
import json
import threading
import queue

class SpeechRecognitionNode(Node):
    def __init__(self):
        super().__init__('speech_recognition_node')

        # Initialize speech recognition components
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)

        # Publishers
        self.transcript_pub = self.create_publisher(String, 'speech_transcript', 10)
        self.intent_pub = self.create_publisher(String, 'speech_intent', 10)
        self.audio_level_pub = self.create_publisher(String, 'audio_level', 10)

        # Audio processing components
        self.intent_analyzer = IntentAnalyzer()
        self.audio_analyzer = AudioAnalyzer()

        # Queues for audio processing
        self.audio_queue = queue.Queue()

        # Start audio listening thread
        self.listening_thread = threading.Thread(target=self.listen_continuously, daemon=True)
        self.listening_thread.start()

        self.get_logger().info('Speech Recognition Node initialized')

    def listen_continuously(self):
        """Continuously listen for speech and process it"""
        with self.microphone as source:
            while rclpy.ok():
                try:
                    # Listen for audio with timeout
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)

                    # Process audio in separate thread to avoid blocking
                    processing_thread = threading.Thread(
                        target=self.process_audio,
                        args=(audio,),
                        daemon=True
                    )
                    processing_thread.start()

                except sr.WaitTimeoutError:
                    # No speech detected, continue listening
                    continue
                except Exception as e:
                    self.get_logger().error(f'Error in audio listening: {str(e)}')

    def process_audio(self, audio):
        """Process audio data and extract speech"""
        try:
            # Recognize speech using Google's service
            text = self.recognizer.recognize_google(audio)

            # Publish transcript
            transcript_msg = String()
            transcript_msg.data = text
            self.transcript_pub.publish(transcript_msg)

            # Analyze intent
            intent_analysis = self.intent_analyzer.analyze_intent(text)

            # Publish intent
            intent_msg = String()
            intent_msg.data = json.dumps(intent_analysis)
            self.intent_pub.publish(intent_msg)

            self.get_logger().info(f'Recognized: {text}')

        except sr.UnknownValueError:
            self.get_logger().info('Could not understand audio')
        except sr.RequestError as e:
            self.get_logger().error(f'Could not request results from speech service: {e}')
        except Exception as e:
            self.get_logger().error(f'Error in audio processing: {str(e)}')

class IntentAnalyzer:
    def __init__(self):
        self.intent_patterns = {
            'navigation': {
                'keywords': ['go to', 'move to', 'navigate', 'walk to', 'go', 'move', 'navigate to'],
                'entities': ['location', 'room', 'object']
            },
            'manipulation': {
                'keywords': ['pick up', 'grab', 'take', 'lift', 'hold', 'place', 'put', 'drop'],
                'entities': ['object', 'location']
            },
            'information': {
                'keywords': ['what', 'how', 'when', 'where', 'who', 'why', 'tell me', 'explain'],
                'entities': ['topic', 'subject']
            },
            'social': {
                'keywords': ['hello', 'hi', 'goodbye', 'bye', 'thank you', 'please', 'sorry'],
                'entities': ['greeting_type', 'politeness']
            }
        }

    def analyze_intent(self, text):
        """Analyze intent from text"""
        text_lower = text.lower()
        analysis = {
            'primary_intent': 'unknown',
            'confidence': 0.0,
            'entities': [],
            'action_suggestion': 'wait_for_clarification'
        }

        # Check for intent patterns
        for intent_name, intent_data in self.intent_patterns.items():
            for keyword in intent_data['keywords']:
                if keyword in text_lower:
                    analysis['primary_intent'] = intent_name
                    analysis['confidence'] = 0.8  # High confidence for keyword match

                    # Extract entities
                    analysis['entities'] = self.extract_entities(text, intent_data['entities'])

                    # Suggest action based on intent
                    analysis['action_suggestion'] = self.get_action_suggestion(intent_name)

                    return analysis

        # If no pattern matches, use more sophisticated analysis
        analysis = self.analyze_complex_intent(text)
        return analysis

    def extract_entities(self, text, entity_types):
        """Extract named entities from text"""
        entities = []

        # Simple entity extraction based on common patterns
        # In practice, this would use NLP libraries like spaCy or NLTK
        words = text.lower().split()

        for word in words:
            # Simple location detection
            if word in ['kitchen', 'bedroom', 'living room', 'bathroom', 'office']:
                entities.append({'type': 'location', 'value': word})
            elif word in ['ball', 'cup', 'book', 'phone', 'bottle']:
                entities.append({'type': 'object', 'value': word})

        return entities

    def get_action_suggestion(self, intent):
        """Get suggested action for intent"""
        actions = {
            'navigation': 'plan_navigation_path',
            'manipulation': 'plan_manipulation_sequence',
            'information': 'search_knowledge_base',
            'social': 'generate_appropriate_response'
        }

        return actions.get(intent, 'wait_for_clarification')

    def analyze_complex_intent(self, text):
        """Analyze intent using more sophisticated methods"""
        # This would use more advanced NLP techniques
        # For now, return a default analysis
        return {
            'primary_intent': 'information',
            'confidence': 0.5,
            'entities': [],
            'action_suggestion': 'search_knowledge_base'
        }

class AudioAnalyzer:
    def __init__(self):
        self.audio_level_thresholds = {
            'quiet': 0.1,
            'normal': 0.3,
            'loud': 0.6,
            'very_loud': 0.9
        }

    def analyze_audio_level(self, audio_data):
        """Analyze audio level from raw audio data"""
        # Convert audio data to numpy array for analysis
        # This is a simplified approach - real implementation would use proper audio analysis
        audio_array = np.frombuffer(audio_data, dtype=np.int16)

        # Calculate RMS (Root Mean Square) amplitude
        rms = np.sqrt(np.mean(audio_array**2))

        # Normalize to 0-1 range
        normalized_level = min(1.0, rms / 32767.0)  # 32767 is max for 16-bit audio

        # Determine audio level category
        level_category = 'normal'
        for category, threshold in self.audio_level_thresholds.items():
            if normalized_level <= threshold:
                level_category = category
                break

        return {
            'level': float(normalized_level),
            'category': level_category,
            'decibels': 20 * np.log10(normalized_level + 1e-10) if normalized_level > 0 else -100
        }

    def detect_speech_activity(self, audio_data):
        """Detect if speech is present in audio data"""
        # Use energy-based voice activity detection
        audio_array = np.frombuffer(audio_data, dtype=np.int16)

        # Calculate energy in the audio frame
        energy = np.mean(audio_array**2)

        # Compare to threshold (this is a simplified approach)
        speech_threshold = 1000  # This would need calibration
        is_speech = energy > speech_threshold

        return is_speech
```

### Sound Source Localization

```python
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointStamped
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
import json

class SoundLocalizationNode(Node):
    def __init__(self):
        super().__init__('sound_localization_node')

        # Assume multiple microphones for localization
        # In practice, you'd have multiple audio input topics
        self.microphone_positions = [
            [0.1, 0.0, 0.0],  # Mic 1
            [-0.1, 0.0, 0.0], # Mic 2
            [0.0, 0.1, 0.0],  # Mic 3
            [0.0, -0.1, 0.0]  # Mic 4
        ]

        # Publishers
        self.sound_source_pub = self.create_publisher(PointStamped, 'sound_source_location', 10)
        self.sound_event_pub = self.create_publisher(String, 'sound_event', 10)

        # Audio processing components
        self.tdoa_estimator = TDOAEstimator()
        self.sound_classifier = SoundClassifier()

        # Timer for processing audio data
        self.processing_timer = self.create_timer(0.1, self.process_audio_data)

        # Store audio data for processing
        self.audio_buffers = {i: [] for i in range(len(self.microphone_positions))}

        self.get_logger().info('Sound Localization Node initialized')

    def process_audio_data(self):
        """Process audio data for sound localization"""
        # This is a simplified approach - in practice, you'd need real microphone array data
        # For demonstration, we'll simulate processing

        # Simulate TDOA (Time Difference of Arrival) processing
        # In real implementation, this would use actual microphone array data
        if self.has_audio_data():
            # Estimate sound source location using TDOA
            source_location = self.tdoa_estimator.estimate_location(self.audio_buffers)

            if source_location is not None:
                # Publish sound source location
                point_msg = PointStamped()
                point_msg.header.frame_id = "base_link"
                point_msg.header.stamp = self.get_clock().now().to_msg()
                point_msg.point.x = source_location[0]
                point_msg.point.y = source_location[1]
                point_msg.point.z = source_location[2]

                self.sound_source_pub.publish(point_msg)

                # Classify the sound
                sound_classification = self.sound_classifier.classify_sound(source_location)

                # Publish sound event
                event_msg = String()
                event_msg.data = json.dumps({
                    'location': source_location,
                    'classification': sound_classification,
                    'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
                })
                self.sound_event_pub.publish(event_msg)

    def has_audio_data(self):
        """Check if we have sufficient audio data for processing"""
        # Check if any of the audio buffers have data
        return any(len(buffer) > 0 for buffer in self.audio_buffers.values())

class TDOAEstimator:
    def __init__(self):
        self.speed_of_sound = 343.0  # m/s at 20°C

    def estimate_location(self, audio_buffers):
        """Estimate sound source location using TDOA"""
        # This is a simplified approach
        # In practice, this would involve cross-correlation and geometric calculations

        # For demonstration, return a fixed location
        # Real implementation would:
        # 1. Compute cross-correlation between microphone signals
        # 2. Find time delays (TDOA) between signals
        # 3. Use geometric triangulation to find 3D location

        # Simulate finding a sound source at a specific location
        # This would use actual microphone array processing
        return [1.0, 0.5, 1.2]  # x, y, z coordinates

class SoundClassifier:
    def __init__(self):
        self.sound_patterns = {
            'speech': ['hello', 'help', 'stop', 'go', 'come'],
            'alarm': ['beep', 'ring', 'siren'],
            'environmental': ['door', 'glass', 'footstep']
        }

    def classify_sound(self, location):
        """Classify sound based on characteristics and location"""
        # In practice, this would use audio feature extraction and ML
        # For now, return a default classification
        return {
            'type': 'speech',
            'confidence': 0.8,
            'direction': self.calculate_direction(location)
        }

    def calculate_direction(self, location):
        """Calculate direction to sound source"""
        # Calculate azimuth and elevation from robot's perspective
        x, y, z = location

        azimuth = np.arctan2(y, x)  # Horizontal angle
        elevation = np.arctan2(z, np.sqrt(x*x + y*y))  # Vertical angle

        return {
            'azimuth': float(azimuth),
            'elevation': float(elevation),
            'distance': float(np.sqrt(x*x + y*y + z*z))
        }
```

## Tactile Sensing and Physical Interaction

Tactile sensing enables robots to understand physical contact, grasp objects appropriately, and interact safely with their environment.

### Tactile Sensor Integration

```python
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, WrenchStamped
from std_msgs.msg import String
from geometry_msgs.msg import Vector3
import json

class TactileSensingNode(Node):
    def __init__(self):
        super().__init__('tactile_sensing_node')

        # Publishers
        self.tactile_map_pub = self.create_publisher(String, 'tactile_map', 10)
        self.grasp_quality_pub = self.create_publisher(String, 'grasp_quality', 10)
        self.contact_force_pub = self.create_publisher(WrenchStamped, 'contact_force', 10)

        # Subscribers
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)
        self.force_torque_sub = self.create_subscription(
            WrenchStamped, 'wrench', self.force_torque_callback, 10)

        # Tactile processing components
        self.tactile_processor = TactileProcessor()
        self.grasp_analyzer = GraspAnalyzer()

        # Timer for tactile processing
        self.processing_timer = self.create_timer(0.01, self.process_tactile_data)

        # Robot state
        self.joint_positions = {}
        self.joint_velocities = {}
        self.contact_force = None

        self.get_logger().info('Tactile Sensing Node initialized')

    def joint_state_callback(self, msg):
        """Process joint state information"""
        self.joint_positions = dict(zip(msg.name, msg.position))
        if msg.velocity:
            self.joint_velocities = dict(zip(msg.name, msg.velocity))

    def force_torque_callback(self, msg):
        """Process force/torque sensor data"""
        self.contact_force = {
            'force': [msg.wrench.force.x, msg.wrench.force.y, msg.wrench.force.z],
            'torque': [msg.wrench.torque.x, msg.wrench.torque.y, msg.wrench.torque.z]
        }

    def process_tactile_data(self):
        """Process tactile sensor data"""
        if self.contact_force:
            # Process force/torque data
            tactile_map = self.tactile_processor.process_force_data(self.contact_force)

            # Analyze grasp quality
            grasp_quality = self.grasp_analyzer.analyze_grasp(
                self.contact_force, self.joint_positions
            )

            # Publish tactile map
            tactile_msg = String()
            tactile_msg.data = json.dumps(tactile_map)
            self.tactile_map_pub.publish(tactile_msg)

            # Publish grasp quality
            grasp_msg = String()
            grasp_msg.data = json.dumps(grasp_quality)
            self.grasp_quality_pub.publish(grasp_msg)

            # Publish contact force
            force_msg = WrenchStamped()
            force_msg.header.frame_id = "end_effector"
            force_msg.header.stamp = self.get_clock().now().to_msg()
            force_msg.wrench.force.x = self.contact_force['force'][0]
            force_msg.wrench.force.y = self.contact_force['force'][1]
            force_msg.wrench.force.z = self.contact_force['force'][2]
            force_msg.wrench.torque.x = self.contact_force['torque'][0]
            force_msg.wrench.torque.y = self.contact_force['torque'][1]
            force_msg.wrench.torque.z = self.contact_force['torque'][2]

            self.contact_force_pub.publish(force_msg)

class TactileProcessor:
    def __init__(self):
        self.tactile_resolution = 64  # 64x64 tactile sensor array
        self.pressure_threshold = 0.1  # Minimum pressure to register contact

    def process_force_data(self, force_data):
        """Process force/torque data into tactile map"""
        # Convert force/torque data to tactile representation
        # This is a simplified approach - real tactile sensors provide spatial maps

        tactile_map = {
            'pressure_map': self.create_pressure_map(force_data),
            'shear_map': self.create_shear_map(force_data),
            'contact_points': self.identify_contact_points(force_data),
            'object_properties': self.estimate_object_properties(force_data)
        }

        return tactile_map

    def create_pressure_map(self, force_data):
        """Create pressure distribution map"""
        # For demonstration, create a simple pressure map
        # Real tactile sensors provide spatial pressure distributions
        force_magnitude = np.linalg.norm(force_data['force'])

        # Create a simple map based on force magnitude
        pressure_map = np.zeros((self.tactile_resolution, self.tactile_resolution))

        # Distribute force across the tactile array
        center_x, center_y = self.tactile_resolution // 2, self.tactile_resolution // 2
        sigma = 5  # Distribution parameter

        for i in range(self.tactile_resolution):
            for j in range(self.tactile_resolution):
                distance = np.sqrt((i - center_x)**2 + (j - center_y)**2)
                pressure_map[i, j] = force_magnitude * np.exp(-(distance**2) / (2 * sigma**2))

        return pressure_map.tolist()

    def create_shear_map(self, force_data):
        """Create shear force distribution map"""
        # Shear forces indicate sliding or lateral movement
        shear_force = [force_data['force'][0], force_data['force'][1]]  # X, Y components
        shear_magnitude = np.linalg.norm(shear_force)

        # Create shear map similar to pressure map
        shear_map = np.zeros((self.tactile_resolution, self.tactile_resolution))

        center_x, center_y = self.tactile_resolution // 2, self.tactile_resolution // 2
        sigma = 5

        for i in range(self.tactile_resolution):
            for j in range(self.tactile_resolution):
                distance = np.sqrt((i - center_x)**2 + (j - center_y)**2)
                shear_map[i, j] = shear_magnitude * np.exp(-(distance**2) / (2 * sigma**2))

        return shear_map.tolist()

    def identify_contact_points(self, force_data):
        """Identify contact points from force data"""
        contact_points = []

        # For now, identify contact based on force threshold
        force_magnitude = np.linalg.norm(force_data['force'])

        if force_magnitude > self.pressure_threshold:
            contact_points.append({
                'position': [0.0, 0.0, 0.0],  # Relative to sensor
                'force': force_data['force'],
                'pressure': float(force_magnitude)
            })

        return contact_points

    def estimate_object_properties(self, force_data):
        """Estimate object properties from tactile data"""
        force_magnitude = np.linalg.norm(force_data['force'])
        torque_magnitude = np.linalg.norm(force_data['torque'])

        object_properties = {
            'stiffness': self.estimate_stiffness(force_magnitude),
            'friction': self.estimate_friction(force_data),
            'slip_detected': self.detect_slip(force_data),
            'object_size': self.estimate_size(force_magnitude)
        }

        return object_properties

    def estimate_stiffness(self, force_magnitude):
        """Estimate object stiffness from force response"""
        # Stiffness estimation requires deformation data
        # For now, return a simplified estimate
        if force_magnitude < 5.0:
            return 'soft'
        elif force_magnitude < 20.0:
            return 'medium'
        else:
            return 'stiff'

    def estimate_friction(self, force_data):
        """Estimate friction from force components"""
        normal_force = abs(force_data['force'][2])  # Assuming Z is normal direction
        shear_force = np.linalg.norm([force_data['force'][0], force_data['force'][1]])

        if normal_force > 0:
            friction_coefficient = shear_force / normal_force
            return float(min(1.0, friction_coefficient))
        else:
            return 0.5  # Default estimate

    def detect_slip(self, force_data):
        """Detect slip from force/torque patterns"""
        # Slip detection typically involves high-frequency force changes
        # For now, use a simple threshold
        torque_magnitude = np.linalg.norm(force_data['torque'])
        return torque_magnitude > 0.5

    def estimate_size(self, force_magnitude):
        """Estimate object size from force distribution"""
        # Size estimation from force requires spatial tactile data
        # For now, return a simple estimate
        if force_magnitude < 2.0:
            return 'small'
        elif force_magnitude < 10.0:
            return 'medium'
        else:
            return 'large'

class GraspAnalyzer:
    def __init__(self):
        self.grasp_quality_thresholds = {
            'stable': 0.7,
            'adequate': 0.4,
            'unstable': 0.2
        }

    def analyze_grasp(self, contact_force, joint_positions):
        """Analyze grasp quality based on contact forces and joint positions"""
        grasp_analysis = {
            'quality_score': 0.0,
            'stability': 'unstable',
            'required_adjustments': [],
            'object_slip_risk': 'high',
            'suggested_modifications': []
        }

        # Calculate grasp quality metrics
        force_magnitude = np.linalg.norm(contact_force['force'])
        torque_magnitude = np.linalg.norm(contact_force['torque'])

        # Simple grasp quality calculation
        # In practice, this would use more sophisticated grasp stability metrics
        quality_score = self.calculate_grasp_quality(
            force_magnitude, torque_magnitude, joint_positions
        )

        grasp_analysis['quality_score'] = float(quality_score)
        grasp_analysis['stability'] = self.classify_stability(quality_score)
        grasp_analysis['object_slip_risk'] = self.assess_slip_risk(torque_magnitude)

        # Suggest adjustments if grasp quality is low
        if quality_score < self.grasp_quality_thresholds['adequate']:
            grasp_analysis['suggested_modifications'] = self.suggest_grasp_modifications(
                contact_force, quality_score
            )

        return grasp_analysis

    def calculate_grasp_quality(self, force_magnitude, torque_magnitude, joint_positions):
        """Calculate grasp quality based on force and torque data"""
        # Simple quality metric combining force and torque
        # In practice, this would use grasp stability analysis
        force_factor = min(1.0, force_magnitude / 50.0)  # Normalize force
        torque_factor = max(0.0, 1.0 - torque_magnitude / 10.0)  # Inverse torque effect

        # Weighted combination
        quality = 0.7 * force_factor + 0.3 * torque_factor

        return min(1.0, max(0.0, quality))

    def classify_stability(self, quality_score):
        """Classify grasp stability based on quality score"""
        if quality_score >= self.grasp_quality_thresholds['stable']:
            return 'stable'
        elif quality_score >= self.grasp_quality_thresholds['adequate']:
            return 'adequate'
        else:
            return 'unstable'

    def assess_slip_risk(self, torque_magnitude):
        """Assess risk of object slip"""
        if torque_magnitude > 2.0:
            return 'high'
        elif torque_magnitude > 0.5:
            return 'medium'
        else:
            return 'low'

    def suggest_grasp_modifications(self, contact_force, quality_score):
        """Suggest modifications to improve grasp quality"""
        suggestions = []

        force_magnitude = np.linalg.norm(contact_force['force'])

        if force_magnitude < 5.0:  # Too little force
            suggestions.append('increase_grip_force')
        elif force_magnitude > 50.0:  # Too much force
            suggestions.append('decrease_grip_force')

        torque_magnitude = np.linalg.norm(contact_force['torque'])
        if torque_magnitude > 1.0:
            suggestions.append('adjust_grasp_position')
            suggestions.append('improve_contact_distribution')

        if not suggestions:
            suggestions.append('maintain_current_grasp')

        return suggestions
```

## Sensor Fusion and Integration

Sensor fusion combines data from multiple sensors to create a more accurate and robust understanding of the environment.

### Multi-Sensor Data Integration

```python
import numpy as np
from scipy.spatial.transform import Rotation as R
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, PointCloud2, JointState
from geometry_msgs.msg import PoseStamped, TwistStamped
from std_msgs.msg import String
import json
import threading
from collections import defaultdict, deque

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion_node')

        # Initialize sensor data storage
        self.sensor_data = defaultdict(lambda: {'timestamp': 0, 'data': None})
        self.data_lock = threading.Lock()

        # Fused state representation
        self.fused_state = {
            'objects': [],
            'environment_map': {},
            'robot_state': {},
            'human_state': {},
            'interaction_context': {}
        }

        # Subscribers for different sensor modalities
        self.camera_sub = self.create_subscription(
            Image, 'camera/image_raw', self.camera_callback, 10)
        self.pointcloud_sub = self.create_subscription(
            PointCloud2, 'camera/depth/points', self.pointcloud_callback, 10)
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)
        self.imu_sub = self.create_subscription(
            Imu, 'imu/data', self.imu_callback, 10)
        self.odom_sub = self.create_subscription(
            Odometry, 'odom', self.odom_callback, 10)

        # Publishers for fused data
        self.fused_objects_pub = self.create_publisher(String, 'fused_objects', 10)
        self.environment_map_pub = self.create_publisher(String, 'environment_map', 10)
        self.robot_state_pub = self.create_publisher(String, 'robot_state', 10)

        # Sensor fusion components
        self.data_associator = DataAssociator()
        self.state_estimator = StateEstimator()
        self.tracker = MultiObjectTracker()

        # Timer for fusion processing
        self.fusion_timer = self.create_timer(0.05, self.perform_fusion)  # 20 Hz

        self.get_logger().info('Sensor Fusion Node initialized')

    def camera_callback(self, msg):
        """Process camera data"""
        with self.data_lock:
            self.sensor_data['camera'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': msg
            }

    def pointcloud_callback(self, msg):
        """Process point cloud data"""
        with self.data_lock:
            self.sensor_data['pointcloud'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': msg
            }

    def joint_state_callback(self, msg):
        """Process joint state data"""
        with self.data_lock:
            self.sensor_data['joint_state'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': msg
            }

    def imu_callback(self, msg):
        """Process IMU data"""
        with self.data_lock:
            self.sensor_data['imu'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': msg
            }

    def odom_callback(self, msg):
        """Process odometry data"""
        with self.data_lock:
            self.sensor_data['odometry'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': msg
            }

    def perform_fusion(self):
        """Perform sensor fusion to create unified state representation"""
        with self.data_lock:
            # Check if we have recent data from all sensors
            current_time = self.get_clock().now().nanoseconds
            timeout_ns = 1e8  # 100ms timeout

            # Only perform fusion if all critical sensors have recent data
            all_recent = True
            critical_sensors = ['camera', 'odometry']  # At minimum, need these

            for sensor in critical_sensors:
                if current_time - self.sensor_data[sensor]['timestamp'] > timeout_ns:
                    all_recent = False
                    break

            if not all_recent:
                return  # Wait for more data

            # Perform data association - match observations across sensors
            associated_data = self.data_associator.associate_data(self.sensor_data)

            # Estimate current state
            self.fused_state['robot_state'] = self.state_estimator.estimate_robot_state(
                self.sensor_data
            )

            # Track objects in environment
            self.fused_state['objects'] = self.tracker.update_tracks(
                associated_data, self.fused_state['objects']
            )

            # Create environment map
            self.fused_state['environment_map'] = self.create_environment_map(
                associated_data
            )

            # Publish fused results
            self.publish_fused_data()

    def create_environment_map(self, associated_data):
        """Create unified environment map from sensor data"""
        environment_map = {
            'static_objects': [],
            'dynamic_objects': [],
            'free_space': [],
            'obstacles': [],
            'navigation_cost_map': []
        }

        # Process associated objects
        for obj_id, obj_data in associated_data.items():
            obj_type = obj_data.get('type', 'unknown')
            position = obj_data.get('position', [0, 0, 0])
            velocity = obj_data.get('velocity', [0, 0, 0])

            obj_info = {
                'id': obj_id,
                'type': obj_type,
                'position': position,
                'velocity': velocity,
                'timestamp': obj_data.get('timestamp', 0),
                'confidence': obj_data.get('confidence', 0.5)
            }

            # Classify as static or dynamic based on velocity
            speed = np.linalg.norm(velocity)
            if speed < 0.1:  # Consider as static if moving slowly
                environment_map['static_objects'].append(obj_info)
            else:
                environment_map['dynamic_objects'].append(obj_info)

        return environment_map

    def publish_fused_data(self):
        """Publish fused sensor data"""
        # Publish fused objects
        objects_msg = String()
        objects_msg.data = json.dumps(self.fused_state['objects'])
        self.fused_objects_pub.publish(objects_msg)

        # Publish environment map
        map_msg = String()
        map_msg.data = json.dumps(self.fused_state['environment_map'])
        self.environment_map_pub.publish(map_msg)

        # Publish robot state
        state_msg = String()
        state_msg.data = json.dumps(self.fused_state['robot_state'])
        self.robot_state_pub.publish(state_msg)

class DataAssociator:
    def __init__(self):
        self.association_threshold = 0.5  # Distance threshold for association
        self.max_association_age = 1.0   # Maximum time to keep associations

    def associate_data(self, sensor_data):
        """Associate data from different sensors"""
        # This is a simplified approach
        # In practice, this would use techniques like Kalman filtering,
        # particle filtering, or other data association algorithms

        associated_objects = {}

        # Extract objects from different sensor modalities
        camera_objects = self.extract_camera_objects(sensor_data.get('camera', {}).get('data'))
        pointcloud_objects = self.extract_pointcloud_objects(sensor_data.get('pointcloud', {}).get('data'))

        # Associate objects from different sensors
        for cam_obj in camera_objects:
            best_match = None
            best_score = 0

            for pc_obj in pointcloud_objects:
                score = self.calculate_association_score(cam_obj, pc_obj)
                if score > best_score and score > self.association_threshold:
                    best_score = score
                    best_match = pc_obj

            if best_match:
                # Create associated object combining data from both sensors
                associated_obj = self.combine_sensor_data(cam_obj, best_match)
                obj_id = f"assoc_{len(associated_objects)}"
                associated_objects[obj_id] = associated_obj

        return associated_objects

    def extract_camera_objects(self, camera_data):
        """Extract objects from camera data"""
        # This would process image data to detect objects
        # For demonstration, return mock objects
        return [
            {'type': 'person', 'position': [1.0, 0.5, 0.0], 'confidence': 0.9},
            {'type': 'table', 'position': [2.0, 1.0, 0.0], 'confidence': 0.8}
        ]

    def extract_pointcloud_objects(self, pointcloud_data):
        """Extract objects from point cloud data"""
        # This would process point cloud to segment objects
        # For demonstration, return mock objects
        return [
            {'type': 'unknown', 'position': [1.0, 0.5, 0.8], 'confidence': 0.85},
            {'type': 'unknown', 'position': [2.0, 1.0, 0.75], 'confidence': 0.75}
        ]

    def calculate_association_score(self, obj1, obj2):
        """Calculate association score between two objects"""
        pos1 = np.array(obj1['position'])
        pos2 = np.array(obj2['position'])

        # Calculate distance between objects
        distance = np.linalg.norm(pos1 - pos2)

        # Calculate score based on distance and confidence
        distance_score = max(0, 1 - distance)  # Higher score for closer objects
        confidence_score = (obj1['confidence'] + obj2['confidence']) / 2

        # Weighted combination
        score = 0.7 * distance_score + 0.3 * confidence_score

        return score

    def combine_sensor_data(self, obj1, obj2):
        """Combine data from two associated objects"""
        combined = {
            'type': obj1.get('type', obj2.get('type', 'unknown')),
            'position': self.fuse_positions(obj1['position'], obj2['position']),
            'confidence': (obj1['confidence'] + obj2['confidence']) / 2,
            'timestamp': max(obj1.get('timestamp', 0), obj2.get('timestamp', 0)),
            'sensor_sources': [obj1.get('source', 'camera'), obj2.get('source', 'lidar')]
        }

        return combined

    def fuse_positions(self, pos1, pos2):
        """Fuse position estimates from different sensors"""
        # Simple averaging - in practice, this would use weighted fusion
        # based on sensor accuracies
        pos1_arr = np.array(pos1)
        pos2_arr = np.array(pos2)

        fused_pos = (pos1_arr + pos2_arr) / 2
        return fused_pos.tolist()

class StateEstimator:
    def __init__(self):
        self.robot_pose = np.array([0.0, 0.0, 0.0])  # x, y, theta
        self.robot_velocity = np.array([0.0, 0.0, 0.0])  # vx, vy, omega

    def estimate_robot_state(self, sensor_data):
        """Estimate robot state using sensor fusion"""
        # Use odometry as primary source, with IMU for correction
        odometry_data = sensor_data.get('odometry', {}).get('data')
        imu_data = sensor_data.get('imu', {}).get('data')

        estimated_state = {
            'pose': {'x': 0.0, 'y': 0.0, 'theta': 0.0},
            'velocity': {'linear': {'x': 0.0, 'y': 0.0}, 'angular': {'z': 0.0}},
            'timestamp': 0,
            'confidence': 0.9
        }

        if odometry_data:
            # Extract pose from odometry
            pose = odometry_data.pose.pose
            estimated_state['pose']['x'] = pose.position.x
            estimated_state['pose']['y'] = pose.position.y

            # Convert quaternion to euler for theta
            orientation = pose.orientation
            siny_cosp = 2 * (orientation.w * orientation.z + orientation.x * orientation.y)
            cosy_cosp = 1 - 2 * (orientation.y * orientation.y + orientation.z * orientation.z)
            estimated_state['pose']['theta'] = np.arctan2(siny_cosp, cosy_cosp)

            # Extract velocity
            twist = odometry_data.twist.twist
            estimated_state['velocity']['linear']['x'] = twist.linear.x
            estimated_state['velocity']['linear']['y'] = twist.linear.y
            estimated_state['velocity']['angular']['z'] = twist.angular.z

        if imu_data:
            # Use IMU for additional orientation and angular velocity
            # This would be fused with odometry data
            pass

        estimated_state['timestamp'] = self.get_clock().now().seconds_nanoseconds()[0]

        return estimated_state

class MultiObjectTracker:
    def __init__(self):
        self.tracks = {}
        self.track_id_counter = 0
        self.max_track_age = 5.0  # Remove tracks after 5 seconds of no updates
        self.min_track_hits = 2   # Need at least 2 hits to confirm track

    def update_tracks(self, detections, existing_tracks):
        """Update object tracks with new detections"""
        # This is a simplified tracking approach
        # In practice, this would use techniques like Kalman filtering
        # or particle filtering

        updated_tracks = []

        for det_id, detection in detections.items():
            # Find best matching existing track
            best_match = None
            best_score = 0

            for track in existing_tracks:
                score = self.calculate_track_detection_score(detection, track)
                if score > best_score and score > 0.3:
                    best_score = score
                    best_match = track

            if best_match:
                # Update existing track
                updated_track = self.update_track(best_match, detection)
                updated_tracks.append(updated_track)
            else:
                # Create new track
                new_track = self.create_new_track(detection)
                updated_tracks.append(new_track)

        return updated_tracks

    def calculate_track_detection_score(self, detection, track):
        """Calculate score for matching detection to track"""
        det_pos = np.array(detection['position'])
        track_pos = np.array(track['position'])

        distance = np.linalg.norm(det_pos - track_pos)
        score = max(0, 1 - distance)  # Higher score for closer matches

        return score

    def update_track(self, track, detection):
        """Update existing track with new detection"""
        # Update position with weighted average
        det_weight = 0.7
        track_weight = 0.3

        det_pos = np.array(detection['position'])
        track_pos = np.array(track['position'])

        updated_pos = det_weight * det_pos + track_weight * track_pos

        # Update track information
        track['position'] = updated_pos.tolist()
        track['last_seen'] = self.get_clock().now().seconds_nanoseconds()[0]
        track['hits'] += 1
        track['velocity'] = self.estimate_velocity(track, updated_pos)

        return track

    def create_new_track(self, detection):
        """Create new track from detection"""
        track = {
            'id': f"track_{self.track_id_counter}",
            'position': detection['position'],
            'velocity': [0.0, 0.0, 0.0],
            'type': detection['type'],
            'confidence': detection['confidence'],
            'created': self.get_clock().now().seconds_nanoseconds()[0],
            'last_seen': self.get_clock().now().seconds_nanoseconds()[0],
            'hits': 1
        }

        self.track_id_counter += 1
        return track

    def estimate_velocity(self, track, new_position):
        """Estimate velocity from position history"""
        # Simplified velocity estimation
        # In practice, this would use proper filtering
        if track['hits'] > 1:
            pos_diff = np.array(new_position) - np.array(track['position'])
            time_diff = 0.05  # Assuming 20Hz update rate

            velocity = pos_diff / time_diff
            return velocity.tolist()
        else:
            return [0.0, 0.0, 0.0]
```

## Summary

Perception and understanding form the foundation of Physical AI, enabling robots to interpret and respond to their physical environment. This chapter has covered the essential perception systems:

1. **Computer Vision**: Semantic scene understanding, 3D reconstruction, and human pose/gesture recognition enable robots to see and interpret visual information.

2. **Auditory Perception**: Speech recognition and sound localization allow robots to understand spoken language and locate sound sources in their environment.

3. **Tactile Sensing**: Tactile sensors and force/torque sensing enable robots to understand physical contact and interact safely with objects.

4. **Sensor Fusion**: Combining data from multiple sensors creates a unified, robust understanding of the environment that surpasses what any single sensor can provide.

These perception systems work together in a continuous loop with action and cognition, allowing Physical AI systems to operate effectively in complex, dynamic environments. The integration of multiple sensory modalities provides redundancy and robustness, ensuring that robots can continue to function even when individual sensors fail or provide incomplete information.

The field continues to advance with new sensor technologies, improved algorithms, and better integration techniques. As Physical AI systems become more sophisticated, their perception capabilities will continue to improve, enabling more natural and effective human-robot interaction.