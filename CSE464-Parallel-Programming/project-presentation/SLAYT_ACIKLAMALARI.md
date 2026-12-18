# CSE464 Slayt Açıklamaları ve Olası Sorular

Her slayt için önce kısa bir açıklama, sonra hocanın sorabileceği sorular var. Cevabın Türkçesi önce, İngilizcesi altında gri olarak.

**Ezber sayılar (4K):** seri 22,13 ms · OpenMP 8 thread dynamic 5,58 ms (3,97×) · MPI 4 proses 8,00 ms (2,77×) · MPI 8 proses 16,74 ms, iletişim 11,93 ms · 42/42 çıktı birebir aynı.

---

## Slayt 1 · Kapak

Proje: 3 aşamalı görüntü işleme hattı (pipeline). Aynı iş üç kez yazıldı: seri C++, OpenMP (paylaşımlı bellek), MPI (dağıtık bellek).

**Proje tek kişilik mi?**

> Grup 13 olarak kayıtlıyım, projeyi ben yaptım.
>
> *I am registered as Group 13 and I did the project myself.*

**Kod nerede, nasıl derleniyor?**

> `serial/`, `openmp/`, `mpi/` klasörlerinde birer `main.cpp` var. Tek bir `CMakeLists.txt` üç programı derliyor: `serial_pipeline`, `openmp_pipeline`, `mpi_pipeline`.
>
> *Each folder has one main.cpp; a single CMakeLists.txt builds all three executables.*

---

## Slayt 2 · Sonuç önce

- **Speedup (hızlanma)** S = T_seri / T_paralel.
- **Bit-identical (birebir aynı):** paralel çıktının her baytı seri çıktıyla aynı.

**Doğruluğu nasıl kontrol ettin?**

> Her paralel çıktıyı seri çıktıyla bayt bayt karşılaştırdım. 2 resim × 21 paralel konfigürasyon = 42 karşılaştırma, hepsi aynı.
>
> *I compared every parallel output byte by byte with the serial one: 42 comparisons, all identical.*

**Float hesapta sıra değişince sonuç farklı olmaz mı? Neden birebir aynı?**

> Bir pikselin hesabı tek bir thread'de, serideki sırayla yapılıyor. Paralellik sadece satırları bölüyor. Max işlemi yuvarlama yapmaz, sıradan bağımsızdır. Kenar sayısı da tam sayı toplamı. Bu yüzden sonuç değişmiyor.
>
> *Each pixel is computed by one worker in the same order as in serial; max is exact and the edge count is an integer sum, so nothing changes.*

**Neden 8'de değil 4'te en iyi MPI?**

> 8 proseste iletişim 12 ms'ye çıkıyor ve 4 proses yavaş çekirdeklere düşüyor. Slayt 18'de anlatıyorum.
>
> *At 8 processes communication grows to 12 ms and four ranks run on slow cores.*

---

## Slayt 3 · Pipeline

- **Aşama 1, Grayscale:** g = (0,299R + 0,587G + 0,114B) / 255. Katsayılar ITU-R BT.601 standardından; insan gözü yeşile en duyarlı. Sonuç 0–1 arası float.
- **Aşama 2, Sobel:** iki 3×3 çekirdek (Kx yatay, Ky dikey türev). Büyüklük m = √(Gx² + Gy²).
- **Aşama 3, Threshold:** m ≥ 0,25 · max(m) ise 255 (kenar), değilse 0.

**Eşik neden 0,25 · max?**

> Sabit bir eşik her resimde çalışmaz; maksimuma göre oransal eşik resmin parlaklığından bağımsız. 0,25 deneyerek seçtim, kenarlar temiz çıkıyor.
>
> *A threshold relative to the maximum works for any brightness; 0.25 gave clean edges.*

**Kenar piksellerinde (resmin en dış satırı/sütunu) ne yapıyorsun?**

