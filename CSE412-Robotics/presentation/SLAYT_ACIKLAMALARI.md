# CSE412: Slayt Slayt Her Şeyin Açıklaması

Hoca Türkçe soruyor. Kutulardaki ilk cümle söyleyeceğin **Türkçe cevap**, altındaki italik satır İngilizcesi (gerekirse).

---

## Slayt 1: Kapak

- **SLAM Toolbox:** Haritayı çıkaran ROS 2 paketi.
- **Nav2:** ROS 2'nin navigasyon sistemi. Yol planlar, robotu sürer.
- **Gazebo Harmonic:** Fizik simülatörü. Harmonic, ROS 2 Jazzy ile eşleşen sürüm.

> Gazebo Harmonic'i kullandım çünkü ROS 2 Jazzy ile eşleşen sürüm o.
>
> *İngilizcesi: I used Gazebo Harmonic because it is the version paired with ROS 2 Jazzy.*


**Derin sorular**

**Neden ROS 2 Jazzy?**

> Ubuntu 24.04'ün uzun destekli (LTS) ROS 2 sürümü. Gazebo Harmonic ile resmi olarak eşleşiyor. Dersin izin verdiği iki seçenekten biri.

**Simülasyonu nerede çalıştırdın?**

> Mac'te UTM sanal makinesinde, Ubuntu 24.04 üzerinde. Ekran kartı olmadığı için yazılımla görüntü oluşturuluyor, bu yüzden biraz yavaş.

---

## Slayt 2: The Challenge

- **Arena 6 × 4 m, 4 iç duvar:** Üç oda gibi. Duvarlarda geçiş boşlukları var.
- **Küpler 0,18 m:** Kırmızı, yeşil, mavi. Sabit başlangıç yerleri.
- **Hedefler 0,60 × 0,60 m:** Sağ tarafta, her renk kendi alanına.
- **8 dakika, tam otonom:** Başladıktan sonra kimse dokunamaz.
- **Zorunlu:** SLAM Toolbox haritası, Nav2, kamera.
- **Puan:** Küp hedef alanın **tamamen** içinde olmalı.

> Küp ancak aynı renkteki alanın tamamen içindeyse sayılır.
>
> *İngilizcesi: The cube counts only if it is completely inside the zone with the same colour.*


**Derin sorular**

**Kurallar neler?**

> Robot başladıktan sonra kimse dokunamaz, 8 dakika süre var. Harita SLAM Toolbox ile çıkarılmalı, navigasyon Nav2 ile yapılmalı, küpler kamerayla bulunmalı. Küp, kendi rengindeki alanın tamamen içindeyse sayılır.

**Küplerin yeri biliniyor mu?**

> Başlangıç yerleri sabit ve dersin dokümanında veriliyor. Ama robot itmeden önce her küpü kamerayla yeniden ölçüyor, çünkü itince yer değiştiriyorlar.

**Arenayı sen mi yaptın?**

> Dersin verdiği ölçülere göre arena.sdf dosyasında ben yazdım: duvarlar, küpler ve hedef alanlar.

---

## Slayt 3: Team

- Tek kişi, hocanın onayıyla. Bütün parçaları sen yaptın.

> Takım arkadaşım başka gruba geçti, siz de bireysel projeyi onayladınız.
>
> *İngilizcesi: My team member moved to another group, and you approved an individual project.*


**Derin sorular**

**Hangi kısım en çok zamanını aldı?**

> Navigasyonu itmeyle birlikte çalıştırmak. Özellikle itilen küpün Nav2'yi engellemesi ve yeşil küp ölçümündeki hatalar.

**Hazır kod kullandın mı?**

> ROS 2'nin standart paketlerini kullandım: SLAM Toolbox, Nav2, ros_gz_bridge. Robot modeli, dünya, dedektör, görev ve hakem node'larını kendim yazdım.

---

## Slayt 4: Result First

- **9/9 küp:** 3 kayıtlı denemenin hepsinde 3/3.
- **204,6 s:** Ortalama görev süresi. Sınır 480 s, yani yarısından az.
- **21/22 Nav2 hedefi ilk denemede:** Nav2'ye 22 "şuraya git" komutu verildi, 21'i ilk seferde başardı. Diğeri tekrar denemeyle oldu.
- **4 cm AMCL RMSE:** Robotun tahmin ettiği konum ile Gazebo'daki gerçek konum arasındaki ortalama hata. RMSE = hataların karelerinin ortalamasının karekökü.
- **24 cm:** Robot gövdesinin bir duvara en çok yaklaştığı mesafe. Hiç çarpmadı.

> RMSE, hataların karelerinin ortalamasının kareköküdür. AMCL'nin tahmin ettiği konumu Gazebo'daki gerçek konumla karşılaştırdım.
>
> *İngilizcesi: RMSE is the root mean square error. I compared the AMCL pose with the true pose from Gazebo.*

