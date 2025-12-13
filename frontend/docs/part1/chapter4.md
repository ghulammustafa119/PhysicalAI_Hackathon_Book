---
sidebar_position: 4
title: Chapter 4 - Learning and Adaptation in Physical AI
---

# Chapter 4: Learning and Adaptation in Physical AI

## Introduction to Learning in Physical AI

Learning and adaptation are fundamental capabilities that distinguish Physical AI from traditional programmed systems. While conventional robots execute pre-defined behaviors, Physical AI systems continuously acquire new knowledge, refine their understanding, and adapt their behavior based on experience. This chapter explores the diverse learning paradigms that enable robots to improve their performance over time and adapt to new situations.

### The Learning-Action Loop

Physical AI systems operate within a continuous learning-action loop that enables them to improve through experience:

- **Experience**: Interaction with the environment generates data and feedback
- **Learning**: New information is processed to update internal models and behaviors
- **Adaptation**: Behavior is modified based on learned information
- **Action**: Updated behaviors are executed in the environment
- **Evaluation**: Performance is assessed and used for further learning

This loop creates systems that become more capable and efficient over time, adapting to their specific operational contexts and user preferences.

### Types of Learning in Physical AI

Physical AI systems employ multiple learning paradigms, each suited to different aspects of robotic behavior:

- **Supervised Learning**: Learning from labeled examples provided by humans or other sources
- **Reinforcement Learning**: Learning through trial and error with reward feedback
- **Unsupervised Learning**: Discovering patterns and structure in unlabeled data
- **Imitation Learning**: Learning by observing and mimicking expert demonstrations
- **Lifelong Learning**: Continuously acquiring new skills while preserving existing knowledge

## Supervised Learning for Physical AI

Supervised learning enables robots to learn mappings from inputs to outputs based on labeled training examples, forming the basis for many perception and control tasks.

### Training Data Collection and Annotation

Effective supervised learning requires high-quality training data that represents the operational environment:

```python
import numpy as np
import cv2
import json
import os
from datetime import datetime
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from cv_bridge import CvBridge
import threading
import queue

class DataCollectionNode(Node):
    def __init__(self):
        super().__init__('data_collection_node')

        # Initialize data collection components
        self.bridge = CvBridge()
        self.data_queue = queue.Queue()
        self.collection_active = False
        self.dataset_path = '/data/robot_dataset'

        # Create dataset directory
        os.makedirs(self.dataset_path, exist_ok=True)
        os.makedirs(os.path.join(self.dataset_path, 'images'), exist_ok=True)
        os.makedirs(os.path.join(self.dataset_path, 'labels'), exist_ok=True)

        # Subscribers
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_callback, 10)
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)
        self.pose_sub = self.create_subscription(
            PoseStamped, 'target_pose', self.pose_callback, 10)
        self.command_sub = self.create_subscription(
            String, 'data_collection_command', self.command_callback, 10)

        # Publishers
        self.status_pub = self.create_publisher(String, 'data_collection_status', 10)

        # Data storage
        self.current_sample = {}
        self.sample_count = 0

        # Threading for data processing
        self.processing_thread = threading.Thread(target=self.process_data, daemon=True)
        self.processing_thread.start()

        self.get_logger().info('Data Collection Node initialized')

    def image_callback(self, msg):
        """Process image data for training"""
        if not self.collection_active:
            return

        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Store image temporarily
            timestamp = self.get_clock().now().seconds_nanoseconds()[0]
            image_filename = f"image_{timestamp}_{self.sample_count}.jpg"
            image_path = os.path.join(self.dataset_path, 'images', image_filename)

            # Save image
            cv2.imwrite(image_path, cv_image)

            # Store image reference in current sample
            self.current_sample['image_path'] = image_path
            self.current_sample['image_timestamp'] = timestamp

        except Exception as e:
            self.get_logger().error(f'Error in image processing: {str(e)}')

    def joint_state_callback(self, msg):
        """Process joint state data"""
        if not self.collection_active:
            return

        # Store joint positions for training
        self.current_sample['joint_positions'] = dict(zip(msg.name, msg.position))
        self.current_sample['joint_timestamp'] = self.get_clock().now().seconds_nanoseconds()[0]

    def pose_callback(self, msg):
        """Process target pose data"""
        if not self.collection_active:
            return

        # Store target pose as label
        self.current_sample['target_pose'] = {
            'position': {
                'x': msg.pose.position.x,
                'y': msg.pose.position.y,
                'z': msg.pose.position.z
            },
            'orientation': {
                'x': msg.pose.orientation.x,
                'y': msg.pose.orientation.y,
                'z': msg.pose.orientation.z,
                'w': msg.pose.orientation.w
            }
        }
        self.current_sample['pose_timestamp'] = self.get_clock().now().seconds_nanoseconds()[0]

    def command_callback(self, msg):
        """Handle data collection commands"""
        command_data = json.loads(msg.data)
        command = command_data.get('command')

        if command == 'start_collection':
            self.collection_active = True
            self.get_logger().info('Data collection started')
        elif command == 'stop_collection':
            self.collection_active = False
            self.get_logger().info('Data collection stopped')
        elif command == 'save_sample':
            self.save_current_sample()

    def save_current_sample(self):
        """Save the current sample to the dataset"""
        if not self.current_sample:
            return

        # Check if we have all required data
        required_keys = ['image_path', 'joint_positions', 'target_pose']
        if not all(key in self.current_sample for key in required_keys):
            self.get_logger().warn('Incomplete sample, skipping')
            return

        # Create sample filename
        timestamp = self.get_clock().now().seconds_nanoseconds()[0]
        sample_filename = f"sample_{timestamp}_{self.sample_count}.json"
        sample_path = os.path.join(self.dataset_path, 'labels', sample_filename)

        # Save sample data
        with open(sample_path, 'w') as f:
            json.dump(self.current_sample, f, indent=2)

        self.get_logger().info(f'Saved sample {self.sample_count}: {sample_filename}')
        self.sample_count += 1

        # Clear current sample
        self.current_sample = {}

    def process_data(self):
        """Process data in separate thread"""
        while rclpy.ok():
            try:
                # Process any queued data
                if not self.data_queue.empty():
                    item = self.data_queue.get(timeout=0.1)
                    # Process item (implementation depends on use case)
                    pass
            except queue.Empty:
                continue

class DataAnnotationNode(Node):
    def __init__(self):
        super().__init__('data_annotation_node')

        # Publishers and subscribers
        self.annotation_request_pub = self.create_publisher(String, 'annotation_request', 10)
        self.annotation_result_sub = self.create_subscription(
            String, 'annotation_result', self.annotation_result_callback, 10)

        # Annotation components
        self.annotation_queue = queue.Queue()
        self.annotation_history = []

        # Timer for annotation requests
        self.annotation_timer = self.create_timer(1.0, self.request_annotations)

        self.get_logger().info('Data Annotation Node initialized')

    def request_annotations(self):
        """Request human annotations for collected data"""
        # This would typically interface with a human annotation system
        # For demonstration, we'll simulate annotation requests
        if self.annotation_queue.empty():
            # Request annotation for a sample
            request = {
                'sample_id': f'sample_{len(self.annotation_history)}',
                'task': 'object_detection',
                'instructions': 'Label all objects in the image with bounding boxes'
            }

            request_msg = String()
            request_msg.data = json.dumps(request)
            self.annotation_request_pub.publish(request_msg)

    def annotation_result_callback(self, msg):
        """Process annotation results"""
        try:
            result = json.loads(msg.data)
            self.annotation_history.append(result)

            self.get_logger().info(f'Received annotation for sample: {result.get("sample_id")}')
        except json.JSONDecodeError:
            self.get_logger().error('Invalid annotation result format')

    def validate_annotations(self):
        """Validate annotation quality"""
        # Implement validation logic to ensure annotation quality
        # This might include consistency checks, expert review, etc.
        pass

class DatasetManager:
    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        self.samples = []
        self.metadata = {}

    def load_dataset(self):
        """Load dataset from disk"""
        # Load image and label files
        label_dir = os.path.join(self.dataset_path, 'labels')
        image_dir = os.path.join(self.dataset_path, 'images')

        for filename in os.listdir(label_dir):
            if filename.endswith('.json'):
                sample_path = os.path.join(label_dir, filename)

                with open(sample_path, 'r') as f:
                    sample_data = json.load(f)

                # Add image path if not in label file
                image_filename = filename.replace('.json', '.jpg')
                image_path = os.path.join(image_dir, image_filename)

                if os.path.exists(image_path):
                    sample_data['image_path'] = image_path
                    self.samples.append(sample_data)

        self.metadata['total_samples'] = len(self.samples)
        self.metadata['created'] = datetime.now().isoformat()

    def split_dataset(self, train_ratio=0.7, val_ratio=0.2, test_ratio=0.1):
        """Split dataset into training, validation, and test sets"""
        np.random.shuffle(self.samples)

        n_samples = len(self.samples)
        n_train = int(n_samples * train_ratio)
        n_val = int(n_samples * val_ratio)

        train_set = self.samples[:n_train]
        val_set = self.samples[n_train:n_train + n_val]
        test_set = self.samples[n_train + n_val:]

        return {
            'train': train_set,
            'validation': val_set,
            'test': test_set
        }

    def get_statistics(self):
        """Get dataset statistics"""
        stats = {
            'total_samples': len(self.samples),
            'sample_types': {},
            'class_distribution': {}
        }

        # Analyze sample types and distributions
        for sample in self.samples:
            # Count different types of samples
            sample_type = sample.get('task', 'unknown')
            stats['sample_types'][sample_type] = stats['sample_types'].get(sample_type, 0) + 1

        return stats
```

### Supervised Learning Models for Robotics

Supervised learning models form the backbone of many robotic capabilities, from perception to control:

