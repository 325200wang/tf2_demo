# ROS2 TF2 VLA Spatial Reasoning Demo

## Overview

This project demonstrates a complete understanding of **coordinate transformation** and **spatial reasoning** in robotics - key concepts for Vision-Language Action (VLA) tasks. Rather than just publishing TF transformations, this demo shows the full pipeline:

**从相机看到的物体 → 机器人坐标系 → 全局地图坐标系**

(From camera-detected objects → robot coordinate frame → global map frame)

### Key Insight

The demo shows how a robot can:
1. Detect an object in its **camera frame** (via a "VLA model")
2. Transform that detection to its own **base_link frame** (where am I in my body?)
3. Transform it further to a **global map frame** (where is it in the world?)

This demonstrates the core ability: **understanding how spatial relationships change across different reference frames** - exactly what an embodied AI agent must do.

## TF Tree Structure

```
map (world reference frame)
 └── base_link (robot body center)
      └── camera_link (where the camera sees from)
           └── object_frame (dynamic target, moves in front of camera)
```

**Frame Meanings:**
- **map**: Global coordinate system (static)
- **base_link**: Robot body center (static relative to map in this demo)
- **camera_link**: Camera's optical frame (fixed to robot)
- **object_frame**: Dynamic target position (moves in sinusoidal pattern)

## Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│ SPATIAL REASONING PIPELINE                                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  moving_object_broadcaster                                  │
│  ▼                                                           │
│  camera_link → object_frame (TF)                            │
│                ▲                                             │
│                │                                             │
│  fake_detector_in_camera                                    │
│  ▼                                                           │
│  PoseStamped (frame_id='camera_link')                       │
│  /detected_object_in_camera                                 │
│                │                                             │
│                ▼                                             │
│  tf_listener_base_map                                       │
│  ├─ lookup_transform(base_link, camera_link, timestamp)     │
│  ├─ transform pose to base_link                             │
│  ├─ lookup_transform(map, base_link, timestamp)             │
│  ├─ transform pose to map                                   │
│  └─ publish /detected_object_in_map                         │
│                │                                             │
│                ▼                                             │
│  RViz Visualization                                         │
│  └─ See objects in camera, base, and map frames             │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
ros2_tf2_vla_demo/
├── package.xml                      # ROS2 package metadata
├── setup.py                         # Python package configuration
├── setup.cfg
│
├── launch/                          # ROS2 launch files
│   ├── static_frames.launch.py      # Only static TF + RViz (Step 1)
│   ├── moving_object.launch.py      # Add dynamic object (Step 2)
│   └── full_demo.launch.py          # Complete pipeline (Step 3)
│
├── rviz/                            # RViz configurations
│   └── tf2_vla_demo.rviz           # Pre-configured visualization
│
└── ros2_tf2_vla_demo/               # Python module
    ├── __init__.py
    ├── static_camera_broadcaster.py # Publish static transforms
    ├── moving_object_broadcaster.py # Publish dynamic object transform
    ├── fake_detector_in_camera.py   # Simulate VLA detection output
    ├── tf_listener_base_map.py      # Transform detection between frames
    └── project_utils.py             # Utility functions
