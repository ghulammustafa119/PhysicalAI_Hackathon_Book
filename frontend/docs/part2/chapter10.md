---
sidebar_position: 6
title: Chapter 10 - Human-Robot Interaction
---

# Chapter 10: Human-Robot Interaction

## Introduction to Human-Robot Interaction

Human-Robot Interaction (HRI) is an interdisciplinary field that studies the design, development, and evaluation of robots that interact with humans. Unlike traditional automation, HRI focuses on creating robots that can work alongside humans, understand human intentions, and adapt their behavior to human preferences and social norms.

### Historical Context and Evolution

HRI has evolved significantly since the early days of industrial robotics. Initially, robots were designed to operate in isolation from humans, performing repetitive tasks in controlled environments. However, as robotics technology advanced and became more accessible, the focus shifted toward collaborative robots (cobots) that could work safely alongside humans.

The field draws from multiple disciplines including psychology, sociology, cognitive science, computer science, and robotics engineering. Early HRI research focused on safety and basic communication, but modern HRI encompasses complex social interactions, emotional intelligence, and adaptive behaviors.

### Key Challenges in HRI

Modern HRI faces several significant challenges:

- **Social Acceptance**: Robots must behave in ways that are intuitive and acceptable to humans
- **Trust Building**: Establishing trust between humans and robots through reliable and predictable behavior
- **Context Awareness**: Understanding the social and environmental context of interactions
- **Adaptation**: Learning and adapting to individual user preferences and capabilities
- **Safety**: Ensuring physical and psychological safety during human-robot interactions
- **Natural Communication**: Developing intuitive communication channels that mirror human-human interaction

## Communication Modalities

Effective HRI relies on multiple communication channels that mirror natural human communication patterns.

### Natural Language Processing

Natural language serves as the primary communication modality for many HRI applications. Modern robots utilize advanced NLP techniques to understand and generate human language.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
import speech_recognition as sr
import pyttsx3

class HRICommunicationNode(Node):
    def __init__(self):
        super().__init__('hri_communication_node')

        # Publishers and subscribers
        self.speech_pub = self.create_publisher(String, 'robot_speech', 10)
        self.text_pub = self.create_publisher(String, 'robot_text', 10)
        self.audio_sub = self.create_subscription(AudioData, 'audio_input', self.audio_callback, 10)

        # Speech recognition setup
        self.recognizer = sr.Recognizer()
        self.tts_engine = pyttsx3.init()

        # Start listening
        self.get_logger().info('HRI Communication Node initialized')

    def audio_callback(self, msg):
        """Process incoming audio data"""
        try:
            # Convert audio data to text
            audio_data = sr.AudioData(msg.data, sample_rate=16000, sample_width=2)
            text = self.recognizer.recognize_google(audio_data)

            # Process the recognized text
            response = self.process_natural_language(text)

            # Speak the response
            self.speak(response)

        except Exception as e:
            self.get_logger().error(f'Audio processing error: {str(e)}')

    def process_natural_language(self, text):
        """Process natural language input and generate response"""
        # Implement NLP processing logic here
        # This could involve intent recognition, entity extraction, etc.
        if "hello" in text.lower():
            return "Hello! How can I assist you today?"
        elif "weather" in text.lower():
            return "I can check the weather for you. What location are you interested in?"
        else:
            return f"I understood you said: '{text}'. How can I help?"

    def speak(self, text):
        """Generate speech output"""
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()

        # Also publish to ROS topic
        msg = String()
        msg.data = text
        self.speech_pub.publish(msg)
```

### Gesture Recognition and Interpretation

Gestures provide a rich channel for human-robot communication, especially in collaborative environments where verbal communication might be impractical.

```python
import cv2
import numpy as np
from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
import mediapipe as mp

class GestureRecognitionNode(Node):
    def __init__(self):
        super().__init__('gesture_recognition_node')

        # Camera subscriber
        self.image_sub = self.create_subscription(Image, 'camera/image_raw', self.image_callback, 10)
        self.gesture_pub = self.create_publisher(Point, 'gesture_position', 10)

        # Initialize MediaPipe for hand tracking
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        self.mp_drawing = mp.solutions.drawing_utils

        self.get_logger().info('Gesture Recognition Node initialized')

    def image_callback(self, msg):
        """Process incoming image data for gesture recognition"""
        try:
            # Convert ROS Image to OpenCV format
            # This is a simplified example - actual conversion may vary
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Process the image for hand detection
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_image)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Extract key points (e.g., index finger tip)
                    index_finger_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]

                    # Calculate position relative to image
                    x = int(index_finger_tip.x * cv_image.shape[1])
                    y = int(index_finger_tip.y * cv_image.shape[0])

                    # Publish gesture position
                    point_msg = Point()
                    point_msg.x = x
                    point_msg.y = y
                    point_msg.z = 0.0  # Depth could be estimated
                    self.gesture_pub.publish(point_msg)

                    # Draw landmarks on image
                    self.mp_drawing.draw_landmarks(cv_image, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            # Display the processed image (optional)
            cv2.imshow('Gesture Recognition', cv_image)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f'Gesture recognition error: {str(e)}')
```

### Visual Communication and Social Cues

Robots can communicate through visual cues such as LED indicators, screen displays, eye movements, and body posture.

```python
from std_msgs.msg import ColorRGBA
from geometry_msgs.msg import Vector3
from visualization_msgs.msg import Marker

class VisualCommunicationNode(Node):
    def __init__(self):
        super().__init__('visual_communication_node')

        # Publishers for different visual elements
        self.led_pub = self.create_publisher(ColorRGBA, 'robot_led', 10)
        self.display_pub = self.create_publisher(String, 'robot_display', 10)
        self.eye_control_pub = self.create_publisher(Vector3, 'eye_direction', 10)
        self.emotion_pub = self.create_publisher(Marker, 'emotion_visualization', 10)

        self.current_emotion = "neutral"

        self.get_logger().info('Visual Communication Node initialized')

    def set_emotion(self, emotion):
        """Set robot's emotional state and visualize it"""
        self.current_emotion = emotion

        # Set LED color based on emotion
        led_color = ColorRGBA()
        if emotion == "happy":
            led_color.r = 0.0
            led_color.g = 1.0
            led_color.b = 0.0
            led_color.a = 1.0
        elif emotion == "sad":
            led_color.r = 0.0
            led_color.g = 0.0
            led_color.b = 1.0
            led_color.a = 1.0
        elif emotion == "excited":
            led_color.r = 1.0
            led_color.g = 1.0
            led_color.b = 0.0
            led_color.a = 1.0
        else:  # neutral
            led_color.r = 0.5
            led_color.g = 0.5
            led_color.b = 0.5
            led_color.a = 1.0

        self.led_pub.publish(led_color)

        # Update display message
        display_msg = String()
        display_msg.data = f"I'm feeling {emotion}"
        self.display_pub.publish(display_msg)

    def look_at_point(self, x, y, z):
        """Direct robot's gaze toward a specific point"""
        eye_direction = Vector3()
        eye_direction.x = x
        eye_direction.y = y
        eye_direction.z = z
        self.eye_control_pub.publish(eye_direction)

    def express_emotion_visually(self):
        """Create visual markers to represent emotions"""
        marker = Marker()
        marker.header.frame_id = "base_link"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD

        # Set size and color based on emotion
        marker.scale.x = 0.1
        marker.scale.y = 0.1
        marker.scale.z = 0.1

        if self.current_emotion == "happy":
            marker.color.r = 0.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            marker.color.a = 0.7
        elif self.current_emotion == "sad":
            marker.color.r = 0.0
            marker.color.g = 0.0
            marker.color.b = 1.0
            marker.color.a = 0.7

        marker.pose.position.x = 0.0
        marker.pose.position.y = 0.0
        marker.pose.position.z = 0.5  # Above the robot

        self.emotion_pub.publish(marker)