> Sobel komşu istediği için en dış çerçeve hesaplanmıyor, 0 yazılıyor.
>
> *The outermost border has no full 3×3 neighbourhood, so it is set to 0.*

**Neden float, neden 0–1?**

> Sobel'de negatif değerler ve karekök var; 8 bit tamsayı taşar. Float hassas ve üç versiyonda aynı.
>
> *Sobel needs negative values and a square root; 8-bit integers would overflow.*

---

## Slayt 4 · Kendi fotoğrafım

4284 × 5712 = 24,5 megapiksel, 4K'nın yaklaşık 3 katı. Metadata (konum vb.) silindi.

**Neden ikinci resim?**

> Sonuçların tek resme bağlı olmadığını ve daha büyük veride de aynı eğilimi gördüğümü göstermek için.
>
> *To show the trends do not depend on one picture and hold for a larger working set.*

**Büyük resimde MPI neden biraz daha verimli?**

> Proses başına daha çok hesap var, iletişim oransal olarak küçülüyor (4 proseste verim 0,72 vs 0,69).
>
> *More computation per process hides the communication better (0.72 vs 0.69).*

---

## Slayt 5 · Neden bu algoritmalar

- **Stencil:** her çıktı pikseli komşu piksellere bakar.
- **Memory-bound (bellek sınırlı):** hız işlemciyle değil bellek bant genişliğiyle sınırlı.
- **Compute-bound (hesap sınırlı):** hız hesapla sınırlı, çekirdek ekleyince hızlanır.
- **Halo satırı:** komşu prosesin sınır satırının kopyası.
- **Reduction:** her worker'ın yerel değerini tek değere indirme (max, toplam).

**Sobel nerede matris çarpımı?**

> Her çıktı pikseli 3×3'lük bir pencerenin çekirdekle eleman eleman çarpılıp toplanması. Piksel başına 18 çarp-topla ve bir karekök; 4K'da yaklaşık 150 milyon işlem.
>
> *Each output pixel is a 3×3 window multiplied element-wise with the kernel and summed: 18 multiply-adds per pixel.*

**Veri boyutları?**

> 4K: 8,3 milyon piksel. Giriş RGB 24,9 MB, float gri ve gradyan dizileri 33,2'şer MB, çıktı 8,3 MB.
>
> *Input 24.9 MB, two float arrays 33.2 MB each, output 8.3 MB.*

---

## Slayt 6 · Veri bağımlılıkları

- **Foster yöntemi:** partitioning (bölme) → communication → agglomeration (birleştirme) → mapping (eşleme).
- En küçük görev = bir piksel. Pikseller ardışık satır bloklarına birleştirildi, her worker'a bir blok.

**Neden satır bloğu, neden sütun ya da 2D blok değil?**

> Resim bellekte satır satır duruyor; satır bloğu ardışık bellek demek, Scatterv ile tek parça gönderilir. Halo da sadece üst ve alt satır. 2D blokta 4 komşu ve sütun kopyalama gerekirdi.
>
> *Images are stored row-major, so row blocks are contiguous and need halos only above and below.*

**Aşamalar arası bağımlılık?**

> Aşama 3, aşama 2'nin global maksimumunu bekliyor. Bu yüzden aralarında senkronizasyon (OpenMP'de bariyer, MPI'da Reduce+Bcast) var.
>
> *Stage 3 needs the global max of stage 2, so a synchronisation point is required.*

---

## Slayt 7 · Bölüm 2

Ara slayt. *"Two parallel versions, same row functions, same output, different memory models."*

**Paylaşımlı bellek ile dağıtık bellek farkı?**

> OpenMP'de thread'ler aynı belleği görür, veri kopyalanmaz. MPI'da her prosesin kendi belleği var, veri mesajla gönderilir.
>
> *OpenMP threads share memory; MPI processes have private memory and exchange messages.*

---

## Slayt 8 · OpenMP

