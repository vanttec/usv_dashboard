#!/usr/bin/env python3

import math
import os
import struct
import sys
import rclpy
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Pose2D, Vector3
from std_msgs.msg import Float64, Int8, UInt8, UInt32
from usv_interfaces.msg import Waypoint, ObjectList, Object, UsvLoc


INFLUX_URL = os.environ["INFLUX_URL"]
INFLUX_TOKEN = os.environ["INFLUX_TOKEN"]
INFLUX_ORG = os.environ["INFLUX_ORG"]
INFLUX_BUCKET = os.environ["INFLUX_BUCKET"]
VESSEL = 'VTec-SIV'

class InfluxdbPorter(Node):

    def __init__(self):
        """Initialize base node"""
        super().__init__('influxdb_porter')
        
        self.pose_sub = self.create_subscription(
            Pose2D,
            "/usv/state/pose",
            self.pose_callback,
            10)
        
        self.pose_sub # Avoid unused warning
        
        self.loc_sub = self.create_subscription(
            UsvLoc,
            "/usv/loc",
            self.loc_callback,
            10)
        
        self.loc_sub # Avoid unused warning
        
        self.op_mode_sub = self.create_subscription(
            UInt8,
            "/usv/telemetry/op_mode",
            self.op_mode_callback,
            10)
        
        self.op_mode_sub # Avoid unused warning
        
        self.heartbeat_sub = self.create_subscription(
            UInt32,
            "/usv/telemetry/heartbeat",
            self.heartbeat_callback,
            10)
        
        self.heartbeat_sub
        
        self.client = InfluxDBClient(
            url=INFLUX_URL,
            token=INFLUX_TOKEN,
            org=INFLUX_ORG
        )
        
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
        
        
        
        
    def pose_callback(self, msg):
        # self.get_logger().info('Received pose')
        
        # Create influxdb point
        point = Point('pose').tag("vessel", VESSEL)
        point.field("x",msg.x)
        point.field("y",msg.y)
        point.field("theta",msg.theta)
        self.write_api.write(bucket=INFLUX_BUCKET,record=point)
        
    def loc_callback(self, msg):
        # self.get_logger ().info('Received location')
        
        # Create influxdb point
        point = Point('loc').tag("vessel", VESSEL)
        point.field("lat",msg.latitud)
        point.field("long",msg.longitud)
        point.field("sbg_solution_status",msg.status)
        point.field("heading_valid",msg.heading_valid)
        self.write_api.write(bucket=INFLUX_BUCKET,record=point)
        
    def op_mode_callback(self, msg):
        # self.get_logger().info('Received op_mode')
        
        #Create influxdb point
        point = Point('op_mode').tag("vessel", VESSEL)
        point.field("mode",msg.data)
        self.write_api.write(bucket=INFLUX_BUCKET,record=point)
        
    def heartbeat_callback(self, msg):
        # self.get_logger().info('Received heartbeat')
        
        #Create influxdb point
        point = Point('heartbeat').tag("vessel", VESSEL)
        point.field("heartbeat",msg.data)
        self.write_api.write(bucket=INFLUX_BUCKET,record=point)
        
        

def main(args=None):
    rclpy.init(args=args)

    influxdb_porter = InfluxdbPorter()

    rclpy.spin(influxdb_porter)

    influxdb_porter.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