```

## Social Intelligence and Behavior Modeling

Robots must exhibit social intelligence to interact effectively with humans in shared spaces.

### Theory of Mind in Robots

Theory of mind refers to the ability to attribute mental states—beliefs, intents, desires, emotions, and knowledge—to oneself and others. For robots, this means understanding that humans have perspectives, intentions, and goals that may differ from their own.

```python
class TheoryOfMindModel:
    def __init__(self):
        self.human_beliefs = {}
        self.human_intents = {}
        self.human_goals = {}
        self.belief_update_threshold = 0.1

    def update_human_belief(self, human_id, belief_key, confidence, evidence=None):
        """Update robot's understanding of human beliefs"""
        if human_id not in self.human_beliefs:
            self.human_beliefs[human_id] = {}

        current_confidence = self.human_beliefs[human_id].get(belief_key, 0.0)
        new_confidence = max(current_confidence, confidence)

        if abs(new_confidence - current_confidence) > self.belief_update_threshold:
            self.human_beliefs[human_id][belief_key] = new_confidence
            self.get_logger().info(f'Updated belief for human {human_id}: {belief_key} = {new_confidence}')

    def predict_human_action(self, human_id, context):
        """Predict what action a human might take based on their beliefs and goals"""
        if human_id not in self.human_intents:
            return None

        # Simple prediction based on current intent and context
        current_intent = self.human_intents[human_id]
        predicted_action = self._infer_action_from_intent(current_intent, context)

        return predicted_action

    def _infer_action_from_intent(self, intent, context):
        """Internal method to infer likely actions from intent and context"""
        # Implementation would involve complex reasoning
        # This is a simplified example
        if intent == "reach_object" and context.get("object_visible"):
            return "move_towards_object"
        elif intent == "avoid_collision":
            return "stop_or_change_direction"
        else:
            return "continue_current_behavior"

class SocialBehaviorNode(Node):
    def __init__(self):
        super().__init__('social_behavior_node')

        # Theory of mind model
        self.theory_of_mind = TheoryOfMindModel()

        # Social behavior parameters
        self.personal_space_radius = 1.0  # meters
        self.social_distance = 1.5  # meters
        self.approach_speed = 0.5  # m/s

        # Publishers for social behaviors
        self.motion_cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.social_state_pub = self.create_publisher(String, 'social_state', 10)

        # Timer for periodic social behavior updates
        self.timer = self.create_timer(0.1, self.social_behavior_loop)

        self.get_logger().info('Social Behavior Node initialized')

    def social_behavior_loop(self):
        """Main loop for social behavior management"""
        # Check for nearby humans
        nearby_humans = self.detect_nearby_humans()

        for human in nearby_humans:
            distance = self.calculate_distance(human.position)

            # Maintain appropriate social distance
            if distance < self.personal_space_radius:
                self.maintain_personal_space(human)
            elif distance < self.social_distance:
                self.engage_socially(human)
            else:
                self.acknowledge_presence(human)

    def maintain_personal_space(self, human):
        """Move away from human to maintain personal space"""
        # Calculate movement direction away from human
        robot_pos = self.get_robot_position()
        direction_vector = [robot_pos.x - human.position.x,
                           robot_pos.y - human.position.y]

        # Normalize and scale
        magnitude = (direction_vector[0]**2 + direction_vector[1]**2)**0.5
        if magnitude > 0:
            direction_vector[0] /= magnitude
            direction_vector[1] /= magnitude

            # Move away
            cmd_vel = Twist()
            cmd_vel.linear.x = self.approach_speed * direction_vector[0] * 0.5
            cmd_vel.linear.y = self.approach_speed * direction_vector[1] * 0.5
            self.motion_cmd_pub.publish(cmd_vel)

    def engage_socially(self, human):
        """Engage with human at appropriate social distance"""
        # Turn to face human
        robot_pos = self.get_robot_position()
        angle_to_human = math.atan2(human.position.y - robot_pos.y,
                                   human.position.x - robot_pos.x)

        # Rotate to face human
        cmd_vel = Twist()
        cmd_vel.angular.z = self.calculate_rotation_speed(angle_to_human)
        self.motion_cmd_pub.publish(cmd_vel)

        # Update social state
        social_msg = String()
        social_msg.data = f"Engaging with human {human.id} at social distance"
        self.social_state_pub.publish(social_msg)

    def acknowledge_presence(self, human):
        """Acknowledge human presence from afar"""
        # Simple acknowledgment - perhaps a light flash or sound
        # Could trigger visual or auditory cues
        pass
```

### Cultural Adaptation and Context Awareness

Robots must adapt their behavior to different cultural contexts and social situations.

```python
class CulturalAdaptationModule:
    def __init__(self):
        self.cultural_rules = {
            'USA': {
                'personal_space': 1.2,
                'eye_contact_duration': 3.0,
                'formality_level': 0.5,
                'touch_aversion': True
            },
            'Japan': {
                'personal_space': 1.5,
                'bow_angle': 15.0,
                'formality_level': 0.8,
                'eye_contact_duration': 2.0
            },
            'Italy': {
                'personal_space': 0.8,
                'gestures_frequency': 1.5,
                'formality_level': 0.3,
                'touch_acceptance': True
            }
        }

        self.current_culture = 'USA'
        self.context_sensitivity = 0.7

    def set_cultural_context(self, culture_code):
        """Set the robot's cultural adaptation parameters"""
        if culture_code in self.cultural_rules:
            self.current_culture = culture_code
            self.get_logger().info(f'Cultural context set to {culture_code}')
            return True
        else:
            self.get_logger().warn(f'Unknown culture code: {culture_code}')
            return False

    def adapt_behavior(self, base_behavior):
        """Adapt a base behavior according to cultural context"""
        culture_params = self.cultural_rules[self.current_culture]
        adapted_behavior = base_behavior.copy()

        # Adjust personal space requirement
        if 'personal_space' in culture_params:
            adapted_behavior['personal_space'] *= culture_params['personal_space']

        # Adjust formality
        if 'formality_level' in culture_params:
            adapted_behavior['formality'] = min(1.0,
                                              adapted_behavior.get('formality', 0.5) +
                                              culture_params['formality_level'] - 0.5)

        # Adjust other cultural parameters as needed
        return adapted_behavior

class ContextAwareInteractionNode(Node):
    def __init__(self):
        super().__init__('context_aware_interaction_node')

        # Cultural adaptation module
        self.cultural_module = CulturalAdaptationModule()

        # Context sensors
        self.room_type_sub = self.create_subscription(String, 'room_type', self.room_type_callback, 10)
        self.time_of_day_sub = self.create_subscription(Float64, 'time_of_day', self.time_callback, 10)
        self.event_context_sub = self.create_subscription(String, 'event_context', self.event_callback, 10)

        # Current context
        self.current_room_type = 'unknown'
        self.current_time = 12.0  # 24-hour format
        self.current_event = 'normal_operation'

        # Publishers
        self.behavior_pub = self.create_publisher(String, 'adapted_behavior', 10)

        self.get_logger().info('Context Aware Interaction Node initialized')

    def room_type_callback(self, msg):
        """Handle room type updates"""
        self.current_room_type = msg.data
        self.update_context_behavior()

    def time_callback(self, msg):
        """Handle time updates"""
        self.current_time = msg.data
        self.update_context_behavior()

    def event_callback(self, msg):
        """Handle event context updates"""
        self.current_event = msg.data
        self.update_context_behavior()

    def update_context_behavior(self):
        """Update behavior based on current context"""
        base_behavior = self.get_base_behavior()
        adapted_behavior = self.adapt_behavior_to_context(base_behavior)

        behavior_msg = String()
        behavior_msg.data = str(adapted_behavior)
        self.behavior_pub.publish(behavior_msg)

    def get_base_behavior(self):
        """Get the robot's base behavior parameters"""
        return {
            'speed': 0.5,
            'volume': 0.7,
            'formality': 0.5,
            'greeting_frequency': 0.8,
            'personal_space': 1.0
        }

    def adapt_behavior_to_context(self, base_behavior):
        """Adapt behavior based on room type, time, and event context"""
        adapted = base_behavior.copy()

        # Room type adaptations
        if self.current_room_type == 'library':
            adapted['volume'] = 0.3
            adapted['speed'] = 0.3
        elif self.current_room_type == 'office':
            adapted['formality'] = 0.7
        elif self.current_room_type == 'home':
            adapted['formality'] = 0.3

        # Time of day adaptations
        if 22.0 <= self.current_time or self.current_time <= 6.0:  # Night time
            adapted['volume'] = 0.4
            adapted['greeting_frequency'] = 0.3

        # Event context adaptations
        if self.current_event == 'meeting':
            adapted['formality'] = 0.8
            adapted['personal_space'] = 1.2
        elif self.current_event == 'party':
            adapted['formality'] = 0.2
            adapted['greeting_frequency'] = 1.0

        # Apply cultural adaptation
        adapted = self.cultural_module.adapt_behavior(adapted)

        return adapted