```python
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class RobotDataset(Dataset):
    def __init__(self, samples, transform=None):
        """
        Robot dataset for supervised learning
        samples: list of sample dictionaries with input/output pairs
        """
        self.samples = samples
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        sample = self.samples[idx]

        # Extract input features (e.g., image, joint positions, sensor readings)
        input_features = self.extract_features(sample)
        target = self.extract_target(sample)

        if self.transform:
            input_features = self.transform(input_features)

        return torch.FloatTensor(input_features), torch.FloatTensor(target)

    def extract_features(self, sample):
        """Extract input features from sample"""
        # This would extract relevant features based on the task
        features = []

        # Example: concatenate joint positions and image features
        if 'joint_positions' in sample:
            joint_pos = list(sample['joint_positions'].values())
            features.extend(joint_pos)

        # Add other sensor features as needed
        # For example, if we had image features:
        # features.extend(sample.get('image_features', []))

        return features

    def extract_target(self, sample):
        """Extract target output from sample"""
        # This would extract the target based on the task
        # For example, target pose, action, classification label, etc.
        if 'target_pose' in sample:
            pose = sample['target_pose']
            target = [
                pose['position']['x'],
                pose['position']['y'],
                pose['position']['z']
            ]
        elif 'target_action' in sample:
            target = sample['target_action']
        else:
            target = [0.0] * 3  # Default target

        return target

class PerceptionModel(nn.Module):
    def __init__(self, input_size, output_size, hidden_sizes=[256, 128, 64]):
        super(PerceptionModel, self).__init__()

        layers = []
        prev_size = input_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, output_size))
        self.network = nn.Sequential(*layers)

    def forward(self, x):
        return self.network(x)

class ControlModel(nn.Module):
    def __init__(self, state_size, action_size, hidden_sizes=[128, 64]):
        super(ControlModel, self).__init__()

        layers = []
        prev_size = state_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, action_size))
        self.network = nn.Sequential(*layers)

    def forward(self, x):
        return self.network(x)

class SupervisedLearningNode(Node):
    def __init__(self):
        super().__init__('supervised_learning_node')

        # Model parameters
        self.input_size = 10  # Example input size
        self.output_size = 6  # Example output size (e.g., pose x,y,z + orientation)
        self.hidden_sizes = [256, 128, 64]

        # Initialize model
        self.model = PerceptionModel(self.input_size, self.output_size, self.hidden_sizes)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()

        # Publishers and subscribers
        self.model_update_pub = self.create_publisher(String, 'model_update', 10)
        self.training_status_pub = self.create_publisher(String, 'training_status', 10)
        self.prediction_request_sub = self.create_subscription(
            String, 'prediction_request', self.prediction_request_callback, 10)

        # Training components
        self.dataset_manager = DatasetManager('/data/robot_dataset')
        self.is_training = False
        self.training_history = []

        self.get_logger().info('Supervised Learning Node initialized')

    def start_training(self, dataset_samples):
        """Start supervised learning training"""
        if self.is_training:
            self.get_logger().warn('Training already in progress')
            return

        self.is_training = True

        # Create dataset and data loader
        robot_dataset = RobotDataset(dataset_samples)
        train_loader = DataLoader(robot_dataset, batch_size=32, shuffle=True)

        # Training loop
        num_epochs = 100
        for epoch in range(num_epochs):
            total_loss = 0.0

            for batch_idx, (inputs, targets) in enumerate(train_loader):
                # Forward pass
                outputs = self.model(inputs)
                loss = self.criterion(outputs, targets)

                # Backward pass
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

                total_loss += loss.item()

            avg_loss = total_loss / len(train_loader)
            self.training_history.append({'epoch': epoch, 'loss': avg_loss})

            # Publish training status
            status_msg = String()
            status_msg.data = json.dumps({
                'epoch': epoch,
                'loss': avg_loss,
                'status': 'training'
            })
            self.training_status_pub.publish(status_msg)

            self.get_logger().info(f'Epoch {epoch}, Loss: {avg_loss:.4f}')

        # Training complete
        self.is_training = False

        # Publish model update
        model_msg = String()
        model_msg.data = json.dumps({
            'model_state': self.serialize_model(),
            'training_complete': True
        })
        self.model_update_pub.publish(model_msg)

        self.get_logger().info('Training completed')

    def prediction_request_callback(self, msg):
        """Handle prediction requests"""
        try:
            request_data = json.loads(msg.data)
            input_features = torch.FloatTensor(request_data['features'])

            # Make prediction
            with torch.no_grad():
                prediction = self.model(input_features.unsqueeze(0))

            # Publish prediction
            prediction_msg = String()
            prediction_msg.data = json.dumps({
                'prediction': prediction.squeeze().tolist(),
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.model_update_pub.publish(prediction_msg)

        except Exception as e:
            self.get_logger().error(f'Error in prediction: {str(e)}')

    def serialize_model(self):
        """Serialize model state for transmission"""
        # In practice, you might want to use a more efficient serialization method
        # or save to file and transmit file path
        return str(self.model.state_dict())

    def evaluate_model(self, test_samples):
        """Evaluate model performance on test data"""
        self.model.eval()
        test_dataset = RobotDataset(test_samples)
        test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)

        total_loss = 0.0
        predictions = []
        targets = []

        with torch.no_grad():
            for inputs, batch_targets in test_loader:
                outputs = self.model(inputs)
                loss = self.criterion(outputs, batch_targets)
                total_loss += loss.item()

                predictions.extend(outputs.numpy())
                targets.extend(batch_targets.numpy())

        avg_loss = total_loss / len(test_loader)

        evaluation_results = {
            'average_loss': avg_loss,
            'predictions': predictions,
            'targets': targets,
            'metrics': self.calculate_metrics(predictions, targets)
        }

        return evaluation_results

    def calculate_metrics(self, predictions, targets):
        """Calculate evaluation metrics"""
        predictions = np.array(predictions)
        targets = np.array(targets)

        # Calculate various metrics
        mse = np.mean((predictions - targets) ** 2)
        mae = np.mean(np.abs(predictions - targets))

        # For classification tasks, you might calculate accuracy, precision, recall
        # For regression, use MSE, MAE, R², etc.

        return {
            'mse': float(mse),
            'mae': float(mae),
            'rmse': float(np.sqrt(mse))
        }

    def fine_tune_model(self, new_samples, learning_rate=0.0001):
        """Fine-tune model with new samples"""
        # Reduce learning rate for fine-tuning
        for param_group in self.optimizer.param_groups:
            param_group['lr'] = learning_rate

        # Train on new samples
        self.start_training(new_samples)

        # Restore original learning rate
        for param_group in self.optimizer.param_groups:
            param_group['lr'] = 0.001
```

### Transfer Learning and Domain Adaptation

Transfer learning enables robots to apply knowledge from one domain to another, accelerating learning and reducing data requirements:

