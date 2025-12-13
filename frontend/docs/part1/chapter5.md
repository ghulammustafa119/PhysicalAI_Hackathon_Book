---
sidebar_position: 5
title: Chapter 5 - Human-Robot Interaction and Social Intelligence
---

# Chapter 5: Human-Robot Interaction and Social Intelligence

## Introduction to Human-Robot Interaction

Human-Robot Interaction (HRI) is a critical component of Physical AI that enables robots to work effectively alongside humans in shared environments. Unlike traditional automation, HRI focuses on creating robots that can understand human intentions, communicate naturally, and adapt their behavior to human preferences and social norms. This chapter explores the principles and technologies that enable robots to interact socially and collaborate effectively with humans.

### The Evolution of Human-Robot Interaction

HRI has evolved significantly from simple command-response interactions to sophisticated social partnerships:

- **First Generation**: Basic command interfaces with limited feedback
- **Second Generation**: Multimodal interaction with speech and gesture recognition
- **Third Generation**: Context-aware interaction with social intelligence
- **Fourth Generation**: Proactive collaboration with predictive capabilities

### Core Principles of HRI

Effective HRI is built on several core principles:

- **Transparency**: Robots should clearly communicate their intentions and current state
- **Predictability**: Robot behavior should be consistent and understandable
- **Appropriateness**: Interactions should be culturally and contextually appropriate
- **Safety**: Both physical and psychological safety must be ensured
- **Usability**: Systems should be intuitive and easy to use

## Social Perception and Understanding

Social perception enables robots to interpret human social signals and understand the social context of interactions.

### Non-Verbal Communication Recognition

Non-verbal communication is crucial for natural human-robot interaction:

```python
import cv2
import numpy as np
import mediapipe as mp
from scipy.spatial.distance import pdist, squareform
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from geometry_msgs.msg import Point
from cv_bridge import CvBridge
import json

class NonVerbalCommunicationNode(Node):
    def __init__(self):
        super().__init__('nonverbal_communication_node')

        # Initialize MediaPipe components
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils

        # Initialize detectors
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5
        )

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

        # Publishers and subscribers
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_callback, 10)
        self.social_signals_pub = self.create_publisher(String, 'social_signals', 10)
        self.gaze_direction_pub = self.create_publisher(Point, 'gaze_direction', 10)

        # Bridge for image conversion
        self.bridge = CvBridge()

        # Social signal analysis components
        self.gesture_analyzer = GestureAnalyzer()
        self.emotion_detector = EmotionDetector()
        self.attention_analyzer = AttentionAnalyzer()

        self.get_logger().info('Non-Verbal Communication Node initialized')

    def image_callback(self, msg):
        """Process image for non-verbal communication signals"""
        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Process face mesh for facial expressions and gaze
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            face_results = self.face_mesh.process(rgb_image)

            # Process pose for body language
            pose_results = self.pose_detector.process(rgb_image)

            # Process hands for gestures
            hand_results = self.hand_detector.process(rgb_image)

            # Analyze social signals
            social_signals = {
                'facial_expressions': self.analyze_facial_expressions(face_results, cv_image),
                'body_language': self.analyze_body_language(pose_results),
                'hand_gestures': self.analyze_hand_gestures(hand_results),
                'gaze_direction': self.analyze_gaze_direction(face_results, cv_image),
                'proximity_behavior': self.estimate_proximity_behavior()
            }

            # Publish social signals
            signals_msg = String()
            signals_msg.data = json.dumps(social_signals)
            self.social_signals_pub.publish(signals_msg)

            # Publish gaze direction if detected
            if social_signals['gaze_direction'] is not None:
                gaze_msg = Point()
                gaze_msg.x = social_signals['gaze_direction']['x']
                gaze_msg.y = social_signals['gaze_direction']['y']
                gaze_msg.z = social_signals['gaze_direction']['z']
                self.gaze_direction_pub.publish(gaze_msg)

            # Draw landmarks for visualization (optional)
            if face_results.multi_face_landmarks:
                for face_landmarks in face_results.multi_face_landmarks:
                    self.mp_drawing.draw_landmarks(
                        cv_image,
                        face_landmarks,
                        self.mp_face_mesh.FACEMESH_TESSELATION,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=self.mp_drawing.DrawingSpec(thickness=1, circle_radius=1)
                    )

        except Exception as e:
            self.get_logger().error(f'Error in non-verbal processing: {str(e)}')

    def analyze_facial_expressions(self, face_results, image):
        """Analyze facial expressions from face landmarks"""
        if not face_results.multi_face_landmarks:
            return {'expression': 'neutral', 'confidence': 0.0}

        expressions = []
        for face_landmarks in face_results.multi_face_landmarks:
            # Analyze key facial features for expressions
            landmarks = face_landmarks.landmark

            # Example: analyze mouth openness for smiling
            mouth_top = landmarks[13].y
            mouth_bottom = landmarks[14].y
            mouth_openness = abs(mouth_bottom - mouth_top)

            # Example: analyze eye openness
            left_eye_top = landmarks[386].y
            left_eye_bottom = landmarks[374].y
            left_eye_openness = abs(left_eye_top - left_eye_bottom)

            # Determine expression based on features
            if mouth_openness > 0.02 and left_eye_openness > 0.015:
                expression = 'happy'
                confidence = 0.8
            elif mouth_openness < 0.01:
                expression = 'sad'
                confidence = 0.7
            else:
                expression = 'neutral'
                confidence = 0.6

            expressions.append({
                'expression': expression,
                'confidence': confidence,
                'mouth_openness': float(mouth_openness),
                'eye_openness': float(left_eye_openness)
            })

        return expressions[0] if expressions else {'expression': 'neutral', 'confidence': 0.0}

    def analyze_body_language(self, pose_results):
        """Analyze body language from pose landmarks"""
        if not pose_results.pose_landmarks:
            return {'posture': 'neutral', 'gesture': 'none'}

        landmarks = pose_results.pose_landmarks.landmark

        # Calculate body angles and positions
        left_shoulder = np.array([landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                                  landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y])
        right_shoulder = np.array([landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                                   landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y])
        left_hip = np.array([landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].x,
                             landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].y])
        right_hip = np.array([landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                              landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value].y])

        # Calculate shoulder and hip alignment (for posture analysis)
        shoulder_width = np.linalg.norm(left_shoulder - right_shoulder)
        hip_width = np.linalg.norm(left_hip - right_hip)

        # Analyze posture
        posture = 'upright'
        if shoulder_width < 0.1:  # Shoulders hunched
            posture = 'closed'
        elif shoulder_width > 0.3:  # Shoulders wide
            posture = 'open'

        return {
            'posture': posture,
            'shoulder_width': float(shoulder_width),
            'hip_width': float(hip_width),
            'gesture': self.identify_body_gesture(landmarks)
        }

    def identify_body_gesture(self, landmarks):
        """Identify body gestures from pose landmarks"""
        # Analyze arm positions for gestures
        left_wrist = np.array([landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                               landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y])
        left_shoulder = np.array([landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                                  landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y])
        right_wrist = np.array([landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                                landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST.value].y])
        right_shoulder = np.array([landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                                   landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y])

        # Calculate distances for gesture recognition
        left_arm_raised = left_wrist[1] < left_shoulder[1] - 0.1
        right_arm_raised = right_wrist[1] < right_shoulder[1] - 0.1

        if left_arm_raised and right_arm_raised:
            return 'both_arms_raised'
        elif left_arm_raised:
            return 'left_arm_raised'
        elif right_arm_raised:
            return 'right_arm_raised'
        else:
            return 'normal'

    def analyze_hand_gestures(self, hand_results):
        """Analyze hand gestures from hand landmarks"""
        if not hand_results.multi_hand_landmarks:
            return []

        gestures = []
        for hand_landmarks in hand_results.multi_hand_landmarks:
            gesture = self.gesture_analyzer.analyze_gesture(hand_landmarks)
            gestures.append(gesture)

        return gestures

    def analyze_gaze_direction(self, face_results, image):
        """Analyze gaze direction from face landmarks"""
        if not face_results.multi_face_landmarks:
            return None

        for face_landmarks in face_results.multi_face_landmarks:
            landmarks = face_landmarks.landmark

            # Get eye landmarks
            left_eye_inner = np.array([landmarks[33].x, landmarks[33].y])
            left_eye_outer = np.array([landmarks[133].x, landmarks[133].y])
            right_eye_inner = np.array([landmarks[362].x, landmarks[362].y])
            right_eye_outer = np.array([landmarks[263].x, landmarks[263].y])

            # Calculate eye centers
            left_eye_center = (left_eye_inner + left_eye_outer) / 2
            right_eye_center = (right_eye_inner + right_eye_outer) / 2

            # Estimate gaze direction (simplified)
            # In practice, this would require more sophisticated 3D modeling
            gaze_vector = (left_eye_center + right_eye_center) / 2

            # Convert to 3D direction (simplified)
            return {
                'x': float(gaze_vector[0]),
                'y': float(gaze_vector[1]),
                'z': 1.0  # Assuming looking forward
            }

        return None

    def estimate_proximity_behavior(self):
        """Estimate social proximity behavior"""
        # This would integrate with proximity sensors or depth cameras
        # For now, return a placeholder
        return {
            'preferred_distance': 1.0,  # meters
            'comfort_zone': 'personal',
            'approach_behavior': 'respectful'
        }

class GestureAnalyzer:
    def __init__(self):
        self.gesture_templates = {
            'pointing': self.is_pointing_gesture,
            'waving': self.is_waving_gesture,
            'thumbs_up': self.is_thumbs_up_gesture,
            'stop': self.is_stop_gesture,
            'peace': self.is_peace_gesture
        }

    def analyze_gesture(self, hand_landmarks):
        """Analyze hand gesture from landmarks"""
        gesture_analysis = {
            'gesture_type': 'unknown',
            'confidence': 0.0,
            'parameters': {}
        }

        # Check against gesture templates
        for gesture_name, gesture_check_func in self.gesture_templates.items():
            if gesture_check_func(hand_landmarks):
                gesture_analysis['gesture_type'] = gesture_name
                gesture_analysis['confidence'] = 0.9
                gesture_analysis['parameters'] = self.extract_gesture_parameters(hand_landmarks)
                break

        return gesture_analysis

    def is_pointing_gesture(self, hand_landmarks):
        """Check if gesture is pointing"""
        # Pointing: index finger extended, other fingers curled
        landmarks = hand_landmarks.landmark

        # Get fingertip and pip (proximal interphalangeal) joint positions
        index_tip = np.array([landmarks[8].x, landmarks[8].y, landmarks[8].z])
        index_pip = np.array([landmarks[6].x, landmarks[6].y, landmarks[6].z])

        middle_tip = np.array([landmarks[12].x, landmarks[12].y, landmarks[12].z])
        middle_pip = np.array([landmarks[10].x, landmarks[10].y, landmarks[10].z])

        # Index finger should be more extended than middle finger
        index_extension = np.linalg.norm(index_tip - index_pip)
        middle_extension = np.linalg.norm(middle_tip - middle_pip)

        # Check if other fingers are curled
        ring_tip = np.array([landmarks[16].x, landmarks[16].y, landmarks[16].z])
        ring_pip = np.array([landmarks[14].x, landmarks[14].y, landmarks[14].z])
        pinky_tip = np.array([landmarks[20].x, landmarks[20].y, landmarks[20].z])
        pinky_pip = np.array([landmarks[18].x, landmarks[18].y, landmarks[18].z])

        ring_curled = np.linalg.norm(ring_tip - ring_pip) < 0.05
        pinky_curled = np.linalg.norm(pinky_tip - pinky_pip) < 0.05

        return (index_extension > middle_extension and ring_curled and pinky_curled)

    def is_waving_gesture(self, hand_landmarks):
        """Check if gesture is waving"""
        # Waving: all fingers extended, hand moving (would need temporal information)
        # For static analysis, check if all fingers are extended
        landmarks = hand_landmarks.landmark

        # Check if fingertips are higher (more extended) than pip joints
        extended_fingers = 0
        for finger_tip_idx, finger_pip_idx in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            tip = np.array([landmarks[finger_tip_idx].x, landmarks[finger_tip_idx].y])
            pip = np.array([landmarks[finger_pip_idx].x, landmarks[finger_pip_idx].y])

            if tip[1] < pip[1]:  # Tip is higher than pip (in image coordinates)
                extended_fingers += 1

        return extended_fingers >= 3

    def is_thumbs_up_gesture(self, hand_landmarks):
        """Check if gesture is thumbs up"""
        landmarks = hand_landmarks.landmark

        # Thumbs up: thumb extended, other fingers curled
        thumb_tip = np.array([landmarks[4].x, landmarks[4].y, landmarks[4].z])
        thumb_ip = np.array([landmarks[3].x, landmarks[3].y, landmarks[3].z])

        # Check if thumb is extended (high in y coordinate)
        thumb_extended = thumb_tip[1] < thumb_ip[1]

        # Check if other fingers are curled
        curled_fingers = 0
        for finger_tip_idx, finger_pip_idx in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            tip = np.array([landmarks[finger_tip_idx].x, landmarks[finger_tip_idx].y])
            pip = np.array([landmarks[finger_pip_idx].x, landmarks[finger_pip_idx].y])

            if tip[1] > pip[1]:  # Finger is curled (tip lower than pip)
                curled_fingers += 1

        return thumb_extended and curled_fingers >= 3

    def is_stop_gesture(self, hand_landmarks):
        """Check if gesture is stop (palm facing outward)"""
        landmarks = hand_landmarks.landmark

        # Stop: palm facing forward, fingers extended
        wrist = np.array([landmarks[0].x, landmarks[0].y, landmarks[0].z])
        middle_finger_tip = np.array([landmarks[12].x, landmarks[12].y, landmarks[12].z])

        # Check if palm is oriented toward camera
        # This is simplified - real implementation would need 3D orientation
        return True  # Placeholder

    def is_peace_gesture(self, hand_landmarks):
        """Check if gesture is peace sign"""
        landmarks = hand_landmarks.landmark

        # Peace: index and middle fingers extended, others curled
        index_tip = np.array([landmarks[8].x, landmarks[8].y])
        index_pip = np.array([landmarks[6].x, landmarks[6].y])
        middle_tip = np.array([landmarks[12].x, landmarks[12].y])
        middle_pip = np.array([landmarks[10].x, landmarks[10].y])

        index_extended = index_tip[1] < index_pip[1]
        middle_extended = middle_tip[1] < middle_pip[1]

        # Check if ring and pinky are curled
        ring_tip = np.array([landmarks[16].x, landmarks[16].y])
        ring_pip = np.array([landmarks[14].x, landmarks[14].y])
        pinky_tip = np.array([landmarks[20].x, landmarks[20].y])
        pinky_pip = np.array([landmarks[18].x, landmarks[18].y])

        ring_curled = ring_tip[1] > ring_pip[1]
        pinky_curled = pinky_tip[1] > pinky_pip[1]

        return index_extended and middle_extended and ring_curled and pinky_curled

    def extract_gesture_parameters(self, hand_landmarks):
        """Extract parameters from gesture"""
        landmarks = hand_landmarks.landmark

        # Calculate hand openness (distance between fingertips and palm)
        palm_center = np.array([landmarks[0].x, landmarks[0].y, landmarks[0].z])
        fingertips = [landmarks[i] for i in [8, 12, 16, 20]]  # Fingertip indices

        distances = []
        for fingertip in fingertips:
            tip_pos = np.array([fingertip.x, fingertip.y, fingertip.z])
            dist = np.linalg.norm(tip_pos - palm_center)
            distances.append(dist)

        return {
            'hand_openness': float(np.mean(distances)),
            'palm_orientation': self.calculate_palm_orientation(landmarks)
        }

    def calculate_palm_orientation(self, landmarks):
        """Calculate palm orientation from landmarks"""
        # Simplified orientation calculation
        wrist = np.array([landmarks[0].x, landmarks[0].y, landmarks[0].z])
        middle_finger_mcp = np.array([landmarks[9].x, landmarks[9].y, landmarks[9].z])

        direction = middle_finger_mcp - wrist
        direction = direction / np.linalg.norm(direction)

        return direction.tolist()

class EmotionDetector:
    def __init__(self):
        # In practice, this would use a trained model
        # For now, we'll use rule-based detection from facial features
        pass

    def detect_emotion(self, face_landmarks, image):
        """Detect emotion from facial features"""
        if not face_landmarks:
            return {'emotion': 'unknown', 'confidence': 0.0}

        # Analyze facial features for emotion detection
        # This is a simplified approach - real implementation would use ML
        emotion_scores = {
            'happy': 0.0,
            'sad': 0.0,
            'angry': 0.0,
            'surprised': 0.0,
            'neutral': 0.5  # Default neutral
        }

        # Example: happy if mouth is open and eyes are wide
        if self.is_smiling(face_landmarks):
            emotion_scores['happy'] = 0.8
        elif self.is_frowning(face_landmarks):
            emotion_scores['sad'] = 0.7

        # Find emotion with highest score
        detected_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = emotion_scores[detected_emotion]

        return {
            'emotion': detected_emotion,
            'confidence': confidence,
            'emotion_scores': emotion_scores
        }

    def is_smiling(self, face_landmarks):
        """Check if face is smiling"""
        # Simplified smile detection
        # In practice, this would use more sophisticated geometric analysis
        return True  # Placeholder

    def is_frowning(self, face_landmarks):
        """Check if face is frowning"""
        # Simplified frown detection
        return False  # Placeholder

class AttentionAnalyzer:
    def __init__(self):
        self.attention_history = []

    def analyze_attention(self, social_signals):
        """Analyze attention from social signals"""
        attention_analysis = {
            'focus_of_attention': 'unknown',
            'attention_level': 0.0,
            'engagement_quality': 'low'
        }

        # Analyze gaze direction
        if 'gaze_direction' in social_signals and social_signals['gaze_direction']:
            gaze = social_signals['gaze_direction']
            # If gaze is directed toward robot, high attention
            if gaze['x'] > 0.3 and gaze['x'] < 0.7:  # Center of image
                attention_analysis['focus_of_attention'] = 'robot'
                attention_analysis['attention_level'] = 0.8
                attention_analysis['engagement_quality'] = 'high'

        # Analyze facial expressions
        if 'facial_expressions' in social_signals:
            expr = social_signals['facial_expressions']
            if expr.get('expression') == 'happy' and expr.get('confidence', 0) > 0.7:
                attention_analysis['engagement_quality'] = 'high'

        # Analyze body language
        if 'body_language' in social_signals:
            body_lang = social_signals['body_language']
            if body_lang.get('posture') == 'open':
                attention_analysis['engagement_quality'] = 'high'

        return attention_analysis
```