```

## Adaptive Interaction and Learning

Robots must learn from interactions to improve their performance and adapt to individual users.

### Personalization Algorithms

Personalization enables robots to adapt their behavior to individual user preferences and characteristics.

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
import pickle

class PersonalizationEngine:
    def __init__(self):
        self.user_profiles = {}
        self.interaction_history = []
        self.preference_models = {}
        self.similarity_threshold = 0.7

    def create_user_profile(self, user_id):
        """Create a new user profile"""
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                'preferences': {},
                'interaction_style': 'neutral',
                'comfort_zone': 1.0,  # Distance in meters
                'communication_preference': 'verbal',
                'learning_rate': 0.1,
                'trust_level': 0.5,
                'interaction_count': 0
            }

    def update_user_preferences(self, user_id, interaction_data):
        """Update user preferences based on interaction data"""
        if user_id not in self.user_profiles:
            self.create_user_profile(user_id)

        profile = self.user_profiles[user_id]
        profile['interaction_count'] += 1

        # Update comfort zone based on user reactions
        if 'distance_reaction' in interaction_data:
            if interaction_data['distance_reaction'] == 'positive':
                profile['comfort_zone'] = min(profile['comfort_zone'] * 1.05, 2.0)
            elif interaction_data['distance_reaction'] == 'negative':
                profile['comfort_zone'] = max(profile['comfort_zone'] * 0.95, 0.5)

        # Update communication preference
        if 'communication_effectiveness' in interaction_data:
            if interaction_data['communication_effectiveness'] > 0.7:
                profile['communication_preference'] = 'verbal'
            else:
                profile['communication_preference'] = 'visual'

        # Update trust level
        if 'trust_indicators' in interaction_data:
            trust_change = sum(interaction_data['trust_indicators']) / len(interaction_data['trust_indicators'])
            profile['trust_level'] = max(0.0, min(1.0, profile['trust_level'] + trust_change * 0.1))

    def get_adapted_behavior(self, user_id, base_behavior):
        """Get behavior adapted to specific user"""
        if user_id not in self.user_profiles:
            return base_behavior

        profile = self.user_profiles[user_id]
        adapted_behavior = base_behavior.copy()

        # Adjust based on user preferences
        adapted_behavior['personal_space'] = profile['comfort_zone']
        adapted_behavior['speed'] = adapted_behavior['speed'] * (profile['trust_level'] + 0.5)
        adapted_behavior['formality'] = adapted_behavior['formality'] * profile['trust_level']

        return adapted_behavior

    def cluster_users(self):
        """Group users with similar interaction patterns"""
        if len(self.user_profiles) < 2:
            return {}

        # Prepare feature vectors for clustering
        feature_vectors = []
        user_ids = []

        for user_id, profile in self.user_profiles.items():
            features = [
                profile['comfort_zone'],
                profile['trust_level'],
                1 if profile['communication_preference'] == 'verbal' else 0,
                profile['interaction_count']
            ]
            feature_vectors.append(features)
            user_ids.append(user_id)

        # Perform clustering
        n_clusters = min(len(feature_vectors), 3)  # Max 3 clusters
        if n_clusters > 1:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(feature_vectors)

            # Group users by cluster
            clusters = {}
            for i, user_id in enumerate(user_ids):
                cluster_id = cluster_labels[i]
                if cluster_id not in clusters:
                    clusters[cluster_id] = []
                clusters[cluster_id].append(user_id)

            return clusters
        else:
            return {0: user_ids}

class AdaptiveInteractionNode(Node):
    def __init__(self):
        super().__init__('adaptive_interaction_node')

        # Personalization engine
        self.personalization = PersonalizationEngine()

        # Interaction tracking
        self.current_user = None
        self.interaction_start_time = None

        # Subscribers for interaction feedback
        self.user_id_sub = self.create_subscription(String, 'user_id', self.user_id_callback, 10)
        self.feedback_sub = self.create_subscription(String, 'interaction_feedback', self.feedback_callback, 10)
        self.behavior_request_sub = self.create_subscription(String, 'behavior_request', self.behavior_request_callback, 10)

        # Publishers
        self.adapted_behavior_pub = self.create_publisher(String, 'adapted_behavior', 10)
        self.user_profile_pub = self.create_publisher(String, 'user_profile', 10)

        # Timer for periodic updates
        self.timer = self.create_timer(5.0, self.periodic_update)

        self.get_logger().info('Adaptive Interaction Node initialized')

    def user_id_callback(self, msg):
        """Handle user identification"""
        self.current_user = msg.data
        self.interaction_start_time = self.get_clock().now()

        # Ensure user profile exists
        self.personalization.create_user_profile(self.current_user)

    def feedback_callback(self, msg):
        """Handle interaction feedback"""
        if self.current_user:
            try:
                feedback_data = eval(msg.data)  # In practice, use proper JSON parsing
                self.personalization.update_user_preferences(self.current_user, feedback_data)

                # Publish updated user profile
                profile_msg = String()
                profile_msg.data = str(self.personalization.user_profiles[self.current_user])
                self.user_profile_pub.publish(profile_msg)

            except Exception as e:
                self.get_logger().error(f'Error processing feedback: {str(e)}')

    def behavior_request_callback(self, msg):
        """Handle requests for adapted behavior"""
        if self.current_user:
            base_behavior = eval(msg.data)  # In practice, use proper JSON parsing
            adapted_behavior = self.personalization.get_adapted_behavior(self.current_user, base_behavior)

            behavior_msg = String()
            behavior_msg.data = str(adapted_behavior)
            self.adapted_behavior_pub.publish(behavior_msg)

    def periodic_update(self):
        """Periodic update of user clusters and preferences"""
        # Cluster users periodically
        user_clusters = self.personalization.cluster_users()

        if user_clusters:
            self.get_logger().info(f'Identified {len(user_clusters)} user clusters')

    def save_personalization_data(self, filepath):
        """Save personalization data to file"""
        data = {
            'user_profiles': self.personalization.user_profiles,
            'interaction_history': self.personalization.interaction_history
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)

    def load_personalization_data(self, filepath):
        """Load personalization data from file"""
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
                self.personalization.user_profiles = data.get('user_profiles', {})
                self.personalization.interaction_history = data.get('interaction_history', [])
        except FileNotFoundError:
            self.get_logger().warn(f'Personalization data file not found: {filepath}')
```

### Reinforcement Learning for Interaction Optimization

Reinforcement learning can be used to optimize interaction strategies based on feedback and outcomes.

