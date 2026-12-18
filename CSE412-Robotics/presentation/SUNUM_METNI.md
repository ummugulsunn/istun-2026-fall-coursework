# CSE412 Robotics: Sunum Metni

**15 Ara Salı 19:20–19:40**, Grup 15, İngilizce. Yaklaşık 15 dk sunum + 5 dk soru.
Slaytlar: `CSE412_Presentation_Ummugulsun_Turkmen.pdf` (18 slayt).

Bu dosyayı yukarıdan aşağı takip et. **⚙️ YAP** satırları yapacağın işler, **>** ile başlayan satırlar söyleyeceklerin.

---

## A. 19:00, sunumdan önce

⚙️ YAP:

1. Mac'te görüntülü görüşme, tarayıcı sekmeleri gibi gereksiz şeyleri kapat. Şarj kablosunu tak.
2. UTM'de **ROS2-Jazzy** sanal makinesini başlat. Şifre: `ros2jazzy`
3. UTM penceresinin sol üstteki **yeşil düğmesine** bas, tam ekran olsun.
4. **Ctrl+Alt+T** ile terminal aç, `demo` yaz ve Enter'a bas.
5. Yaklaşık 1 dakika bekle. Terminal solda, Gazebo sağ üstte, RViz sağ altta açılır. Terminalde `>>> Press Enter to start the mission` yazısı çıkınca hazırsın. **Enter'a BASMA.**
6. Mac'e geç (UTM tam ekrandan çıkmak için üç parmakla sağa ya da sola kaydır). PDF'i aç ve tam ekran yap.
7. Blackboard'da **tüm ekranı** paylaş, tek pencereyi değil.

Bir pencere açılmazsa: terminalde Ctrl+C yap, tekrar `demo` yaz.

---

## B. Sunum

### Slayt 1: Kapak

> Good evening. I am Ümmügülsün Türkmen, Group 15, and I did the project alone.
>
> You all know the task, so I will keep it short and focus on how my robot solves it and how well it works. In three recorded runs, it delivered nine out of nine cubes, in about 205 seconds on average. I will also run it live now, and while it runs, I will explain the design.

### Slayt 2: The challenge

> This is the standard arena and rules, the same for every group: three cubes, three zones, eight minutes, fully autonomous.

### Slayt 3: Team

> I did every part myself, with the instructor's approval: the robot model, the world, SLAM and Nav2 settings, the colour detector, the mission logic, the tests and the report.

### Slayt 4: Result first

> Here is the result first. Nine out of nine cubes in three runs. The mean mission time was 204.6 seconds, less than half of the limit. Twenty-one of twenty-two navigation goals were reached on the first try. And I measured the accuracy: the localisation error is about 4 centimetres.

### ⚙️ CANLI DEMO BAŞLAT (slayt 4'ten sonra)

⚙️ YAP: UTM'e geç, **terminale bir kere tıkla**, sonra şunu söyle:

> To save time, I wrote a small demo script. It runs the same two launch files from the README, navigation and mission, and it shows only the mission and referee messages.
>
> On the right, Gazebo is the simulation, and RViz shows what the robot knows: the saved map, the laser scan and the planned path. The terminal shows my computer name. I start the mission now. From here, it runs fully on its own.

⚙️ YAP: **Enter'a bas.** Robot hareket edene kadar 20–30 saniye izle ve şunu söyle:

> The robot is driving behind the green cube. Green goes straight to its zone. While it works, I will explain how it is built.

⚙️ YAP: PDF'e dön, **5. slayta** geç. Sanal makineye bir daha tıklama, robot arkada çalışmaya devam ediyor.

### Slayt 5: Robot

> This is a differential-drive robot, built to the course specification. The LiDAR is at 25 centimetres, so it scans above the cubes and sees only the walls. The camera finds the cubes. In front there is a fixed funnel pusher that keeps the cube in the centre while pushing.

### Slayt 6: Architecture

> Everything is in one ROS 2 package, cube_pusher, with four nodes: the colour detector, the mission, the map explorer and a referee. Under it I use the standard tools: the Gazebo bridge, SLAM Toolbox and Nav2. Goals are sent with the NavigateToPose action.

### Slayt 7: Mapping

> For mapping, the robot follows a fixed route of nineteen waypoints, at least half a metre from the walls. SLAM Toolbox builds the map from LiDAR and wheel odometry, in about 160 seconds. One problem here: in Jazzy, SLAM Toolbox is a lifecycle node, so I had to add a lifecycle manager to start it.