- `#pragma omp parallel for`: döngüyü thread'lere böler.
- `schedule(static)`: satırlar baştan eşit bloklara bölünür.
- `schedule(dynamic, 16)`: 16 satırlık parçalar kuyruktan dağıtılır; işi biten yenisini alır.
- `reduction(max: max_val)`, `reduction(+: edge_count)`: her thread'in özel kopyası, sonda birleştirilir.
- **Implicit barrier:** her `parallel for` sonunda thread'ler birbirini bekler.

**Race condition var mı?**

> Yok. Her thread sadece kendi satırlarına yazıyor; ortak değişkenler (max, sayaç) reduction ile korunuyor.
>
> *No: each thread writes only its own rows and shared values use reductions.*

**Reduction yerine `critical` ya da `atomic` kullansan?**

> Her pikselde kilit olurdu, çok yavaşlardı. Reduction'da her thread kendi kopyasında çalışır, sadece sonda bir kez birleşir.
>
> *Critical/atomic would lock per update; reduction combines once at the end.*

**Neden chunk 16?**

> Sekiz thread'i dengeleyecek kadar küçük (2160 satır → 135 parça), kuyruk maliyeti önemsiz olacak kadar büyük.
>
> *Small enough to balance (135 chunks), large enough that queue overhead is negligible.*

**False sharing olur mu?**

> Neredeyse yok. 16 satır yaklaşık 245 kB, thread'ler sadece parça sınırlarında yan yana; bu ihmal edilebilir.
>
> *Chunks are about 245 kB, so cache lines are shared only at chunk borders.*

**Thread sayısını nasıl veriyorsun?**

> Komut satırından: `openmp_pipeline <resim> <thread> <static|dynamic>`. İçeride `omp_set_num_threads()`.
>
> *From the command line, applied with omp_set_num_threads().*

**Süreyi nasıl ölçtün?**

> `omp_get_wtime()` ile; 1 ısınma + 5 ölçülen tekrarın ortalaması.
>
> *With omp_get_wtime(): one warm-up and the mean of five timed iterations.*

---

## Slayt 9 · MPI