```python
import numpy as np
import tensorflow as tf
from collections import deque
import random

class InteractionRLAgent:
    def __init__(self, state_size=10, action_size=5, learning_rate=0.001):
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate

        # Neural networks
        self.q_network = self._build_model()
        self.target_network = self._build_model()
        self.update_target_network()

        # Experience replay
        self.memory = deque(maxlen=10000)
        self.batch_size = 32
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.gamma = 0.95  # Discount factor

    def _build_model(self):
        """Build the neural network model"""
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(64, input_dim=self.state_size, activation='relu'),
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.Dense(self.action_size, activation='linear')
        ])
        model.compile(optimizer=tf.keras.optimizers.Adam(lr=self.learning_rate),
                     loss='mse')
        return model

    def update_target_network(self):
        """Update target network with weights from main network"""
        self.target_network.set_weights(self.q_network.get_weights())

    def remember(self, state, action, reward, next_state, done):
        """Store experience in replay buffer"""
        self.memory.append((state, action, reward, next_state, done))

    def act(self, state):
        """Choose action based on epsilon-greedy policy"""
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size)

        q_values = self.q_network.predict(state.reshape(1, -1), verbose=0)
        return np.argmax(q_values[0])

    def replay(self):
        """Train the model on experiences from replay buffer"""
        if len(self.memory) < self.batch_size:
            return

        batch = random.sample(self.memory, self.batch_size)
        states = np.array([e[0] for e in batch])
        actions = np.array([e[1] for e in batch])
        rewards = np.array([e[2] for e in batch])
        next_states = np.array([e[3] for e in batch])
        dones = np.array([e[4] for e in batch])

        target_q_values = self.target_network.predict(next_states, verbose=0)
        targets = rewards + (self.gamma * np.max(target_q_values, axis=1) * (1 - dones))

        target_f = self.q_network.predict(states, verbose=0)
        target_f[np.arange(self.batch_size), actions] = targets

        self.q_network.fit(states, target_f, epochs=1, verbose=0)

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

class RLInteractionNode(Node):
    def __init__(self):
        super().__init__('rl_interaction_node')

        # RL agent
        self.rl_agent = InteractionRLAgent(state_size=10, action_size=5)

        # Interaction state representation
        self.current_state = np.zeros(10)
        self.last_action = 0
        self.last_reward = 0.0

        # Subscribers
        self.interaction_state_sub = self.create_subscription(String, 'interaction_state',
                                                            self.interaction_state_callback, 10)
        self.reward_signal_sub = self.create_subscription(Float64, 'reward_signal',
                                                        self.reward_callback, 10)

        # Publishers
        self.action_pub = self.create_publisher(String, 'selected_action', 10)

        # Timer for learning updates
        self.timer = self.create_timer(0.1, self.learning_loop)

        self.get_logger().info('RL Interaction Node initialized')

    def interaction_state_callback(self, msg):
        """Update current state based on interaction data"""
        try:
            state_data = eval(msg.data)  # In practice, use proper JSON parsing
            # Convert state data to numerical array
            self.current_state = self.encode_state(state_data)
        except Exception as e:
            self.get_logger().error(f'Error processing state: {str(e)}')

    def reward_callback(self, msg):
        """Receive reward signal from interaction"""
        self.last_reward = msg.data

    def encode_state(self, state_data):
        """Encode interaction state into numerical vector"""
        # This is a simplified example - real implementation would be more complex
        encoded = np.zeros(self.rl_agent.state_size)

        # Example encoding:
        # [user_proximity, user_attention, user_emotion, robot_battery, interaction_duration, ...]
        if isinstance(state_data, dict):
            encoded[0] = state_data.get('user_proximity', 0.0)
            encoded[1] = state_data.get('user_attention', 0.0)
            encoded[2] = state_data.get('user_emotion', 0.0)
            encoded[3] = state_data.get('robot_battery', 1.0)
            encoded[4] = state_data.get('interaction_duration', 0.0)
            # Additional state variables...

        return encoded

    def learning_loop(self):
        """Main learning loop"""
        if self.current_state is not None:
            # Select action using RL policy
            action = self.rl_agent.act(self.current_state)

            # Remember the transition
            if hasattr(self, 'previous_state'):
                self.rl_agent.remember(self.previous_state, self.last_action,
                                     self.last_reward, self.current_state, False)

            # Train the network
            self.rl_agent.replay()

            # Store for next iteration
            self.previous_state = self.current_state.copy()
            self.last_action = action

            # Publish selected action
            action_msg = String()
            action_msg.data = f"action_{action}"
            self.action_pub.publish(action_msg)

    def save_model(self, filepath):
        """Save the trained model"""
        self.rl_agent.q_network.save(filepath)

    def load_model(self, filepath):
        """Load a trained model"""
        self.rl_agent.q_network = tf.keras.models.load_model(filepath)
        self.rl_agent.update_target_network()
```

## Safety and Social Protocols

Safety is paramount in HRI, encompassing both physical safety and social acceptability.

### Physical Safety Protocols

Physical safety protocols ensure that robots operate safely around humans, preventing injury and damage.