```python
import torch
import torch.nn as nn
import torchvision.models as models
from torch.utils.data import DataLoader
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
import json

class TransferLearningNode(Node):
    def __init__(self):
        super().__init__('transfer_learning_node')

        # Pre-trained model (e.g., ResNet for vision tasks)
        self.pretrained_model = models.resnet18(pretrained=True)

        # Modify the final layer for our specific task
        num_features = self.pretrained_model.fc.in_features
        self.pretrained_model.fc = nn.Linear(num_features, 64)  # 64 features for robot task

        # Task-specific head
        self.task_head = nn.Sequential(
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 6)  # 6 outputs for our specific task
        )

        # Combined model
        self.model = nn.Sequential(
            self.pretrained_model,
            self.task_head
        )

        # Optimizer with different learning rates for different parts
        self.optimizer = optim.Adam([
            {'params': self.pretrained_model.parameters(), 'lr': 0.0001},  # Lower LR for pre-trained layers
            {'params': self.task_head.parameters(), 'lr': 0.001}        # Higher LR for new layers
        ])

        self.criterion = nn.MSELoss()

        # Publishers and subscribers
        self.transfer_status_pub = self.create_publisher(String, 'transfer_status', 10)

        # Training parameters
        self.fine_tuning = False
        self.freeze_pretrained = True

        self.get_logger().info('Transfer Learning Node initialized')

    def freeze_pretrained_layers(self, freeze=True):
        """Freeze or unfreeze pre-trained layers"""
        for param in self.pretrained_model.parameters():
            param.requires_grad = not freeze

        self.freeze_pretrained = freeze

    def adapt_to_new_domain(self, source_samples, target_samples):
        """Adapt model from source domain to target domain"""
        # Domain adaptation using unsupervised learning on target domain
        # This is a simplified approach - real domain adaptation is more complex

        # First, fine-tune on source domain
        self.freeze_pretrained_layers(True)  # Freeze most layers initially
        self.train_on_samples(source_samples, epochs=10)

        # Then, gradually unfreeze and adapt to target domain
        self.freeze_pretrained_layers(False)  # Unfreeze for adaptation
        self.train_on_samples(target_samples, epochs=20, learning_rate=0.00005)

        # Publish adaptation status
        status_msg = String()
        status_msg.data = json.dumps({
            'status': 'domain_adaptation_complete',
            'source_samples': len(source_samples),
            'target_samples': len(target_samples),
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        })
        self.transfer_status_pub.publish(status_msg)

    def train_on_samples(self, samples, epochs=10, learning_rate=0.001):
        """Train model on samples"""
        # Update learning rate if specified
        if learning_rate != 0.001:
            for param_group in self.optimizer.param_groups:
                param_group['lr'] = learning_rate

        # Create dataset and dataloader
        dataset = RobotDataset(samples)
        dataloader = DataLoader(dataset, batch_size=16, shuffle=True)

        self.model.train()
        for epoch in range(epochs):
            total_loss = 0.0

            for inputs, targets in dataloader:
                outputs = self.model(inputs)
                loss = self.criterion(outputs, targets)

                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

                total_loss += loss.item()

            avg_loss = total_loss / len(dataloader)
            self.get_logger().info(f'Domain adaptation epoch {epoch}, Loss: {avg_loss:.4f}')

class DomainAdaptationNode(Node):
    def __init__(self):
        super().__init__('domain_adaptation_node')

        # Domain adaptation components
        self.source_model = None
        self.target_model = None
        self.domain_discriminator = self.create_domain_discriminator()

        # Publishers and subscribers
        self.adaptation_status_pub = self.create_publisher(String, 'adaptation_status', 10)

        self.get_logger().info('Domain Adaptation Node initialized')

    def create_domain_discriminator(self):
        """Create domain discriminator for domain adaptation"""
        # Discriminator to distinguish between source and target domains
        discriminator = nn.Sequential(
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(16, 2),  # 2 classes: source and target
            nn.Softmax(dim=1)
        )
        return discriminator

    def adversarial_domain_adaptation(self, source_loader, target_loader):
        """Perform adversarial domain adaptation"""
        # This implements a simplified version of domain adversarial training
        # where we train the feature extractor to fool the domain discriminator

        feature_extractor = self.source_model  # The shared feature extractor
        discriminator = self.domain_discriminator

        # Optimizers for feature extractor and discriminator
        fe_optimizer = optim.Adam(feature_extractor.parameters(), lr=0.0001)
        disc_optimizer = optim.Adam(discriminator.parameters(), lr=0.0001)

        criterion = nn.CrossEntropyLoss()
        domain_criterion = nn.CrossEntropyLoss()  # For domain classification

        num_epochs = 20
        for epoch in range(num_epochs):
            for (source_data, _), (target_data, _) in zip(source_loader, target_loader):
                # Prepare domain labels (0 for source, 1 for target)
                source_domains = torch.zeros(source_data.size(0), dtype=torch.long)
                target_domains = torch.ones(target_data.size(0), dtype=torch.long)

                # Train discriminator
                disc_optimizer.zero_grad()

                # Source domain features
                source_features = feature_extractor(source_data)
                source_preds = discriminator(source_features.detach())
                source_loss = domain_criterion(source_preds, source_domains)

                # Target domain features
                target_features = feature_extractor(target_data)
                target_preds = discriminator(target_features.detach())
                target_loss = domain_criterion(target_preds, target_domains)

                disc_loss = source_loss + target_loss
                disc_loss.backward()
                disc_optimizer.step()

                # Train feature extractor to fool discriminator
                fe_optimizer.zero_grad()

                source_features = feature_extractor(source_data)
                source_preds = discriminator(source_features)
                source_adv_loss = domain_criterion(source_preds, target_domains)  # Try to predict as target

                target_features = feature_extractor(target_data)
                target_preds = discriminator(target_features)
                target_adv_loss = domain_criterion(target_preds, source_domains)  # Try to predict as source

                fe_loss = source_adv_loss + target_adv_loss
                fe_loss.backward()
                fe_optimizer.step()

            self.get_logger().info(f'Domain adaptation epoch {epoch} complete')

    def evaluate_domain_adaptation(self, source_test_loader, target_test_loader):
        """Evaluate domain adaptation performance"""
        # Evaluate model performance on both source and target domains
        self.source_model.eval()

        source_accuracy = self.evaluate_on_loader(source_test_loader)
        target_accuracy = self.evaluate_on_loader(target_test_loader)

        adaptation_results = {
            'source_accuracy': source_accuracy,
            'target_accuracy': target_accuracy,
            'adaptation_improvement': target_accuracy - 0.0,  # Assuming baseline
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        return adaptation_results

    def evaluate_on_loader(self, data_loader):
        """Evaluate model on data loader"""
        correct = 0
        total = 0

        with torch.no_grad():
            for inputs, targets in data_loader:
                outputs = self.source_model(inputs)
                _, predicted = torch.max(outputs.data, 1)
                total += targets.size(0)
                correct += (predicted == targets).sum().item()

        return correct / total if total > 0 else 0.0
```

## Reinforcement Learning in Physical AI

Reinforcement learning enables robots to learn optimal behaviors through interaction with their environment, receiving rewards for successful actions and penalties for failures.

### Markov Decision Processes for Robotics

Reinforcement learning in robotics is typically formulated as a Markov Decision Process (MDP), where the robot learns to select actions that maximize cumulative rewards:

```python
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import random
from collections import deque
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Image
from geometry_msgs.msg import Twist, Pose
from std_msgs.msg import String
import json

class RobotMDP:
    def __init__(self, state_space, action_space, gamma=0.99):
        """
        Markov Decision Process for robotic tasks
        state_space: dimension of state space
        action_space: dimension of action space
        gamma: discount factor
        """
        self.state_space = state_space
        self.action_space = action_space
        self.gamma = gamma

        # Robot-specific parameters
        self.state = np.zeros(state_space)
        self.action = np.zeros(action_space)
        self.reward = 0.0
        self.done = False

    def reset(self):
        """Reset the environment to initial state"""
        self.state = np.random.random(self.state_space) * 0.1  # Small random initial state
        self.reward = 0.0
        self.done = False
        return self.state

    def step(self, action):
        """
        Execute action and return (next_state, reward, done, info)
        """
        # Apply action to current state
        self.state = self.transition_function(self.state, action)

        # Calculate reward based on new state
        self.reward = self.reward_function(self.state, action)

        # Check if episode is done
        self.done = self.terminal_condition(self.state)

        return self.state.copy(), self.reward, self.done, {}

    def transition_function(self, state, action):
        """Define state transition function"""
        # This would be specific to the robotic task
        # For example, applying physics simulation or kinematic equations
        new_state = state + action * 0.01  # Simplified transition

        # Add some noise to make it more realistic
        noise = np.random.normal(0, 0.01, size=state.shape)
        new_state = new_state + noise

        return np.clip(new_state, -1.0, 1.0)  # Keep within bounds

    def reward_function(self, state, action):
        """Define reward function"""
        # Example: reward for reaching a target state
        target_state = np.zeros_like(state)
        target_state[0] = 0.5  # Target x position

        distance_to_target = np.linalg.norm(state - target_state)

        # Negative reward proportional to distance (closer = higher reward)
        reward = -distance_to_target

        # Add small penalty for large actions to encourage smooth behavior
        action_penalty = -0.01 * np.linalg.norm(action)

        return reward + action_penalty

    def terminal_condition(self, state):
        """Define terminal condition"""
        # Example: episode ends if robot reaches target or goes out of bounds
        target_state = np.zeros_like(state)
        target_state[0] = 0.5

        distance_to_target = np.linalg.norm(state - target_state)

        # Episode ends if close to target or state is too large
        return distance_to_target < 0.1 or np.any(np.abs(state) > 2.0)

class DQN(nn.Module):
    def __init__(self, state_size, action_size, hidden_sizes=[64, 64]):
        super(DQN, self).__init__()

        layers = []
        prev_size = state_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, action_size))
        self.network = nn.Sequential(*layers)

    def forward(self, state):
        return self.network(state)

class DQNAgent:
    def __init__(self, state_size, action_size, learning_rate=0.001, gamma=0.99, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min

        # Neural networks
        self.q_network = DQN(state_size, action_size)
        self.target_network = DQN(state_size, action_size)
        self.optimizer = optim.Adam(self.q_network.parameters(), lr=learning_rate)

        # Experience replay
        self.memory = deque(maxlen=10000)
        self.batch_size = 32

        # Update target network
        self.update_target_network()

    def update_target_network(self):
        """Update target network with weights from main network"""
        self.target_network.load_state_dict(self.q_network.state_dict())

    def remember(self, state, action, reward, next_state, done):
        """Store experience in replay buffer"""
        self.memory.append((state, action, reward, next_state, done))

    def act(self, state):
        """Choose action using epsilon-greedy policy"""
        if np.random.random() <= self.epsilon:
            return random.randrange(self.action_size)

        state_tensor = torch.FloatTensor(state).unsqueeze(0)
        q_values = self.q_network(state_tensor)
        return q_values.max(1)[1].item()

    def replay(self):
        """Train the model on experiences from replay buffer"""
        if len(self.memory) < self.batch_size:
            return

        batch = random.sample(self.memory, self.batch_size)
        states = torch.FloatTensor([e[0] for e in batch])
        actions = torch.LongTensor([e[1] for e in batch])
        rewards = torch.FloatTensor([e[2] for e in batch])
        next_states = torch.FloatTensor([e[3] for e in batch])
        dones = torch.BoolTensor([e[4] for e in batch])

        current_q_values = self.q_network(states).gather(1, actions.unsqueeze(1))
        next_q_values = self.target_network(next_states).max(1)[0].detach()
        target_q_values = rewards + (self.gamma * next_q_values * ~dones)

        loss = nn.MSELoss()(current_q_values.squeeze(), target_q_values)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

class ReinforcementLearningNode(Node):
    def __init__(self):
        super().__init__('reinforcement_learning_node')

        # RL parameters
        self.state_size = 10  # Example state size
        self.action_size = 4  # Example action size
        self.episode_count = 0
        self.max_episodes = 1000

        # Initialize DQN agent
        self.agent = DQNAgent(self.state_size, self.action_size)
        self.env = RobotMDP(self.state_size, self.action_size)

        # Publishers and subscribers
        self.rl_status_pub = self.create_publisher(String, 'rl_status', 10)
        self.action_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.rl_command_sub = self.create_subscription(
            String, 'rl_command', self.rl_command_callback, 10)

        # Training parameters
        self.is_training = False
        self.training_thread = None

        self.get_logger().info('Reinforcement Learning Node initialized')

    def rl_command_callback(self, msg):
        """Handle RL commands"""
        try:
            command_data = json.loads(msg.data)
            command = command_data.get('command')

            if command == 'start_training':
                self.start_training()
            elif command == 'stop_training':
                self.stop_training()
            elif command == 'reset_environment':
                self.env.reset()

        except json.JSONDecodeError:
            self.get_logger().error('Invalid RL command format')

    def start_training(self):
        """Start reinforcement learning training"""
        if self.is_training:
            self.get_logger().warn('Training already in progress')
            return

        self.is_training = True
        self.get_logger().info('Starting RL training')

        # Training loop
        scores = deque(maxlen=100)

        for episode in range(self.max_episodes):
            state = self.env.reset()
            total_reward = 0
            step_count = 0
            max_steps = 1000

            while step_count < max_steps and not self.env.done:
                # Choose action
                action = self.agent.act(state)

                # Take action
                next_state, reward, done, _ = self.env.step(self.discretize_action(action))

                # Store experience
                self.agent.remember(state, action, reward, next_state, done)

                # Train agent
                self.agent.replay()

                state = next_state
                total_reward += reward
                step_count += 1

                if done:
                    break

            scores.append(total_reward)

            # Update target network periodically
            if episode % 10 == 0:
                self.agent.update_target_network()

            # Publish training status
            status_msg = String()
            status_msg.data = json.dumps({
                'episode': episode,
                'reward': total_reward,
                'average_reward': np.mean(scores) if scores else 0,
                'epsilon': self.agent.epsilon,
                'status': 'training'
            })
            self.rl_status_pub.publish(status_msg)

            self.get_logger().info(f'Episode {episode}, Reward: {total_reward:.2f}, Avg: {np.mean(scores):.2f}')

            # Check if training should continue
            if not self.is_training:
                break

        self.is_training = False
        self.get_logger().info('RL training completed')

    def stop_training(self):
        """Stop reinforcement learning training"""
        self.is_training = False
        self.get_logger().info('RL training stopped')

    def discretize_action(self, action_idx):
        """Convert discrete action index to continuous action"""
        # Map discrete action to continuous space
        # This is a simple example - real implementation would be task-specific
        action = np.zeros(self.action_size)

        if action_idx < self.action_size:
            action[action_idx] = 1.0  # One-hot encoding for discrete action

        # Convert to more meaningful continuous action
        continuous_action = self.map_discrete_to_continuous(action)
        return continuous_action

    def map_discrete_to_continuous(self, discrete_action):
        """Map discrete action to continuous action space"""
        # Example mapping for navigation: [forward, backward, left, right]
        continuous_action = np.zeros(6)  # [vx, vy, vz, wx, wy, wz]

        if len(discrete_action) >= 4:
            # Map to velocity commands
            continuous_action[0] = discrete_action[0] - discrete_action[1]  # forward/backward
            continuous_action[1] = discrete_action[3] - discrete_action[2]  # left/right

        return continuous_action

    def execute_policy(self, observation):
        """Execute learned policy on current observation"""
        if not self.is_training:  # Only execute when not training
            action_idx = self.agent.act(observation)
            continuous_action = self.discretize_action(action_idx)

            # Publish action
            twist_msg = Twist()
            twist_msg.linear.x = float(continuous_action[0])
            twist_msg.linear.y = float(continuous_action[1])
            twist_msg.angular.z = float(continuous_action[5])

            self.action_pub.publish(twist_msg)
```