### Slayt 8: Map accuracy

> I did not only check the map by eye. I compared it with the real walls from the world file. On average, the map is 1.6 centimetres from the real wall, and 93 percent of the cells are within one cell.

### Slayt 9: Navigation

> For navigation, AMCL finds the robot on the saved map, NavFn plans the path, and Regulated Pure Pursuit follows it. The LiDAR cannot see the cubes, so I draw them into a keepout mask as obstacles, except the cube that is being pushed. If a goal fails, the robot backs up and tries again.

### Slayt 10: Localisation accuracy

> I also compared AMCL with the true position from Gazebo. The error stays under 10 centimetres, about 4 centimetres on average.

### Slayt 11: Perception

> The camera finds each colour in HSV. The bottom centre of the blob is projected onto the floor, and this gives the cube position. Bad detections are rejected: too far, cut by the image border, too wide, or hidden by another cube.

### Slayt 12: Detection accuracy

> The cube positions are accurate to about 5 centimetres. At first, the green cube had a 33 centimetre error, because the pushed cube hid it. After the occlusion check, the error dropped to 6 centimetres.

### Slayt 13: Mission

> For each cube, the mission has five steps: drive behind the cube, measure it again with the camera, push it along a straight line, back off and check, and finally check that it is fully inside the zone. If not, and there is time, it pushes again.

### ⚙️ CANLI DEMOYA DÖN (slayt 13'ten sonra)

⚙️ YAP: UTM'e geç (üç parmakla kaydır). Terminale bak.

Görev bittiyse, yani terminalde `MISSION END ... delivered 3/3` yazıyorsa:

> Back to the live run. The referee reads the true cube positions from Gazebo, and the terminal says: mission end, delivered three out of three.

Görev bitmediyse:

> It is pushing the blue cube now, the last one.

⚙️ YAP: Bitene kadar bekle, sonra yukarıdaki cümleyi söyle.

Robot takıldıysa:

> This is exactly why I recorded three test runs. All of them delivered three out of three.

⚙️ YAP: PDF'e dön, **14. slayta** geç. Sanal makineyi kapatma.

### Slayt 14: Results

> These are my three recorded runs. Every run delivered three out of three, and the mission ended in about 205 seconds.

### Slayt 15: Trajectories

> The robot follows almost the same path every time. The largest distance from a cube to its zone centre is 9 centimetres, and the limit is 21, so every cube is safely inside.

### Slayt 16: Problems solved

> I want to highlight one problem. At first, the robot could not get behind the red and blue cubes. The reason was the keepout mask: the cube being pushed was also marked as a wall. I gave it a lower cost, and success went from one out of three to three out of three. The other five problems and fixes are in the table and the report.

### Slayt 17: Conclusion

> What I learned: check the simulated physics first, then tune navigation, and let perception check itself with known geometry. The main limitation is that the push paths are planned for this fixed arena.

### Slayt 18: Thank you

> Thank you for listening. The code and the report are public on GitHub. I am happy to answer your questions.

---

## C. Olası sorular

**Why did you do it alone?** (Neden tek başına?)

> My team member moved to another group, and the instructor approved an individual project.

**Why can't the LiDAR see the cubes?** (LiDAR küpleri neden göremiyor?)

> The cubes are 18 centimetres tall and the LiDAR scans at 25 centimetres. So the camera and the keepout mask handle them.

**What is AMCL?** (AMCL nedir?)

> It is a particle filter. It compares the LiDAR scan with the saved map and estimates where the robot is.

**What is a costmap / keepout mask?** (Costmap / keepout mask nedir?)

> A grid that says where the robot can drive. High cost means do not go there. The mask adds the cubes as obstacles.

**What if the cubes were in different places?** (Küpler başka yerde olsaydı?)

> Detection would still work, but the push waypoints are planned for this layout. That is a limitation.

**Why Regulated Pure Pursuit?** (Neden bu kontrolcü?)

> It follows the path smoothly, slows down near obstacles, and checks collisions with the full robot shape, including the pusher.

**How do you know a cube is delivered?** (Teslimi nasıl anlıyorsun?)

> A referee node reads the true cube position from Gazebo and checks that the whole cube is inside the zone.

**Can we see the full log?** (Tüm logu görebilir miyiz?)

> Sure.

⚙️ YAP: Sanal makinede yeni bir terminal aç, `cat /tmp/nav.log` yaz.

**Bilmediğin bir soru gelirse:**