```python
from geometry_msgs.msg import Twist, Pose
from sensor_msgs.msg import LaserScan, PointCloud2
from nav_msgs.msg import Odometry
import math

class SafetyProtocolNode(Node):
    def __init__(self):
        super().__init__('safety_protocol_node')

        # Safety parameters
        self.safe_distance = 0.5  # meters
        self.emergency_stop_distance = 0.2  # meters
        self.max_velocity = 0.5  # m/s
        self.max_acceleration = 0.3  # m/s²

        # Robot state
        self.robot_pose = Pose()
        self.robot_velocity = Twist()
        self.human_positions = []

        # Subscribers
        self.odom_sub = self.create_subscription(Odometry, 'odom', self.odom_callback, 10)
        self.laser_sub = self.create_subscription(LaserScan, 'scan', self.laser_callback, 10)
        self.human_detection_sub = self.create_subscription(PoseArray, 'detected_humans',
                                                          self.human_detection_callback, 10)

        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, 'safe_cmd_vel', 10)
        self.safety_status_pub = self.create_publisher(String, 'safety_status', 10)
        self.emergency_stop_pub = self.create_publisher(Bool, 'emergency_stop', 10)

        # Timer for safety checks
        self.safety_timer = self.create_timer(0.05, self.safety_check)  # 20 Hz

        self.get_logger().info('Safety Protocol Node initialized')

    def odom_callback(self, msg):
        """Update robot pose and velocity"""
        self.robot_pose = msg.pose.pose
        self.robot_velocity = msg.twist.twist

    def laser_callback(self, msg):
        """Process laser scan for obstacle detection"""
        min_distance = float('inf')

        for i, range_val in enumerate(msg.ranges):
            if not math.isnan(range_val) and range_val < min_distance:
                min_distance = range_val

        # Check if too close to obstacles
        if min_distance < self.emergency_stop_distance:
            self.trigger_emergency_stop()
        elif min_distance < self.safe_distance:
            self.adjust_velocity_for_obstacles(min_distance)

    def human_detection_callback(self, msg):
        """Process detected human positions"""
        self.human_positions = msg.poses

        for human_pose in self.human_positions:
            distance = self.calculate_distance(self.robot_pose.position, human_pose.position)

            if distance < self.emergency_stop_distance:
                self.trigger_emergency_stop()
            elif distance < self.safe_distance:
                self.adjust_velocity_for_humans(distance, human_pose)

    def calculate_distance(self, pos1, pos2):
        """Calculate Euclidean distance between two positions"""
        dx = pos1.x - pos2.x
        dy = pos1.y - pos2.y
        dz = pos1.z - pos2.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def trigger_emergency_stop(self):
        """Stop robot immediately for safety"""
        stop_cmd = Twist()
        self.cmd_vel_pub.publish(stop_cmd)

        emergency_msg = Bool()
        emergency_msg.data = True
        self.emergency_stop_pub.publish(emergency_msg)

        status_msg = String()
        status_msg.data = "EMERGENCY_STOP_TRIGGERED"
        self.safety_status_pub.publish(status_msg)

        self.get_logger().warn('Emergency stop triggered for safety!')

    def adjust_velocity_for_obstacles(self, distance):
        """Adjust velocity based on obstacle proximity"""
        # Scale velocity inversely with distance
        scaled_velocity = self.max_velocity * (distance / self.safe_distance)
        current_cmd = Twist()
        current_cmd.linear.x = min(self.robot_velocity.linear.x, scaled_velocity)
        current_cmd.angular.z = self.robot_velocity.angular.z  # Keep angular unchanged

        self.cmd_vel_pub.publish(current_cmd)

    def adjust_velocity_for_humans(self, distance, human_pose):
        """Adjust velocity based on human proximity and movement"""
        # Calculate relative velocity to human
        relative_x = human_pose.position.x - self.robot_pose.position.x
        relative_y = human_pose.position.y - self.robot_pose.position.y

        # Adjust movement to avoid approaching human directly
        avoidance_cmd = Twist()
        avoidance_cmd.linear.x = self.robot_velocity.linear.x * (distance / self.safe_distance)

        # Add slight angular adjustment to move around human
        angle_to_human = math.atan2(relative_y, relative_x)
        current_angle = math.atan2(self.robot_pose.orientation.z, self.robot_pose.orientation.w) * 2

        # Adjust angular velocity to move away from human
        angular_adjustment = (angle_to_human - current_angle) * 0.1
        avoidance_cmd.angular.z = self.robot_velocity.angular.z + angular_adjustment

        self.cmd_vel_pub.publish(avoidance_cmd)

        status_msg = String()
        status_msg.data = f"ADJUSTING_FOR_HUMAN_PROXIMITY: {distance:.2f}m"
        self.safety_status_pub.publish(status_msg)

    def safety_check(self):
        """Periodic safety checks"""
        # Check if robot is moving too fast
        linear_speed = math.sqrt(
            self.robot_velocity.linear.x**2 +
            self.robot_velocity.linear.y**2 +
            self.robot_velocity.linear.z**2
        )

        if linear_speed > self.max_velocity:
            # Apply emergency brake
            brake_cmd = Twist()
            brake_cmd.linear.x = max(0, self.robot_velocity.linear.x - self.max_acceleration * 0.05)
            self.cmd_vel_pub.publish(brake_cmd)

        # Publish safety status
        status_msg = String()
        status_msg.data = "SAFE_OPERATION"
        self.safety_status_pub.publish(status_msg)

class SocialProtocolNode(Node):
    def __init__(self):
        super().__init__('social_protocol_node')

        # Social parameters
        self.appropriate_greeting_distance = 2.0  # meters
        self.conversation_distance = 1.0  # meters
        self.appropriate_gaze_duration = 3.0  # seconds
        self.respectful_turn_wait_time = 5.0  # seconds

        # Social state
        self.is_greeting = False
        self.is_in_conversation = False
        self.conversation_partner = None
        self.last_gaze_time = None

        # Subscribers
        self.human_proximity_sub = self.create_subscription(Float64, 'human_proximity',
                                                          self.proximity_callback, 10)
        self.turn_indication_sub = self.create_subscription(Bool, 'turn_indication',
                                                          self.turn_callback, 10)
        self.gaze_request_sub = self.create_subscription(String, 'gaze_request',
                                                       self.gaze_callback, 10)

        # Publishers
        self.social_behavior_pub = self.create_publisher(String, 'social_behavior', 10)
        self.gaze_command_pub = self.create_publisher(Vector3, 'gaze_command', 10)
        self.voice_command_pub = self.create_publisher(String, 'voice_command', 10)

        # Timer for social behavior updates
        self.social_timer = self.create_timer(1.0, self.social_behavior_update)

        self.get_logger().info('Social Protocol Node initialized')

    def proximity_callback(self, msg):
        """Handle human proximity updates"""
        distance = msg.data

        if distance < self.appropriate_greeting_distance and not self.is_greeting:
            self.initiate_greeting()
        elif distance > self.appropriate_greeting_distance and self.is_greeting:
            self.end_greeting()

        if distance < self.conversation_distance and not self.is_in_conversation:
            self.start_conversation()
        elif distance > self.conversation_distance and self.is_in_conversation:
            self.end_conversation()

    def turn_callback(self, msg):
        """Handle turn indication from human"""
        if msg.data and self.is_in_conversation:
            # Human indicates turn, wait respectfully
            self.get_logger().info('Human has speaking turn, waiting...')
            # Stop interrupting behaviors
            self.pause_interrupting_actions()

    def gaze_callback(self, msg):
        """Handle gaze requests"""
        if msg.data == "request_permission":
            # Check if appropriate to look
            if self.is_appropriate_gaze_time():
                self.allow_gaze()
            else:
                self.defer_gaze_request()

    def initiate_greeting(self):
        """Initiate appropriate greeting behavior"""
        self.is_greeting = True

        greeting_msg = String()
        greeting_msg.data = "initiating_greeting"
        self.voice_command_pub.publish(greeting_msg)

        # Turn to face human appropriately
        gaze_cmd = Vector3()
        gaze_cmd.x = 1.0  # Look toward human
        gaze_cmd.y = 0.0
        gaze_cmd.z = 0.0
        self.gaze_command_pub.publish(gaze_cmd)

        self.get_logger().info('Initiated greeting protocol')

    def end_greeting(self):
        """End greeting behavior"""
        self.is_greeting = False

        behavior_msg = String()
        behavior_msg.data = "greeting_ended"
        self.social_behavior_pub.publish(behavior_msg)

    def start_conversation(self):
        """Start conversation mode"""
        self.is_in_conversation = True
        self.conversation_partner = "detected_human"  # Would be actual ID in real system

        behavior_msg = String()
        behavior_msg.data = "conversation_started"
        self.social_behavior_pub.publish(behavior_msg)

        self.get_logger().info('Started conversation protocol')

    def end_conversation(self):
        """End conversation mode"""
        self.is_in_conversation = False
        self.conversation_partner = None

        behavior_msg = String()
        behavior_msg.data = "conversation_ended"
        self.social_behavior_pub.publish(behavior_msg)

    def is_appropriate_gaze_time(self):
        """Check if it's appropriate to maintain eye contact"""
        current_time = self.get_clock().now().nanoseconds / 1e9

        if self.last_gaze_time is None:
            self.last_gaze_time = current_time
            return True

        elapsed_time = current_time - self.last_gaze_time
        if elapsed_time > self.appropriate_gaze_duration:
            # Take break from gazing
            self.last_gaze_time = current_time
            return False
        else:
            return True

    def allow_gaze(self):
        """Allow gaze behavior"""
        # Reset gaze timer
        self.last_gaze_time = self.get_clock().now().nanoseconds / 1e9

        # Allow gaze for appropriate duration
        gaze_cmd = Vector3()
        gaze_cmd.x = 1.0
        gaze_cmd.y = 0.0
        gaze_cmd.z = 0.0
        self.gaze_command_pub.publish(gaze_cmd)

    def defer_gaze_request(self):
        """Defer gaze request to maintain social appropriateness"""
        # Look slightly away
        gaze_cmd = Vector3()
        gaze_cmd.x = 0.7
        gaze_cmd.y = 0.0
        gaze_cmd.z = 0.0
        self.gaze_command_pub.publish(gaze_cmd)

        self.get_logger().info('Deferred gaze request to maintain social appropriateness')

    def pause_interrupting_actions(self):
        """Pause actions that might interrupt human turn"""
        behavior_msg = String()
        behavior_msg.data = "pausing_for_human_turn"
        self.social_behavior_pub.publish(behavior_msg)

    def social_behavior_update(self):
        """Periodic update of social behaviors"""
        if self.is_in_conversation:
            # Maintain appropriate social distance
            behavior_msg = String()
            behavior_msg.data = f"maintaining_conversation_distance:{self.conversation_distance}"
            self.social_behavior_pub.publish(behavior_msg)
```

## Multi-Modal Integration

Effective HRI requires seamless integration of multiple sensory and communication modalities.

### Sensor Fusion for Situation Awareness

Sensor fusion combines data from multiple sensors to create a comprehensive understanding of the environment and human state.