### Policy Gradient Methods

Policy gradient methods directly optimize the policy function, making them suitable for continuous action spaces common in robotics:

```python
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.distributions import Normal
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Image
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class PolicyNetwork(nn.Module):
    def __init__(self, state_size, action_size, hidden_sizes=[64, 64]):
        super(PolicyNetwork, self).__init__()

        layers = []
        prev_size = state_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size

        # Output mean and log_std for continuous action space
        self.network = nn.Sequential(*layers)
        self.mean_layer = nn.Linear(prev_size, action_size)
        self.log_std_layer = nn.Linear(prev_size, action_size)

    def forward(self, state):
        features = self.network(state)
        mean = torch.tanh(self.mean_layer(features))  # Tanh to bound mean
        log_std = self.log_std_layer(features)
        return mean, log_std

class ValueNetwork(nn.Module):
    def __init__(self, state_size, hidden_sizes=[64, 64]):
        super(ValueNetwork, self).__init__()

        layers = []
        prev_size = state_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, 1))
        self.network = nn.Sequential(*layers)

    def forward(self, state):
        return self.network(state)

class PPOAgent:
    def __init__(self, state_size, action_size, lr_actor=0.0003, lr_critic=0.001, gamma=0.99,
                 eps_clip=0.2, k_epochs=4, entropy_coef=0.01):
        self.state_size = state_size
        self.action_size = action_size
        self.gamma = gamma
        self.eps_clip = eps_clip
        self.k_epochs = k_epochs
        self.entropy_coef = entropy_coef

        # Networks
        self.policy_old = PolicyNetwork(state_size, action_size)
        self.policy_new = PolicyNetwork(state_size, action_size)
        self.value_old = ValueNetwork(state_size)
        self.value_new = ValueNetwork(state_size)

        # Optimizers
        self.optimizer_actor = optim.Adam(self.policy_new.parameters(), lr=lr_actor)
        self.optimizer_critic = optim.Adam(self.value_new.parameters(), lr=lr_critic)

        # Initialize old networks with new networks' parameters
        self.update_old_networks()

    def select_action(self, state):
        """Select action using current policy"""
        state = torch.FloatTensor(state).unsqueeze(0)

        mean, log_std = self.policy_old(state)
        std = log_std.exp()

        dist = Normal(mean, std)
        action = dist.sample()
        action_logprob = dist.log_prob(action)

        return action.detach().cpu().numpy()[0], action_logprob.detach().cpu().numpy()[0]

    def evaluate(self, state, action):
        """Evaluate (state, action) pair"""
        mean, log_std = self.policy_new(state)
        std = log_std.exp()

        dist = Normal(mean, std)
        action_logprobs = dist.log_prob(action)
        dist_entropy = dist.entropy()

        state_values = self.value_new(state)

        return action_logprobs, torch.squeeze(state_values), dist_entropy

    def update_old_networks(self):
        """Copy new networks' parameters to old networks"""
        self.policy_old.load_state_dict(self.policy_new.state_dict())
        self.value_old.load_state_dict(self.value_new.state_dict())

    def update(self, states, actions, logprobs, rewards, state_values, masks):
        """Update networks using PPO"""
        # Convert to tensors
        states = torch.FloatTensor(states)
        actions = torch.FloatTensor(actions)
        old_logprobs = torch.FloatTensor(logprobs)
        rewards = torch.FloatTensor(rewards).view(-1, 1)
        state_values = torch.FloatTensor(state_values).view(-1, 1)
        masks = torch.FloatTensor(masks).view(-1, 1)

        # Calculate discounted rewards
        discounted_rewards = []
        running_reward = 0
        for reward, mask in zip(reversed(rewards), reversed(masks)):
            running_reward = reward + self.gamma * running_reward * mask
            discounted_rewards.insert(0, running_reward)
        discounted_rewards = torch.FloatTensor(discounted_rewards)

        # Normalize rewards
        discounted_rewards = (discounted_rewards - discounted_rewards.mean()) / (discounted_rewards.std() + 1e-5)

        # Optimize policy for K epochs
        for _ in range(self.k_epochs):
            # Evaluate actions at current policy
            logprobs, state_values_new, dist_entropy = self.evaluate(states, actions)

            # Find ratio (pi_theta / pi_theta__old)
            ratios = torch.exp(logprobs - old_logprobs.detach())

            # Calculate surrogate losses
            advantages = discounted_rewards - state_values_new.detach()
            surr1 = ratios * advantages
            surr2 = torch.clamp(ratios, 1 - self.eps_clip, 1 + self.eps_clip) * advantages

            # Actor loss
            actor_loss = -torch.min(surr1, surr2) + self.entropy_coef * dist_entropy

            # Critic loss
            critic_loss = nn.MSELoss()(state_values_new, discounted_rewards)

            # Update networks
            self.optimizer_actor.zero_grad()
            actor_loss.mean().backward()
            self.optimizer_actor.step()

            self.optimizer_critic.zero_grad()
            critic_loss.backward()
            self.optimizer_critic.step()

        # Copy new networks' parameters to old networks
        self.update_old_networks()

class PPOReinforcementNode(Node):
    def __init__(self):
        super().__init__('ppo_reinforcement_node')

        # PPO parameters
        self.state_size = 12  # Example: joint positions, velocities, and sensor readings
        self.action_size = 6  # Example: joint velocity commands
        self.max_episodes = 500
        self.max_timesteps = 1000
        self.update_timestep = 2000  # Update policy every n timesteps

        # Initialize PPO agent
        self.agent = PPOAgent(self.state_size, self.action_size)

        # Storage for experiences
        self.states = []
        self.actions = []
        self.logprobs = []
        self.rewards = []
        self.state_values = []
        self.is_terminals = []

        # Current environment state
        self.current_state = np.zeros(self.state_size)
        self.timestep_count = 0

        # Publishers and subscribers
        self.ppo_status_pub = self.create_publisher(String, 'ppo_status', 10)
        self.action_pub = self.create_publisher(JointState, 'joint_velocity_commands', 10)
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)

        # Training parameters
        self.is_training = False
        self.episode_count = 0

        self.get_logger().info('PPO Reinforcement Learning Node initialized')

    def joint_state_callback(self, msg):
        """Process joint state and update current state representation"""
        # Update current state with joint information
        if len(msg.position) >= 6 and len(msg.velocity) >= 6:
            # Example: use first 6 joints for state
            joint_positions = msg.position[:6]
            joint_velocities = msg.velocity[:6]

            # Create state vector: [positions, velocities, additional features]
            self.current_state[:6] = joint_positions
            self.current_state[6:12] = joint_velocities

        # If training, continue with PPO logic
        if self.is_training:
            self.continue_training()

    def continue_training(self):
        """Continue training with current state"""
        if self.timestep_count % self.update_timestep == 0:
            # Update policy
            self.update_policy()

        # Select action
        action, logprob = self.agent.select_action(self.current_state)

        # Store experience
        with torch.no_grad():
            mean, log_std = self.agent.policy_old(torch.FloatTensor(self.current_state).unsqueeze(0))
            std = log_std.exp()
            dist = Normal(mean, std)
            state_value = self.agent.value_old(torch.FloatTensor(self.current_state).unsqueeze(0))

        self.states.append(self.current_state)
        self.actions.append(action)
        self.logprobs.append(logprob)
        self.state_values.append(state_value.item())
        self.is_terminals.append(False)  # Assume not terminal for now

        # Calculate reward (this would be based on task-specific criteria)
        reward = self.calculate_reward(action)
        self.rewards.append(reward)

        # Publish action
        joint_cmd = JointState()
        joint_cmd.name = [f'joint_{i}' for i in range(len(action))]
        joint_cmd.velocity = action.tolist()
        self.action_pub.publish(joint_cmd)

        self.timestep_count += 1

    def calculate_reward(self, action):
        """Calculate reward based on action and current state"""
        # Example reward function - this would be task-specific
        reward = 0.0

        # Penalize large actions to encourage smooth behavior
        action_penalty = -0.01 * np.sum(np.square(action))
        reward += action_penalty

        # Reward for maintaining stable joint positions (example)
        position_stability = -0.1 * np.sum(np.square(self.current_state[:6]))
        reward += position_stability

        # Additional task-specific rewards would go here
        # For example, if doing reaching task: reward for getting closer to target

        return reward

    def update_policy(self):
        """Update policy using collected experiences"""
        # Convert to numpy arrays
        old_states = np.squeeze(np.array(self.states), axis=1)
        old_actions = np.squeeze(np.array(self.actions), axis=1)
        old_logprobs = torch.squeeze(torch.tensor(self.logprobs), 1).detach()
        old_state_values = torch.squeeze(torch.tensor(self.state_values), 1).detach()
        old_rewards = self.rewards
        masks = self.is_terminals

        # Update networks
        self.agent.update(old_states, old_actions, old_logprobs, old_rewards, old_state_values, masks)

        # Clear stored experiences
        self.states = []
        self.actions = []
        self.logprobs = []
        self.rewards = []
        self.state_values = []
        self.is_terminals = []

        # Publish update status
        status_msg = String()
        status_msg.data = json.dumps({
            'timestep': self.timestep_count,
            'episode': self.episode_count,
            'status': 'policy_updated'
        })
        self.ppo_status_pub.publish(status_msg)

    def start_training(self):
        """Start PPO training"""
        self.is_training = True
        self.get_logger().info('Starting PPO training')

    def stop_training(self):
        """Stop PPO training"""
        self.is_training = False
        self.get_logger().info('PPO training stopped')
```