```

## Key Concepts Demonstrated

### 1. Static Transforms (`static_camera_broadcaster.py`)
- Using `StaticTransformBroadcaster` to publish **fixed** transforms
- Understanding robot **geometry**: camera mounted 0.2m forward, 0.5m high with 15° downward pitch
- **map → base_link → camera_link** hierarchy

### 2. Dynamic Transforms (`moving_object_broadcaster.py`)
- Using `TransformBroadcaster` for **time-varying** transforms
- Object moves in sinusoidal pattern in front of camera (±0.2m in Y and Z)
- Demonstrates **temporal variation** in TF

### 3. VLA Simulation (`fake_detector_in_camera.py`)
- Simulates a VLA model (like GroundingDINO + action predictor) 
- Publishes detected pose as `PoseStamped` with:
  - `frame_id = 'camera_link'` (detection is in camera's perspective)
  - Position synchronized with moving object
- In real scenario, this would come from actual vision model

### 4. TF2 Listener & Transform (`tf_listener_base_map.py`)
- **Core TF2 skills** demonstrated:
  - `lookup_transform()` with **time alignment**
  - Using message `header.stamp` to get correct transform at that moment
  - Chaining transforms: camera → base → map
  - `tf2_geometry_msgs.do_transform_pose()` for coordinate conversion
- Outputs:
  - `/detected_object_in_base`: Object position in robot's frame
  - `/detected_object_in_map`: Object position in world map frame

### 5. RViz Visualization
- **TF Tree Display**: See coordinate frame hierarchy
- **Axes & Arrows**: Visualize frame origins and orientations
- **Pose Arrays**: See detected object in all three frames with different colors:
  - **Red**: Camera frame detection
  - **Green**: Base_link frame transformed position
  - **Blue**: Map frame final position

## Usage

### Prerequisites
```bash
# Ensure ROS2 is sourced (e.g., humble)
source /opt/ros/humble/setup.bash

# Install dependencies
sudo apt-get install ros-humble-tf2 ros-humble-tf2-ros ros-humble-geometry-msgs \
                    ros-humble-tf2-geometry-msgs ros-humble-rviz2
```

### Build the Package
```bash
cd /media/dubhe/store/sim/tf2_demo
colcon build
source install/setup.bash
```

### Run Step 1: Only Static TF
See the TF tree with just the robot structure:
```bash
ros2 launch ros2_tf2_vla_demo static_frames.launch.py
```

This shows:
- map → base_link → camera_link transform tree
- RViz visualization of coordinate frames
- Understand robot geometry

### Run Step 2: Add Moving Object
See the dynamic object moving in camera frame:
```bash
ros2 launch ros2_tf2_vla_demo moving_object.launch.py
```

This shows:
- Dynamic object_frame swinging in front of camera
- Understand temporal transforms
- See the motion in RViz

### Run Step 3: Full Demo
Complete pipeline with detection and transformation:
```bash
ros2 launch ros2_tf2_vla_demo full_demo.launch.py
```

This runs all nodes:
1. Static transforms (robot structure)
2. Moving object broadcaster
3. Fake detector (publishes detections in camera frame)
4. TF listener (transforms to base and map frames)
5. RViz (visualizes everything)

**What you see:**
- Red arrows: Raw detection in camera frame
- Green arrows: Same detection transformed to base_link
- Blue arrows: Same detection transformed to map
- Console output: Numerical values of transformation
- TF tree: All coordinate relationships

### Optional: Run Without RViz
```bash
ros2 launch ros2_tf2_vla_demo full_demo.launch.py use_rviz:=false
```

### Inspect TF Tree in Terminal
```bash
# View TF tree structure
ros2 run tf2_tools view_frames.py
# View specific transform
ros2 run tf2_ros tf2_echo map object_frame
```

## Skills Demonstrated

This demo showcases **production-level TF2 understanding**:

✅ **Basic TF2 Concepts**
- Frame hierarchy and parent-child relationships
- Static vs. dynamic transforms
- Transform broadcaster and listener pattern

✅ **Temporal Understanding**
- Using `header.stamp` for time-aligned lookups
- Querying transforms at specific moments in time
- Handling time synchronization between nodes

✅ **Coordinate Transformations**
- `lookup_transform()` API
- Chaining multiple transforms (camera → base → map)
- `tf2_geometry_msgs` for point/pose transformations

✅ **ROS2 Integration**
- Python nodes with rclpy
- Publishers and subscribers
- Callbacks and timers
- Proper node lifecycle management

✅ **Visualization**
- RViz pre-configuration
- TF tree display
- Multi-frame pose visualization

## Why This Matters for VLA/Embodied AI

A robot's understanding of space is fundamental to all actions:
1. **Vision (V)**: Camera detects object at (x=0.8, y=0.1, z=1.0) in camera frame
2. **Reasoning (L)**: VLA model says "pick this object" 
3. **Action (A)**: Robot needs to know where it is in its own body coordinate system

This demo shows the crucial step between vision and action: **translating what the camera sees into what the robot's body needs to know to act on it**.

Without proper coordinate transformation:
- ❌ Robot tries to reach the wrong location
- ❌ Motion controller gets confused coordinates
- ❌ Task fails

With proper TF2 usage:
- ✅ Detection in camera frame → execution in body frame
- ✅ Time-synchronized transforms → correct motion timing
- ✅ Reliable coordinate changes → successful manipulation

## Future Extensions (TODO)

### TODO 1: Real Camera Integration
Replace `fake_detector_in_camera.py` with actual image input:
- Hook up real camera or simulation camera (Gazebo)
- Use lightweight object detector (YOLOv8, ONNX model)
- Publish real `PoseStamped` with detected object bounds

```python
# Pseudocode for future version
def process_image(image):
    detections = lightweight_detector(image)
    for det in detections:
        pose = camera_frame_from_bbox(det)
        publish_pose_stamped(pose)