### Proxemics and Personal Space

Proxemics is the study of personal space and spatial relationships in social interaction:

```python
import math
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud2
from geometry_msgs.msg import PoseStamped, Twist
from std_msgs.msg import String
from visualization_msgs.msg import Marker
import json

class ProxemicsNode(Node):
    def __init__(self):
        super().__init__('proxemics_node')

        # Proxemics parameters
        self.intimate_distance = 0.45  # meters
        self.personal_distance = 1.2   # meters
        self.social_distance = 3.6     # meters
        self.public_distance = 7.6     # meters

        # Current social context
        self.social_context = {
            'relationship_type': 'stranger',  # stranger, acquaintance, friend, intimate
            'cultural_context': 'default',
            'environment_type': 'indoor',
            'activity_context': 'neutral'
        }

        # Publishers and subscribers
        self.laser_sub = self.create_subscription(
            LaserScan, 'scan', self.laser_callback, 10)
        self.human_pose_sub = self.create_subscription(
            PoseStamped, 'human_pose', self.human_pose_callback, 10)
        self.social_context_sub = self.create_subscription(
            String, 'social_context', self.social_context_callback, 10)

        self.proxemics_pub = self.create_publisher(String, 'proxemics_analysis', 10)
        self.motion_cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.violation_pub = self.create_publisher(String, 'proxemics_violation', 10)
        self.proxemics_viz_pub = self.create_publisher(Marker, 'proxemics_visualization', 10)

        # Robot and human positions
        self.robot_position = np.array([0.0, 0.0])
        self.human_positions = []

        # Timer for proxemics analysis
        self.proxemics_timer = self.create_timer(0.1, self.analyze_proxemics)

        self.get_logger().info('Proxemics Node initialized')

    def laser_callback(self, msg):
        """Process laser scan for human detection"""
        # Convert laser scan to potential human positions
        # This is a simplified approach - real implementation would use people detection
        self.human_positions = self.detect_humans_from_laser(msg)

    def detect_humans_from_laser(self, laser_msg):
        """Detect humans from laser scan data"""
        human_positions = []

        # Simple clustering of laser points to detect humans
        # In practice, this would use more sophisticated people detection
        min_distance = float('inf')
        closest_point = None

        for i, range_val in enumerate(laser_msg.ranges):
            if not math.isnan(range_val) and range_val < 3.0:  # Only consider close points
                angle = laser_msg.angle_min + i * laser_msg.angle_increment
                x = range_val * math.cos(angle)
                y = range_val * math.sin(angle)

                # Check if this point is part of a cluster that might be a human
                if self.is_human_sized_cluster(x, y, laser_msg):
                    human_positions.append(np.array([x, y]))

        return human_positions

    def is_human_sized_cluster(self, x, y, laser_msg):
        """Check if point is part of human-sized cluster"""
        # Simplified check - in reality, this would use clustering algorithms
        return True  # Placeholder

    def human_pose_callback(self, msg):
        """Process human pose for proxemics analysis"""
        human_pos = np.array([msg.pose.position.x, msg.pose.position.y])

        # Update human positions list
        self.human_positions = [human_pos]

    def social_context_callback(self, msg):
        """Update social context"""
        try:
            context_data = json.loads(msg.data)
            self.social_context.update(context_data)
        except json.JSONDecodeError:
            self.get_logger().error('Invalid social context data')

    def analyze_proxemics(self):
        """Analyze proxemics and social distance"""
        if not self.human_positions:
            return

        for human_pos in self.human_positions:
            # Calculate distance to human
            distance = np.linalg.norm(human_pos - self.robot_position)

            # Determine appropriate distance based on social context
            appropriate_distance = self.get_appropriate_distance()

            # Analyze proximity zone
            proximity_zone = self.classify_proximity_zone(distance)
            comfort_level = self.calculate_comfort_level(distance, appropriate_distance)

            # Check for proxemics violations
            if distance < appropriate_distance * 0.8:  # 80% of appropriate distance
                self.handle_proxemics_violation(distance, appropriate_distance)

            # Prepare proxemics analysis
            proxemics_analysis = {
                'distance': float(distance),
                'appropriate_distance': appropriate_distance,
                'proximity_zone': proximity_zone,
                'comfort_level': comfort_level,
                'social_context': self.social_context,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            }

            # Publish analysis
            analysis_msg = String()
            analysis_msg.data = json.dumps(proxemics_analysis)
            self.proxemics_pub.publish(analysis_msg)

            # Visualize proxemics zones
            self.visualize_proxemics_zones(human_pos, appropriate_distance)

    def get_appropriate_distance(self):
        """Get appropriate distance based on social context"""
        base_distance = {
            'stranger': self.personal_distance,
            'acquaintance': self.personal_distance * 0.8,
            'friend': self.personal_distance * 0.6,
            'intimate': self.intimate_distance
        }

        relationship = self.social_context.get('relationship_type', 'stranger')
        base_dist = base_distance.get(relationship, self.personal_distance)

        # Adjust for cultural context
        cultural_factor = self.get_cultural_factor()
        adjusted_distance = base_dist * cultural_factor

        # Adjust for environment
        environment_factor = self.get_environment_factor()
        final_distance = adjusted_distance * environment_factor

        return final_distance

    def get_cultural_factor(self):
        """Get cultural factor for distance adjustment"""
        cultural_context = self.social_context.get('cultural_context', 'default')

        cultural_factors = {
            'default': 1.0,
            'middle_eastern': 0.8,  # Closer interaction
            'north_american': 1.0,
            'latin_american': 0.9,
            'asian': 1.2,  # More personal space
            'mediterranean': 0.85
        }

        return cultural_factors.get(cultural_context, 1.0)

    def get_environment_factor(self):
        """Get environment factor for distance adjustment"""
        environment_type = self.social_context.get('environment_type', 'indoor')

        environment_factors = {
            'indoor': 1.0,
            'outdoor': 1.2,  # More space outdoors
            'crowded': 0.7,   # Less space in crowded areas
            'private': 0.8,   # Closer in private settings
            'public': 1.3     # More space in public settings
        }

        return environment_factors.get(environment_type, 1.0)

    def classify_proximity_zone(self, distance):
        """Classify the proximity zone"""
        if distance <= self.intimate_distance:
            return 'intimate'
        elif distance <= self.personal_distance:
            return 'personal'
        elif distance <= self.social_distance:
            return 'social'
        else:
            return 'public'

    def calculate_comfort_level(self, current_distance, appropriate_distance):
        """Calculate comfort level based on distance"""
        # Comfort decreases as we move away from appropriate distance
        distance_ratio = current_distance / appropriate_distance

        if 0.8 <= distance_ratio <= 1.2:  # Within 20% of appropriate distance
            return 0.9  # Very comfortable
        elif 0.6 <= distance_ratio <= 1.4:  # Within 40% of appropriate distance
            return 0.7  # Comfortable
        elif 0.4 <= distance_ratio <= 1.6:  # Within 60% of appropriate distance
            return 0.4  # Somewhat comfortable
        else:
            return 0.1  # Uncomfortable

    def handle_proxemics_violation(self, current_distance, appropriate_distance):
        """Handle proxemics violation"""
        violation_data = {
            'current_distance': current_distance,
            'appropriate_distance': appropriate_distance,
            'violation_severity': appropriate_distance / current_distance,
            'recommended_action': 'move_away',
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        # Publish violation
        violation_msg = String()
        violation_msg.data = json.dumps(violation_data)
        self.violation_pub.publish(violation_msg)

        # Take corrective action
        self.take_corrective_action(current_distance, appropriate_distance)

    def take_corrective_action(self, current_distance, appropriate_distance):
        """Take corrective action for proxemics violation"""
        if current_distance < appropriate_distance:
            # Too close - move away
            self.move_away_from_human(appropriate_distance)

    def move_away_from_human(self, target_distance):
        """Move away from detected human to appropriate distance"""
        if not self.human_positions:
            return

        # Get the closest human
        closest_human = min(self.human_positions,
                           key=lambda pos: np.linalg.norm(pos - self.robot_position))

        # Calculate direction away from human
        direction_to_human = closest_human - self.robot_position
        direction_to_human = direction_to_human / np.linalg.norm(direction_to_human)

        # Calculate target position at appropriate distance
        target_position = self.robot_position + direction_to_human * target_distance

        # Generate motion command
        cmd_vel = Twist()
        cmd_vel.linear.x = 0.2  # Move away slowly
        cmd_vel.angular.z = 0.0

        self.motion_cmd_pub.publish(cmd_vel)

    def visualize_proxemics_zones(self, human_pos, appropriate_distance):
        """Visualize proxemics zones for debugging"""
        # Create visualization marker for appropriate distance circle
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "proxemics"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD

        marker.pose.position.x = float(human_pos[0])
        marker.pose.position.y = float(human_pos[1])
        marker.pose.position.z = 0.5  # Height above ground
        marker.pose.orientation.w = 1.0

        marker.scale.x = appropriate_distance * 2  # Diameter
        marker.scale.y = appropriate_distance * 2
        marker.scale.z = 0.1  # Flat circle

        marker.color.a = 0.3  # Transparency
        marker.color.r = 1.0  # Red for personal space

        self.proxemics_viz_pub.publish(marker)

class SocialContextNode(Node):
    def __init__(self):
        super().__init__('social_context_node')

        # Social context management
        self.social_context = {
            'relationship_type': 'stranger',
            'cultural_background': 'default',
            'social_role': 'assistant',
            'interaction_history': [],
            'cultural_rules': {}
        }

        # Publishers and subscribers
        self.context_request_sub = self.create_subscription(
            String, 'context_request', self.context_request_callback, 10)
        self.context_update_sub = self.create_subscription(
            String, 'context_update', self.context_update_callback, 10)
        self.social_context_pub = self.create_publisher(String, 'social_context', 10)

        # Timer for context updates
        self.context_timer = self.create_timer(1.0, self.update_context)

        self.get_logger().info('Social Context Node initialized')

    def context_request_callback(self, msg):
        """Handle context requests"""
        try:
            request_data = json.loads(msg.data)
            request_type = request_data.get('request_type')

            if request_type == 'current_context':
                self.publish_current_context()
            elif request_type == 'update_relationship':
                self.update_relationship(request_data.get('new_relationship'))
            elif request_type == 'update_cultural_context':
                self.update_cultural_context(request_data.get('cultural_context'))

        except json.JSONDecodeError:
            self.get_logger().error('Invalid context request format')

    def context_update_callback(self, msg):
        """Handle context updates from other nodes"""
        try:
            update_data = json.loads(msg.data)
            self.social_context.update(update_data)
        except json.JSONDecodeError:
            self.get_logger().error('Invalid context update format')

    def update_relationship(self, new_relationship):
        """Update relationship type"""
        old_relationship = self.social_context['relationship_type']
        self.social_context['relationship_type'] = new_relationship

        # Log relationship change
        self.log_interaction_event('relationship_change', {
            'old_relationship': old_relationship,
            'new_relationship': new_relationship
        })

    def update_cultural_context(self, cultural_context):
        """Update cultural context"""
        self.social_context['cultural_background'] = cultural_context

        # Load cultural rules for this context
        self.social_context['cultural_rules'] = self.load_cultural_rules(cultural_context)

    def load_cultural_rules(self, cultural_context):
        """Load cultural rules for specific context"""
        cultural_rules = {
            'default': {
                'personal_space': 1.0,
                'greeting_distance': 1.5,
                'eye_contact_duration': 3.0,
                'formality_level': 0.5
            },
            'japanese': {
                'personal_space': 1.2,
                'greeting_distance': 2.0,  # Bowing distance
                'eye_contact_duration': 2.0,
                'formality_level': 0.8,
                'bow_angle': 15.0
            },
            'middle_eastern': {
                'personal_space': 0.8,
                'greeting_distance': 1.0,
                'eye_contact_duration': 4.0,
                'formality_level': 0.7,
                'touch_acceptance': True
            },
            'scandinavian': {
                'personal_space': 1.3,
                'greeting_distance': 1.8,
                'eye_contact_duration': 2.5,
                'formality_level': 0.4
            }
        }

        return cultural_rules.get(cultural_context, cultural_rules['default'])

    def log_interaction_event(self, event_type, event_data):
        """Log interaction events for context learning"""
        event = {
            'type': event_type,
            'data': event_data,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        self.social_context['interaction_history'].append(event)

        # Keep history to reasonable size
        if len(self.social_context['interaction_history']) > 100:
            self.social_context['interaction_history'] = \
                self.social_context['interaction_history'][-50:]

    def update_context(self):
        """Periodic context updates"""
        # This could include context learning, adaptation, etc.
        pass

    def publish_current_context(self):
        """Publish current social context"""
        context_msg = String()
        context_msg.data = json.dumps(self.social_context)
        self.social_context_pub.publish(context_msg)
```