## Imitation Learning and Learning from Demonstration

Imitation learning enables robots to learn complex behaviors by observing and mimicking expert demonstrations, providing an efficient way to acquire skills.

### Behavioral Cloning

Behavioral cloning learns to map observations to actions by mimicking expert demonstrations:

```python
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from geometry_msgs.msg import Twist, Pose
from std_msgs.msg import String
from cv_bridge import CvBridge
import json

class DemonstrationDataset(Dataset):
    def __init__(self, demonstrations, transform=None):
        """
        Dataset for learning from demonstrations
        demonstrations: list of (state, action) pairs from expert demonstrations
        """
        self.demonstrations = demonstrations
        self.transform = transform

    def __len__(self):
        return len(self.demonstrations)

    def __getitem__(self, idx):
        state, action = self.demonstrations[idx]

        if self.transform:
            state = self.transform(state)

        return torch.FloatTensor(state), torch.FloatTensor(action)

class ImitationNetwork(nn.Module):
    def __init__(self, state_size, action_size, hidden_sizes=[256, 128, 64]):
        super(ImitationNetwork, self).__init__()

        layers = []
        prev_size = state_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, action_size))
        self.network = nn.Sequential(*layers)

    def forward(self, x):
        return self.network(x)

class BehavioralCloningNode(Node):
    def __init__(self):
        super().__init__('behavioral_cloning_node')

        # Network parameters
        self.state_size = 20  # Example: vision + joint + sensor data
        self.action_size = 6  # Example: velocity commands
        self.hidden_sizes = [256, 128, 64]

        # Initialize network
        self.network = ImitationNetwork(self.state_size, self.action_size, self.hidden_sizes)
        self.optimizer = optim.Adam(self.network.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()

        # Publishers and subscribers
        self.bc_status_pub = self.create_publisher(String, 'bc_status', 10)
        self.action_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.demo_data_sub = self.create_subscription(
            String, 'demonstration_data', self.demo_data_callback, 10)
        self.state_sub = self.create_subscription(
            String, 'robot_state', self.state_callback, 10)

        # Demonstration storage
        self.demonstrations = []
        self.is_training = False
        self.bridge = CvBridge()

        self.get_logger().info('Behavioral Cloning Node initialized')

    def demo_data_callback(self, msg):
        """Process demonstration data"""
        try:
            demo_data = json.loads(msg.data)

            # Extract state and action from demonstration
            state = demo_data.get('state', [0.0] * self.state_size)
            action = demo_data.get('action', [0.0] * self.action_size)

            # Store demonstration
            self.demonstrations.append((state, action))

            self.get_logger().info(f'Added demonstration {len(self.demonstrations)}')

        except json.JSONDecodeError:
            self.get_logger().error('Invalid demonstration data format')

    def state_callback(self, msg):
        """Process current state and execute learned policy"""
        try:
            state_data = json.loads(msg.data)

            # Extract current state features
            current_state = self.extract_state_features(state_data)

            # If trained, execute policy
            if not self.is_training and len(self.demonstrations) > 0:
                with torch.no_grad():
                    state_tensor = torch.FloatTensor(current_state).unsqueeze(0)
                    action = self.network(state_tensor).squeeze().numpy()

                    # Publish action
                    self.publish_action(action)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid state data format')

    def extract_state_features(self, state_data):
        """Extract features from state data"""
        # This would extract relevant features based on available sensors
        features = np.zeros(self.state_size)

        # Example: fill with mock data
        # In practice, this would extract from actual sensor data
        if 'joint_positions' in state_data:
            joint_pos = state_data['joint_positions']
            features[:len(joint_pos)] = joint_pos

        if 'sensor_readings' in state_data:
            sensors = state_data['sensor_readings']
            start_idx = len(joint_pos) if 'joint_positions' in state_data else 0
            end_idx = min(start_idx + len(sensors), self.state_size)
            features[start_idx:end_idx] = sensors[:end_idx-start_idx]

        return features.tolist()

    def publish_action(self, action):
        """Publish action to robot"""
        twist_msg = Twist()
        twist_msg.linear.x = float(action[0]) if len(action) > 0 else 0.0
        twist_msg.linear.y = float(action[1]) if len(action) > 1 else 0.0
        twist_msg.linear.z = float(action[2]) if len(action) > 2 else 0.0
        twist_msg.angular.x = float(action[3]) if len(action) > 3 else 0.0
        twist_msg.angular.y = float(action[4]) if len(action) > 4 else 0.0
        twist_msg.angular.z = float(action[5]) if len(action) > 5 else 0.0

        self.action_pub.publish(twist_msg)

    def train_behavioral_cloning(self):
        """Train behavioral cloning model"""
        if len(self.demonstrations) < 10:
            self.get_logger().warn('Not enough demonstrations for training')
            return

        self.is_training = True
        self.get_logger().info(f'Starting behavioral cloning with {len(self.demonstrations)} demonstrations')

        # Create dataset and dataloader
        dataset = DemonstrationDataset(self.demonstrations)
        dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

        # Training loop
        num_epochs = 100
        for epoch in range(num_epochs):
            total_loss = 0.0

            for states, actions in dataloader:
                # Forward pass
                predicted_actions = self.network(states)
                loss = self.criterion(predicted_actions, actions)

                # Backward pass
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

                total_loss += loss.item()

            avg_loss = total_loss / len(dataloader)

            # Publish training status
            status_msg = String()
            status_msg.data = json.dumps({
                'epoch': epoch,
                'loss': avg_loss,
                'demonstrations': len(self.demonstrations),
                'status': 'training'
            })
            self.bc_status_pub.publish(status_msg)

            self.get_logger().info(f'BC Epoch {epoch}, Loss: {avg_loss:.4f}')

        self.is_training = False
        self.get_logger().info('Behavioral cloning training completed')

    def evaluate_performance(self, test_demonstrations):
        """Evaluate behavioral cloning performance"""
        self.network.eval()

        total_error = 0.0
        num_samples = 0

        with torch.no_grad():
            for state, true_action in test_demonstrations:
                state_tensor = torch.FloatTensor(state).unsqueeze(0)
                predicted_action = self.network(state_tensor).squeeze().numpy()

                error = np.mean((predicted_action - np.array(true_action)) ** 2)
                total_error += error
                num_samples += 1

        avg_error = total_error / num_samples if num_samples > 0 else 0.0

        evaluation_results = {
            'mean_squared_error': avg_error,
            'num_samples': num_samples,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        return evaluation_results

class DemonstrationCollectionNode(Node):
    def __init__(self):
        super().__init__('demonstration_collection_node')

        # Publishers and subscribers
        self.demo_data_pub = self.create_publisher(String, 'demonstration_data', 10)
        self.status_pub = self.create_publisher(String, 'demo_collection_status', 10)

        # Subscribe to all relevant sensor data
        self.joint_state_sub = self.create_subscription(
            JointState, 'joint_states', self.joint_state_callback, 10)
        self.imu_sub = self.create_subscription(
            Imu, 'imu/data', self.imu_callback, 10)
        self.camera_sub = self.create_subscription(
            Image, 'camera/image_raw', self.camera_callback, 10)

        # Demonstration collection state
        self.collecting_demonstration = False
        self.current_demo = []
        self.demo_count = 0
        self.bridge = CvBridge()

        self.get_logger().info('Demonstration Collection Node initialized')

    def start_demonstration(self):
        """Start collecting a new demonstration"""
        self.collecting_demonstration = True
        self.current_demo = []
        self.get_logger().info('Started new demonstration collection')

    def stop_demonstration(self):
        """Stop demonstration collection and save"""
        if self.collecting_demonstration and self.current_demo:
            # Save demonstration
            demo_msg = String()
            demo_msg.data = json.dumps({
                'demo_id': f'demo_{self.demo_count}',
                'steps': self.current_demo,
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            })
            self.demo_data_pub.publish(demo_msg)

            self.demo_count += 1
            self.collecting_demonstration = False

            self.get_logger().info(f'Saved demonstration {self.demo_count} with {len(self.current_demo)} steps')

    def joint_state_callback(self, msg):
        """Process joint state for demonstration"""
        if not self.collecting_demonstration:
            return

        # Extract joint information
        joint_data = {
            'positions': list(msg.position),
            'velocities': list(msg.velocity),
            'effort': list(msg.effort),
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        # Add to current demonstration step
        if self.current_demo:
            self.current_demo[-1]['joint_state'] = joint_data
        else:
            # Start new step
            self.current_demo.append({'joint_state': joint_data})

    def imu_callback(self, msg):
        """Process IMU data for demonstration"""
        if not self.collecting_demonstration:
            return

        # Extract IMU information
        imu_data = {
            'linear_acceleration': [msg.linear_acceleration.x, msg.linear_acceleration.y, msg.linear_acceleration.z],
            'angular_velocity': [msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z],
            'orientation': [msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w],
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

        # Add to current demonstration step
        if self.current_demo:
            self.current_demo[-1]['imu'] = imu_data

    def camera_callback(self, msg):
        """Process camera data for demonstration"""
        if not self.collecting_demonstration:
            return

        # For demonstration, we might extract simple features
        # In practice, you'd process the image to extract relevant features
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")

            # Extract simple features (mean color, edges, etc.)
            features = {
                'mean_color': [
                    float(np.mean(cv_image[:,:,0])),
                    float(np.mean(cv_image[:,:,1])),
                    float(np.mean(cv_image[:,:,2]))
                ],
                'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
            }

            # Add to current demonstration step
            if self.current_demo:
                self.current_demo[-1]['camera_features'] = features

        except Exception as e:
            self.get_logger().error(f'Error processing camera data: {str(e)}')

    def extract_state_action_pair(self, demo_step):
        """Extract (state, action) pair from demonstration step"""
        # This would convert the rich demonstration data into
        # a (state, action) pair suitable for training
        state_features = []
        action_features = []

        # Extract state features from all sensor modalities
        if 'joint_state' in demo_step:
            joint_state = demo_step['joint_state']
            state_features.extend(joint_state['positions'])
            state_features.extend(joint_state['velocities'])

        if 'imu' in demo_step:
            imu = demo_step['imu']
            state_features.extend(imu['linear_acceleration'])
            state_features.extend(imu['angular_velocity'])

        if 'camera_features' in demo_step:
            cam_features = demo_step['camera_features']
            state_features.extend(cam_features['mean_color'])

        # Extract action (this might come from recorded commands or inferred from next state)
        # For now, we'll use the next joint velocities as the action
        action_features = state_features[len(state_features)//2:]  # Simplified

        return state_features[:20], action_features[:6]  # Limit to our network sizes
```

