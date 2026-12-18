# Parantez içi = okunuş. Parantezleri okuma.

## 0_intro: VİDEO, yatay, yüzün görünsün
Hello, my name is Ümmügülsün Türkmen, student number 230611056 (tu tri ziro, siks van van, ziro fayv siks).
This is my CSE412 (si es i, for van tu) Robotics term project, the Autonomous (otonımıs) Object-Pushing Challenge (çelınc).
I worked individually (indivicuıli), with the approval (ıpruvıl) of our instructor.
I was responsible for all parts: the robot and Gazebo (gızibo) world, SLAM (slem) and Nav2 (nev tu), the camera detection (ditekşın), and the mission logic (locik).

## 1_mapping: SES
This is the six by four metre arena (ırina) in Gazebo (gızibo), running on Ubuntu 24.04 (ubuntu tventi for, o for) with ROS 2 Jazzy (ros tu cezi).
The terminal shows my computer name, ummugulsun-ros (Ümmügülsün ros).
The robot is a differential-drive (difırenşıl drayv) robot with a 2D LiDAR (tu di laydar), an RGB (ar ci bi) camera and a fixed passive pusher (fikst pesiv puşır).
First, I map the arena with SLAM Toolbox (slem tulbaks).
The robot follows a scripted route (skriptıd rut), and the map grows on the right side in RViz (ar viz).
The LiDAR (laydar) is higher (hayır) than the cubes (kyubz), so the map contains only the walls (volz).

## 2_nav2: SES
Now I load the saved map.
AMCL (ey em si el) localises (lokılayzız) the robot on this map, and Nav2 (nev tu) plans the path (peth).
In the middle, you can see the robot's camera.
It detects the cubes (kyubz) by colour (kalır).

## 3_mission: SES
Now I start the mission (mişın).
From this point, there is no manual input (menyuıl input).
For each cube, the robot goes behind it with Nav2 (nev tu), measures (mejırz) its position with the camera, and pushes it slowly.
Then it backs off and checks the result (rizalt).
The green cube is first, because its path is straight (streyt).
The red cube is second, and the blue cube is last.
They go through (tru) the two wall gaps (geps) in three segments.
Because the cubes are invisible (invizıbıl) to the LiDAR (laydar), I add them to the costmap (kostmep) with a keepout mask (kiipaut mesk).

## 4_result: SES
The referee node (refıri nod) reads the true cube positions from Gazebo (gızibo) and prints each delivery (dilivıri) in the terminal.
In this run, all three cubes are delivered in about 200 (tu handrıd) seconds.
In my three earlier (örliyır) test runs, the robot delivered nine out of nine (nayn aut ov nayn) cubes, in about 205 (tu handrıd end fayv) seconds on average (evrıc).
The limit is 480 (for handrıd end eyti) seconds.
The main limitation (limiteyşın) is that the push path is planned for this fixed arena (ırina).
Thank you for watching.
