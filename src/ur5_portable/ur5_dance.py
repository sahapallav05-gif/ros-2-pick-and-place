import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math
import time

class RobotDancer(Node):
    def __init__(self):
        super().__init__('robot_dancer')
        # This is the "Mouth" that talks to the robot
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.timer = self.create_timer(0.05, self.timer_callback) # Talk every 0.05 seconds
        self.t = 0.0

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        # These are the names of the bones in your UR5 robot
        msg.name = [
            'shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
            'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint'
        ]

        # CALCULATE THE DANCE MOVES (Math Magic!)
        # We use sine waves so the movement is smooth like a swing
        now = self.t
        shoulder_pan = math.sin(now * 0.5)  # Slow swing left/right
        shoulder_lift = math.sin(now * 0.3) * 0.5 - 1.57 # Nod up/down (offset to look forward)
        elbow = math.sin(now * 0.8) * 0.5 # Bend elbow
        
        # Tell the robot the new angles
        msg.position = [shoulder_pan, shoulder_lift, elbow, 0.0, 0.0, 0.0]
        
        # Send the message!
        self.publisher_.publish(msg)
        self.get_logger().info(f'Dancing... Time: {now:.2f}')
        self.t += 0.05

def main(args=None):
    rclpy.init(args=args)
    node = RobotDancer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