### Inverse Reinforcement Learning

Inverse reinforcement learning learns the reward function from expert demonstrations, enabling more robust policy learning:

```python
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.distributions import Categorical
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Image
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class RewardNetwork(nn.Module):
    def __init__(self, state_action_size, hidden_sizes=[64, 32]):
        super(RewardNetwork, self).__init__()

        layers = []
        prev_size = state_action_size

        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size

        layers.append(nn.Linear(prev_size, 1))
        self.network = nn.Sequential(*layers)

    def forward(self, state_action):
        return torch.sigmoid(self.network(state_action))  # Sigmoid to bound reward

class IRLAgent:
    def __init__(self, state_size, action_size, learning_rate=0.001):
        self.state_size = state_size
        self.action_size = action_size

        # Networks
        self.reward_network = RewardNetwork(state_size + action_size)
        self.policy_network = PolicyNetwork(state_size, action_size)

        # Optimizers
        self.reward_optimizer = optim.Adam(self.reward_network.parameters(), lr=learning_rate)
        self.policy_optimizer = optim.Adam(self.policy_network.parameters(), lr=learning_rate)

    def get_reward(self, state, action):
        """Get reward from reward network"""
        state_action = torch.cat([torch.FloatTensor(state), torch.FloatTensor(action)], dim=-1)
        if state_action.dim() == 1:
            state_action = state_action.unsqueeze(0)
        return self.reward_network(state_action)

    def update_reward(self, expert_states, expert_actions, policy_states, policy_actions):
        """Update reward network to distinguish expert from policy"""
        # Expert demonstrations should have higher reward than policy rollouts
        expert_rewards = self.reward_network(torch.cat([expert_states, expert_actions], dim=1))
        policy_rewards = self.reward_network(torch.cat([policy_states, policy_actions], dim=1))

        # Maximize log probability of expert being better than policy
        loss = -torch.log(torch.sigmoid(expert_rewards - policy_rewards)).mean()

        self.reward_optimizer.zero_grad()
        loss.backward()
        self.reward_optimizer.step()

        return loss.item()

    def update_policy(self, states, actions, rewards):
        """Update policy using computed rewards"""
        # This would typically use a policy gradient method like PPO
        # For simplicity, we'll use a basic policy gradient update
        states_tensor = torch.FloatTensor(states)
        actions_tensor = torch.FloatTensor(actions)
        rewards_tensor = torch.FloatTensor(rewards).unsqueeze(1)

        # Get action probabilities from policy
        means, log_stds = self.policy_network(states_tensor)
        stds = torch.exp(log_stds)

        # Calculate log probabilities
        dist = torch.distributions.Normal(means, stds)
        log_probs = dist.log_prob(actions_tensor).sum(dim=1, keepdim=True)

        # Policy loss (maximize expected reward)
        policy_loss = -(log_probs * rewards_tensor).mean()

        self.policy_optimizer.zero_grad()
        policy_loss.backward()
        self.policy_optimizer.step()

class IRLNode(Node):
    def __init__(self):
        super().__init__('irl_node')

        # IRL parameters
        self.state_size = 12
        self.action_size = 6
        self.learning_rate = 0.001

        # Initialize IRL agent
        self.agent = IRLAgent(self.state_size, self.action_size, self.learning_rate)

        # Publishers and subscribers
        self.irl_status_pub = self.create_publisher(String, 'irl_status', 10)
        self.action_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.demo_sub = self.create_subscription(
            String, 'expert_demonstration', self.demo_callback, 10)
        self.state_sub = self.create_subscription(
            String, 'robot_state', self.state_callback, 10)

        # Storage for demonstrations and rollouts
        self.expert_demonstrations = []
        self.policy_rollouts = []
        self.is_training = False

        self.get_logger().info('Inverse Reinforcement Learning Node initialized')

    def demo_callback(self, msg):
        """Process expert demonstrations"""
        try:
            demo_data = json.loads(msg.data)

            # Store expert demonstration
            self.expert_demonstrations.append(demo_data)

            self.get_logger().info(f'Stored expert demonstration {len(self.expert_demonstrations)}')

        except json.JSONDecodeError:
            self.get_logger().error('Invalid demonstration data format')

    def state_callback(self, msg):
        """Process current state"""
        try:
            state_data = json.loads(msg.data)

            # Extract state features
            current_state = self.extract_state_features(state_data)

            # If trained, execute policy
            if not self.is_training and len(self.expert_demonstrations) > 0:
                with torch.no_grad():
                    # Get action from policy network
                    mean, log_std = self.agent.policy_network(torch.FloatTensor(current_state).unsqueeze(0))
                    std = torch.exp(log_std)

                    # Sample action from distribution
                    dist = torch.distributions.Normal(mean, std)
                    action = dist.sample().squeeze().numpy()

                    # Publish action
                    self.publish_action(action)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid state data format')

    def extract_state_features(self, state_data):
        """Extract features from state data"""
        # This would extract relevant features from actual sensor data
        features = np.zeros(self.state_size).tolist()

        # Example extraction logic
        if 'joint_positions' in state_data:
            joints = state_data['joint_positions']
            features[:len(joints)] = joints[:self.state_size]

        return features

    def publish_action(self, action):
        """Publish action to robot"""
        twist_msg = Twist()
        twist_msg.linear.x = float(action[0]) if len(action) > 0 else 0.0
        twist_msg.linear.y = float(action[1]) if len(action) > 1 else 0.0
        twist_msg.linear.z = float(action[2]) if len(action) > 2 else 0.0
        twist_msg.angular.x = float(action[3]) if len(action) > 3 else 0.0
        twist_msg.angular.y = float(action[4]) if len(action) > 4 else 0.0
        twist_msg.angular.z = float(action[5]) if len(action) > 5 else 0.0

        self.action_pub.publish(twist_msg)

    def train_irl(self):
        """Train Inverse Reinforcement Learning model"""
        if len(self.expert_demonstrations) < 5:
            self.get_logger().warn('Not enough expert demonstrations for IRL training')
            return

        self.is_training = True
        self.get_logger().info('Starting IRL training')

        # Training parameters
        num_iterations = 100
        policy_updates_per_iter = 5

        for iteration in range(num_iterations):
            # Collect policy rollouts by executing current policy
            policy_rollouts = self.collect_policy_rollouts(10)  # Collect 10 rollouts

            if not policy_rollouts:
                continue

            # Convert demonstrations and rollouts to tensors
            expert_states = torch.FloatTensor([step['state'] for demo in self.expert_demonstrations for step in demo['steps']])
            expert_actions = torch.FloatTensor([step['action'] for demo in self.expert_demonstrations for step in demo['steps']])

            policy_states = torch.FloatTensor([step['state'] for rollout in policy_rollouts for step in rollout])
            policy_actions = torch.FloatTensor([step['action'] for rollout in policy_rollouts for step in rollout])

            # Update reward network to distinguish expert from policy
            reward_loss = self.agent.update_reward(
                expert_states, expert_actions,
                policy_states, policy_actions
            )

            # Update policy using learned rewards
            for _ in range(policy_updates_per_iter):
                # Calculate rewards for policy rollouts using learned reward function
                with torch.no_grad():
                    rollout_rewards = self.agent.get_reward(policy_states, policy_actions).squeeze().numpy()

                # Update policy
                self.agent.update_policy(
                    policy_states.numpy(),
                    policy_actions.numpy(),
                    rollout_rewards
                )

            # Publish training status
            status_msg = String()
            status_msg.data = json.dumps({
                'iteration': iteration,
                'reward_loss': reward_loss,
                'expert_demos': len(self.expert_demonstrations),
                'policy_rollouts': len(policy_rollouts),
                'status': 'training'
            })
            self.irl_status_pub.publish(status_msg)

            self.get_logger().info(f'IRL Iteration {iteration}, Reward Loss: {reward_loss:.4f}')

        self.is_training = False
        self.get_logger().info('IRL training completed')

    def collect_policy_rollouts(self, num_rollouts):
        """Collect rollouts using current policy"""
        rollouts = []

        # This would involve executing the current policy in simulation or real environment
        # For demonstration, we'll create mock rollouts
        for _ in range(num_rollouts):
            rollout = []
            state = np.random.random(self.state_size).tolist()

            for step in range(50):  # 50 steps per rollout
                # Get action from current policy
                with torch.no_grad():
                    mean, log_std = self.agent.policy_network(torch.FloatTensor(state).unsqueeze(0))
                    std = torch.exp(log_std)
                    dist = torch.distributions.Normal(mean, std)
                    action = dist.sample().squeeze().numpy()

                # Simulate next state (simplified)
                next_state = (np.array(state) + action * 0.01 + np.random.normal(0, 0.01, size=state.shape)).tolist()

                rollout.append({
                    'state': state,
                    'action': action.tolist()
                })

                state = next_state

                # Check termination condition
                if np.linalg.norm(np.array(state)) > 2.0:
                    break

            if rollout:
                rollouts.append(rollout)

        return rollouts
```