> Good question. I did not test that, but I would try ... (sonra aklına geleni söyle)

---

## D. Okunuşlar

- SLAM → "slam"
- AMCL → "ey-em-si-el"
- Nav2 → "nav tu"
- LiDAR → "lay-dar"
- Gazebo → "ga-zii-bo"
- Jazzy → "ceyzi"
- odometry → "o-DO-me-tri"
- localisation → "lo-ka-lay-ZEY-şın"
- trajectory → "tra-CEK-tı-ri"
- waypoint → "ueypoynt"
- occlusion → "o-KLU-jın"
- referee → "re-fı-Rİİ"

---

## E. Süre

- Hedef: 15 dakika. 4. slayta kadar yaklaşık 3 dakika, demo başlatma 1 dakika, 5–13. slaytlar 7 dakika, kalan kısım 4 dakika.
- Süre uzarsa 8, 10 ve 15. slaytları tek cümleyle geç.
- 13. slayta geldiğinde görev henüz bitmediyse 5–13. slaytlarda biraz daha yavaş konuş.

---

## F. "Hangi dosya?" soruları (kendi projen)

Hepsi `cse412_ws/src/cube_pusher/` içinde.

| Soru | Dosya | Değer |
|---|---|---|
| Inflation radius nerede? | `config/nav2_params.yaml`, local ve global costmap → `inflation_layer` | `inflation_radius: 0.40`, `cost_scaling_factor: 5.0` |
| Footprint (robot şekli) | `config/nav2_params.yaml`, iki costmap | itici dahil çokgen, öne 0.38 m |
| Hız (controller) | `config/nav2_params.yaml` → `FollowPath` (Regulated Pure Pursuit) | `desired_linear_vel: 0.45` |
| Hedef toleransı | `config/nav2_params.yaml` → `goal_checker` | `xy 0.08 m`, `yaw 0.10 rad` |
| AMCL ayarları | `config/nav2_params.yaml` → `amcl` | `likelihood_field`, 500–2000 parçacık, `update_min_d 0.05`, `update_min_a 0.1` |
| Global planner | `config/nav2_params.yaml` → `planner_server` | NavFn |
| Keepout (küpler) | `config/nav2_params.yaml` → `keepout_filter` | `/cube_keepout_info` |
| SLAM ayarları | `config/slam_toolbox.yaml` | 5 cm hücre, Ceres solver |
| Bridge (Gazebo ↔ ROS) | `config/bridge.yaml` | `/cmd_vel` ROS→GZ; `/scan`, `/odom`, `/tf`, `/clock`, kamera GZ→ROS |
| Robot modeli, sensörler, tekerlek plugin'i | `urdf/robot.urdf.xacro` | `gz-sim-diff-drive-system`, `/cmd_vel` dinler, `/odom` yayınlar |
| Arena | `worlds/arena.sdf` | duvarlar, küpler, hedefler |
| Harita | `maps/arena.yaml` + `arena.pgm` | SLAM'den kaydedildi |
| İtme hızları, ara noktalar | `config/mission.yaml` | yaklaşma 0.12, itme 0.20, son kısım 0.08 m/s |
| Başlatma | `launch/` | sim, mapping, navigation, mission |

**Inflation radius nedir?**
> It is the distance around obstacles where the cost slowly goes down. The robot prefers to stay away from walls. If it is too large, narrow gaps close and the robot cannot pass. I set it to 0.40 metres in nav2_params.yaml.

**Değiştirdikten sonra ne yaparsın?**
> I use colcon build with symlink-install, so I only restart the navigation launch file.

---

## G. Slayt slayt olası sorular

**Slayt 4: Result first**
- *How did you measure the error?* (Hatayı nasıl ölçtün?)
  > I compared with the ground truth from Gazebo. Gazebo knows the true pose of the robot and the cubes.
- *What does "21 of 22 goals" mean?* (21/22 ne demek?)
  > Nav2 reached 21 of 22 goals on the first try. The other one succeeded after a retry.

**Slayt 5: Robot**
- *What is differential drive?* (Diferansiyel sürüş nedir?)
  > Two wheels with separate speeds. Same speed: straight. Different speeds: it turns. It cannot move sideways.