- **Scatterv / Gatherv:** "v" = her prosese farklı boyutta parça gönderilebilir (satır sayısı p'ye bölünmeyebilir).
- **Send / Recv:** bloklayan noktadan noktaya mesaj; halo değişimi.
- **Reduce + Bcast:** local max → root'ta global max → herkese yayın.
- Proses k'nın satırları: k·H/p ile (k+1)·H/p arası.

**Deadlock nasıl önledin?**

> Değişim iki fazda: önce 0–1 ve 2–3 çiftleri, sonra 1–2. Her çiftte küçük rank önce gönderir, büyük rank önce alır. Böylece iki proses aynı anda göndermeye çalışıp beklemez.
>
> *Two phases of pairs; in each pair the lower rank sends first and the higher receives first.*

**Neden `MPI_Sendrecv` ya da `MPI_Allreduce` kullanmadın?**

> İkisi de olurdu. Ödev Send/Recv ve Bcast/Reduce kullanımını istediği için onları açıkça kullandım; Reduce+Bcast, Allreduce ile aynı sonucu verir.
>
> *Both would work; I used Send/Recv and Reduce+Bcast because the brief asks for them.*

**Halo neden tek satır?**

> Sobel 3×3; bir piksel için sadece bir üst ve bir alt satır gerekiyor. 4K'da bir satır 3840 float = 15 kB.
>
> *A 3×3 stencil needs one row above and below: 15 kB per border.*

**Neden halo değişimi grayscale'den sonra, öncesinde değil?**

> Sobel gri görüntüyü okuyor; komşunun gri satırı lazım. RGB yerine gri satır göndermek de daha az veri.
>
> *Sobel reads the grey image, and a grey row is smaller than an RGB row.*

**MPI'da zaman nasıl ölçüldü?**

> Her tekrar öncesi `MPI_Barrier`, sonra `MPI_Wtime`. Sonunda prosesler arası maksimum alındı (en yavaş rank belirler).
>
> *Barrier before each run, MPI_Wtime, and the maximum over ranks.*

**p satır sayısını bölmezse?**

> k·H/p formülü kalanı dağıtır, bloklar en fazla 1 satır farklı olur; Scatterv bu yüzden.
>
> *The k·H/p split differs by at most one row; that is why Scatterv is used.*

---

## Slayt 10 · Bölüm 3

Ara slayt. p = 1, 2, 4, 8 için süre, speedup, verim.

---

## Slayt 11 · Test ortamı

- Apple M2: 4 performance (3,5 GHz) + 4 efficiency (2,4 GHz) çekirdek. **SMT yok** (çekirdek başına tek thread).
- Clang `-O3`, libomp, Open MPI 5.0.11, OpenCV sadece okuma/yazma.
- Her konfigürasyon 10 kez, karışık sırayla; **medyan** raporlandı.

**Ödev Windows/MinGW/MS-MPI diyor, neden Mac?**

> Elimdeki bilgisayar Mac. Kod standart C++, OpenMP ve MPI kullanıyor, CMake şablona uyuyor; Windows'ta aynı şekilde derlenir, sadece `mpirun` yerine `mpiexec`.
>
> *My machine is a Mac; the code is standard and builds the same on Windows with mpiexec.*

**Neden medyan, neden ortalama değil?**

> Arka planda bir şey çalışınca tek tük yavaş ölçüm oluyor; medyan bunlardan etkilenmez.
>
> *The median is robust to occasional slow runs caused by background activity.*

**Neden karışık sırayla çalıştırdın?**

> Isınma ya da arka plan değişimi gibi yavaş kaymalar tüm konfigürasyonları eşit etkilesin diye.
>
> *So slow drifts like heat affect all configurations equally.*

**Neden resim okuma/yazma ölçülmedi?**

> Disk işlemi paralel algoritmanın parçası değil; ödev aşamaların süresini istiyor.
>
> *Disk I/O is not part of the parallel algorithm.*

**OpenCV'nin kendi Sobel'ini neden kullanmadın?**

> Şablon elle yazılmış döngüler istiyor; OpenCV sadece `imread`, `imwrite` ve `cv::Mat` için.
>
> *The template asks for hand-written loops; OpenCV is used for I/O only.*

**`--oversubscribe` ne?**

> Open MPI'ın boş slot saydığından fazla proses başlatmaya izin verir. 8 proses 8 çekirdekte; çekirdek aşırı yüklenmedi.
>
> *It lets Open MPI start more processes than detected slots; 8 processes on 8 cores.*

---

## Slayt 12 · Tablolar

- Buradaki speedup = T₁ / Tₚ (aynı programın 1 worker'lı haline göre), şablondaki gibi.
- Seriye göre en iyiler: 3,97× (OpenMP dynamic 8), 2,77× (MPI 4).

**1 thread OpenMP neden seriden %2 hızlı (21,69 vs 22,13)? Süper-lineer mi?**

> Hayır. Seri program aşama 2'den önce tüm gradyan dizisini sıfırlıyor (`mag.setTo(0)`), OpenMP sadece kenar piksellerine sıfır yazıyor. Seri biraz fazla bellek işi yapıyor.
>
> *No: the serial program clears the whole gradient buffer, OpenMP only writes the borders.*

**MPI p=1 neden seriden yavaş?**

> Tek proseste bile Scatterv ve Gatherv resmi kopyalıyor (yaklaşık 0,94 ms).
>
> *Even with one process, scatter and gather copy the image (about 0.94 ms).*

**Static 8 thread neden 4 thread'le aynı (6,15 vs 6,17)?**

> Static her thread'e eşit pay veriyor; hızlı çekirdekler bitirip yavaş çekirdekleri bekliyor. Toplam süreyi en yavaş thread belirliyor.
>
> *Static gives equal shares; the slow efficiency cores set the total time.*

---

## Slayt 13 · Seri vs OpenMP vs MPI grafiği

**4 worker'da OpenMP ile MPI arasındaki fark nereden?**

> Yaklaşık 1,9 ms fark var; MPI'ın iletişim süresi 2,07 ms. Yani fark neredeyse tamamen iletişim.
>
> *The 1.9 ms gap is about MPI's 2.1 ms of communication.*

---

## Slayt 14 · Speedup ve verim

- **Efficiency (verim)** E = S / p. 1 = mükemmel.
- 4 → 8: OpenMP verimi yarıya (0,90 → 0,45–0,50), MPI dörtte bire (0,69 → 0,17).

**Verim neden 4'ten sonra düşüyor?**

> İlk 4 worker performance çekirdeklere yerleşiyor. 5–8. worker'lar efficiency çekirdeklerde; saat hızı düşük, işlem hattı dar. Yani 8 worker, 8 hızlı çekirdek değil. Bellek bant genişliği de zaten 4 çekirdekle dolu.
>
> *Workers 5–8 run on slower efficiency cores, and memory bandwidth is already shared.*

**Hangi worker'ın hangi çekirdeğe gittiğini kontrol ettin mi?**

> Hayır, thread/proses bağlama (binding) yapmadım; yerleştirmeyi işletim sistemi yapıyor. macOS 4 ve altı işi performance çekirdeklere koyuyor.
>
> *No binding was set; macOS schedules up to four busy threads on the performance cores.*

---

## Slayt 15 · Bölüm 4

Ara slayt: aşamalar, schedule, iletişim, ölçeklenebilirlik.

---

## Slayt 16 · Hangi aşama daha çok hızlandı

| Aşama | 4 thread | 8 thread |
|---|---|---|
| Grayscale | 2,56 | 1,99 |
| Sobel | 3,84 | 4,56 |
| Threshold | 3,42 | 3,76 |

(OpenMP dynamic, seriye göre.)

- **Arithmetic intensity:** taşınan bayt başına yapılan işlem.

**Sobel neden en iyi ölçekleniyor?**

> Piksel başına 18 çarp-topla ve karekök, komşu satırlar zaten cache'te. Hesap sınırlı, çekirdek eklenince hızlanıyor.
>
> *Sobel is compute-bound and its neighbour rows are already in cache.*

**Grayscale 8 thread'de neden 4'ten yavaş?**

> 3 çarpma için 7 bayt taşıyor (3 okuma + 4 yazma). Bellek sınırlı; 4 çekirdek bant genişliğini dolduruyor, fazla thread sadece bekleme ve yavaş çekirdek ekliyor.
>
> *It moves 7 bytes for 3 multiplications; four cores already saturate the bandwidth.*

---

## Slayt 17 · Schedule türleri

- 8 thread: dynamic static'ten %9 hızlı (4K: 5,58 vs 6,15 ms), fotoğrafta %10 (16,79 vs 18,71 ms).
- 1–4 thread'de eşit.
- **Load imbalance (yük dengesizliği):** bazı thread'ler erken bitip bekliyor.

**Veri dengeli; dengesizlik nereden geliyor?**

> Veriden değil donanımdan. Her satırın maliyeti aynı ama çekirdeklerin hızı farklı. Static'te hızlı thread'ler bariyerde yavaşları bekliyor.
>
> *From the hardware: equal rows, unequal cores.*

**`guided` denedin mi?**

> Hayır, ödev static ve dynamic karşılaştırmasını istiyor. Guided da büyükten küçüğe parçalarla benzer şekilde dengelerdi.
>
> *No; the brief asks for static vs dynamic. Guided would also balance.*

**Dynamic'in maliyeti?**

> Her parça için kuyruktan senkronize alma. 135 parçada önemsiz; 1–4 thread'de static ile eşit çıkması bunu gösteriyor.
>
> *A synchronised queue access per chunk; negligible with 135 chunks.*

---

## Slayt 18 · MPI iletişim maliyeti

İletişim: p=1 0,94 ms → p=4 2,07 ms → p=8 11,93 ms (çalışma süresinin %71'i).

**İletişim neden p ile artıyor?**

> 1) Scatterv ve Gatherv her zaman tüm resmi (yaklaşık 33 MB) root üzerinden taşıyor; root darboğaz. 2) Bloklayan çağrılar beklemeyi de ölçüyor: 8 proseste 4'ü yavaş çekirdekte, hızlılar Reduce ve Gatherv'de onları bekliyor. 3) MPI blokları sabit, dynamic gibi yeniden dengelenemiyor.
>
> *Root bottleneck, waiting for slow ranks inside blocking calls, and fixed blocks that cannot rebalance.*

