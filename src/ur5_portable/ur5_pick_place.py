import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import time
import math

class PickAndPlace(Node):
    def __init__(self):
        super().__init__('pick_and_place')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.timer = self.create_timer(0.02, self.timer_callback)
        self.start_time = time.time()
        
        self.joint_names = [
            'shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
            'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint',
            'left_finger_joint', 'right_finger_joint'
        ]

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = self.joint_names
        
        t = time.time() - self.start_time
        cycle = 24.0 # Time per job
        
        job_number = int(t / cycle)
        current_time = t % cycle
        
        # Decide Bin Location (Red or Blue)
        if job_number % 2 == 0:
            target_bin_angle = 3.14  # Left side (Red Bin)
            color_name = "RED"
        else:
            target_bin_angle = -1.57 # Right side (Blue Bin)
            color_name = "BLUE"

        # --- THE MOVEMENT LOGIC ---
        
        # 1. PREPARE & GO DOWN (0-4 sec)
        if current_time < 4.0:
            base = 0.0
            shoulder = -1.57 + (current_time/4.0) * 0.5
            elbow = 1.0 + (current_time/4.0) * 1.0
            wrist_1 = -1.0
            finger = 0.0 

        # 2. GRAB (4-6 sec)
        elif current_time < 6.0:
            base = 0.0
            shoulder = -1.07 
            elbow = 2.0      
            wrist_1 = -1.0
            grab_progress = (current_time - 4.0) / 2.0
            finger = grab_progress * 0.04 

        # 3. LIFT UP (6-10 sec)
        elif current_time < 10.0:
            lift_progress = current_time - 6.0
            base = 0.0
            shoulder = -1.07 - (lift_progress/4.0) * 0.5 
            elbow = 2.0 - (lift_progress/4.0) * 1.0      
            wrist_1 = -1.0
            finger = 0.04 

        # 4. MOVE TO BIN (10-15 sec)
        elif current_time < 15.0:
            move_progress = current_time - 10.0
            base = (move_progress/5.0) * target_bin_angle 
            shoulder = -1.57
            elbow = 1.0
            wrist_1 = -1.0
            finger = 0.04 

        # 5. PLACE DOWN (15-19 sec)
        elif current_time < 19.0:
            place_progress = current_time - 15.0
            base = target_bin_angle 
            shoulder = -1.57 + (place_progress/4.0) * 0.5 
            elbow = 1.0 + (place_progress/4.0) * 1.0
            wrist_1 = -1.0
            finger = 0.04 

        # 6. UNGRAB (19-21 sec)
        elif current_time < 21.0:
            base = target_bin_angle
            shoulder = -1.07
            elbow = 2.0
            wrist_1 = -1.0
            release_progress = (current_time - 19.0) / 2.0
            finger = 0.04 - (release_progress * 0.04)

        # 7. RETURN HOME GRADUALLY (21-24 sec) - **UPDATED PART**
        else:
            reset_progress = current_time - 21.0
            duration = 3.0 # How long we have to get home
            
            # Smoothly move from Bin Angle back to 0.0
            # Formula: start + (progress/duration) * (end - start)
            base = target_bin_angle + (reset_progress/duration) * (0.0 - target_bin_angle)
            
            # Smoothly move Shoulder back to -1.57 (Upright)
            # Starting from -1.07 (Down)
            shoulder = -1.07 + (reset_progress/duration) * (-1.57 - (-1.07))
            
            # Smoothly move Elbow back to 0.0 (Straight) or 1.0 (Bent)
            # Starting from 2.0 (Bent) -> Going to 1.0 (Safe Home)
            elbow = 2.0 + (reset_progress/duration) * (1.0 - 2.0)
            
            # Wrist stays ready
            wrist_1 = -1.0
            finger = 0.0

        msg.position = [
            float(base), float(shoulder), float(elbow), 
            float(wrist_1), -1.57, 0.0, 
            float(finger), float(finger) 
        ]
        
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = PickAndPlace()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