- *Why is the LiDAR at 25 cm?* (LiDAR neden 25 cm'de?)
  > The cubes are 18 cm, so the LiDAR sees only the walls. Then the map has no cubes in it, because the cubes move.
- *Why a funnel pusher?* (Neden huni şeklinde itici?)
  > The angled lips keep the cube in the centre while pushing, so it does not slide off.
- *Why is the camera tilted down?* (Kamera neden aşağı bakıyor?)
  > To see the floor and the cubes close to the robot.

**Slayt 6: Architecture**
- *What is a node / topic / action?* (Node, topic, action nedir?)
  > A node is one program. A topic is a stream of messages, like the laser scan. An action is a long task with feedback and a result, like "go to this pose".
- *Why an action for navigation?* (Navigasyon neden action?)
  > Driving takes time. The action gives feedback while driving, and it can be cancelled.
- *What does robot_state_publisher do?* (robot_state_publisher ne yapar?)
  > It reads the URDF and publishes the fixed TF frames of the robot, like the LiDAR and camera positions.
- *What is the TF tree?* (TF ağacı?)
  > map → odom → base_footprint → sensors. AMCL publishes map to odom. Odometry publishes odom to base_footprint.

**Slayt 7: Mapping**
- *What is SLAM?* (SLAM nedir?)
  > Building the map and finding the robot's position on it at the same time.
- *Why online async?* (Neden online async?)
  > It runs live while the robot drives, and it processes the newest scan instead of waiting for every scan.
- *What is a lifecycle node?* (Lifecycle node nedir?)
  > A node with states: unconfigured, inactive, active. It does nothing until it is configured and activated. The lifecycle manager does this.
- *What is loop closure?* (Loop closure nedir?)
  > When the robot comes back to a known place, SLAM recognises it and corrects the drift in the map.
- *How do you save the map?* (Haritayı nasıl kaydedersin?)
  > With map_saver. It writes a PGM image and a YAML file with the resolution and the origin.

**Slayt 8: Map accuracy**
- *What is resolution?* (Resolution nedir?)
  > The size of one map cell: 5 centimetres.

**Slayt 9: Navigation**
- *Global planner and controller: what is the difference?* (Planner ile controller farkı?)
  > The planner finds the whole path on the map. The controller follows it step by step and sends cmd_vel.
- *What is a costmap? Global and local?* (Costmap nedir? Global/local?)
  > A grid with a cost for each cell. The global costmap covers the whole map, for planning. The local costmap is a small window around the robot, for following the path and avoiding obstacles.
- *What is the inflation layer?* (Inflation layer?)
  > It adds cost around obstacles, so the robot keeps a distance from walls. My radius is 0.40 metres.
- *What is a behaviour tree?* (Behaviour tree nedir?)
  > It decides what Nav2 does step by step: plan, follow, and if something fails, run recovery behaviours like back up or spin.
- *Why the cube being pushed is not lethal?* (İtilen küp neden lethal değil?)
  > The robot must touch it to push it. If it is lethal, Nav2 cannot plan a pose right behind it.

**Slayt 10: Localisation**
- *How does AMCL work?* (AMCL nasıl çalışır?)
  > Particles are guesses of the pose. They move with odometry, then each is scored against the LiDAR scan and the map. Good ones survive, bad ones are removed.
- *What is the likelihood field model?* (Likelihood field?)
  > For each laser point, it checks how close it is to a wall on the map. It is fast and smooth.
- *Why do we need AMCL if we have odometry?* (Odometri varken neden AMCL?)
  > Odometry drifts over time, especially in turns. AMCL corrects it with the map.

**Slayt 11: Perception**
- *Why HSV and not RGB?* (Neden HSV?)
  > In HSV, the colour is in one channel, hue. So it changes less with light and shadow.
- *What is morphological opening?* (Morphological opening?)
  > It removes small noise pixels from the mask before finding the blob.
- *How do you get 3D from one camera?* (Tek kamerayla konum nasıl?)
  > I know the camera height and angle, and the cube is on the floor. So I project the bottom pixel as a ray and intersect it with the floor.

**Slayt 13: Mission**
- *What is a state machine?* (State machine nedir?)
  > The program is always in one state, like navigate or push, and moves to the next state when a condition is met.
- *Why do you push without Nav2?* (İtmede neden Nav2 yok?)
  > Nav2 avoids obstacles, but here we want to touch the cube. So the mission follows the push line itself, with pure pursuit.

**Slayt 16: Problems solved**
- *Which problem was the hardest?* (En zor sorun?)
  > The keepout problem. Red and blue failed, and it was not obvious that the pushed cube itself was blocking the plan.
- *Why did the robot tip?* (Robot neden devrildi?)
  > The centre of mass was in front of the axle, so the weight went onto the pusher. I moved it 6 cm behind the axle.