## Natural Language Interaction

Natural language enables robots to communicate with humans using spoken or written language, making interactions more intuitive and natural.

### Speech Recognition and Understanding

```python
import speech_recognition as sr
import pyaudio
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
from geometry_msgs.msg import Twist
import json
import threading
import queue
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
import spacy

class SpeechRecognitionNode(Node):
    def __init__(self):
        super().__init__('speech_recognition_node')

        # Initialize speech recognition components
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)

        # Publishers and subscribers
        self.transcript_pub = self.create_publisher(String, 'speech_transcript', 10)
        self.command_pub = self.create_publisher(String, 'robot_command', 10)
        self.nlu_pub = self.create_publisher(String, 'natural_language_understanding', 10)

        # Natural language understanding components
        self.nlu_processor = NLUProcessor()
        self.command_interpreter = CommandInterpreter()

        # Audio processing components
        self.audio_queue = queue.Queue()
        self.listening_active = False

        # Start listening thread
        self.listening_thread = threading.Thread(target=self.listen_continuously, daemon=True)
        self.listening_thread.start()

        self.get_logger().info('Speech Recognition Node initialized')

    def listen_continuously(self):
        """Continuously listen for speech"""
        with self.microphone as source:
            while rclpy.ok():
                try:
                    # Listen for audio
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)

                    # Process audio in separate thread
                    processing_thread = threading.Thread(
                        target=self.process_audio,
                        args=(audio,),
                        daemon=True
                    )
                    processing_thread.start()

                except sr.WaitTimeoutError:
                    continue  # No speech detected, continue listening
                except Exception as e:
                    self.get_logger().error(f'Error in audio listening: {str(e)}')

    def process_audio(self, audio):
        """Process audio and extract speech"""
        try:
            # Recognize speech using Google's service
            text = self.recognizer.recognize_google(audio)

            # Publish transcript
            transcript_msg = String()
            transcript_msg.data = text
            self.transcript_pub.publish(transcript_msg)

            # Process with natural language understanding
            nlu_result = self.nlu_processor.process_text(text)

            # Publish NLU result
            nlu_msg = String()
            nlu_msg.data = json.dumps(nlu_result)
            self.nlu_pub.publish(nlu_msg)

            # Interpret as command if applicable
            command = self.command_interpreter.interpret_command(nlu_result)

            if command:
                cmd_msg = String()
                cmd_msg.data = json.dumps(command)
                self.command_pub.publish(cmd_msg)

            self.get_logger().info(f'Recognized: {text}')

        except sr.UnknownValueError:
            self.get_logger().info('Could not understand audio')
        except sr.RequestError as e:
            self.get_logger().error(f'Could not request results from speech service: {e}')
        except Exception as e:
            self.get_logger().error(f'Error in audio processing: {str(e)}')

class NLUProcessor:
    def __init__(self):
        # Try to load spaCy model, fall back to NLTK if not available
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.use_spacy = True
        except OSError:
            self.use_spacy = False
            # NLTK will be used instead

        # Define intent patterns
        self.intent_patterns = {
            'navigation': {
                'keywords': ['go to', 'move to', 'navigate', 'walk to', 'go', 'move', 'travel'],
                'entities': ['location', 'room', 'object', 'person']
            },
            'manipulation': {
                'keywords': ['pick up', 'grab', 'take', 'lift', 'hold', 'place', 'put', 'drop'],
                'entities': ['object', 'location']
            },
            'information': {
                'keywords': ['what', 'how', 'when', 'where', 'who', 'why', 'tell me', 'explain'],
                'entities': ['topic', 'subject', 'object']
            },
            'social': {
                'keywords': ['hello', 'hi', 'goodbye', 'bye', 'thank you', 'please', 'sorry'],
                'entities': ['greeting_type', 'politeness']
            },
            'control': {
                'keywords': ['stop', 'start', 'pause', 'continue', 'help', 'wait'],
                'entities': ['action', 'duration']
            }
        }

    def process_text(self, text):
        """Process text with natural language understanding"""
        text_lower = text.lower()

        # Extract intent
        intent_result = self.extract_intent(text_lower)

        # Extract entities
        entities = self.extract_entities(text)

        # Analyze sentiment
        sentiment = self.analyze_sentiment(text)

        # Parse dependencies (if using spaCy)
        dependencies = self.parse_dependencies(text) if self.use_spacy else []

        nlu_result = {
            'original_text': text,
            'intent': intent_result,
            'entities': entities,
            'sentiment': sentiment,
            'dependencies': dependencies,
            'timestamp': rclpy.clock.Clock().now().seconds_nanoseconds()[0]
        }

        return nlu_result

    def extract_intent(self, text_lower):
        """Extract intent from text"""
        best_intent = 'unknown'
        best_confidence = 0.0

        for intent_name, intent_data in self.intent_patterns.items():
            for keyword in intent_data['keywords']:
                if keyword in text_lower:
                    # Simple keyword matching for now
                    confidence = 0.8
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_intent = intent_name

        return {
            'name': best_intent,
            'confidence': best_confidence,
            'parameters': self.extract_intent_parameters(text_lower, best_intent)
        }

    def extract_intent_parameters(self, text_lower, intent):
        """Extract parameters for specific intent"""
        params = {}

        if intent == 'navigation':
            # Look for location entities
            locations = ['kitchen', 'bedroom', 'living room', 'bathroom', 'office', 'dining room']
            for loc in locations:
                if loc in text_lower:
                    params['destination'] = loc
                    break

        elif intent == 'manipulation':
            # Look for object entities
            objects = ['cup', 'book', 'phone', 'bottle', 'ball', 'box']
            for obj in objects:
                if obj in text_lower:
                    params['object'] = obj
                    break

        return params

    def extract_entities(self, text):
        """Extract named entities from text"""
        entities = []

        if self.use_spacy:
            # Use spaCy for entity recognition
            doc = self.nlp(text)
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'start': ent.start_char,
                    'end': ent.end_char
                })
        else:
            # Fallback to simple keyword-based extraction
            common_entities = {
                'locations': ['kitchen', 'bedroom', 'office', 'bathroom'],
                'objects': ['cup', 'book', 'phone', 'bottle'],
                'people': ['person', 'man', 'woman', 'child']
            }

            text_lower = text.lower()
            for entity_type, entity_list in common_entities.items():
                for entity in entity_list:
                    if entity in text_lower:
                        entities.append({
                            'text': entity,
                            'label': entity_type,
                            'start': text_lower.find(entity),
                            'end': text_lower.find(entity) + len(entity)
                        })

        return entities

    def analyze_sentiment(self, text):
        """Analyze sentiment of text"""
        # Simple sentiment analysis based on positive/negative words
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'perfect']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate']

        words = text.lower().split()
        pos_count = sum(1 for word in words if word in positive_words)
        neg_count = sum(1 for word in words if word in negative_words)

        if pos_count > neg_count:
            sentiment = 'positive'
            confidence = pos_count / len(words) if words else 0
        elif neg_count > pos_count:
            sentiment = 'negative'
            confidence = neg_count / len(words) if words else 0
        else:
            sentiment = 'neutral'
            confidence = 0.5

        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'positive_words': pos_count,
            'negative_words': neg_count
        }

    def parse_dependencies(self, text):
        """Parse syntactic dependencies using spaCy"""
        if not self.use_spacy:
            return []

        doc = self.nlp(text)
        dependencies = []

        for token in doc:
            dependencies.append({
                'text': token.text,
                'dep': token.dep_,
                'head': token.head.text,
                'pos': token.pos_
            })

        return dependencies

class CommandInterpreter:
    def __init__(self):
        self.command_mappings = {
            'navigation': self.interpret_navigation_command,
            'manipulation': self.interpret_manipulation_command,
            'control': self.interpret_control_command
        }

    def interpret_command(self, nlu_result):
        """Interpret NLU result as robot command"""
        intent = nlu_result['intent']['name']

        if intent in self.command_mappings:
            return self.command_mappings[intent](nlu_result)

        return None

    def interpret_navigation_command(self, nlu_result):
        """Interpret navigation command"""
        params = nlu_result['intent']['parameters']
        destination = params.get('destination')

        if destination:
            return {
                'command_type': 'navigation',
                'destination': destination,
                'confidence': nlu_result['intent']['confidence']
            }

        return None

    def interpret_manipulation_command(self, nlu_result):
        """Interpret manipulation command"""
        params = nlu_result['intent']['parameters']
        obj = params.get('object')

        if obj:
            return {
                'command_type': 'manipulation',
                'action': 'pick_up',  # Default action
                'object': obj,
                'confidence': nlu_result['intent']['confidence']
            }

        return None

    def interpret_control_command(self, nlu_result):
        """Interpret control command"""
        text = nlu_result['original_text'].lower()

        if 'stop' in text:
            return {
                'command_type': 'control',
                'action': 'stop',
                'confidence': nlu_result['intent']['confidence']
            }
        elif 'go' in text or 'move' in text:
            return {
                'command_type': 'control',
                'action': 'move',
                'confidence': nlu_result['intent']['confidence']
            }

        return None
```