> Ground truth gerçek konum demek, Gazebo bunu tam olarak biliyor.
>
> *İngilizcesi: Ground truth means the real position, which Gazebo knows exactly.*


**Derin sorular**

**Bu sayıları nasıl ölçtün?**

> Küçük değerlendirme script'leri yazdım. Çalışma sırasında AMCL konumunu ve Gazebo'daki gerçek konumu kaydediyorlar, sonra hataları hesaplıyorlar.
>
> *İngilizcesi: I wrote small evaluation scripts. During the runs, they record the AMCL pose and the true pose from Gazebo, and then compute the errors.*

---

## Slayt 5: Robot

- **Differential drive:** İki tekerlek ayrı hızlarda döner. Aynı hız: düz gider. Farklı hız: döner. Yana gidemez.
- **Gövde 0,40 × 0,30 × 0,20 m:** Dersin verdiği ölçüler.
- **Tekerlek Ø0,10 m, aralık 0,30 m:** Odometri bu iki sayıyla hesaplanır.
- **Caster:** Arkadaki serbest küçük teker. Sadece denge sağlar.
- **LiDAR 360°, 10 Hz, 0,25 m:** Etrafı saniyede 10 kere tarar. Küpler 18 cm olduğu için üstlerinden geçer, sadece duvarları görür.
- **Kamera 640 × 480, 80° FOV, 0,5 rad aşağı:** FOV = görüş açısı. 0,5 rad yaklaşık 29°, yere ve küplere bakar.
- **Pusher, huni, kenarlar 17° dışa:** Sabit itici. Eğik kenarlar küpü ortada tutar.
- **Limitler 0,8 m/s, 1,5 rad/s:** Dersin verdiği en yüksek hızlar.

> LiDAR bilerek küplerin üstünde. Harita sadece duvarları içeriyor, çünkü küpler görev sırasında yer değiştiriyor.
>
> *İngilizcesi: The LiDAR is above the cubes on purpose. The map contains only the walls, because the cubes move during the mission.*

> Odometri, tekerlek dönüşlerinden hesaplanan konumdur. Zamanla kayar.
>
> *İngilizcesi: Odometry is the position estimated from wheel rotations. It drifts over time.*


**Derin sorular**

**Robotu nasıl tanımladın?**

> urdf/robot.urdf.xacro dosyasında. Gövde, tekerlekler, caster, itici, LiDAR ve kamera orada. Gazebo plugin'leri de aynı dosyada: diff drive, LiDAR ve kamera sensörleri.

**Diff drive plugin'i ne yapıyor?**

> /cmd_vel'den gelen doğrusal ve açısal hızı iki tekerleğin hızına çeviriyor. Tekerlek dönüşlerinden odometriyi hesaplıyor ve /odom ile odom→base_footprint TF'sini yayınlıyor.

**Gerçek robotta ne değişirdi?**

> Gazebo yerine gerçek motor sürücüsü cmd_vel'i dinlerdi, gerçek LiDAR ve kamera sürücüleri aynı topic'leri yayınlardı. Nav2, AMCL ve görev kodu aynı kalırdı.

**Collision ile visual farkı ne?**

> Visual görünen şekil. Collision fizik motorunun temas için kullandığı şekil. Tekerlekte collision'ı küre yaptım, görünüş silindir kaldı.

**Kütle ve ağırlık merkezi neden önemli?**

> Ağırlık merkezi aksın önündeyken robot iticinin üstüne devriliyordu. Aksın 6 cm arkasına aldım, yük arkadaki caster'a bindi.

**Kamera neden 0,5 radyan aşağı bakıyor?**

> Yerdeki küpleri yakından görmek için. Ayrıca küpün alt kenarını görmek gerekiyor, mesafe oradan hesaplanıyor.

---

## Slayt 6: Architecture

- **cube_pusher (ament_python):** Senin ROS 2 paketin. ament_python = Python ile yazılmış paket türü.
- **4 node:**
  - **Colour detector:** Kameradan küpleri bulur.
  - **Mission:** Görevi yöneten durum makinesi.
  - **Map explorer:** Haritalama sırasında robotu 19 noktalı rotada gezdirir.
  - **Delivery referee:** Gazebo'daki gerçek konumdan küp teslim edildi mi diye bakar.
