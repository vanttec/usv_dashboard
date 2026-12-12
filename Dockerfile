FROM ros:humble-ros-core
WORKDIR /app
COPY requirements.txt .
COPY ros_ws/ ros_ws/
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip \
    python3-colcon-common-extensions \
    build-essential cmake \
    qtbase5-dev \
    ros-humble-rviz2 \
    ros-humble-pluginlib \
    ros-humble-tf2-geometry-msgs \
    ros-humble-rosidl-default-generators \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt
COPY usv_receiver.py .


# Build ros2 ws and source packages
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && cd ros_ws && colcon build"

ENTRYPOINT ["bash", "-c", "source /app/ros_ws/install/setup.bash && exec ros2 run usv_ros2_influx_bridge influxdb_porter.py"]