### Dialogue Management

Dialogue management coordinates the flow of conversation between humans and robots:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
import json
from datetime import datetime
from collections import defaultdict, deque

class DialogueManagerNode(Node):
    def __init__(self):
        super().__init__('dialogue_manager_node')

        # Dialogue state
        self.dialogue_state = {
            'current_topic': 'greeting',
            'conversation_history': deque(maxlen=20),
            'user_context': {},
            'dialogue_acts': [],
            'turn_count': 0
        }

        # Dialogue policies
        self.dialogue_policies = {
            'greeting': self.handle_greeting,
            'question_answering': self.handle_question_answering,
            'task_execution': self.handle_task_execution,
            'small_talk': self.handle_small_talk,
            'farewell': self.handle_farewell
        }

        # Publishers and subscribers
        self.user_input_sub = self.create_subscription(
            String, 'user_input', self.user_input_callback, 10)
        self.system_output_pub = self.create_publisher(String, 'system_output', 10)
        self.dialogue_state_pub = self.create_publisher(String, 'dialogue_state', 10)

        # Knowledge base
        self.knowledge_base = KnowledgeBase()

        self.get_logger().info('Dialogue Manager Node initialized')

    def user_input_callback(self, msg):
        """Process user input and generate system response"""
        try:
            user_input_data = json.loads(msg.data)
            user_text = user_input_data.get('text', '')
            user_id = user_input_data.get('user_id', 'unknown')

            # Update user context
            self.dialogue_state['user_context'][user_id] = {
                'last_interaction': datetime.now().isoformat(),
                'preference': self.dialogue_state['user_context'].get(user_id, {}).get('preference', {})
            }

            # Determine dialogue act
            dialogue_act = self.classify_dialogue_act(user_text)

            # Update conversation history
            self.dialogue_state['conversation_history'].append({
                'speaker': 'user',
                'text': user_text,
                'dialogue_act': dialogue_act,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })

            # Determine appropriate response based on context and dialogue act
            response = self.generate_response(user_text, dialogue_act, user_id)

            # Update dialogue state
            self.dialogue_state['turn_count'] += 1
            self.dialogue_state['dialogue_acts'].append(dialogue_act)

            # Publish system response
            response_msg = String()
            response_msg.data = json.dumps({
                'response': response,
                'user_id': user_id,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.system_output_pub.publish(response_msg)

            # Publish dialogue state
            state_msg = String()
            state_msg.data = json.dumps(self.dialogue_state)
            self.dialogue_state_pub.publish(state_msg)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid user input format')

    def classify_dialogue_act(self, text):
        """Classify the dialogue act of user input"""
        text_lower = text.lower()

        # Simple classification based on keywords and patterns
        if any(word in text_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good evening']):
            return 'greeting'
        elif any(word in text_lower for word in ['what', 'how', 'when', 'where', 'who', 'why', 'tell me']):
            return 'question'
        elif any(word in text_lower for word in ['please', 'could you', 'can you', 'would you']):
            return 'request'
        elif any(word in text_lower for word in ['thank you', 'thanks', 'appreciate']):
            return 'appreciation'
        elif any(word in text_lower for word in ['bye', 'goodbye', 'see you', 'farewell']):
            return 'farewell'
        else:
            return 'statement'

    def generate_response(self, user_text, dialogue_act, user_id):
        """Generate appropriate response based on dialogue act and context"""
        # Determine current topic based on context
        if self.dialogue_state['turn_count'] == 0:
            self.dialogue_state['current_topic'] = 'greeting'
        elif dialogue_act == 'question':
            self.dialogue_state['current_topic'] = 'question_answering'
        elif dialogue_act == 'request':
            self.dialogue_state['current_topic'] = 'task_execution'
        elif dialogue_act == 'farewell':
            self.dialogue_state['current_topic'] = 'farewell'
        else:
            self.dialogue_state['current_topic'] = 'small_talk'

        # Generate response based on current topic
        if self.dialogue_state['current_topic'] in self.dialogue_policies:
            return self.dialogue_policies[self.dialogue_state['current_topic']](
                user_text, user_id
            )
        else:
            return self.handle_default_response(user_text)

    def handle_greeting(self, user_text, user_id):
        """Handle greeting dialogue act"""
        import random
        greetings = [
            "Hello! How can I assist you today?",
            "Hi there! What can I help you with?",
            "Greetings! I'm here to help. What do you need?",
            "Hello! Nice to meet you. How may I assist?"
        ]
        return random.choice(greetings)

    def handle_question_answering(self, user_text, user_id):
        """Handle question answering"""
        # Look up answer in knowledge base
        answer = self.knowledge_base.find_answer(user_text)

        if answer:
            return answer
        else:
            return "I'm not sure about that. Could you rephrase your question or ask something else?"

    def handle_task_execution(self, user_text, user_id):
        """Handle task execution requests"""
        # Parse the request to determine the task
        task = self.parse_task_request(user_text)

        if task:
            return f"I'll help you with {task}. How would you like me to proceed?"
        else:
            return "I can help with various tasks. Could you please specify what you'd like me to do?"

    def handle_small_talk(self, user_text, user_id):
        """Handle small talk and general conversation"""
        # For now, provide a friendly response
        responses = [
            "That's interesting. Tell me more!",
            "I see. How does that make you feel?",
            "That's a good point. What else would you like to discuss?",
            "I understand. Is there anything specific you'd like help with?"
        ]
        import random
        return random.choice(responses)

    def handle_farewell(self, user_text, user_id):
        """Handle farewell"""
        farewells = [
            "Goodbye! Feel free to ask if you need anything else.",
            "See you later! Have a great day!",
            "Farewell! I'm here whenever you need assistance.",
            "Bye for now! It was nice talking with you."
        ]
        import random
        return random.choice(farewells)

    def handle_default_response(self, user_text):
        """Handle default response for unknown dialogue acts"""
        return "I'm here to help. Could you please clarify what you need assistance with?"

    def parse_task_request(self, user_text):
        """Parse task request from user text"""
        # Simple parsing - in practice, this would be more sophisticated
        user_lower = user_text.lower()

        if 'move' in user_lower or 'go to' in user_lower:
            return 'navigation'
        elif 'pick up' in user_lower or 'grab' in user_lower:
            return 'manipulation'
        elif 'tell me' in user_lower or 'explain' in user_lower:
            return 'information'
        else:
            return None

class KnowledgeBase:
    def __init__(self):
        # Simple knowledge base - in practice, this would be a database or external service
        self.knowledge = {
            'robot capabilities': {
                'navigation': 'I can navigate to different locations in the environment.',
                'manipulation': 'I can pick up and place objects using my manipulator arm.',
                'conversation': 'I can engage in natural language conversations.',
                'perception': 'I can recognize objects, people, and understand the environment.'
            },
            'common questions': {
                'what can you do': 'I can navigate, manipulate objects, answer questions, and assist with various tasks.',
                'how do you work': 'I use AI and robotics technologies to perceive, plan, and act in the environment.',
                'what are your capabilities': 'I can move around, recognize objects and people, understand speech, and perform tasks.',
                'who created you': 'I am a robot designed for human-robot interaction and assistance.'
            }
        }

    def find_answer(self, question):
        """Find answer to question in knowledge base"""
        question_lower = question.lower()

        # Check common questions first
        for q, a in self.knowledge['common questions'].items():
            if q in question_lower:
                return a

        # Check capabilities
        for topic, info in self.knowledge['robot capabilities'].items():
            if topic in question_lower:
                return info

        return None  # No answer found

class ContextManager:
    def __init__(self):
        self.user_contexts = defaultdict(dict)
        self.conversation_contexts = defaultdict(list)

    def update_user_context(self, user_id, context_data):
        """Update context for specific user"""
        self.user_contexts[user_id].update(context_data)

    def get_user_context(self, user_id):
        """Get context for specific user"""
        return self.user_contexts.get(user_id, {})

    def add_conversation_turn(self, conversation_id, turn_data):
        """Add turn to conversation context"""
        self.conversation_contexts[conversation_id].append(turn_data)

    def get_conversation_context(self, conversation_id):
        """Get context for specific conversation"""
        return self.conversation_contexts.get(conversation_id, [])

    def clear_context(self, user_id, conversation_id):
        """Clear context for user and conversation"""
        if user_id in self.user_contexts:
            del self.user_contexts[user_id]
        if conversation_id in self.conversation_contexts:
            del self.conversation_contexts[conversation_id]
```

## Social Behavior and Adaptation

Social behavior enables robots to adapt their actions based on social context and human preferences.

### Social Behavior Modeling

```python
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist, Pose
from sensor_msgs.msg import LaserScan
import json
from collections import defaultdict
import math

class SocialBehaviorNode(Node):
    def __init__(self):
        super().__init__('social_behavior_node')

        # Social behavior parameters
        self.social_parameters = {
            'personality': 'helpful',  # helpful, formal, casual, etc.
            'formality_level': 0.5,    # 0.0 to 1.0
            'extroversion': 0.7,      # 0.0 to 1.0
            'patience_level': 0.8,    # 0.0 to 1.0
            'assertiveness': 0.6      # 0.0 to 1.0
        }

        # Social context
        self.social_context = {
            'number_of_people': 0,
            'activity_type': 'neutral',
            'environment_formality': 'casual',
            'time_of_day': 'daytime'
        }

        # Publishers and subscribers
        self.social_signal_sub = self.create_subscription(
            String, 'social_signals', self.social_signal_callback, 10)
        self.social_context_sub = self.create_subscription(
            String, 'social_context', self.social_context_callback, 10)
        self.laser_sub = self.create_subscription(
            LaserScan, 'scan', self.laser_callback, 10)

        self.behavior_pub = self.create_publisher(String, 'social_behavior', 10)
        self.motion_cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # Social behavior models
        self.behavior_models = {
            'greeting': GreetingBehavior(),
            'navigation': NavigationBehavior(),
            'conversation': ConversationBehavior(),
            'task_assistance': TaskAssistanceBehavior()
        }

        # Timer for behavior updates
        self.behavior_timer = self.create_timer(0.5, self.update_behavior)

        self.get_logger().info('Social Behavior Node initialized')

    def social_signal_callback(self, msg):
        """Process social signals and update behavior"""
        try:
            social_data = json.loads(msg.data)

            # Update social context based on signals
            self.social_context['number_of_people'] = len(social_data.get('detected_people', []))
            self.social_context['activity_type'] = social_data.get('activity_context', 'neutral')

            # Update behavior parameters based on social signals
            self.adapt_behavior_to_social_signals(social_data)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid social signal data')

    def social_context_callback(self, msg):
        """Update social context"""
        try:
            context_data = json.loads(msg.data)
            self.social_context.update(context_data)
        except json.JSONDecodeError:
            self.get_logger().error('Invalid social context data')

    def laser_callback(self, msg):
        """Process laser data for social context"""
        # Count number of people based on laser clusters
        people_count = self.count_people_from_laser(msg)
        self.social_context['number_of_people'] = people_count

    def count_people_from_laser(self, laser_msg):
        """Count people from laser scan using simple clustering"""
        # This is a simplified approach - real implementation would use people detection
        valid_ranges = [r for r in laser_msg.ranges if not math.isnan(r) and r < 3.0]
        return min(len(valid_ranges) // 10, 10)  # Rough estimate

    def adapt_behavior_to_social_signals(self, social_data):
        """Adapt behavior parameters based on social signals"""
        # Adjust formality based on detected social context
        if social_data.get('body_language', {}).get('posture') == 'formal':
            self.social_parameters['formality_level'] = min(1.0, self.social_parameters['formality_level'] + 0.1)

        # Adjust extroversion based on group size
        if self.social_context['number_of_people'] > 3:
            self.social_parameters['extroversion'] = min(1.0, self.social_parameters['extroversion'] + 0.2)
        else:
            self.social_parameters['extroversion'] = max(0.0, self.social_parameters['extroversion'] - 0.1)

        # Adjust patience based on interaction pace
        if social_data.get('interaction_pace', 'fast') == 'slow':
            self.social_parameters['patience_level'] = min(1.0, self.social_parameters['patience_level'] + 0.1)

    def update_behavior(self):
        """Update social behavior based on current context"""
        # Determine appropriate behavior based on context
        current_behavior = self.select_behavior()

        # Generate behavior command
        behavior_command = self.generate_behavior_command(current_behavior)

        # Publish behavior command
        behavior_msg = String()
        behavior_msg.data = json.dumps(behavior_command)
        self.behavior_pub.publish(behavior_msg)

        # Execute motion if applicable
        if 'motion_command' in behavior_command:
            twist_msg = Twist()
            cmd = behavior_command['motion_command']
            twist_msg.linear.x = cmd.get('linear_x', 0.0)
            twist_msg.linear.y = cmd.get('linear_y', 0.0)
            twist_msg.angular.z = cmd.get('angular_z', 0.0)
            self.motion_cmd_pub.publish(twist_msg)

    def select_behavior(self):
        """Select appropriate behavior based on context"""
        # Priority-based behavior selection
        if self.social_context['number_of_people'] == 0:
            return 'idle'
        elif self.social_context['number_of_people'] == 1:
            return 'one_on_one_interaction'
        elif self.social_context['number_of_people'] > 1 and self.social_context['number_of_people'] <= 4:
            return 'small_group_interaction'
        else:
            return 'large_group_interaction'

    def generate_behavior_command(self, behavior_type):
        """Generate command for specific behavior type"""
        command = {
            'behavior_type': behavior_type,
            'parameters': {},
            'social_signals': self.social_parameters,
            'context': self.social_context,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        if behavior_type == 'one_on_one_interaction':
            command['motion_command'] = self.behavior_models['navigation'].get_approach_command(
                self.social_parameters, self.social_context
            )
            command['greeting'] = self.behavior_models['greeting'].generate_greeting(
                self.social_parameters, self.social_context
            )
        elif behavior_type == 'small_group_interaction':
            command['motion_command'] = self.behavior_models['navigation'].get_group_positioning_command(
                self.social_parameters, self.social_context
            )
        elif behavior_type == 'large_group_interaction':
            command['motion_command'] = self.behavior_models['navigation'].get_peripheral_positioning_command(
                self.social_parameters, self.social_context
            )

        return command

class GreetingBehavior:
    def generate_greeting(self, social_params, context):
        """Generate appropriate greeting based on context"""
        import random

        formality = social_params['formality_level']
        extroversion = social_params['extroversion']

        if formality > 0.7:
            greetings = [
                "Good day! How may I assist you?",
                "Hello! I'm here to help. What do you need?",
                "Greetings! How can I be of service?"
            ]
        elif extroversion > 0.6:
            greetings = [
                "Hi there! Great to see you!",
                "Hello! What's up?",
                "Hey! I'm excited to help you today!"
            ]
        else:
            greetings = [
                "Hello.",
                "Hi, how can I help?",
                "Good to see you."
            ]

        return random.choice(greetings)

class NavigationBehavior:
    def get_approach_command(self, social_params, context):
        """Get navigation command for approaching one person"""
        formality = social_params['formality_level']
        personal_space = 1.0  # Base distance

        # Adjust distance based on formality
        if formality > 0.7:
            personal_space = 1.5  # More formal = more distance
        elif formality < 0.3:
            personal_space = 0.8  # Less formal = closer

        return {
            'linear_x': 0.3,  # Move forward slowly
            'linear_y': 0.0,
            'angular_z': 0.0,
            'target_distance': personal_space
        }

    def get_group_positioning_command(self, social_params, context):
        """Get navigation command for positioning in small group"""
        extroversion = social_params['extroversion']
        group_size = context['number_of_people']

        if extroversion > 0.7:
            # More extroverted - move closer to group center
            return {
                'linear_x': 0.1,
                'linear_y': 0.0,
                'angular_z': 0.1,
                'target_position': 'center'
            }
        else:
            # Less extroverted - stay at edge
            return {
                'linear_x': 0.0,
                'linear_y': 0.0,
                'angular_z': -0.1,
                'target_position': 'periphery'
            }

    def get_peripheral_positioning_command(self, social_params, context):
        """Get navigation command for positioning in large group"""
        # In large groups, stay at periphery to avoid crowding
        return {
            'linear_x': -0.1,  # Move away slightly
            'linear_y': 0.0,
            'angular_z': 0.0,
            'target_position': 'periphery'
        }

class ConversationBehavior:
    def __init__(self):
        self.response_templates = {
            'engagement': [
                "That's interesting! Could you tell me more?",
                "I see. How does that make you feel?",
                "That's a good point. What else can you tell me about that?"
            ],
            'transition': [
                "That reminds me of something else...",
                "Speaking of which...",
                "On a related note..."
            ],
            'closure': [
                "It was great talking with you!",
                "Thank you for the interesting conversation!",
                "I enjoyed our discussion!"
            ]
        }

    def generate_response(self, context, turn_type):
        """Generate appropriate conversational response"""
        import random

        if turn_type == 'engagement':
            return random.choice(self.response_templates['engagement'])
        elif turn_type == 'transition':
            return random.choice(self.response_templates['transition'])
        elif turn_type == 'closure':
            return random.choice(self.response_templates['closure'])
        else:
            return "I'm listening. Please continue."

class TaskAssistanceBehavior:
    def __init__(self):
        self.assistance_strategies = {
            'demonstration': self.provide_demonstration,
            'verbal_guidance': self.provide_verbal_guidance,
            'physical_assistance': self.provide_physical_assistance,
            'monitoring': self.provide_monitoring
        }

    def provide_demonstration(self, task, user_skill_level):
        """Provide task demonstration"""
        return {
            'action': 'demonstrate',
            'task': task,
            'speed': 'slow' if user_skill_level == 'beginner' else 'normal'
        }

    def provide_verbal_guidance(self, task, user_skill_level):
        """Provide verbal guidance for task"""
        return {
            'action': 'guide',
            'task': task,
            'detail_level': 'high' if user_skill_level == 'beginner' else 'medium'
        }

    def provide_physical_assistance(self, task, user_skill_level):
        """Provide physical assistance with task"""
        return {
            'action': 'assist',
            'task': task,
            'assistance_level': 'high' if user_skill_level == 'beginner' else 'low'
        }

    def provide_monitoring(self, task, user_skill_level):
        """Provide monitoring of task progress"""
        return {
            'action': 'monitor',
            'task': task,
            'check_frequency': 'high' if user_skill_level == 'beginner' else 'normal'
        }
```

### Cultural Adaptation

Cultural adaptation enables robots to adjust their behavior according to different cultural norms and expectations:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
import json

class CulturalAdaptationNode(Node):
    def __init__(self):
        super().__init__('cultural_adaptation_node')

        # Cultural parameters
        self.cultural_context = {
            'country': 'default',
            'region': 'default',
            'specific_culture': 'default',
            'cultural_dimensions': {}
        }

        # Cultural adaptation parameters
        self.cultural_params = {
            'power_distance': 0.5,      # How hierarchical should interactions be
            'individualism': 0.5,       # Individual vs collective focus
            'masculinity': 0.5,         # Competitive vs cooperative
            'uncertainty_avoidance': 0.5, # Preference for structure vs flexibility
            'long_term_orientation': 0.5, # Focus on future vs present
            'indulgence': 0.5          # Restrained vs indulgent
        }

        # Publishers and subscribers
        self.cultural_context_sub = self.create_subscription(
            String, 'cultural_context', self.cultural_context_callback, 10)
        self.social_behavior_sub = self.create_subscription(
            String, 'social_behavior', self.social_behavior_callback, 10)

        self.adapted_behavior_pub = self.create_publisher(String, 'adapted_behavior', 10)
        self.cultural_status_pub = self.create_publisher(String, 'cultural_status', 10)

        # Cultural adaptation rules
        self.cultural_adaptation_rules = CulturalAdaptationRules()

        self.get_logger().info('Cultural Adaptation Node initialized')

    def cultural_context_callback(self, msg):
        """Update cultural context"""
        try:
            context_data = json.loads(msg.data)
            self.cultural_context.update(context_data)

            # Update cultural parameters based on new context
            self.update_cultural_parameters()

        except json.JSONDecodeError:
            self.get_logger().error('Invalid cultural context data')

    def social_behavior_callback(self, msg):
        """Process social behavior and adapt to cultural context"""
        try:
            behavior_data = json.loads(msg.data)

            # Adapt behavior to cultural context
            adapted_behavior = self.adapt_behavior_to_culture(behavior_data)

            # Publish adapted behavior
            adapted_msg = String()
            adapted_msg.data = json.dumps(adapted_behavior)
            self.adapted_behavior_pub.publish(adapted_msg)

            # Publish cultural status
            status_msg = String()
            status_msg.data = json.dumps({
                'cultural_context': self.cultural_context,
                'cultural_params': self.cultural_params,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.cultural_status_pub.publish(status_msg)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid social behavior data')

    def update_cultural_parameters(self):
        """Update cultural parameters based on cultural context"""
        culture = self.cultural_context['specific_culture']

        # Load cultural dimensions for specific culture
        cultural_dims = self.get_cultural_dimensions(culture)
        self.cultural_params.update(cultural_dims)

    def get_cultural_dimensions(self, culture):
        """Get cultural dimensions for specific culture"""
        # Based on Hofstede's cultural dimensions model
        cultural_dimensions = {
            'default': {
                'power_distance': 0.5,
                'individualism': 0.5,
                'masculinity': 0.5,
                'uncertainty_avoidance': 0.5,
                'long_term_orientation': 0.5,
                'indulgence': 0.5
            },
            'japanese': {
                'power_distance': 0.8,
                'individualism': 0.2,
                'masculinity': 0.9,
                'uncertainty_avoidance': 0.8,
                'long_term_orientation': 0.9,
                'indulgence': 0.4
            },
            'german': {
                'power_distance': 0.3,
                'individualism': 0.7,
                'masculinity': 0.6,
                'uncertainty_avoidance': 0.9,
                'long_term_orientation': 0.8,
                'indulgence': 0.4
            },
            'swedish': {
                'power_distance': 0.2,
                'individualism': 0.9,
                'masculinity': 0.5,
                'uncertainty_avoidance': 0.3,
                'long_term_orientation': 0.8,
                'indulgence': 0.7
            },
            'saudi_arabian': {
                'power_distance': 0.9,
                'individualism': 0.1,
                'masculinity': 0.8,
                'uncertainty_avoidance': 0.7,
                'long_term_orientation': 0.5,
                'indulgence': 0.3
            },
            'chinese': {
                'power_distance': 0.8,
                'individualism': 0.2,
                'masculinity': 0.6,
                'uncertainty_avoidance': 0.4,
                'long_term_orientation': 0.9,
                'indulgence': 0.3
            }
        }

        return cultural_dimensions.get(culture, cultural_dimensions['default'])

    def adapt_behavior_to_culture(self, behavior_data):
        """Adapt behavior to cultural context"""
        adapted_behavior = behavior_data.copy()
        culture = self.cultural_context['specific_culture']

        # Apply cultural adaptation rules
        adapted_behavior = self.cultural_adaptation_rules.adapt_greeting(
            adapted_behavior, self.cultural_params
        )

        adapted_behavior = self.cultural_adaptation_rules.adapt_interaction_style(
            adapted_behavior, self.cultural_params
        )

        adapted_behavior = self.cultural_adaptation_rules.adapt_communication_style(
            adapted_behavior, self.cultural_params
        )

        # Add cultural metadata
        adapted_behavior['cultural_adaptation'] = {
            'original_culture': self.cultural_context['specific_culture'],
            'applied_rules': [],
            'adaptation_level': self.calculate_adaptation_level()
        }

        return adapted_behavior

    def calculate_adaptation_level(self):
        """Calculate level of cultural adaptation applied"""
        # This would be based on how many cultural parameters were adjusted
        adjusted_params = sum(1 for param in self.cultural_params.values() if param != 0.5)
        return min(1.0, adjusted_params / len(self.cultural_params))

class CulturalAdaptationRules:
    def __init__(self):
        pass

    def adapt_greeting(self, behavior, cultural_params):
        """Adapt greeting behavior to culture"""
        if cultural_params['power_distance'] > 0.7:
            # High power distance cultures prefer formal greetings
            if 'greeting' in behavior:
                behavior['greeting'] = self.make_greeting_more_formal(behavior['greeting'])
        elif cultural_params['power_distance'] < 0.3:
            # Low power distance cultures prefer informal greetings
            if 'greeting' in behavior:
                behavior['greeting'] = self.make_greeting_more_informal(behavior['greeting'])

        return behavior

    def make_greeting_more_formal(self, greeting):
        """Make greeting more formal"""
        formal_prefixes = ["Respected", "Honored", "Dear"]
        import random
        return f"{random.choice(formal_prefixes)} {greeting}"

    def make_greeting_more_informal(self, greeting):
        """Make greeting more informal"""
        informal_greetings = ["Hey", "Hi", "Hello"]
        import random
        return greeting.replace("Hello", random.choice(informal_greetings))

    def adapt_interaction_style(self, behavior, cultural_params):
        """Adapt interaction style to culture"""
        # In collectivistic cultures, emphasize group harmony
        if cultural_params['individualism'] < 0.3:
            if 'response' in behavior:
                behavior['response'] = self.emphasize_group_in_response(behavior['response'])

        # In high uncertainty avoidance cultures, provide more structure
        if cultural_params['uncertainty_avoidance'] > 0.7:
            if 'instructions' in behavior:
                behavior['instructions'] = self.add_structure_to_instructions(behavior['instructions'])

        return behavior

    def emphasize_group_in_response(self, response):
        """Emphasize group in response"""
        group_phrases = [" as a team", " together", " in our community"]
        import random
        return response + random.choice(group_phrases)

    def add_structure_to_instructions(self, instructions):
        """Add more structure to instructions"""
        structured_instructions = f"Please follow these steps: 1) {instructions}"
        return structured_instructions

    def adapt_communication_style(self, behavior, cultural_params):
        """Adapt communication style to culture"""
        # In high-context cultures, be more indirect
        if cultural_params['long_term_orientation'] > 0.7:  # Often correlates with high-context
            if 'response' in behavior:
                behavior['response'] = self.make_response_more_indirect(behavior['response'])

        # In masculine cultures, be more direct about achievements
        if cultural_params['masculinity'] > 0.7:
            if 'feedback' in behavior:
                behavior['feedback'] = self.add_achievement_focus(behavior['feedback'])

        return behavior

    def make_response_more_indirect(self, response):
        """Make response more indirect (high-context culture)"""
        indirect_phrases = ["Perhaps we could consider", "It might be beneficial to", "One approach could be"]
        import random
        return f"{random.choice(indirect_phrases)} {response.lower()}"

    def add_achievement_focus(self, feedback):
        """Add focus on achievements and results"""
        achievement_phrases = ["This will help you achieve", "This leads to better results", "This maximizes performance"]
        import random
        return f"{random.choice(achievement_phrases)}: {feedback}"

class CulturalLearningNode(Node):
    def __init__(self):
        super().__init__('cultural_learning_node')

        # Cultural learning components
        self.cultural_preferences = {}
        self.interaction_history = []
        self.cultural_feedback = {}

        # Publishers and subscribers
        self.interaction_feedback_sub = self.create_subscription(
            String, 'interaction_feedback', self.interaction_feedback_callback, 10)
        self.cultural_preference_pub = self.create_publisher(String, 'cultural_preference', 10)

        # Timer for cultural learning
        self.learning_timer = self.create_timer(5.0, self.update_cultural_model)

        self.get_logger().info('Cultural Learning Node initialized')

    def interaction_feedback_callback(self, msg):
        """Process interaction feedback for cultural learning"""
        try:
            feedback_data = json.loads(msg.data)
            user_id = feedback_data.get('user_id')
            cultural_feedback = feedback_data.get('cultural_feedback', {})

            # Store feedback for learning
            if user_id not in self.cultural_feedback:
                self.cultural_feedback[user_id] = []
            self.cultural_feedback[user_id].append(cultural_feedback)

            # Update interaction history
            self.interaction_history.append({
                'user_id': user_id,
                'feedback': cultural_feedback,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })

        except json.JSONDecodeError:
            self.get_logger().error('Invalid feedback data')

    def update_cultural_model(self):
        """Update cultural model based on interaction history"""
        # Analyze interaction patterns to learn cultural preferences
        for user_id, feedback_list in self.cultural_feedback.items():
            if len(feedback_list) > 5:  # Enough data to learn
                learned_preferences = self.analyze_cultural_preferences(feedback_list)
                self.cultural_preferences[user_id] = learned_preferences

                # Publish learned preferences
                pref_msg = String()
                pref_msg.data = json.dumps({
                    'user_id': user_id,
                    'preferences': learned_preferences,
                    'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
                })
                self.cultural_preference_pub.publish(pref_msg)

    def analyze_cultural_preferences(self, feedback_list):
        """Analyze feedback to learn cultural preferences"""
        preferences = {
            'preferred_distance': 1.0,
            'formality_level': 0.5,
            'communication_style': 'neutral',
            'interaction_frequency': 'moderate'
        }

        # Simple analysis - in practice, this would use ML
        formality_scores = [f.get('formality_comfort', 0.5) for f in feedback_list if 'formality_comfort' in f]
        if formality_scores:
            preferences['formality_level'] = sum(formality_scores) / len(formality_scores)

        return preferences
```

## Safety and Ethical Considerations

Safety and ethics are paramount in human-robot interaction, ensuring that robots behave appropriately and protect human well-being.

### Safety Protocols

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from sensor_msgs.msg import LaserScan, PointCloud2
from geometry_msgs.msg import Twist, Pose
from nav_msgs.msg import Odometry
import json
import math
import threading
from enum import Enum

class SafetyLevel(Enum):
    SAFE = "safe"
    WARNING = "warning"
    DANGEROUS = "dangerous"
    EMERGENCY = "emergency"

class SafetyProtocolNode(Node):
    def __init__(self):
        super().__init__('safety_protocol_node')

        # Safety parameters
        self.safety_thresholds = {
            'min_proximity_distance': 0.5,  # meters
            'max_velocity': 0.5,            # m/s
            'max_acceleration': 0.3,        # m/s²
            'max_force': 20.0,              # Newtons
            'max_torque': 5.0               # Newton-meters
        }

        # Current safety state
        self.safety_state = {
            'level': SafetyLevel.SAFE,
            'risk_factors': [],
            'safety_violations': [],
            'emergency_active': False
        }

        # Publishers and subscribers
        self.laser_sub = self.create_subscription(
            LaserScan, 'scan', self.laser_callback, 10)
        self.odom_sub = self.create_subscription(
            Odometry, 'odom', self.odom_callback, 10)
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)
        self.force_torque_sub = self.create_subscription(
            WrenchStamped, 'wrench', self.force_torque_callback, 10)

        self.safety_status_pub = self.create_publisher(String, 'safety_status', 10)
        self.emergency_stop_pub = self.create_publisher(Bool, 'emergency_stop', 10)
        self.safety_cmd_pub = self.create_publisher(Twist, 'safety_cmd', 10)

        # Robot state
        self.robot_velocity = Twist()
        self.robot_pose = Pose()
        self.joint_states = {}
        self.force_torque = None

        # Safety monitoring
        self.safety_lock = threading.Lock()
        self.safety_timer = self.create_timer(0.1, self.safety_monitor)

        self.get_logger().info('Safety Protocol Node initialized')

    def laser_callback(self, msg):
        """Process laser scan for safety monitoring"""
        with self.safety_lock:
            # Check for proximity violations
            min_distance = min([r for r in msg.ranges if not math.isnan(r)], default=float('inf'))

            if min_distance < self.safety_thresholds['min_proximity_distance']:
                self.add_safety_violation('proximity_violation', {
                    'distance': min_distance,
                    'threshold': self.safety_thresholds['min_proximity_distance']
                })

    def odom_callback(self, msg):
        """Process odometry for velocity monitoring"""
        with self.safety_lock:
            self.robot_pose = msg.pose.pose
            self.robot_velocity = msg.twist.twist

            # Check velocity limits
            linear_speed = math.sqrt(
                self.robot_velocity.linear.x**2 +
                self.robot_velocity.linear.y**2 +
                self.robot_velocity.linear.z**2
            )

            if linear_speed > self.safety_thresholds['max_velocity']:
                self.add_safety_violation('velocity_violation', {
                    'speed': linear_speed,
                    'threshold': self.safety_thresholds['max_velocity']
                })

            # Check acceleration limits
            if hasattr(self, 'prev_velocity'):
                dt = 0.1  # Assuming 10Hz update rate
                acceleration = (linear_speed - self.prev_speed) / dt

                if acceleration > self.safety_thresholds['max_acceleration']:
                    self.add_safety_violation('acceleration_violation', {
                        'acceleration': acceleration,
                        'threshold': self.safety_thresholds['max_acceleration']
                    })

            self.prev_velocity = self.robot_velocity
            self.prev_speed = linear_speed

    def joint_state_callback(self, msg):
        """Process joint states for safety monitoring"""
        with self.safety_lock:
            self.joint_states = dict(zip(msg.name, msg.position))

            # Check joint limits and velocities
            if msg.velocity:
                joint_velocities = dict(zip(msg.name, msg.velocity))
                for joint_name, velocity in joint_velocities.items():
                    if abs(velocity) > 2.0:  # Example threshold
                        self.add_safety_violation('joint_velocity_violation', {
                            'joint': joint_name,
                            'velocity': abs(velocity),
                            'threshold': 2.0
                        })

    def force_torque_callback(self, msg):
        """Process force/torque data for safety monitoring"""
        with self.safety_lock:
            self.force_torque = msg

            # Check force limits
            force_magnitude = math.sqrt(
                msg.wrench.force.x**2 +
                msg.wrench.force.y**2 +
                msg.wrench.force.z**2
            )

            if force_magnitude > self.safety_thresholds['max_force']:
                self.add_safety_violation('force_violation', {
                    'force': force_magnitude,
                    'threshold': self.safety_thresholds['max_force']
                })

            # Check torque limits
            torque_magnitude = math.sqrt(
                msg.wrench.torque.x**2 +
                msg.wrench.torque.y**2 +
                msg.wrench.torque.z**2
            )

            if torque_magnitude > self.safety_thresholds['max_torque']:
                self.add_safety_violation('torque_violation', {
                    'torque': torque_magnitude,
                    'threshold': self.safety_thresholds['max_torque']
                })

    def safety_monitor(self):
        """Main safety monitoring loop"""
        with self.safety_lock:
            # Update safety level based on violations
            self.update_safety_level()

            # Take appropriate action based on safety level
            self.take_safety_action()

            # Publish safety status
            status_msg = String()
            status_msg.data = json.dumps({
                'safety_level': self.safety_state['level'].value,
                'violations': self.safety_state['safety_violations'],
                'risk_factors': self.safety_state['risk_factors'],
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.safety_status_pub.publish(status_msg)

    def update_safety_level(self):
        """Update safety level based on current state"""
        violations = self.safety_state['safety_violations']

        if any(v['type'] == 'emergency' for v in violations):
            self.safety_state['level'] = SafetyLevel.EMERGENCY
        elif len([v for v in violations if v['severity'] == 'high']) > 0:
            self.safety_state['level'] = SafetyLevel.DANGEROUS
        elif len(violations) > 0:
            self.safety_state['level'] = SafetyLevel.WARNING
        else:
            self.safety_state['level'] = SafetyLevel.SAFE

    def take_safety_action(self):
        """Take appropriate safety action based on safety level"""
        if self.safety_state['level'] == SafetyLevel.EMERGENCY:
            self.trigger_emergency_stop()
        elif self.safety_state['level'] == SafetyLevel.DANGEROUS:
            self.execute_dangerous_mode()
        elif self.safety_state['level'] == SafetyLevel.WARNING:
            self.execute_warning_mode()
        # SAFE level requires no special action

    def trigger_emergency_stop(self):
        """Trigger emergency stop"""
        if not self.safety_state['emergency_active']:
            self.safety_state['emergency_active'] = True

            # Publish emergency stop
            stop_msg = Bool()
            stop_msg.data = True
            self.emergency_stop_pub.publish(stop_msg)

            self.get_logger().error('EMERGENCY STOP TRIGGERED')

    def execute_dangerous_mode(self):
        """Execute dangerous mode safety measures"""
        # Reduce speed significantly
        slow_cmd = Twist()
        slow_cmd.linear.x = min(0.1, abs(self.robot_velocity.linear.x) * 0.5)
        slow_cmd.angular.z = min(0.1, abs(self.robot_velocity.angular.z) * 0.5)
        self.safety_cmd_pub.publish(slow_cmd)

    def execute_warning_mode(self):
        """Execute warning mode safety measures"""
        # Issue warning but continue operation
        self.get_logger().warn('Safety warning: continuing with caution')

    def add_safety_violation(self, violation_type, details):
        """Add safety violation to state"""
        violation = {
            'type': violation_type,
            'details': details,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0],
            'severity': self.assess_violation_severity(violation_type)
        }

        self.safety_state['safety_violations'].append(violation)

        # Keep violations list to reasonable size
        if len(self.safety_state['safety_violations']) > 50:
            self.safety_state['safety_violations'] = self.safety_state['safety_violations'][-25:]

    def assess_violation_severity(self, violation_type):
        """Assess severity of safety violation"""
        high_severity = ['force_violation', 'torque_violation', 'proximity_violation']
        medium_severity = ['velocity_violation', 'acceleration_violation']

        if violation_type in high_severity:
            return 'high'
        elif violation_type in medium_severity:
            return 'medium'
        else:
            return 'low'

class EthicalDecisionNode(Node):
    def __init__(self):
        super().__init__('ethical_decision_node')

        # Ethical principles
        self.ethical_principles = {
            'beneficence': 0.9,      # Do good
            'non_malfeasance': 1.0,  # Do no harm
            'autonomy': 0.8,         # Respect human autonomy
            'justice': 0.7,          # Fair treatment
            'veracity': 0.9          # Truthfulness
        }

        # Ethical decision factors
        self.decision_factors = {
            'harm_to_human': 0.0,
            'benefit_to_human': 0.0,
            'respect_for_autonomy': 0.0,
            'fairness': 0.0,
            'transparency': 0.0
        }

        # Publishers and subscribers
        self.ethical_request_sub = self.create_subscription(
            String, 'ethical_decision_request', self.ethical_request_callback, 10)
        self.ethical_decision_pub = self.create_publisher(String, 'ethical_decision', 10)

        self.get_logger().info('Ethical Decision Node initialized')

    def ethical_request_callback(self, msg):
        """Process ethical decision request"""
        try:
            request_data = json.loads(msg.data)
            scenario = request_data.get('scenario', {})
            action_options = request_data.get('action_options', [])

            # Evaluate each action option ethically
            ethical_analysis = self.evaluate_ethical_options(action_options, scenario)

            # Select most ethical option
            best_option = self.select_most_ethical_option(ethical_analysis)

            # Publish ethical decision
            decision_msg = String()
            decision_msg.data = json.dumps({
                'selected_option': best_option,
                'ethical_analysis': ethical_analysis,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.ethical_decision_pub.publish(decision_msg)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid ethical request format')

    def evaluate_ethical_options(self, action_options, scenario):
        """Evaluate action options using ethical principles"""
        analysis = []

        for option in action_options:
            evaluation = {
                'option': option,
                'principle_scores': {},
                'overall_score': 0.0
            }

            # Evaluate against each ethical principle
            for principle, weight in self.ethical_principles.items():
                score = self.evaluate_action_for_principle(option, scenario, principle)
                evaluation['principle_scores'][principle] = score * weight

            # Calculate overall score
            total_weight = sum(self.ethical_principles.values())
            evaluation['overall_score'] = sum(evaluation['principle_scores'].values()) / total_weight if total_weight > 0 else 0.0

            analysis.append(evaluation)

        return analysis

    def evaluate_action_for_principle(self, action, scenario, principle):
        """Evaluate action for specific ethical principle"""
        # This is a simplified evaluation - in practice, this would be much more complex
        if principle == 'non_malfeasance':  # Do no harm
            # Check if action could cause harm
            potential_harm = scenario.get('potential_harm', 0.0)
            return max(0.0, 1.0 - potential_harm)  # Lower harm = higher score

        elif principle == 'beneficence':  # Do good
            # Check if action provides benefit
            potential_benefit = scenario.get('potential_benefit', 0.0)
            return min(1.0, potential_benefit)  # Higher benefit = higher score

        elif principle == 'autonomy':  # Respect autonomy
            # Check if action respects human autonomy
            autonomy_respect = scenario.get('autonomy_respect', 0.5)
            return autonomy_respect

        elif principle == 'justice':  # Fairness
            # Check if action is fair
            fairness_score = scenario.get('fairness_score', 0.5)
            return fairness_score

        elif principle == 'veracity':  # Truthfulness
            # Check if action involves truthfulness
            truthfulness_score = scenario.get('truthfulness_score', 0.5)
            return truthfulness_score

        return 0.5  # Default score

    def select_most_ethical_option(self, ethical_analysis):
        """Select the most ethical action option"""
        if not ethical_analysis:
            return None

        # Select option with highest overall score
        best_option = max(ethical_analysis, key=lambda x: x['overall_score'])
        return best_option['option']

class PrivacyProtectionNode(Node):
    def __init__(self):
        super().__init__('privacy_protection_node')

        # Privacy protection parameters
        self.privacy_settings = {
            'data_collection_consent': True,
            'face_recognition_enabled': True,
            'voice_recording_enabled': True,
            'data_retention_days': 30,
            'data_sharing_consent': False
        }

        # Publishers and subscribers
        self.privacy_request_sub = self.create_subscription(
            String, 'privacy_request', self.privacy_request_callback, 10)
        self.privacy_status_pub = self.create_publisher(String, 'privacy_status', 10)

        self.get_logger().info('Privacy Protection Node initialized')

    def privacy_request_callback(self, msg):
        """Process privacy-related requests"""
        try:
            request_data = json.loads(msg.data)
            request_type = request_data.get('request_type')

            if request_type == 'get_privacy_settings':
                self.publish_privacy_settings()
            elif request_type == 'update_consent':
                self.update_consent(request_data.get('consent_data', {}))
            elif request_type == 'data_deletion':
                self.handle_data_deletion(request_data.get('user_id'))

        except json.JSONDecodeError:
            self.get_logger().error('Invalid privacy request format')

    def publish_privacy_settings(self):
        """Publish current privacy settings"""
        settings_msg = String()
        settings_msg.data = json.dumps({
            'settings': self.privacy_settings,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        })
        self.privacy_status_pub.publish(settings_msg)

    def update_consent(self, consent_data):
        """Update user consent settings"""
        self.privacy_settings.update(consent_data)
        self.get_logger().info(f'Updated privacy settings: {consent_data}')

    def handle_data_deletion(self, user_id):
        """Handle request for data deletion"""
        # This would implement data deletion procedures
        self.get_logger().info(f'Data deletion requested for user: {user_id}')
```

## Summary

Human-Robot Interaction and Social Intelligence are fundamental capabilities that enable robots to work effectively alongside humans in shared environments. This chapter has explored several key aspects:

1. **Social Perception**: The ability to recognize and interpret human social signals including facial expressions, gestures, body language, and vocal cues.

2. **Proxemics and Personal Space**: Understanding and respecting human spatial preferences and cultural differences in personal space requirements.

3. **Natural Language Interaction**: Enabling communication through speech recognition, natural language understanding, and dialogue management.

4. **Social Behavior Modeling**: Creating adaptive behaviors that respond appropriately to social context and human preferences.

5. **Cultural Adaptation**: Adjusting behavior to respect different cultural norms and expectations.

6. **Safety and Ethics**: Ensuring that human-robot interactions are safe, ethical, and respectful of privacy.

The development of sophisticated HRI systems requires careful consideration of human psychology, social norms, and cultural differences. As robots become more prevalent in human environments, these social intelligence capabilities will become increasingly important for creating positive and effective human-robot partnerships.

Future HRI systems will likely incorporate even more sophisticated social understanding, including theory of mind capabilities that allow robots to understand human mental states, emotions, and intentions more deeply. This will enable robots to form more natural and intuitive partnerships with humans across diverse cultural and social contexts.