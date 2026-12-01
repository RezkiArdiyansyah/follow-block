# Import library ROS 2 dan komunikasi serial
import time

import serial
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


# Node penghubung perintah ROS 2 ke Arduino Mega
class ArduinoMotorNode(Node):
    def __init__(self):
        super().__init__("arduino_motor")

        # Pengaturan komunikasi serial dan skala kecepatan
        self.declare_parameter("serial_port", "COM3")
        self.declare_parameter("baud_rate", 115200)
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter("max_linear_speed", 0.10)
        self.declare_parameter("max_angular_speed", 0.50)

        # Periksa skala kecepatan sebelum membuka port serial
        self.max_linear = float(self.get_parameter("max_linear_speed").value)
        self.max_angular = float(self.get_parameter("max_angular_speed").value)
        if self.max_linear <= 0 or self.max_angular <= 0:
            raise ValueError("Batas kecepatan harus lebih besar dari 0.")

        # Buka serial ke Arduino dan beri waktu board untuk restart
        port = self.get_parameter("serial_port").value
        baud = self.get_parameter("baud_rate").value
        self.serial_port = serial.Serial(port, baud, timeout=0.1)
        time.sleep(2)

        # Terima perintah gerak dari node YOLO
        self.create_subscription(
            Twist,
            self.get_parameter("cmd_vel_topic").value,
            self.command_callback,
            10,
        )
        self.get_logger().info(f"Arduino tersambung pada {port} ({baud} baud).")

    # Ubah kecepatan maju dan putar menjadi PWM kiri dan kanan
    def command_callback(self, message):
        left = message.linear.x / self.max_linear - message.angular.z / self.max_angular
        right = message.linear.x / self.max_linear + message.angular.z / self.max_angular

        # Jaga nilai motor tetap dalam rentang -255 sampai 255
        scale = max(1.0, abs(left), abs(right))
        left_pwm = round(255 * left / scale)
        right_pwm = round(255 * right / scale)
        self.serial_port.write(f"{left_pwm},{right_pwm}\n".encode("ascii"))

    # Tutup serial dengan mengirim perintah berhenti
    def destroy_node(self):
        if self.serial_port.is_open:
            self.serial_port.write(b"0,0\n")
            self.serial_port.close()
        super().destroy_node()


# Jalankan node ROS 2
def main(args=None):
    rclpy.init(args=args)
    node = ArduinoMotorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


# Jalankan fungsi utama
if __name__ == "__main__":
    main()
