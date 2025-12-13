---
sidebar_position: 1
title: Digital Twin Workstation Setup Guide
---

# Digital Twin Workstation Setup Guide

## Overview

The Digital Twin Workstation is a comprehensive development environment for creating, testing, and simulating AI-native robotics applications. This setup provides the computational power and software stack necessary to work with digital twins of physical robots.

## System Requirements

### Minimum Specifications
- **CPU**: Intel i7 or AMD Ryzen 7 (8 cores, 16 threads)
- **RAM**: 32GB DDR4 (64GB recommended)
- **GPU**: NVIDIA RTX 3080 or higher (VRAM: 10GB+)
- **Storage**: 1TB NVMe SSD (2TB recommended)
- **OS**: Ubuntu 20.04 LTS or Windows 10/11 with WSL2

### Recommended Specifications
- **CPU**: Intel i9 or AMD Ryzen 9 (16+ cores)
- **RAM**: 64GB+ DDR4/DDR5
- **GPU**: NVIDIA RTX 4080/4090 or RTX A5000/A6000 (24GB+ VRAM)
- **Storage**: 2TB+ NVMe SSD

## Software Stack

### Core Components
1. **ROS 2 Humble Hawksbill** - Robot Operating System
2. **Gazebo Garden** - Physics simulation environment
3. **Unity 2023.2 LTS** - 3D visualization and simulation
4. **NVIDIA Isaac Sim** - Advanced robotics simulation platform
5. **Docker & NVIDIA Container Toolkit** - Containerized development environments

### Development Tools
- **Python 3.10+** - Primary development language
- **CUDA 11.8+** - GPU computing platform
- **cuDNN 8.6+** - Deep learning primitives
- **OpenCV 4.8+** - Computer vision library
- **PyTorch 2.0+** - Deep learning framework

## Installation Process

### Step 1: System Preparation
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install basic development tools
sudo apt install build-essential cmake git curl wget
```

### Step 2: NVIDIA GPU Drivers
```bash
# Install NVIDIA drivers
sudo apt install nvidia-driver-535 nvidia-utils-535
sudo reboot
```

### Step 3: Docker Setup
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### Step 4: ROS 2 Installation
```bash
# Set locale
sudo locale-gen en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# Add ROS 2 repository
sudo apt update && sudo apt install -y software-properties-common
sudo add-apt-repository universe

sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install ros-humble-desktop
sudo apt install python3-colcon-common-extensions
```

### Step 5: Simulation Environments
```bash
# Install Gazebo Garden
sudo apt install ros-humble-gazebo-*

# Install Unity Hub (via Unity website)
# Download and install from https://unity.com/download
```

## Hardware Components (Optional)

### Recommended Workstation Build
- **Case**: Full tower with excellent airflow
- **Motherboard**: ATX with multiple PCIe slots
- **PSU**: 850W+ 80+ Gold certified
- **Cooling**: AIO liquid cooling for CPU
- **Network**: 2.5GbE or higher for networking with physical robots

## Verification Steps

1. **ROS 2 Test**: Run `ros2 topic list` to verify ROS 2 installation
2. **GPU Test**: Run `nvidia-smi` to verify GPU drivers
3. **Docker Test**: Run `docker run --rm hello-world`
4. **Simulation Test**: Launch Gazebo with `ros2 launch gazebo_ros empty_world.launch.py`

## Troubleshooting

### Common Issues
- **GPU Memory Issues**: Reduce simulation complexity or increase GPU VRAM
- **ROS 2 Network**: Ensure proper ROS_DOMAIN_ID configuration for multi-robot setups
- **Simulation Performance**: Adjust physics engine parameters in Gazebo

### Performance Optimization
- Use dedicated SSD for simulation assets
- Close unnecessary applications during simulation
- Adjust simulation time step for performance vs accuracy trade-offs