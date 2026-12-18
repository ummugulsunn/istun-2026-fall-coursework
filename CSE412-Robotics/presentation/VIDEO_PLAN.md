# Robotics videosu (hedef ~7,5 dk, sınır 5–10 dk)

Zorunlu: başta kameralı tanıtım · simülasyon sırasında terminalde bilgisayar adı (`ummugulsun-ros`) · Gazebo/RViz · mapping · Nav2 · otonom itme. Şifre/token görünmesin.

## Terminal komutları (VM)
Her terminalde önce:
    source /opt/ros/jazzy/setup.bash && source ~/cse412_ws/install/setup.bash && hostname

1. Mapping (~160 s):  `ros2 launch cube_pusher mapping.launch.py explore:=true`
   Bitince Ctrl+C. **map_saver çalıştırma**, kayıtlı harita hazır.
2. Navigation:        `ros2 launch cube_pusher navigation.launch.py`   (RViz'de harita ve robot görünene kadar bekle)
3. Görev, 2. terminal: `ros2 launch cube_pusher mission.launch.py`      (~205 s)
   ⚠️ Bu komuttan sonra fare ve klavyeye dokunma; elle müdahale görev puanını sıfırlar.
   Görev bölümünü kesme ve hızlandırma. 3 küpün `JUDGE: ... delivered` satırı görünsün.

## Akış ve metin
**0:00–0:40, kamera**
> Hello, my name is Ümmügülsün Türkmen, student number 230611056. This is my CSE412 Robotics term project, the Autonomous Object-Pushing Challenge. I worked individually, with the approval of our instructor. I was responsible for all parts: the robot and Gazebo world, SLAM and Nav2, the camera detection, and the mission logic.

**0:40–1:30, Gazebo arenası + terminalde hostname**
> This is the six by four metre arena in Gazebo Harmonic, running on Ubuntu 24.04 with ROS 2 Jazzy. The terminal shows my computer name, ummugulsun-ros. The robot is a differential-drive robot with a 2D LiDAR, an RGB camera and a fixed passive pusher. The LiDAR is 25 centimetres high and the cubes are 18 centimetres, so the LiDAR sees only the walls and the camera finds the cubes.

**1:30–2:30, mapping (3× hızlandır, ekrana "3x speed" yaz)**
> First, I map the arena with SLAM Toolbox. The robot follows a scripted route and the map grows in RViz. The saved map is, on average, 1.6 centimetres from the true walls. This part is sped up three times.

**2:30–3:10, navigation**
> Now I load the saved map. AMCL localises the robot and Nav2 plans the path. The cubes are invisible to the LiDAR, so I add them to the costmap with a keepout mask.

**3:10–6:45, görev (gerçek zamanlı, kesintisiz)**
> Now I start the mission. From this point there is no manual input. For each cube, the robot goes behind it with Nav2, measures its position with the camera, pushes it slowly, then backs off and checks the result.
> The green cube is first, because its path is straight.
> Next is the red cube. It goes through the two wall gaps in three segments.
> The last one is blue. / All three cubes are delivered. The referee reads the true positions from Gazebo.

**6:45–7:30, terminaldeki sonuç**
> In my three recorded test runs, the robot delivered nine out of nine cubes, in about 205 seconds on average, and the limit is 480 seconds. The main limitation is that the push path is planned for this fixed arena. Thank you for watching.

## YouTube
Görünürlük **Unlisted (Liste dışı)** · başlık: CSE412 Robotics Term Project - Autonomous Object-Pushing Challenge - Ümmügülsün Türkmen · linki gizli sekmede aç, çalıştığını gör.

## Blackboard (son: 13 Ara 22:59)
- [ ] CSE412_Report_Ummugulsun_Turkmen.pdf
- [ ] CSE412_Presentation_Ummugulsun_Turkmen.pdf
- [ ] CSE412_Project_Ummugulsun_Turkmen.zip
- [ ] YouTube linki (yorum / metin alanına)