```python
import threading
import queue
from collections import defaultdict
import json

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion_node')

        # Sensor data storage
        self.sensor_data = defaultdict(lambda: {'timestamp': 0, 'data': None})
        self.fusion_lock = threading.Lock()

        # Fused situation awareness
        self.situation_context = {
            'humans_present': [],
            'activity_level': 'low',
            'attention_requirements': 'low',
            'safety_status': 'safe',
            'social_context': 'neutral'
        }

        # Subscribers for different sensor modalities
        self.camera_sub = self.create_subscription(Image, 'camera/image_raw',
                                                 self.camera_callback, 10)
        self.audio_sub = self.create_subscription(AudioData, 'audio/audio_raw',
                                                self.audio_callback, 10)
        self.laser_sub = self.create_subscription(LaserScan, 'scan',
                                                self.laser_callback, 10)
        self.imu_sub = self.create_subscription(Imu, 'imu/data',
                                              self.imu_callback, 10)
        self.odom_sub = self.create_subscription(Odometry, 'odom',
                                               self.odom_callback, 10)

        # Publishers for fused data
        self.situation_pub = self.create_publisher(String, 'situation_context', 10)
        self.attention_map_pub = self.create_publisher(PoseArray, 'attention_map', 10)
        self.threat_assessment_pub = self.create_publisher(String, 'threat_assessment', 10)

        # Timer for fusion processing
        self.fusion_timer = self.create_timer(0.1, self.fusion_process)

        self.get_logger().info('Sensor Fusion Node initialized')

    def camera_callback(self, msg):
        """Process camera data for human detection and activity recognition"""
        with self.fusion_lock:
            self.sensor_data['camera'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': self.process_camera_data(msg)
            }

    def audio_callback(self, msg):
        """Process audio data for speech and sound recognition"""
        with self.fusion_lock:
            self.sensor_data['audio'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': self.process_audio_data(msg)
            }

    def laser_callback(self, msg):
        """Process laser data for proximity and obstacle detection"""
        with self.fusion_lock:
            self.sensor_data['laser'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': self.process_laser_data(msg)
            }

    def imu_callback(self, msg):
        """Process IMU data for motion and orientation"""
        with self.fusion_lock:
            self.sensor_data['imu'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': self.process_imu_data(msg)
            }

    def odom_callback(self, msg):
        """Process odometry data for robot state"""
        with self.fusion_lock:
            self.sensor_data['odometry'] = {
                'timestamp': self.get_clock().now().nanoseconds,
                'data': self.process_odom_data(msg)
            }

    def process_camera_data(self, img_msg):
        """Process camera image for human detection and activity recognition"""
        # This would involve computer vision algorithms
        # Simplified example:
        humans_detected = []  # Would contain detected humans with positions
        activities = []       # Would contain recognized activities

        return {
            'humans': humans_detected,
            'activities': activities,
            'crowd_density': len(humans_detected),
            'attention_objects': []
        }

    def process_audio_data(self, audio_msg):
        """Process audio for speech and sound recognition"""
        # This would involve audio processing algorithms
        return {
            'speech_detected': False,
            'sound_events': [],
            'speaker_direction': None,
            'speech_content': ''
        }

    def process_laser_data(self, laser_msg):
        """Process laser scan for proximity and obstacle detection"""
        min_distance = min([r for r in laser_msg.ranges if not math.isnan(r)], default=float('inf'))
        return {
            'min_obstacle_distance': min_distance,
            'obstacle_locations': [],  # Would contain obstacle coordinates
            'free_space': min_distance > 1.0
        }

    def process_imu_data(self, imu_msg):
        """Process IMU data for motion detection"""
        return {
            'acceleration': [imu_msg.linear_acceleration.x,
                            imu_msg.linear_acceleration.y,
                            imu_msg.linear_acceleration.z],
            'angular_velocity': [imu_msg.angular_velocity.x,
                                imu_msg.angular_velocity.y,
                                imu_msg.angular_velocity.z],
            'orientation': [imu_msg.orientation.x,
                           imu_msg.orientation.y,
                           imu_msg.orientation.z,
                           imu_msg.orientation.w]
        }

    def process_odom_data(self, odom_msg):
        """Process odometry for robot state"""
        return {
            'position': odom_msg.pose.pose.position,
            'velocity': odom_msg.twist.twist.linear,
            'angular_velocity': odom_msg.twist.twist.angular
        }

    def fusion_process(self):
        """Main fusion process combining all sensor data"""
        with self.fusion_lock:
            # Check if we have recent data from all sensors
            current_time = self.get_clock().now().nanoseconds
            timeout_ns = 1e9  # 1 second timeout

            # Only process if all sensors have recent data
            all_recent = True
            for sensor_type, sensor_info in self.sensor_data.items():
                if current_time - sensor_info['timestamp'] > timeout_ns:
                    all_recent = False
                    break

            if not all_recent:
                return  # Wait for all sensors to update

            # Perform fusion
            self.update_situation_context()
            self.assess_threats()
            self.generate_attention_map()

            # Publish fused results
            self.publish_situation_context()

    def update_situation_context(self):
        """Update the overall situation context based on sensor fusion"""
        camera_data = self.sensor_data['camera']['data']
        audio_data = self.sensor_data['audio']['data']
        laser_data = self.sensor_data['laser']['data']

        # Update humans present
        self.situation_context['humans_present'] = camera_data['humans'] if camera_data else []

        # Update activity level based on multiple sensors
        activity_level = 'low'
        if camera_data and camera_data['crowd_density'] > 2:
            activity_level = 'high'
        elif audio_data and audio_data['speech_detected']:
            activity_level = 'medium'

        self.situation_context['activity_level'] = activity_level

        # Update attention requirements
        attention_req = 'low'
        if audio_data and audio_data['speech_detected']:
            attention_req = 'high'
        elif camera_data and len(camera_data['attention_objects']) > 0:
            attention_req = 'medium'

        self.situation_context['attention_requirements'] = attention_req

        # Update safety status
        safety_status = 'safe'
        if laser_data and laser_data['min_obstacle_distance'] < 0.5:
            safety_status = 'unsafe'

        self.situation_context['safety_status'] = safety_status

    def assess_threats(self):
        """Assess potential threats based on fused sensor data"""
        threat_level = 'none'

        # Check for safety threats
        laser_data = self.sensor_data['laser']['data']
        if laser_data and laser_data['min_obstacle_distance'] < 0.3:
            threat_level = 'safety_risk'

        # Check for aggressive behavior
        camera_data = self.sensor_data['camera']['data']
        if camera_data and 'aggressive_behavior' in camera_data['activities']:
            threat_level = 'behavioral_risk'

        # Publish threat assessment
        threat_msg = String()
        threat_msg.data = json.dumps({
            'level': threat_level,
            'details': {
                'safety_risks': laser_data['min_obstacle_distance'] < 0.3 if laser_data else False,
                'behavioral_risks': 'aggressive_behavior' in camera_data['activities'] if camera_data else False
            }
        })
        self.threat_assessment_pub.publish(threat_msg)

    def generate_attention_map(self):
        """Generate attention map based on sensor fusion"""
        attention_map = PoseArray()
        attention_map.header.frame_id = "map"
        attention_map.header.stamp = self.get_clock().now().to_msg()

        # Add poses for humans that deserve attention
        camera_data = self.sensor_data['camera']['data']
        if camera_data:
            for human in camera_data['humans']:
                pose = Pose()
                # Set position based on human detection
                attention_map.poses.append(pose)

        self.attention_map_pub.publish(attention_map)

    def publish_situation_context(self):
        """Publish the fused situation context"""
        context_msg = String()
        context_msg.data = json.dumps(self.situation_context)
        self.situation_pub.publish(context_msg)

class MultiModalIntegrationNode(Node):
    def __init__(self):
        super().__init__('multi_modal_integration_node')

        # Integration manager
        self.integration_manager = MultiModalManager()

        # Modality-specific handlers
        self.modality_handlers = {
            'speech': SpeechHandler(),
            'vision': VisionHandler(),
            'gesture': GestureHandler(),
            'haptic': HapticHandler()
        }

        # Subscribers for modality requests
        self.modality_request_sub = self.create_subscription(String, 'modality_request',
                                                           self.modality_request_callback, 10)
        self.integration_result_sub = self.create_subscription(String, 'integration_result',
                                                             self.integration_result_callback, 10)

        # Publishers for integrated output
        self.integrated_response_pub = self.create_publisher(String, 'integrated_response', 10)
        self.modality_selection_pub = self.create_publisher(String, 'modality_selection', 10)

        self.get_logger().info('Multi-Modal Integration Node initialized')

    def modality_request_callback(self, msg):
        """Handle requests for multi-modal integration"""
        try:
            request_data = json.loads(msg.data)
            selected_modality = self.select_optimal_modality(request_data)

            # Publish selection
            selection_msg = String()
            selection_msg.data = selected_modality
            self.modality_selection_pub.publish(selection_msg)

            # Process with selected handler
            result = self.modality_handlers[selected_modality].process(request_data)

            # Publish integrated response
            response_msg = String()
            response_msg.data = json.dumps(result)
            self.integrated_response_pub.publish(response_msg)

        except Exception as e:
            self.get_logger().error(f'Modality request processing error: {str(e)}')

    def integration_result_callback(self, msg):
        """Handle integration results"""
        # Process and store integration results
        pass

    def select_optimal_modality(self, context_data):
        """Select the optimal communication modality based on context"""
        # Context factors affecting modality selection
        noise_level = context_data.get('noise_level', 0.5)
        lighting_condition = context_data.get('lighting_condition', 0.5)
        user_attention = context_data.get('user_attention', 0.5)
        privacy_requirement = context_data.get('privacy_requirement', 0.3)

        # Calculate scores for each modality
        modality_scores = {}

        # Speech score (decreases with noise)
        modality_scores['speech'] = (1 - noise_level) * user_attention

        # Visual score (decreases with poor lighting)
        modality_scores['vision'] = lighting_condition * user_attention

        # Gesture score (depends on visibility and attention)
        modality_scores['gesture'] = lighting_condition * user_attention

        # Haptic score (works regardless of noise/lighting, good for privacy)
        modality_scores['haptic'] = (1 - privacy_requirement) * 0.8  # High baseline

        # Select modality with highest score
        optimal_modality = max(modality_scores, key=modality_scores.get)

        return optimal_modality

class MultiModalManager:
    def __init__(self):
        self.active_modalities = set()
        self.modality_weights = {}
        self.cross_modality_effects = {}  # How modalities interact

    def register_modality(self, modality_name, handler):
        """Register a new communication modality"""
        self.active_modalities.add(modality_name)
        self.modality_weights[modality_name] = 1.0

    def integrate_modalities(self, inputs):
        """Integrate multiple modalities into coherent output"""
        # Weighted combination of modalities
        integrated_output = {}

        for modality, input_data in inputs.items():
            if modality in self.modality_weights:
                weight = self.modality_weights[modality]
                # Apply weight to input data
                integrated_output[modality] = self.apply_weight(input_data, weight)

        return integrated_output

    def apply_weight(self, data, weight):
        """Apply weight to modality data"""
        # This would involve actual weighting logic
        # Simplified implementation
        if isinstance(data, (int, float)):
            return data * weight
        elif isinstance(data, dict):
            weighted_dict = {}
            for key, value in data.items():
                if isinstance(value, (int, float)):
                    weighted_dict[key] = value * weight
                else:
                    weighted_dict[key] = value
            return weighted_dict
        else:
            return data

class SpeechHandler:
    def process(self, data):
        """Process speech-related requests"""
        return {
            'modality': 'speech',
            'action': 'speak',
            'content': data.get('speech_content', ''),
            'priority': data.get('priority', 0.5)
        }

class VisionHandler:
    def process(self, data):
        """Process vision-related requests"""
        return {
            'modality': 'vision',
            'action': 'display',
            'content': data.get('visual_content', ''),
            'priority': data.get('priority', 0.5)
        }

class GestureHandler:
    def process(self, data):
        """Process gesture-related requests"""
        return {
            'modality': 'gesture',
            'action': 'perform',
            'content': data.get('gesture_content', ''),
            'priority': data.get('priority', 0.5)
        }

class HapticHandler:
    def process(self, data):
        """Process haptic-related requests"""
        return {
            'modality': 'haptic',
            'action': 'vibrate',
            'content': data.get('haptic_content', ''),
            'priority': data.get('priority', 0.5)
        }
```