- **ros_gz_bridge:** Gazebo ve ROS 2 farklı mesaj sistemleri kullanır. Bridge çevirir: `/scan`, `/odom`, `/tf`, `/clock`, kamera Gazebo'dan ROS'a; `/cmd_vel` ROS'tan Gazebo'ya.
- **robot_state_publisher:** URDF'yi okur, robotun sabit parçalarının (LiDAR, kamera) konumlarını TF olarak yayınlar.
- **Topic:** Sürekli mesaj akışı (lazer taraması gibi).
- **Action (NavigateToPose):** Uzun süren iş. Geri bildirim verir, iptal edilebilir, sonunda sonuç döner.
- **TF: map → odom → base_footprint:** Koordinat sistemleri zinciri. AMCL map→odom'u, odometri odom→base_footprint'i yayınlar.
- **Map frame = arena frame:** Haritanın merkezi arenanın merkeziyle aynı. Küp koordinatları doğrudan kullanılabiliyor.
- **4 launch dosyası:** sim, mapping, navigation, mission.

> Topic sürekli bir mesaj akışıdır. Action ise geri bildirim veren, sonuç döndüren ve iptal edilebilen uzun bir iştir. Navigasyon action'dır çünkü sürüş zaman alır.
>
> *İngilizcesi: A topic is a continuous stream. An action is a long task with feedback, a result and the option to cancel. Navigation is an action because driving takes time.*

> Robot şöyle hareket eder: Nav2 cmd_vel yayınlar, bridge bunu Gazebo'ya iletir, diff drive plugin'i tekerlekleri döndürür ve odometriyi geri gönderir.
>
> *İngilizcesi: The robot moves like this: Nav2 publishes cmd_vel, the bridge sends it to Gazebo, the diff drive plugin turns the wheels and sends odometry back.*


**Derin sorular**

**Hangi node ne yayınlıyor?**

> Bridge scan, odom, TF, clock ve kamera görüntüsünü yayınlar. Renk dedektörü küp konumlarını yayınlar. Mission node Nav2'ye hedef gönderir, iterken cmd_vel gönderir ve keepout maskesini yayınlar. Nav2 sürüş sırasında cmd_vel yayınlar.
>
> *İngilizcesi: The bridge publishes scan, odom, TF, clock and the camera image. The colour detector publishes the cube positions. The mission node sends goals to Nav2, sends cmd_vel while pushing, and publishes the keepout mask. Nav2 publishes cmd_vel while driving.*

**use_sim_time nedir?**

