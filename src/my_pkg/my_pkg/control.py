#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
import time

class VehicleControlNode(Node):
    def _init_(self):
        super()._init_('vehicle_control_node')
        
        # Subscribe to vehicle commands
        self.cmd_subscriber = self.create_subscription(
            String,
            '/vehicle_commands',
            self.command_callback,
            10
        )
        
        # Subscribe to buzzer and light controls
        self.buzzer_subscriber = self.create_subscription(
            Bool,
            '/buzzer_control',
            self.buzzer_callback,
            10
        )
        
        self.light_subscriber = self.create_subscription(
            Bool,
            '/light_control', 
            self.light_callback,
            10
        )
        
        # Vehicle state
        self.current_speed = 60  # km/h
        self.current_lane = "middle"
        self.is_moving = True
        self.buzzer_state = False
        self.light_state = False
        
        self.get_logger().info("Vehicle Control Node started - Ready for commands")
    
    def command_callback(self, msg):
        """Handle vehicle control commands"""
        command = msg.data
        self.get_logger().info(f"Received command: {command}")
        
        if command == "SLOW_DOWN":
            self.slow_down_vehicle()
        elif command == "CHANGE_LANE_RIGHT":
            self.change_lane_right()
        elif command == "SAFE_STOP":
            self.safe_stop()
        elif command == "RESUME_NORMAL":
            self.resume_normal_operation()
        else:
            self.get_logger().warning(f"Unknown command: {command}")
    
    def buzzer_callback(self, msg):
        """Control buzzer based on received message"""
        self.buzzer_state = msg.data
        if self.buzzer_state:
            self.get_logger().info("🔊 Buzzer activated")
            # Here you would add GPIO code to turn on physical buzzer
        else:
            self.get_logger().info("🔇 Buzzer deactivated")
            # Here you would add GPIO code to turn off physical buzzer
    
    def light_callback(self, msg):
        """Control warning lights based on received message"""
        self.light_state = msg.data
        if self.light_state:
            self.get_logger().info("💡 Warning lights activated")
            # Here you would add GPIO code to turn on physical lights
        else:
            self.get_logger().info("💡 Warning lights deactivated")
            # Here you would add GPIO code to turn off physical lights
    
    def slow_down_vehicle(self):
        """Gradually reduce vehicle speed"""
        self.get_logger().info("Slowing down vehicle...")
        
        # Simulate gradual slowing
        while self.current_speed > 20:
            self.current_speed -= 10
            self.get_logger().info(f"Speed: {self.current_speed} km/h")
            time.sleep(1)
        
        self.get_logger().info("Vehicle slowed down to safe speed")
    
    def change_lane_right(self):
        """Change lane to the right (slow lane)"""
        self.get_logger().info("Changing to right lane...")
        
        if self.current_lane == "middle":
            self.current_lane = "right"
            self.get_logger().info("✅ Successfully changed to right lane")
        elif self.current_lane == "left":
            self.current_lane = "middle" 
            self.get_logger().info("✅ Successfully changed to middle lane")
        else:
            self.get_logger().info("✅ Already in right lane")
    
    def safe_stop(self):
        """Safely stop the vehicle"""
        self.get_logger().info("Initiating safe stop procedure...")
        
        # Final slowing to stop
        while self.current_speed > 0:
            self.current_speed -= 5
            self.get_logger().info(f"Stopping... Speed: {self.current_speed} km/h")
            time.sleep(0.5)
        
        self.is_moving = False
        self.get_logger().info("🛑 Vehicle safely stopped")
    
    def resume_normal_operation(self):
        """Resume normal driving operation"""
        self.get_logger().info("Resuming normal operation...")
        self.current_speed = 60
        self.is_moving = True
        self.get_logger().info("✅ Normal operation resumed")

def main():
    rclpy.init()
    node = VehicleControlNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()