**Halo değişimi ne kadar tutuyor?**

> Çok az; sınır başına 15 kB. Asıl maliyet scatter/gather ve bekleme.
>
> *Negligible, 15 kB per border.*

**Nasıl düzeltirdin?**

> Non-blocking `MPI_Isend/Irecv` ile halo'yu iç satırların hesabıyla örtüştürmek; tek makinede OpenMP kullanmak; kümede hibrit MPI + OpenMP.
>
> *Non-blocking halo exchange, and hybrid MPI + OpenMP on a cluster.*

---

## Slayt 19 · Ölçeklenebilirlik

- **Amdahl yasası:** S(p) = 1 / (f + (1−f)/p), f = seri kısım. p sonsuza giderse S ≤ 1/f.
- **Karp–Flatt:** e = (1/S − 1/p) / (1 − 1/p). Ölçülen speedup'tan "deneysel seri kesir".
- **Strong scaling:** boyut sabit, worker artıyor (bu çalışma). **Weak scaling / Gustafson:** worker ile boyut birlikte büyüyor.

**Amdahl'a göre 8 çekirdekte ne beklerdin?**

> f ≈ 0,01 ile S = 1 / (0,01 + 0,99/8) ≈ 7,5. Biz yaklaşık 4 ölçtük.
>
> *With f ≈ 0.01, Amdahl gives about 7.5 on eight identical cores; we measured about 4.*