```

### TODO 2: Navigation Integration
Send detected object location to navigation stack:
- Transform object pose to map frame (✓ already done)
- Send goal pose to nav2 to move robot closer to object
- Create closed-loop perception-action feedback

```bash
# Example: robot moves to detected object
ros2 topic pub /goal_pose geometry_msgs/PoseStamped \
  "header: {stamp: now, frame_id: 'map'}
   pose: {position: {x: 1.0, y: 0.2, z: 0.0}}"
```

### TODO 3: Language Interface (True VLA)
Connect language input to perception and action:
- User says: "Pick up the object on the table"
- VLA model identifies object from camera + language
- Generates action trajectory in body frame
- Executes via robot control

### TODO 4: Multi-Object Tracking
Extend to track multiple objects with IDs:
- Use `tf_dynamic_broadcaster` for multiple object_frame_* frames
- Track object history in map frame
- Build spatial memory of scene

### TODO 5: Simulation/Real Robot Swap
Make demo work with actual robot or simulator:
- Abstract TF publishers to work with real robot kinematic chain
- Use with Gazebo/MuJoCo simulation
- Swap fake detector with actual perception pipeline

## Testing

Run the nodes individually to verify each component:

```bash
# Terminal 1: Static transforms
ros2 run ros2_tf2_vla_demo static_camera_broadcaster

# Terminal 2: Moving object
ros2 run ros2_tf2_vla_demo moving_object_broadcaster

# Terminal 3: Fake detector
ros2 run ros2_tf2_vla_demo fake_detector

# Terminal 4: TF listener
ros2 run ros2_tf2_vla_demo tf_listener

# Terminal 5: RViz
rviz2 -d install/ros2_tf2_vla_demo/share/ros2_tf2_vla_demo/rviz/tf2_vla_demo.rviz
```

Or use launch files for convenience (automatically coordinates all nodes).

## Troubleshooting

**"No transform found"**
- Wait a few seconds for all nodes to start and publish transforms
- Check `ros2 topic list` to see if transforms are being published
- Use `ros2 run tf2_tools view_frames.py` to debug TF tree

**RViz shows no frames**
- Ensure all nodes are running with `ros2 node list`
- Check transform timestamps with `ros2 topic echo /tf`
- Verify frame_ids match between broadcasters and listeners

**Detections don't transform**
- Check that fake_detector_in_camera is running
- Verify tf_listener_base_map is subscribing (check console output)
- Ensure header.frame_id in detection message matches expected frame

## Author Notes

This demo was designed with the goal of demonstrating **spatial reasoning understanding** for:
- Embodied AI / Vision-Language Action research
- Robotics motion control interviews
- Understanding multi-coordinate system transformations

Rather than complexity, the focus is on **clarity**: each file is small and focused, with extensive comments explaining what we're doing and why.

The three-step launch structure (static → moving → full) lets you build understanding incrementally, just like teaching someone spatial reasoning.

## License

MIT