## Evaluation and Validation

Evaluating HRI systems is crucial for ensuring effectiveness and safety.

### Metrics and Evaluation Frameworks

Several metrics can be used to evaluate HRI systems:

```python
import time
import statistics
from enum import Enum

class HRIMetric(Enum):
    # Efficiency metrics
    TASK_COMPLETION_TIME = "task_completion_time"
    SUCCESS_RATE = "success_rate"
    EFFICIENCY_RATIO = "efficiency_ratio"

    # Social metrics
    HUMAN_SATISFACTION = "human_satisfaction"
    TRUST_LEVEL = "trust_level"
    COMFORT_LEVEL = "comfort_level"

    # Safety metrics
    SAFETY_INCIDENTS = "safety_incidents"
    PROXIMITY_VIOLATIONS = "proximity_violations"
    EMERGENCY_STOPS = "emergency_stops"

    # Communication metrics
    UNDERSTANDING_ACCURACY = "understanding_accuracy"
    RESPONSE_RELEVANCE = "response_relevance"
    INTERACTION_FLUENCY = "interaction_fluency"

class HRIEvaluator:
    def __init__(self):
        self.metrics = {}
        self.interaction_log = []
        self.start_times = {}

    def start_measurement(self, metric_type, identifier=None):
        """Start measuring a specific metric"""
        key = f"{metric_type.value}_{identifier}" if identifier else metric_type.value
        self.start_times[key] = time.time()

    def stop_measurement(self, metric_type, identifier=None):
        """Stop measuring a specific metric and record result"""
        key = f"{metric_type.value}_{identifier}" if identifier else metric_type.value

        if key in self.start_times:
            duration = time.time() - self.start_times[key]

            if metric_type not in self.metrics:
                self.metrics[metric_type] = []

            self.metrics[metric_type].append(duration)
            del self.start_times[key]

            return duration
        return None

    def record_satisfaction_score(self, score, user_id=None):
        """Record human satisfaction score"""
        if HRIMetric.HUMAN_SATISFACTION not in self.metrics:
            self.metrics[HRIMetric.HUMAN_SATISFACTION] = []

        self.metrics[HRIMetric.HUMAN_SATISFACTION].append({
            'score': score,
            'user_id': user_id,
            'timestamp': time.time()
        })

    def record_trust_level(self, level, user_id=None):
        """Record trust level measurement"""
        if HRIMetric.TRUST_LEVEL not in self.metrics:
            self.metrics[HRIMetric.TRUST_LEVEL] = []

        self.metrics[HRIMetric.TRUST_LEVEL].append({
            'level': level,
            'user_id': user_id,
            'timestamp': time.time()
        })

    def record_safety_incident(self, incident_type, severity):
        """Record a safety incident"""
        if HRIMetric.SAFETY_INCIDENTS not in self.metrics:
            self.metrics[HRIMetric.SAFETY_INCIDENTS] = []

        self.metrics[HRIMetric.SAFETY_INCIDENTS].append({
            'type': incident_type,
            'severity': severity,
            'timestamp': time.time()
        })

    def record_interaction(self, interaction_data):
        """Record detailed interaction data"""
        self.interaction_log.append({
            'data': interaction_data,
            'timestamp': time.time()
        })

    def calculate_average_metrics(self):
        """Calculate average values for numeric metrics"""
        averages = {}

        for metric_type, values in self.metrics.items():
            if metric_type in [HRIMetric.TASK_COMPLETION_TIME,
                             HRIMetric.SUCCESS_RATE,
                             HRIMetric.EFFICIENCY_RATIO]:
                if values:
                    averages[metric_type.value] = statistics.mean(values)

            elif metric_type in [HRIMetric.HUMAN_SATISFACTION, HRIMetric.TRUST_LEVEL]:
                if values:
                    scores = [item['score'] if isinstance(item, dict) else item for item in values]
                    averages[metric_type.value] = statistics.mean(scores)

        return averages

    def generate_evaluation_report(self):
        """Generate a comprehensive evaluation report"""
        averages = self.calculate_average_metrics()

        report = {
            'timestamp': time.time(),
            'total_interactions': len(self.interaction_log),
            'average_metrics': averages,
            'safety_summary': self._generate_safety_summary(),
            'recommendations': self._generate_recommendations()
        }

        return report

    def _generate_safety_summary(self):
        """Generate safety-related summary"""
        incidents = self.metrics.get(HRIMetric.SAFETY_INCIDENTS, [])
        total_incidents = len(incidents)
        severe_incidents = sum(1 for inc in incidents if inc.get('severity', 0) >= 3)

        return {
            'total_incidents': total_incidents,
            'severe_incidents': severe_incidents,
            'incident_types': list(set(inc.get('type', '') for inc in incidents))
        }

    def _generate_recommendations(self):
        """Generate improvement recommendations based on metrics"""
        recommendations = []

        # Check satisfaction levels
        satisfaction_scores = self.metrics.get(HRIMetric.HUMAN_SATISFACTION, [])
        if satisfaction_scores:
            avg_satisfaction = statistics.mean(
                [item['score'] if isinstance(item, dict) else item for item in satisfaction_scores]
            )
            if avg_satisfaction < 0.6:
                recommendations.append("Consider improving user interface and interaction design")

        # Check success rates
        success_rates = self.metrics.get(HRIMetric.SUCCESS_RATE, [])
        if success_rates and statistics.mean(success_rates) < 0.8:
            recommendations.append("Investigate causes of low task success rate")

        # Check safety incidents
        safety_incidents = self.metrics.get(HRIMetric.SAFETY_INCIDENTS, [])
        if len(safety_incidents) > 0:
            recommendations.append("Review and enhance safety protocols")

        return recommendations

class EvaluationNode(Node):
    def __init__(self):
        super().__init__('evaluation_node')

        # Evaluation system
        self.evaluator = HRIEvaluator()

        # Subscribers for evaluation data
        self.interaction_data_sub = self.create_subscription(String, 'interaction_data',
                                                           self.interaction_callback, 10)
        self.satisfaction_sub = self.create_subscription(Float64, 'satisfaction_score',
                                                       self.satisfaction_callback, 10)
        self.trust_sub = self.create_subscription(Float64, 'trust_level',
                                                self.trust_callback, 10)
        self.safety_event_sub = self.create_subscription(String, 'safety_event',
                                                       self.safety_callback, 10)

        # Publishers for evaluation results
        self.evaluation_report_pub = self.create_publisher(String, 'evaluation_report', 10)
        self.performance_metrics_pub = self.create_publisher(String, 'performance_metrics', 10)

        # Timer for periodic evaluation
        self.eval_timer = self.create_timer(30.0, self.periodic_evaluation)

        self.get_logger().info('Evaluation Node initialized')

    def interaction_callback(self, msg):
        """Handle interaction data for evaluation"""
        try:
            interaction_data = eval(msg.data)  # In practice, use proper JSON parsing
            self.evaluator.record_interaction(interaction_data)

            # Calculate and publish performance metrics
            metrics = self.evaluator.calculate_average_metrics()
            metrics_msg = String()
            metrics_msg.data = str(metrics)
            self.performance_metrics_pub.publish(metrics_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing interaction data: {str(e)}')

    def satisfaction_callback(self, msg):
        """Handle satisfaction score"""
        self.evaluator.record_satisfaction_score(msg.data)

    def trust_callback(self, msg):
        """Handle trust level measurement"""
        self.evaluator.record_trust_level(msg.data)

    def safety_callback(self, msg):
        """Handle safety event"""
        try:
            safety_data = eval(msg.data)  # In practice, use proper JSON parsing
            self.evaluator.record_safety_incident(
                safety_data.get('type', 'unknown'),
                safety_data.get('severity', 1)
            )
        except Exception as e:
            self.get_logger().error(f'Error processing safety data: {str(e)}')

    def periodic_evaluation(self):
        """Generate periodic evaluation reports"""
        report = self.evaluator.generate_evaluation_report()

        report_msg = String()
        report_msg.data = str(report)
        self.evaluation_report_pub.publish(report_msg)

        self.get_logger().info(f'Generated evaluation report: {len(report["average_metrics"])} metrics')
```