> Bütün node'lar bilgisayar saati yerine Gazebo'nun simülasyon saatini (/clock topic'i) kullanır. Böylece simülasyon gerçek zamandan yavaş olsa bile zaman doğru kalır.
>
> *İngilizcesi: All nodes use the simulation clock from Gazebo, the /clock topic, instead of the computer clock. So time stays correct even if the simulation is slower than real time.*

**URDF / Xacro nedir?**

> URDF robotu tanımlar: parçalar, eklemler, ölçüler, kütle ve sensörler. Xacro, değişken ve makro kullanılabilen URDF'dir, daha kısa yazılır.
>
> *İngilizcesi: URDF describes the robot: links, joints, sizes, mass and sensors. Xacro is URDF with variables and macros, so it is shorter.*

---

## Slayt 7: Mapping

- **19 noktalı rota, duvarlara ≥0,5 m:** Haritalama için sabit rota. Teleop (klavyeyle sürmek) de olur.
- **Online async SLAM:** Robot giderken canlı çalışır. Her taramayı beklemez, en yenisini işler.
- **5 cm hücre:** Haritanın çözünürlüğü.
- **LiDAR + wheel odometry:** SLAM ikisini birleştirir.
- **Lifecycle node:** Durumları var: unconfigured → inactive → active. Etkinleştirilmezse çalışmaz. Jazzy'de slam_toolbox böyle; lifecycle manager ekledin.
- **map_saver:** Haritayı `arena.pgm` (resim) + `arena.yaml` (çözünürlük, orijin) olarak kaydeder.
- **Origin arena merkezine kaydırıldı:** Harita koordinatları arena koordinatlarıyla aynı olsun diye.
- **~160 s.**

> SLAM, eş zamanlı konum bulma ve haritalama demek: robot haritayı çıkarırken aynı anda haritadaki kendi yerini de bulur.
>
> *İngilizcesi: SLAM means simultaneous localisation and mapping: the robot builds the map and finds itself on it at the same time.*

> Loop closure: robot bildiği bir yere geri döndüğünde SLAM orayı tanır ve birikmiş kaymayı düzeltir.
>
> *İngilizcesi: Loop closure: when the robot returns to a known place, SLAM recognises it and corrects the drift.*


**Derin sorular (hoca bunları soruyor)**

**SLAM'i kim çalıştırdı? Haritayı nasıl oluşturdunuz?**

> Kendim çalıştırdım, bir kere, görevden önce. mapping.launch.py'yi explore true ile başlattım. Bu Gazebo'yu, SLAM Toolbox'ı ve benim map explorer node'umu açar; o da robotu 19 noktalı rotada gezdirir. Robot giderken SLAM Toolbox LiDAR ve odometriden haritayı çıkarır. Sonunda map_saver ile kaydettim.
>
> *İngilizcesi: I ran it myself, once, before the mission. I started mapping.launch.py with explore true. It starts Gazebo, SLAM Toolbox, and my map explorer node, which drives the robot on the 19-point route. While the robot drives, SLAM Toolbox builds the map from the LiDAR and the odometry. At the end I saved it with map_saver.*

**Ortaya çıkan harita direkt mi kullanılıyor?**

> Evet, kaydedilen harita direkt kullanılıyor, tek küçük değişiklikle: haritanın orijinini fix_map_origin adlı küçük bir script ile kaydırdım, böylece harita koordinatları arena koordinatlarıyla aynı oldu. Duvarları elle düzenlemedim. Görev sırasında SLAM artık çalışmıyor. map_server kayıtlı haritayı yükler, AMCL onun üzerinde konum bulur.
>
> *İngilizcesi: Yes, the saved map is used directly, with one small change: I shifted the map origin with a small script, fix_map_origin, so that the map frame is the same as the arena frame. I did not edit the walls by hand. During the mission, SLAM is not running anymore. map_server loads the saved map, and AMCL localises on it.*

**Neden origin'i kaydırdın?**

> SLAM haritayı robotun başladığı yerden başlatır. Robot arenada (−2,4, −1,4) noktasından başlıyor. Kaydırmadan sonra harita koordinatları arena koordinatlarıyla aynı oluyor, küp ve hedef konumlarını direkt kullanabiliyorum.
>
> *İngilizcesi: SLAM starts the map where the robot starts. The robot starts at minus 2.4, minus 1.4 in the arena. After the shift, map coordinates are arena coordinates, so I can use the cube and zone positions directly.*

**Harita dosyası neyi içeriyor?**

> arena.pgm bir resim: beyaz boş, siyah duvar, gri bilinmeyen. arena.yaml'da çözünürlük (5 cm), orijin ve boş/dolu eşikleri var.
>
> *İngilizcesi: arena.pgm is an image: white is free, black is a wall, grey is unknown. arena.yaml has the resolution, 5 centimetres, the origin, and the thresholds for free and occupied.*

**Neden SLAM'i görev sırasında açık bırakmadın?**

> Arena sabit, tek bir iyi harita yeterli. Sabit harita ve AMCL daha kararlı, hareket eden küpler de haritayı değiştiremiyor.
>
> *İngilizcesi: The arena is fixed, so one good map is enough. A fixed map with AMCL is more stable, and the moving cubes cannot change the map.*

**Haritalamada küpler sorun olmadı mı?**

> Hayır. LiDAR küplerin üstünde, harita sadece duvarları içeriyor.
>
> *İngilizcesi: No. The LiDAR is above the cubes, so the map has only the walls.*

---

## Slayt 8: Map Accuracy

- **1,6 cm:** Haritadaki dolu hücrelerin gerçek duvara ortalama uzaklığı.
- **6,6 cm, 95. persentil:** Hücrelerin %95'i bu mesafenin içinde.
- **%93,4 bir hücre (5 cm) içinde.**
- **%100 duvar yüzeyi haritada:** Hiç eksik duvar yok.
- **Referans:** Gerçek duvarlar world SDF dosyasından alındı.
- **863 dolu hücre, 122 × 82 grid.**

> 95. persentil, hücrelerin yüzde 95'inin 6,6 cm'den daha yakın olduğu anlamına gelir.
>
> *İngilizcesi: The 95th percentile means 95 percent of the cells are closer than 6.6 centimetres.*


**Derin sorular**

**Haritanın doğru olduğunu nasıl anladın?**

> Haritadaki dolu hücreleri, world dosyasındaki gerçek duvar geometrisiyle karşılaştıran bir script yazdım. Her dolu hücrenin en yakın gerçek duvara uzaklığını ölçtüm.

**Dolu hücre nedir?**

> Haritada duvar olarak işaretlenen hücre. Eşik 0,65: bu olasılığın üstü dolu, 0,196'nın altı boş, arası bilinmiyor.

**%100 duvar yüzeyi ne demek?**

> Gerçek duvarların her yüzü haritada var, eksik duvar parçası yok.

---

## Slayt 9: Navigation

- **AMCL:** Kayıtlı haritada konum bulma (parçacık filtresi). Resmi başlangıç pozuyla başlar.
- **Likelihood field:** Her lazer noktasının haritadaki en yakın duvara uzaklığına bakar. Hızlı ve pürüzsüz.
- **500–2000 parçacık:** Emin değilken daha çok, eminken daha az parçacık.
- **NavFn (Dijkstra):** Global planner. Haritada tüm yolu bulur.
- **Global costmap:** Tüm harita için maliyet ızgarası, planlama için.
- **Regulated Pure Pursuit, 0,45 m/s:** Controller. Yolu takip eder, cmd_vel gönderir. Yolda biraz ileriye bir nokta seçip ona doğru döner, engellere ve keskin dönüşlere yaklaşınca yavaşlar.
- **Collision check with full footprint:** Çarpışma kontrolünde robotun gerçek şekli (itici dahil) kullanılır, sadece daire değil.
- **Keepout mask:** Küpler haritada yok (LiDAR görmüyor), maskeyle engel olarak eklenir. **Lethal** = asla girme. **İtilen küp cost 251** = girilebilir ama pahalı, çünkü robot ona dokunmak zorunda.
- **Recovery:** Nav2 kurtarma davranışları (geri gitme, dönme, bekleme) + 0,15 m geri gidip 3 kere yeniden deneme.
- **Inflation:** Engellerin etrafına azalan maliyet eklenir, robot duvardan uzak durur. Değer 0,40 m (`config/nav2_params.yaml`).
- **Behaviour tree:** Nav2'nin adım adım ne yapacağını belirler: planla, takip et, hata olursa kurtar.

> Planner tüm yolu bulur. Controller yolu takip eder ve hız komutlarını gönderir.
>
> *İngilizcesi: The planner finds the whole path. The controller follows it and sends velocity commands.*

> Global costmap tüm haritada planlama içindir. Local costmap robotun etrafındaki küçük bir penceredir, yolu takip etmek için kullanılır.
>
> *İngilizcesi: The global costmap is for planning on the whole map. The local costmap is a small window around the robot for following the path.*


**Derin sorular**

**Nav2'yi nasıl başlatıyorsun?**

> navigation.launch.py ile. Kayıtlı haritayla map_server'ı, AMCL'yi, planner'ı, controller'ı, behaviour server'ı ve BT navigator'ı başlatır. İki lifecycle manager bunları etkinleştirir.
>
> *İngilizcesi: With navigation.launch.py. It starts map_server with the saved map, AMCL, the planner, the controller, the behaviour server and the BT navigator. Two lifecycle managers activate them.*

**Keepout maskesini kim üretiyor?**

> Benim mission node'um. Küplerin konumunu biliyor, bunları bir maskeye çizip yayınlıyor. Costmap filtresi maskeyi okuyor.
>
> *İngilizcesi: My mission node. It knows the cube positions, draws them into a mask, and publishes it. The costmap filter reads the mask.*

**Hedefe gittiğini Nav2 nasıl anlar?**

> Goal checker ile. Robot hedefe 8 cm ve 0,1 radyan yakınsa hedefe ulaşılmış sayılır.
>
> *İngilizcesi: The goal checker. If the robot is within 8 centimetres and 0.1 radians of the goal, the goal is reached.*

---

## Slayt 10: Localisation Accuracy

- **Oda oda ortalama hata:** Sol 2–2,5 cm, orta 2–2,7 cm, sağ 5–5,5 cm.
- **RMSE 3,9–4,1 cm, en fazla 9,8 cm.**
- **Yön (heading) RMSE ≤1°.**
- **Sağ odada sabit −5 cm x sapması:** Her denemede aynı, zamanla büyümüyor. Yani sürüklenme değil, o bölgede harita ile gerçek arasında küçük sabit bir kayma.

> AMCL bir parçacık filtresidir. Her parçacık robotun konumu için bir tahmindir. Parçacıklar odometriyle hareket eder, sonra her biri lazer taramasının haritaya ne kadar uyduğuna göre puanlanır. İyi olanlar kalır.
>
> *İngilizcesi: AMCL is a particle filter. Each particle is a guess of the pose. Particles move with odometry, then each one is scored by how well the laser scan fits the map. Good ones survive.*

> AMCL gerekli çünkü odometri, özellikle dönüşlerde, kayar. AMCL bunu haritayla düzeltir.
>
> *İngilizcesi: We need AMCL because odometry drifts, especially in turns. AMCL corrects it with the map.*


**Derin sorular (hoca bunları soruyor)**

**AMCL'yi neden kullanıyorsunuz?**

> Nav2 robotun haritada nerede olduğunu bilmek zorunda. Tek başına odometri kayar, özellikle dönüşlerde. AMCL lazer taramasını kayıtlı haritayla karşılaştırır ve konumu sürekli düzeltir.
>
> *İngilizcesi: Nav2 must know where the robot is on the map. Odometry alone drifts, especially in turns. AMCL compares the laser scan with the saved map and corrects the position all the time.*

**AMCL'nin ihtiyacı olan bilgiler neler?**

> Dört şey. Birincisi harita, map_server'dan. İkincisi lazer taraması, scan topic'inden. Üçüncüsü odometri, odom'dan base_footprint'e olan TF ile. Dördüncüsü başlangıç konumu. Benimkinde parametrelerde ayarlı: resmi başlangıç noktası (−2,4, −1,4), yön 0.
>
> *İngilizcesi: Four things. First, the map, from map_server. Second, the laser scan, on the scan topic. Third, the odometry, through the TF from odom to base_footprint. Fourth, an initial pose. Mine is set in the parameters: the official start, minus 2.4, minus 1.4, yaw zero.*

**AMCL ne yayınlıyor?**

> map'ten odom'a TF'yi ve tahmin edilen konumu belirsizliğiyle birlikte yayınlar.
>
> *İngilizcesi: It publishes the TF from map to odom, and the estimated pose with its uncertainty.*

**Başlangıç konumu verilmezse ne olur?**

> AMCL nereden başlayacağını bilmez, Nav2 da map→odom dönüşümünü alamaz. O zaman RViz'de 2D Pose Estimate ile elle vermen gerekir.
>
> *İngilizcesi: AMCL does not know where to start, and Nav2 does not get a map to odom transform. Then you must set it in RViz with 2D Pose Estimate.*

**Parçacık filtresi nasıl çalışır, adım adım?**

> Bir: başlangıç konumunun etrafına parçacık dağıt. İki: robot hareket edince her parçacığı odometri ve biraz gürültüyle hareket ettir. Üç: her parçacık için taramanın haritaya ne kadar uyduğuna bakıp ağırlık ver. Dört: yeniden örnekle, iyi parçacıklar çoğalır, kötüler kaybolur.
>
> *İngilizcesi: One: spread particles around the initial pose. Two: when the robot moves, move every particle with odometry plus some noise. Three: for each particle, check how well the scan fits the map, and give it a weight. Four: resample, so good particles are copied and bad ones disappear.*

**alpha parametreleri ne?**

> AMCL'ye odometrinin ne kadar gürültülü olduğunu söylerler. Benimkiler 0,1, çünkü simülasyondaki odometri oldukça iyi.
>
> *İngilizcesi: They tell AMCL how noisy the odometry is. Mine are 0.1, because the simulated odometry is quite good.*

**update_min_d / update_min_a ne?**

> AMCL ancak robot 5 cm gidince ya da 0,1 radyan dönünce güncellenir. Küçük değerler küçük dönüşlerden sonra bile konumu doğru tutar.
>
> *İngilizcesi: AMCL updates only after the robot moves 5 centimetres or turns 0.1 radians. Small values keep the pose correct even after small turns.*

---

## Slayt 11: Perception

- **HSV:** Renk tonu tek kanalda (hue), ışık ve gölgeden daha az etkilenir. RGB'de üç kanal birlikte değişir.
- **Morphological opening:** Maskedeki küçük gürültü noktalarını siler.
- **Blob:** Aynı renkteki piksel öbeği.
- **Alt orta piksel → yere ışın:** Kameranın yüksekliği ve açısı biliniyor, küp yerde. Pikselden bir ışın çizilir, yerle kesiştiği nokta küpün ön yüzüdür. Merkez için yarım küp (0,09 m) eklenir.
- **Reddetme kuralları:** 4,5 m'den uzak, resim kenarında kesik, mesafesine göre fazla geniş, alt kenarı başka küple kapalı.
- **Fusion:** Görev, son 1,2 saniyedeki ölçümlerin **medyanını** alır. Beklenen yerin ±0,45 m dışındakileri atar.

> Medyan ortalamadan iyidir çünkü tek bir yanlış ölçüm onu değiştirmez.
>
> *İngilizcesi: Median is better than mean because one wrong detection does not change it.*


**Derin sorular**

**Kamera görüntüsü dedektöre nasıl geliyor?**

> Kamerayı Gazebo üretir. Bridge görüntüyü camera/image_raw topic'ine gönderir. Renk dedektörü buna abone olur, küpleri bulur ve haritadaki konumlarını yayınlar.
>
> *İngilizcesi: Gazebo renders the camera. The bridge sends the image to the camera image_raw topic. The colour detector subscribes to it, finds the cubes, and publishes their positions on the map.*

**Piksel konumunu harita koordinatına nasıl çeviriyorsun?**

> Işın için camera info'yu, kameranın haritadaki konumu için TF'yi kullanıyorum. Işın yere çarpar, o nokta harita koordinatına çevrilir.
>
> *İngilizcesi: I use the camera info for the ray and TF for the camera pose on the map. The ray hits the floor, and that point is converted to the map frame.*

---

## Slayt 12: Detection Accuracy

- **Ortalama ve p95 hatalar:** Kırmızı 4,4 / 8,7 cm, yeşil 6,4 / 12,3 cm, mavi 5,5 / 11,0 cm.
- **Yeşil 33,7 → 6,4 cm:** İtilen küp yeşilin alt kenarını kapatıyordu, mesafe yanlış hesaplanıyordu. Kapanma (occlusion) ve boyut kontrolleriyle düzeldi.

> Occlusion, bir nesnenin başka bir nesneyi kameradan gizlemesi demek.
>
> *İngilizcesi: Occlusion means one object hides another one from the camera.*


**Derin sorular**

**Hatayı nasıl ölçtün?**

> Dedektörün verdiği küp konumunu, Gazebo'daki gerçek küp konumuyla karşılaştırdım.

**p95 ne demek?**

> Ölçümlerin yüzde 95'i bu hatadan küçük. Yeşil için 12,3 cm.

**Yeşilin hatası neden daha büyük?**

> Yeşil ortada, itilen diğer küpler zaman zaman önünü kapatıyor. Kapanma kontrolünden sonra hata 33,7'den 6,4 cm'ye düştü.

**5 cm hata yeterli mi?**

> Evet. Robot itmeden önce küpü yakından tekrar ölçüyor, ayrıca huni şeklindeki itici küpü ortaya topluyor.

---

## Slayt 13: Mission

- **State machine:** Program hep bir durumdadır, koşul sağlanınca sonrakine geçer.
- **5 durum:**
  1. **Navigate:** Nav2 ile küpün arkasındaki "pre-push" pozuna git.
  2. **Perceive:** Küpü kamerayla tekrar ölç. İtme çizgisinden 10 cm'den fazla saptıysa yeniden planla.
  3. **Push:** İtme çizgisi boyunca kapalı döngü pure pursuit ile it (Nav2 değil, çünkü Nav2 engelden kaçar, burada küpe dokunmak gerekiyor).
  4. **Verify:** 0,30 m geri çekil, tekrar ölç, gerekirse tekrar it.
  5. **Zone check:** Küp tamamen içeride mi? Değilse ve 30 s kaldıysa küçük bir itme daha.
- **Yeşil düz gider. Kırmızı ve mavi** duvar boşluklarından iki ara nokta ile geçer.
- **Hızlar:** küpe yaklaşırken 0,12 m/s, iterken 0,20 m/s, son 0,15 m'de 0,08 m/s.

> Kapalı döngü, robotun iterken konumunu sürekli ölçüp yönünü düzeltmesi demek.
>
> *İngilizcesi: Closed loop means the robot measures its position all the time and corrects its direction while pushing.*


**Derin sorular**

**Görev sırasında hangi node robotu sürüyor?**

> İki aşama. Küpün arkasına gitmek için mission Nav2'ye hedef gönderir, Nav2 sürer. İtmenin kendisinde mission node doğrudan cmd_vel gönderir, çünkü Nav2 küpten kaçardı.
>
> *İngilizcesi: Two phases. To get behind the cube, the mission sends a goal to Nav2, and Nav2 drives. For the push itself, the mission node sends cmd_vel directly, because Nav2 would avoid the cube.*

---

## Slayt 14: Results

- 3 deneme, her küpün teslim zamanı. Ortalama: yeşil 37,2 s, kırmızı 122,2 s, mavi 199,1 s.
- **204,6 ± 4,3 s:** Ortalama ± standart sapma. Denemeler birbirine çok yakın, yani sistem tutarlı.

> Küçük standart sapma, sistemin her denemede aynı şekilde davrandığını gösterir.
>
> *İngilizcesi: The small standard deviation shows that the system behaves the same in every run.*


**Derin sorular**

**Neden yeşil en hızlı?**

> Yeşil hedefine düz bir çizgide gidiyor. Kırmızı ve mavi duvar boşluklarından geçmek için iki ara noktadan itiliyor.

**Süre sınırına ne kadar uzaktasın?**

> 480 saniyenin yaklaşık 205'ini kullanıyor, yarısından az.

**Kaç kere denedin?**

> Kayıtlı ve ölçülmüş 3 tam deneme var, hepsi 3/3. Geliştirme sırasında çok daha fazla denedim.

---

## Slayt 15: Trajectories

- **9,2 cm:** Bir küpün hedef merkezinden en büyük sapması.
- **Sınır 21 cm:** Hedef yarı genişliği 30 cm − küpün yarı genişliği 9 cm = 21 cm. Bundan az sapma = küp tamamen içeride.
- **31 m:** Bir görevde robotun gittiği toplam yol.

> Sınır 21 cm: alanın yarısı 30, eksi küpün yarısı 9.
>
> *İngilizcesi: The limit is 21 centimetres: half of the zone, 30, minus half of the cube, 9.*


**Derin sorular**

**Trajectory nedir?**

> Robotun ve küplerin zaman içinde izlediği yol. Üç denemenin yollarını üst üste çizdim, neredeyse aynılar.

**Bu grafik neyi gösteriyor?**

> Sistemin her seferinde aynı davrandığını. Yani başarı şans değil.

---

## Slayt 16: Problems Solved

1. **/map yok:** slam_toolbox Jazzy'de lifecycle node, etkinleştirilmemişti → mapping launch'a lifecycle manager.
2. **Dönüşlerde odometri kayması:** Silindir tekerlek yere iç kenarından değiyordu → tekerlek çarpışma şekli küre.
3. **Robot öne, iticinin üstüne devriliyordu:** Ağırlık merkezi aksın önündeydi → aksın 6 cm arkasına.
4. **Kırmızı ve mavide pre-push hedefi başarısız:** İtilen küp maskede lethal'dı → cost 251, başarı 1/3'ten 3/3'e.
5. **Hakem teslimi görmüyordu:** Bridge, Pose_V mesajındaki model adlarını siliyordu → hakem pozları doğrudan `gz topic` ile okuyor.
6. **Yeşilde 2,9 m'ye varan aykırı ölçümler:** Alt kenar itilen küple kapalıydı → occlusion ve boyut kontrolü.

> En zoru keepout sorunuydu, çünkü planı engelleyen itilen küpün kendisiydi ve bu kolay fark edilmiyordu.
>
> *İngilizcesi: The hardest one was the keepout problem, because the pushed cube itself was blocking the plan, and that was not obvious.*


**Derin sorular**

**Hakem node'u neden gerekli?**

> Teslimi objektif kontrol etmek için. Görev kodu kendi tahminine güveniyor, hakem ise Gazebo'daki gerçek konuma bakıyor.

**Pose_V sorunu neydi?**

> Bridge, Gazebo'nun tüm model konumlarını içeren Pose_V mesajını TF'ye çevirirken model adlarını siliyordu, hangi konumun hangi küpe ait olduğu bilinmiyordu. Hakem konumları doğrudan gz topic ile okuyor.

**Odometri kayması nasıl fark ettin?**

> Odometriyi Gazebo'daki gerçek konumla karşılaştırdım, dönüşlerde yüzde 14 fark vardı.

---

## Slayt 17: Conclusion

- **Dersler:** Önce simüle edilen fiziği gerçek değerle kontrol et, sonra navigasyonu ayarla. Gerçek robot şeklini (itici dahil) modelle, itilen küpü diğer engellerden farklı ele al. Algılama kendini bilinen geometriyle kontrol etsin.
- **Sınırlar:** İtme noktaları sabit arena için planlı. Küpün dönmesi kontrol edilmiyor. LiDAR küpleri görmüyor, kamera ve maskeye güveniliyor. Sadece simülasyon.

> Küpler başka yerde olsaydı algılama yine çalışırdı, ama itme noktalarının sabit değil hesaplanarak bulunması gerekirdi.
>
> *İngilizcesi: If the cubes were somewhere else, detection would still work, but the push waypoints would need to be computed instead of fixed.*


**Derin sorular**

**Tekrar yapsan neyi farklı yapardın?**

> İtme noktalarını sabit yazmak yerine küplerin ölçülen konumundan hesaplardım. Böylece küpler başka yerde olsa da çalışırdı.

**Gerçek robotta çalışır mı?**

> Yapı aynı kalırdı ama ayar gerekirdi: gerçek sensör gürültüsü, kayma, ışık değişimi. Özellikle renk eşikleri ve odometri gürültü parametreleri.

**Küpün dönmesi neden sorun?**

> Robot küpü iterken küp biraz dönebilir. Küp hedefin içinde kaldığı sürece sorun değil, ama kontrol etmiyorum.

---

## Slayt 18: Thank You

- **Sürümler:** Ubuntu 24.04.5, ROS 2 Jazzy, Gazebo Harmonic 8.15.0, SLAM Toolbox 2.8.5, Nav2 1.3.14.
- GitHub reposu herkese açık.


**Derin sorular**

**Kodu nasıl çalıştırırız?**

> README'de yazıyor: colcon build, sonra navigation.launch.py, ikinci terminalde mission.launch.py.

**Repo neden public?**

> Kodu ve raporu herkesin görebilmesi için. Rapor ve video da teslimde var.

---

## Dosya soruları (hepsi `cse412_ws/src/cube_pusher/`)

- **Inflation, footprint, hız, AMCL, planner, controller, keepout:** `config/nav2_params.yaml` (inflation_radius 0.40)
- **Bridge topic'leri:** `config/bridge.yaml`
- **SLAM:** `config/slam_toolbox.yaml`
- **Robot, sensörler, diff drive plugin:** `urdf/robot.urdf.xacro`
- **Arena:** `worlds/arena.sdf`
- **Harita:** `maps/arena.yaml` + `arena.pgm`
- **İtme hızları, ara noktalar:** `config/mission.yaml`

> Bir parametreyi değiştirdikten sonra colcon ile yeniden derler ve navigation launch dosyasını yeniden başlatırım.
>
> *İngilizcesi: After changing a parameter, I rebuild with colcon and restart the navigation launch file.*
