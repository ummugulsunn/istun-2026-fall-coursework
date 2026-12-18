# CSE412 Robotics: Sunum Metni (İngilizce)

15 Ara Salı 19:20, Grup 15. Demo yok, sadece slaytlar. Her slaytta mavi kutudakini söyle. Hoca soru sorarsa **Slayt Açıklamaları** PDF'ine bak.

### Slayt 1: Kapak

> Good evening. I am Ümmügülsün Türkmen, Group 15, and I did the project alone.
>
> You all know the task, so I will keep it short and focus on how my robot solves it and how well it works. In three recorded runs, it delivered nine out of nine cubes, in about 205 seconds on average. Then I will explain how it works, slide by slide.

### Slayt 2: The challenge

> This is the standard arena and rules, the same for every group: three cubes, three zones, eight minutes, fully autonomous.

### Slayt 3: Team

> I did every part myself, with the instructor's approval: the robot model, the world, SLAM and Nav2 settings, the colour detector, the mission logic, the tests and the report.

### Slayt 4: Result first

> Here is the result first. Nine out of nine cubes in three runs. The mean mission time was 204.6 seconds, less than half of the limit. Twenty-one of twenty-two navigation goals were reached on the first try. And I measured the accuracy: the localisation error is about 4 centimetres.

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
