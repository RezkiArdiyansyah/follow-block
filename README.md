# ROS 2 Follow Block

Node ROS 2 Python yang mengikuti alur pada `follow-block1.drawio`: mencari block, memusatkannya di gambar, lalu maju sampai jarak aman. Jarak menggunakan perkiraan monocular dari lebar bounding box, mengikuti kalibrasi di `env_yolo/detect.py`; hasilnya perlu dikalibrasi ulang untuk kamera dan ukuran block yang dipakai.

## Dependensi

- ROS 2 dengan `rclpy`, `sensor_msgs`, `geometry_msgs`, dan `cv_bridge`
- Python package `ultralytics` dan `pyserial` (jalankan `pip install -r requirements.txt` pada environment Python ROS 2)
- Arduino Mega terhubung melalui USB serial; kamera mempublikasikan `sensor_msgs/Image`

## Build dan jalankan

Letakkan folder ini di dalam `src` workspace ROS 2, lalu jalankan:

```text
colcon build --packages-select following_block
.\install\setup.ps1
ros2 run following_block follow_block
```

Jika memakai Command Prompt, gunakan `call install\setup.bat` untuk langkah kedua.

Default model: `D:\Projek Coding\env_yolo\best.pt`. Ubah parameter `model_path` jika node dijalankan di mesin lain. Default topik kamera `/camera/image_raw` dan perintah gerak `/cmd_vel`.

## Jalur Arduino Mega

Upload [mega_bts7960.ino](./arduino/mega_bts7960/mega_bts7960.ino) ke Arduino Mega dan sambungkan pin sesuai tabel:

| BTS7960 | Pin Arduino Mega |
|---|---:|
| Motor kiri RPWM | 5 |
| Motor kiri LPWM | 6 |
| Motor kanan RPWM | 8 |
| Motor kanan LPWM | 9 |
| Kedua R_EN dan L_EN | VCC |

Hubungkan GND Arduino dengan GND driver. Beri motor daya dari catu daya motor yang sesuai, bukan dari pin 5V Arduino. Jalankan node YOLO dan node serial di terminal ROS 2 yang sama-sama sudah source workspace:

```text
ros2 run following_block follow_block
ros2 run following_block arduino_motor --ros-args -p serial_port:=COM3
```

Ganti `COM3` dengan port Arduino yang terlihat di Device Manager. Node serial membaca `/cmd_vel`, mengubah `linear.x` dan `angular.z` menjadi PWM motor kiri/kanan, lalu mengirim format `kiri,kanan` ke Arduino. Sketch Arduino mematikan motor jika perintah serial tidak diterima selama 500 ms. Kecepatan skala default node sesuai batas output node YOLO saat ini (`0.10 m/s` dan `0.50 rad/s`).

Contoh mengganti topik atau jarak berhenti:

```text
ros2 run following_block follow_block --ros-args -p image_topic:=/camera/color/image_raw -p safe_distance_m:=0.35
```

Node mencari kelas `box1` dengan confidence minimal 0.85. Jarak aman default adalah 0,40 m. Kalibrasi jarak memakai lebar block 411.62 piksel pada resolusi 640 piksel saat jarak 0.52 m. Parameter yang dapat diubah: `model_path`, `image_topic`, `cmd_vel_topic`, dan `safe_distance_m`.

Jika frame kamera terputus, node YOLO menerbitkan perintah berhenti; sketch juga memiliki timeout serial untuk menghentikan motor jika komunikasi putus. Uji motor dengan roda terangkat terlebih dahulu dan pastikan polaritas, arah gerak, catu daya, serta jarak aman sudah sesuai.