## Implementation Best Practices

### Design Guidelines

When implementing HRI systems, several best practices should be followed:

1. **Transparency**: Robots should clearly indicate their intentions and current state
2. **Predictability**: Robot behavior should be consistent and predictable
3. **Appropriateness**: Interactions should be culturally and contextually appropriate
4. **Safety**: Physical and psychological safety must be ensured at all times
5. **Usability**: Systems should be intuitive and easy to use

### Testing and Validation

Comprehensive testing is essential for HRI systems:

```python
import unittest
from unittest.mock import Mock, patch

class HRITestSuite(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.test_node = Mock()
        self.test_node.get_logger = Mock()
        self.test_node.create_publisher = Mock()
        self.test_node.create_subscription = Mock()

    def test_safety_protocols(self):
        """Test safety protocol implementation"""
        safety_node = SafetyProtocolNode()

        # Simulate emergency stop condition
        mock_scan = Mock()
        mock_scan.ranges = [0.1] * 360  # Very close obstacle

        # Test emergency stop triggering
        with patch.object(safety_node, 'trigger_emergency_stop') as mock_stop:
            safety_node.laser_callback(mock_scan)
            mock_stop.assert_called_once()

    def test_communication_modalities(self):
        """Test multi-modal communication"""
        comm_node = HRICommunicationNode()

        # Test speech processing
        response = comm_node.process_natural_language("hello robot")
        self.assertIn("Hello!", response)

        # Test that speech is published to ROS topic
        mock_msg = Mock()
        with patch.object(comm_node.speech_pub, 'publish') as mock_publish:
            comm_node.speak("test message")
            mock_publish.assert_called()

    def test_personalization_engine(self):
        """Test personalization and adaptation"""
        engine = PersonalizationEngine()

        # Test user profile creation
        engine.create_user_profile("test_user")
        self.assertIn("test_user", engine.user_profiles)

        # Test preference updates
        test_data = {
            'distance_reaction': 'positive',
            'communication_effectiveness': 0.8,
            'trust_indicators': [0.1, 0.2, 0.1]
        }
        engine.update_user_preferences("test_user", test_data)

        profile = engine.user_profiles["test_user"]
        self.assertGreater(profile['comfort_zone'], 1.0)  # Should increase with positive reaction

    def test_sensor_fusion(self):
        """Test sensor fusion integration"""
        fusion_node = SensorFusionNode()

        # Test that situation context is updated
        initial_context = fusion_node.situation_context.copy()

        # Simulate fusion process
        fusion_node.fusion_process()

        # Context should remain valid
        self.assertIsInstance(fusion_node.situation_context, dict)
        self.assertIn('humans_present', fusion_node.situation_context)

def run_hri_tests():
    """Run the HRI test suite"""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(HRITestSuite)

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()

class HRIImplementationGuide:
    """Comprehensive guide for implementing HRI systems"""

    @staticmethod
    def design_checklist():
        """Design checklist for HRI systems"""
        return [
            "Define clear interaction goals and use cases",
            "Identify target user demographics and needs",
            "Specify required communication modalities",
            "Establish safety requirements and protocols",
            "Plan for cultural and contextual adaptation",
            "Design intuitive feedback mechanisms",
            "Create graceful failure handling",
            "Plan for user training and onboarding",
            "Define success metrics and evaluation criteria"
        ]

    @staticmethod
    def implementation_phases():
        """Phased implementation approach"""
        return [
            {
                'phase': 'Phase 1: Basic Interaction',
                'focus': 'Core communication and safety',
                'deliverables': ['Basic speech recognition', 'Simple gesture recognition', 'Safety protocols']
            },
            {
                'phase': 'Phase 2: Context Awareness',
                'focus': 'Environmental and social context',
                'deliverables': ['Situation awareness', 'Context adaptation', 'Multi-modal integration']
            },
            {
                'phase': 'Phase 3: Personalization',
                'focus': 'Individual user adaptation',
                'deliverables': ['User profiling', 'Preference learning', 'Adaptive behavior']
            },
            {
                'phase': 'Phase 4: Advanced Capabilities',
                'focus': 'Sophisticated interaction',
                'deliverables': ['Theory of mind', 'Complex social behaviors', 'Long-term relationship building']
            }
        ]

    @staticmethod
    def common_pitfalls():
        """Common pitfalls to avoid in HRI implementation"""
        return [
            "Over-complicating interaction design",
            "Ignoring cultural differences",
            "Insufficient safety testing",
            "Lack of user feedback mechanisms",
            "Poor error handling and recovery",
            "Inadequate privacy protection",
            "Failure to consider long-term effects",
            "Not accounting for diverse user abilities"
        ]

# Example usage of the implementation guide
def implement_hri_system():
    """Example implementation following best practices"""
    guide = HRIImplementationGuide()

    print("HRI Design Checklist:")
    for item in guide.design_checklist():
        print(f"- {item}")

    print("\nImplementation Phases:")
    for phase in guide.implementation_phases():
        print(f"\n{phase['phase']}:")
        print(f"  Focus: {phase['focus']}")
        print(f"  Deliverables: {', '.join(phase['deliverables'])}")

if __name__ == '__main__':
    implement_hri_system()
```

## Summary

Human-Robot Interaction represents one of the most challenging and rewarding areas in robotics. Successful HRI systems must seamlessly integrate multiple communication modalities, demonstrate social intelligence, adapt to individual users and cultural contexts, maintain safety protocols, and continuously learn from interactions.

Key takeaways from this chapter include:

1. **Multi-Modal Communication**: Effective HRI requires integrating speech, gesture, visual cues, and other communication channels to mirror natural human communication.

2. **Social Intelligence**: Robots must understand social context, maintain appropriate distances, respect cultural norms, and exhibit theory of mind to interact naturally with humans.

3. **Adaptive Learning**: Personalization engines and reinforcement learning enable robots to adapt their behavior to individual users and improve over time.

4. **Safety First**: Both physical and social safety protocols must be implemented to ensure secure human-robot interactions.

5. **Continuous Evaluation**: Regular assessment using appropriate metrics ensures that HRI systems meet their intended goals and maintain user satisfaction.

The future of HRI lies in creating robots that can form genuine partnerships with humans, understanding not just what people say but what they mean, and adapting their behavior to be helpful, safe, and socially appropriate. As these systems become more sophisticated, they will play an increasingly important role in our daily lives, from assistive robotics in healthcare to collaborative robots in manufacturing and service industries.

The implementation of HRI systems requires careful consideration of technical, social, and ethical factors. By following best practices and maintaining a user-centered design approach, developers can create robots that enhance human capabilities rather than replace them, leading to more effective and satisfying human-robot collaboration.