**Karp–Flatt'ın artması ne demek?**

> Gerçek seri kod olsaydı e sabit kalırdı. Artıyorsa kayıp worker sayısıyla büyüyen ek yük: bant genişliği, yavaş çekirdekler, MPI'da iletişim.
>
> *A rising e means overhead that grows with p, not serial code.*

**Kodda seri kısım ne?**

> Çok az: OpenMP'de paralel bölge başlatma ve bariyerler, MPI'da root'taki dağıtım/toplama.
>
> *Very little: region start-up and barriers, and root work in MPI.*

---

## Slayt 20 · Sonuç

**Projeden çıkan tek cümle?**

> Tek makinede OpenMP daha iyi çünkü kopya yok; ama ölçeklenmeyi algoritmanın türü (hesap mı bellek mi) ve donanım (farklı çekirdekler) belirliyor.
>
> *On one machine OpenMP wins because it avoids copies; scaling depends on the stage type and the hardware.*

**MPI ne zaman daha iyi olurdu?**

> Birden çok bilgisayarlık kümede; OpenMP tek makinenin belleğiyle sınırlı.
>
> *On a multi-node cluster, where OpenMP cannot reach.*

**Aşama 1 ve 2'yi birleştirmek (fusion) neyi kazandırır?**

> Gri diziyi belleğe yazıp tekrar okumak gerekmez; bellek trafiği azalır, bellek sınırlı aşama hızlanır.
>
> *The grey array is not written and re-read, so memory traffic drops.*

---

## Slayt 21 · Teşekkürler

Canlı çalıştırma isterse SUNUM_SCRIPT'in sonundaki üç komut.

**Programın çıktısında ne var?**

> Her aşamanın süresi, toplam süre (5 tekrarın ortalaması), MPI'da ayrıca iletişim süresi, maksimum gradyan ve kenar piksel sayısı.
>
> *Stage times, total time over five runs, and for MPI the communication time.*
