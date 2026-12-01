# Import library ROS 2, konversi gambar, dan YOLO
import time
from pathlib import Path

import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO


# Node untuk mencari dan mengikuti block
class FollowBlockNode(Node):
    def __init__(self):
        super().__init__("follow_block")

        # Pengaturan dasar node
        self.declare_parameter("model_path", r"D:\Projek Coding\env_yolo\best.pt")
        self.declare_parameter("image_topic", "/camera/image_raw")
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter("safe_distance_m", 0.40)

        # Muat model YOLO dan siapkan kamera serta publisher kecepatan
        model_path = Path(self.get_parameter("model_path").value)
        if not model_path.is_file():
            raise FileNotFoundError(f"Model tidak ditemukan: {model_path}")

        self.model = YOLO(str(model_path))
        self.bridge = CvBridge()
        self.safe_distance = float(self.get_parameter("safe_distance_m").value)
        self.cmd_pub = self.create_publisher(
            Twist, self.get_parameter("cmd_vel_topic").value, 10
        )
        self.create_subscription(
            Image,
            self.get_parameter("image_topic").value,
            self.image_callback,
            10,
        )

        # Hentikan robot jika gambar kamera berhenti masuk
        self.last_image_time = None
        self.create_timer(0.1, self.check_camera)
        self.stop_robot()
        self.get_logger().info("Node follow_block siap.")

    # Kirim kecepatan nol
    def stop_robot(self):
        self.cmd_pub.publish(Twist())

    # Hentikan robot saat kamera tidak mengirim gambar
    def check_camera(self):
        if self.last_image_time and time.monotonic() - self.last_image_time > 1.0:
            self.stop_robot()
            self.last_image_time = None
            self.get_logger().warning("Gambar kamera terputus; robot dihentikan.")

    # Deteksi block, arahkan robot, lalu jaga jarak aman
    def image_callback(self, message):
        self.last_image_time = time.monotonic()
        image = self.bridge.imgmsg_to_cv2(message, desired_encoding="bgr8")
        result = self.model.predict(image, conf=0.85, verbose=False)[0]
        boxes = result.boxes

        # Putar mencari block jika tidak terdeteksi
        if boxes is None or len(boxes) == 0:
            command = Twist()
            command.angular.z = 0.30
            self.cmd_pub.publish(command)
            return

        # Pilih deteksi box1 dengan confidence tertinggi
        target = None
        for box in boxes:
            class_id = int(box.cls[0].item())
            class_name = self.model.names[class_id]
            if class_name == "box1" and (
                target is None or box.conf[0] > target.conf[0]
            ):
                target = box

        # Tetap mencari jika objek lain terdeteksi
        if target is None:
            command = Twist()
            command.angular.z = 0.30
            self.cmd_pub.publish(command)
            return

        # Putar untuk memusatkan block di gambar
        x1, _, x2, _ = target.xyxy[0].tolist()
        image_width = image.shape[1]
        center_error = (x1 + x2) / 2 - image_width / 2
        command = Twist()

        if abs(center_error) > image_width * 0.05:
            command.angular.z = -0.5 * center_error / (image_width / 2)
        else:
            # Perkirakan jarak dari lebar block dan maju hingga jarak aman
            box_width = x2 - x1
            if box_width > 0:
                distance = 0.52 * (411.62 * image_width / 640) / box_width
                if distance > self.safe_distance:
                    command.linear.x = 0.10

        self.cmd_pub.publish(command)


# Jalankan node ROS 2
def main(args=None):
    rclpy.init(args=args)
    node = FollowBlockNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Hentikan robot dan tutup node saat program selesai
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()


# Jalankan fungsi utama
if __name__ == "__main__":
    main()