## Lifelong Learning and Continual Adaptation

Lifelong learning enables robots to continuously acquire new skills while preserving previously learned knowledge, crucial for long-term deployment.

### Continual Learning Architectures

```python
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.utils.data import Dataset, DataLoader
import copy
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class ProgressiveNeuralNetworks(nn.Module):
    def __init__(self, input_size, output_size, num_tasks, hidden_sizes=[64, 32]):
        super(ProgressiveNeuralNetworks, self).__init__()

        self.num_tasks = num_tasks
        self.hidden_sizes = hidden_sizes

        # Create networks for each task
        self.task_networks = nn.ModuleList()
        for i in range(num_tasks):
            task_net = self.create_task_network(input_size, output_size, hidden_sizes)
            self.task_networks.append(task_net)

        # Lateral connections for knowledge transfer
        self.lateral_connections = nn.ModuleList()
        for i in range(1, num_tasks):
            lateral_conns = nn.ModuleList()
            for j in range(i):  # Connect to all previous columns
                conn = nn.Linear(hidden_sizes[-1], hidden_sizes[-1])
                lateral_conns.append(conn)
            self.lateral_connections.append(lateral_conns)

    def create_task_network(self, input_size, output_size, hidden_sizes):
        """Create a task-specific network"""
        layers = [nn.Linear(input_size, hidden_sizes[0]), nn.ReLU()]

        for i in range(len(hidden_sizes) - 1):
            layers.extend([
                nn.Linear(hidden_sizes[i], hidden_sizes[i+1]),
                nn.ReLU()
            ])

        layers.append(nn.Linear(hidden_sizes[-1], output_size))
        return nn.Sequential(*layers)

    def forward(self, x, task_id):
        """Forward pass for specific task"""
        if task_id == 0:
            # First task: no lateral connections
            return self.task_networks[0](x)
        else:
            # Later tasks: combine with lateral connections
            # Get output from current task network
            current_output = self.task_networks[task_id][:-1](x)  # All layers except last

            # Get outputs from previous tasks and apply lateral connections
            lateral_outputs = []
            for prev_task_id in range(task_id):
                prev_output = self.task_networks[prev_task_id][:-1](x)  # Output before last layer
                lateral_output = self.lateral_connections[task_id-1][prev_task_id](prev_output)
                lateral_outputs.append(lateral_output)

            # Combine current output with lateral outputs
            combined = current_output
            for lateral_output in lateral_outputs:
                combined = combined + lateral_output

            # Apply final layer
            final_output = self.task_networks[task_id][-1](combined)
            return final_output

class ElasticWeightConsolidation(nn.Module):
    def __init__(self, network, lambda_reg=100):
        super(ElasticWeightConsolidation, self).__init__()

        self.network = network
        self.lambda_reg = lambda_reg

        # Store important weights for each task
        self.task_importance = {}  # Fisher information matrix
        self.task_params = {}      # Optimal parameters for each task

    def update_importance(self, dataloader, task_id):
        """Update importance weights for current task"""
        self.network.eval()

        # Initialize importance for this task
        self.task_importance[task_id] = {}
        self.task_params[task_id] = {}

        # Store current parameters
        for name, param in self.network.named_parameters():
            self.task_params[task_id][name] = param.data.clone()
            self.task_importance[task_id][name] = torch.zeros_like(param.data)

        # Calculate Fisher Information Matrix
        for states, actions in dataloader:
            self.network.zero_grad()
            outputs = self.network(states)

            # Calculate log probabilities
            log_probs = torch.log_softmax(outputs, dim=1)
            loss = -log_probs.gather(1, actions.unsqueeze(1)).mean()
            loss.backward()

            # Accumulate squared gradients (Fisher Information)
            for name, param in self.network.named_parameters():
                if param.grad is not None:
                    self.task_importance[task_id][name] += param.grad.data ** 2

        # Normalize by number of samples
        for name in self.task_importance[task_id]:
            self.task_importance[task_id][name] /= len(dataloader)

    def penalty(self, task_ids):
        """Calculate penalty for deviating from previous tasks' optimal parameters"""
        loss = 0
        for task_id in task_ids:
            if task_id in self.task_importance:
                for name, param in self.network.named_parameters():
                    if name in self.task_importance[task_id]:
                        importance = self.task_importance[task_id][name]
                        opt_param = self.task_params[task_id][name]
                        loss += (importance * (param - opt_param) ** 2).sum()
        return self.lambda_reg * loss

class ContinualLearningNode(Node):
    def __init__(self):
        super().__init__('continual_learning_node')

        # Continual learning parameters
        self.input_size = 20
        self.output_size = 6
        self.num_tasks = 5  # Number of different tasks to learn
        self.hidden_sizes = [128, 64, 32]

        # Initialize continual learning architectures
        self.pnn = ProgressiveNeuralNetworks(
            self.input_size, self.output_size, self.num_tasks, self.hidden_sizes
        )
        self.ewc = ElasticWeightConsolidation(copy.deepcopy(self.pnn))

        # Optimizers for different approaches
        self.pnn_optimizer = optim.Adam(self.pnn.parameters(), lr=0.001)
        self.ewc_optimizer = optim.Adam(self.ewc.network.parameters(), lr=0.001)

        # Publishers and subscribers
        self.cl_status_pub = self.create_publisher(String, 'continual_learning_status', 10)
        self.action_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.task_data_sub = self.create_subscription(
            String, 'task_data', self.task_data_callback, 10)

        # Task management
        self.current_task_id = 0
        self.task_datasets = {}
        self.task_performance = {}
        self.is_training = False

        self.get_logger().info('Continual Learning Node initialized')

    def task_data_callback(self, msg):
        """Process task-specific data"""
        try:
            task_data = json.loads(msg.data)
            task_id = task_data.get('task_id', 0)
            data_type = task_data.get('type', 'training')

            if data_type == 'training':
                # Store training data for this task
                if task_id not in self.task_datasets:
                    self.task_datasets[task_id] = []

                self.task_datasets[task_id].append(task_data)

                self.get_logger().info(f'Added training data for task {task_id}, total: {len(self.task_datasets[task_id])}')

            elif data_type == 'execution':
                # Execute current policy for this task
                self.execute_task_policy(task_id, task_data)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid task data format')

    def execute_task_policy(self, task_id, task_data):
        """Execute policy for specific task"""
        if not self.is_training:
            state = task_data.get('state', [0.0] * self.input_size)

            with torch.no_grad():
                state_tensor = torch.FloatTensor(state).unsqueeze(0)

                # Use appropriate network based on approach
                if hasattr(self, 'use_pnn') and self.use_pnn:
                    action = self.pnn(state_tensor, min(task_id, self.num_tasks-1))
                else:
                    action = self.ewc.network(state_tensor)

                action = action.squeeze().numpy()

            # Publish action
            twist_msg = Twist()
            twist_msg.linear.x = float(action[0]) if len(action) > 0 else 0.0
            twist_msg.linear.y = float(action[1]) if len(action) > 1 else 0.0
            twist_msg.linear.z = float(action[2]) if len(action) > 2 else 0.0
            twist_msg.angular.x = float(action[3]) if len(action) > 3 else 0.0
            twist_msg.angular.y = float(action[4]) if len(action) > 4 else 0.0
            twist_msg.angular.z = float(action[5]) if len(action) > 5 else 0.0

            self.action_pub.publish(twist_msg)

    def train_progressive_networks(self):
        """Train using Progressive Neural Networks"""
        self.is_training = True
        self.use_pnn = True
        self.get_logger().info('Training with Progressive Neural Networks')

        for task_id in range(min(len(self.task_datasets), self.num_tasks)):
            if task_id not in self.task_datasets or len(self.task_datasets[task_id]) < 10:
                continue

            # Prepare dataset for this task
            dataset = self.prepare_task_dataset(self.task_datasets[task_id])
            dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

            # Train on this task
            num_epochs = 50
            for epoch in range(num_epochs):
                total_loss = 0.0

                for states, actions in dataloader:
                    # Forward pass
                    outputs = self.pnn(states, task_id)
                    loss = nn.MSELoss()(outputs, actions)

                    # Backward pass
                    self.pnn_optimizer.zero_grad()
                    loss.backward()
                    self.pnn_optimizer.step()

                    total_loss += loss.item()

                avg_loss = total_loss / len(dataloader)

                self.get_logger().info(f'Task {task_id}, Epoch {epoch}, Loss: {avg_loss:.4f}')

            # Evaluate performance on this task
            performance = self.evaluate_task_performance(task_id, dataloader)
            self.task_performance[task_id] = performance

            # Publish status
            status_msg = String()
            status_msg.data = json.dumps({
                'task_id': task_id,
                'approach': 'PNN',
                'performance': performance,
                'status': 'trained'
            })
            self.cl_status_pub.publish(status_msg)

        self.is_training = False
        self.get_logger().info('PNN training completed')

    def train_elastic_weight_consolidation(self):
        """Train using Elastic Weight Consolidation"""
        self.is_training = True
        self.use_pnn = False
        self.get_logger().info('Training with Elastic Weight Consolidation')

        for task_id in range(min(len(self.task_datasets), self.num_tasks)):
            if task_id not in self.task_datasets or len(self.task_datasets[task_id]) < 10:
                continue

            # Prepare dataset for this task
            dataset = self.prepare_task_dataset(self.task_datasets[task_id])
            dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

            # Train on this task
            num_epochs = 50
            for epoch in range(num_epochs):
                total_loss = 0.0

                for states, actions in dataloader:
                    # Forward pass
                    outputs = self.ewc.network(states)
                    main_loss = nn.MSELoss()(outputs, actions)

                    # Add EWC penalty for previous tasks
                    ewc_penalty = self.ewc.penalty(list(range(task_id))) if task_id > 0 else 0

                    # Total loss
                    total_batch_loss = main_loss + ewc_penalty

                    # Backward pass
                    self.ewc_optimizer.zero_grad()
                    total_batch_loss.backward()
                    self.ewc_optimizer.step()

                    total_loss += total_batch_loss.item()

                avg_loss = total_loss / len(dataloader)

                self.get_logger().info(f'Task {task_id}, Epoch {epoch}, Loss: {avg_loss:.4f}')

            # Update importance weights for this task
            self.ewc.update_importance(dataloader, task_id)

            # Evaluate performance on this task
            performance = self.evaluate_task_performance(task_id, dataloader)
            self.task_performance[task_id] = performance

            # Publish status
            status_msg = String()
            status_msg.data = json.dumps({
                'task_id': task_id,
                'approach': 'EWC',
                'performance': performance,
                'status': 'trained'
            })
            self.cl_status_pub.publish(status_msg)

        self.is_training = False
        self.get_logger().info('EWC training completed')

    def prepare_task_dataset(self, task_data_list):
        """Prepare dataset from task data list"""
        states = []
        actions = []

        for task_data in task_data_list:
            if 'state' in task_data and 'action' in task_data:
                states.append(task_data['state'])
                actions.append(task_data['action'])

        return ContinualDataset(states, actions)

    def evaluate_task_performance(self, task_id, dataloader):
        """Evaluate performance on a specific task"""
        self.ewc.network.eval()
        total_error = 0.0
        num_samples = 0

        with torch.no_grad():
            for states, true_actions in dataloader:
                if hasattr(self, 'use_pnn') and self.use_pnn:
                    # Use PNN for evaluation
                    outputs = torch.stack([self.pnn(state.unsqueeze(0), task_id) for state in states])
                else:
                    outputs = self.ewc.network(states)

                error = nn.MSELoss()(outputs, true_actions)
                total_error += error.item()
                num_samples += len(states)

        avg_error = total_error / num_samples if num_samples > 0 else float('inf')

        return {
            'mse': avg_error,
            'num_samples': num_samples,
            'timestamp': self.get_clock().now().seconds_nanoseconds()[0]
        }

class ContinualDataset(Dataset):
    def __init__(self, states, actions):
        self.states = torch.FloatTensor(states)
        self.actions = torch.FloatTensor(actions)

    def __len__(self):
        return len(self.states)

    def __getitem__(self, idx):
        return self.states[idx], self.actions[idx]

class MemoryReplayNode(Node):
    def __init__(self):
        super().__init__('memory_replay_node')

        # Memory replay parameters
        self.memory_size = 10000
        self.batch_size = 32
        self.replay_ratio = 0.5  # Ratio of replay samples vs new samples

        # Experience replay buffer
        self.replay_buffer = []
        self.task_labels = []  # Track which task each experience belongs to

        # Publishers and subscribers
        self.memory_status_pub = self.create_publisher(String, 'memory_status', 10)
        self.experience_sub = self.create_subscription(
            String, 'experience_data', self.experience_callback, 10)

        self.get_logger().info('Memory Replay Node initialized')

    def experience_callback(self, msg):
        """Process new experience"""
        try:
            experience = json.loads(msg.data)

            # Add to replay buffer
            self.add_experience(experience)

            # Publish memory status
            status_msg = String()
            status_msg.data = json.dumps({
                'buffer_size': len(self.replay_buffer),
                'max_size': self.memory_size,
                'status': 'experience_added'
            })
            self.memory_status_pub.publish(status_msg)

        except json.JSONDecodeError:
            self.get_logger().error('Invalid experience data format')

    def add_experience(self, experience):
        """Add experience to replay buffer"""
        # Add to buffer
        self.replay_buffer.append(experience)
        self.task_labels.append(experience.get('task_id', 0))

        # Maintain buffer size
        if len(self.replay_buffer) > self.memory_size:
            # Remove oldest experiences
            excess = len(self.replay_buffer) - self.memory_size
            self.replay_buffer = self.replay_buffer[excess:]
            self.task_labels = self.task_labels[excess:]

    def sample_batch(self, current_task_id, batch_size=None):
        """Sample batch with replay of previous tasks"""
        if batch_size is None:
            batch_size = self.batch_size

        if len(self.replay_buffer) == 0:
            return []

        # Calculate how many samples from current vs previous tasks
        new_samples = int(batch_size * (1 - self.replay_ratio))
        replay_samples = batch_size - new_samples

        batch = []

        # Add some recent experiences from current task
        if hasattr(self, 'recent_experiences'):
            recent_current = [exp for exp in self.recent_experiences
                            if exp.get('task_id', 0) == current_task_id]
            batch.extend(recent_current[:new_samples])

        # Add replayed experiences from previous tasks
        if len(self.replay_buffer) > 0:
            # Sample randomly from replay buffer
            indices = np.random.choice(len(self.replay_buffer),
                                     min(replay_samples, len(self.replay_buffer)),
                                     replace=False)
            replay_experiences = [self.replay_buffer[i] for i in indices]
            batch.extend(replay_experiences)

        return batch

    def get_task_experiences(self, task_id, num_samples=100):
        """Get experiences specifically for a task"""
        task_experiences = [exp for i, exp in enumerate(self.replay_buffer)
                           if self.task_labels[i] == task_id]

        # Return random sample
        if len(task_experiences) > num_samples:
            indices = np.random.choice(len(task_experiences), num_samples, replace=False)
            return [task_experiences[i] for i in indices]
        else:
            return task_experiences
```

## Summary

Learning and adaptation are fundamental capabilities that enable Physical AI systems to improve their performance over time and adapt to new situations. This chapter has explored several key learning paradigms:

1. **Supervised Learning**: Enables robots to learn mappings from inputs to outputs based on labeled examples, forming the basis for perception and control systems.

2. **Reinforcement Learning**: Allows robots to learn optimal behaviors through trial and error with reward feedback, particularly useful for sequential decision-making tasks.

3. **Imitation Learning**: Enables rapid skill acquisition by learning from expert demonstrations, providing an efficient alternative to learning from scratch.

4. **Continual Learning**: Addresses the challenge of learning new tasks while preserving knowledge from previous tasks, essential for long-term deployment.

Each learning approach has its strengths and is suitable for different aspects of robotic behavior. The choice of learning method depends on factors such as available training data, task complexity, safety requirements, and computational constraints.

The integration of multiple learning approaches often yields the best results, with supervised learning providing foundational capabilities, reinforcement learning optimizing performance, and continual learning ensuring long-term adaptability. As Physical AI systems become more sophisticated, their learning capabilities will continue to advance, enabling robots to become increasingly capable and adaptable partners in our world.