#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from std_srvs.srv import SetBool
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist


class CmdVelSwitcher(Node):

    def __init__(self):
        super().__init__("cmd_vel_switcher")

        # --- Publishers ---
        self.cmd_vel_pub = self.create_publisher(Twist, "/cmd_vel", 10)

        # --- Subscriptions ---
        self.joy_sub = self.create_subscription(Joy,"/cmd_vel/controller",self.joy_callback,10)

        self.warning_sub = self.create_subscription(Twist,"/cmd_vel/warning",self.warning_callback,10)

        # --- Service Server ---
        self.mode_service = self.create_service(SetBool,"/cmd_vel_switch",self.set_mode_callback)

        # Internal state
        self.use_warning = False   # False = joystick, True = warning Twist

        self.get_logger().info("CmdVelSwitcher READY")

    # -------------------------------------------------------------
    # SERVICE CALLBACK — Switch between joystick and warning mode
    # -------------------------------------------------------------
    def set_mode_callback(self, request, response):
        self.use_warning = request.data

        if self.use_warning:
            response.message = "Switched to WARNING mode (using /cmd_vel/warning)"
        else:
            response.message = "Switched to CONTROLLER mode (using /cmd_vel/controller)"

        response.success = True

        self.get_logger().warn(response.message)
        return response

    # -------------------------------------------------------------
    # JOYSTICK CALLBACK
    # Converts Joy → Twist (ONLY when use_warning == False)
    # -------------------------------------------------------------
    def joy_callback(self, msg):
        if self.use_warning:
            return  # irrelevant when warning mode is active

        twist = Twist()
        twist.linear.x = msg.axes[1] * 1.0     # forward/backward
        twist.angular.z = msg.axes[0] * 1.0    # steering

        self.cmd_vel_pub.publish(twist)

    # -------------------------------------------------------------
    # WARNING CALLBACK
    # Forwards Twist directly (ONLY when use_warning == True)
    # -------------------------------------------------------------
    def warning_callback(self, msg):
        if not self.use_warning:
            return  # irrelevant in controller mode

        self.cmd_vel_pub.publish(msg)


def main():
    rclpy.init()
    node = CmdVelSwitcher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
