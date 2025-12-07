#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from std_srvs.srv import SetBool
import time

class ActionNode(Node):
    def __init__(self):
        super().__init__('action_node')

        # Subscribe to drowsiness topic
        self.sub = self.create_subscription(
            Bool,
            '/drowsiness_warning',
            self.callback,
            10
        )

        # Create a client to call the service
        self.client = self.create_client(SetBool, '/cmd_vel_switch')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Waiting for /cmd_vel_switch service...")

        # Internal state
        self.drowsy_start = None
        self.sent_drowsy_alert = False   # prevent repeated True calls
        self.sent_recovery_alert = True  # ensures first False call isn't sent immediately

        self.get_logger().info("ACTION NODE READY")

    # ---------------------------------------------------------------------
    # Function to call the SetBool service
    # ---------------------------------------------------------------------
    def call_service(self, state: bool):
        request = SetBool.Request()
        request.data = state

        future = self.client.call_async(request)

        # Optional: log the result
        future.add_done_callback(self.service_response)

    def service_response(self, future):
        try:
            response = future.result()
            self.get_logger().warn(f"SERVICE RESPONSE: {response.message}")
        except Exception as e:
            self.get_logger().error(f"Service call failed: {e}")

    # ---------------------------------------------------------------------
    # Drowsiness processing
    # ---------------------------------------------------------------------
    def callback(self, msg):
        if msg.data:  # Drowsy
            if self.drowsy_start is None:
                self.drowsy_start = time.time()
                self.get_logger().warning("DROWSY DETECTED! Starting 30s timer...")

            elapsed = time.time() - self.drowsy_start
            if elapsed >= 30:

                if not self.sent_drowsy_alert:
                    self.get_logger().error("30s TIMEOUT! Sending DROWSY=True to service!")

                    # Call service with True
                    self.call_service(True)

                    self.sent_drowsy_alert = True
                    self.sent_recovery_alert = False

        else:  # Driver awake
            if self.drowsy_start is not None:
                self.get_logger().info("Driver recovered!")
                self.drowsy_start = None

                if not self.sent_recovery_alert:
                    # Call service with False
                    self.get_logger().info("Sending DROWSY=False to service")
                    self.call_service(False)

                    self.sent_recovery_alert = True
                    self.sent_drowsy_alert = False


def main():
    rclpy.init()
    node = ActionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
