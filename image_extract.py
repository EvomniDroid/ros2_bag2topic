#coding:utf-8


import os
import cv2
import numpy as np
from cv_bridge import CvBridge
import rosbag2_py
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import Image

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry

path1 = '/home/zh/rosbag_extract/pic/'
path2 = '/home/zh/rosbag_extract/pos/'
odom_path = '/home/zh/rosbag_extract/odom/'
# path = '/home/1/pic/'  # 存放图片的位置
bag_path = '/home/zh/rosbag_extract/ros2bag/1_0.db3'  # rosbag2文件名
topic_name = '/camera/color/image_raw'  # 目标话题
pose_topic = '/camera/pose'  # 位姿话题
odom_topic = '/odom'  # 里程计话题

def extract_images_from_rosbag2():
    bridge = CvBridge()
    storage_options = rosbag2_py.StorageOptions(uri=bag_path, storage_id='sqlite3')
    converter_options = rosbag2_py.ConverterOptions('', '')
    reader = rosbag2_py.SequentialReader()
    reader.open(storage_options, converter_options)
    topic_types = reader.get_all_topics_and_types()
    type_map = {topic.name: topic.type for topic in topic_types}
    count = 0
    pose_count = 0
    while reader.has_next():
        (topic, data, t) = reader.read_next()
        if topic == topic_name:
            msg = deserialize_message(data, Image)
            try:
                cv_image = bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            except Exception as e:
                print('CvBridge error:', e)
                continue
            timestr = "%.6f" % (msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9)
            image_name = timestr + ".jpg"
            out_path = os.path.join(path1, image_name)
            os.makedirs(path1, exist_ok=True)
            cv2.imwrite(out_path, cv_image)
            count += 1
            print(f"Saved: {out_path}")
        elif topic == pose_topic:
            msg = deserialize_message(data, PoseStamped)
            timestr = "%.6f" % (msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9)
            pos_name = timestr + ".txt"
            out_path = os.path.join(path2, pos_name)
            os.makedirs(path2, exist_ok=True)
            with open(out_path, 'w') as f:
                pos = msg.pose.position
                ori = msg.pose.orientation
                f.write(f"position: {pos.x}, {pos.y}, {pos.z}\n")
                f.write(f"orientation: {ori.x}, {ori.y}, {ori.z}, {ori.w}\n")
            pose_count += 1
            print(f"Saved pose: {out_path}")
        elif topic == odom_topic:
            msg = deserialize_message(data, Odometry)
            timestr = "%.6f" % (msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9)
            odom_name = timestr + ".txt"
            out_path = os.path.join(odom_path, odom_name)
            os.makedirs(odom_path, exist_ok=True)
            with open(out_path, 'w') as f:
                pos = msg.pose.pose.position
                ori = msg.pose.pose.orientation
                twi = msg.twist.twist
                f.write(f"position: {pos.x}, {pos.y}, {pos.z}\n")
                f.write(f"orientation: {ori.x}, {ori.y}, {ori.z}, {ori.w}\n")
                f.write(f"linear: {twi.linear.x}, {twi.linear.y}, {twi.linear.z}\n")
                f.write(f"angular: {twi.angular.x}, {twi.angular.y}, {twi.angular.z}\n")
            print(f"Saved odometry: {out_path}")
    print(f"Total images saved: {count}")
    print(f"Total poses saved: {pose_count}")

if __name__ == '__main__':
    extract_images_from_rosbag2()



