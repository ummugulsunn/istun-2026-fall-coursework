# CSE464 Sunum Scripti (İngilizce)

Slayt linki: claude.ai/artifact/Pp4hikDxNBna2b5pRujBRR (tam ekran: sağ üstteki oynat tuşu). Süre: yaklaşık 10–12 dk. Kalın sayıları vurgula.

---

## 1 · Kapak

> Hello, I am Ümmügülsün Türkmen, Group 13. My project is a three-stage image processing pipeline: grayscale, Sobel edge detection and thresholding. I implemented it three times: a serial C++ baseline, a shared-memory OpenMP version and a distributed-memory MPI version, and I measured how well each one scales. The image on the right is the real output of my pipeline.

## 2 · Result first

> Let me start with the result. On the 4K image the serial program takes **22.13 milliseconds**. OpenMP with eight threads and dynamic scheduling brings this down to **5.58 milliseconds**, a speedup of **3.97**. The best MPI result is four processes, **2.77**. I compared every parallel output byte by byte with the serial output, 42 comparisons, and all of them are identical. I used two inputs: the 4K image the assignment requires and a 24.5 megapixel photo.

## 3 · The pipeline

> The pipeline has three stages, one algorithm each. Stage one converts RGB to grey with the weights 0.299, 0.587 and 0.114. Stage two is the core: Sobel convolves the grey image with two 3 by 3 kernels and computes the gradient magnitude and its maximum. Stage three marks a pixel as an edge if its gradient is at least a quarter of the maximum.

## 4 · My own photo

> As a second input I used a photo I took myself, 24.5 megapixels, about three times the data of the 4K image. Serial needs 65 milliseconds, OpenMP reaches **3.89×**, MPI **2.86×**. The trends are the same as on 4K, and all outputs are again identical, so the conclusions do not depend on one picture.

## 5 · Why these algorithms

> Sobel is the matrix multiplication part of the assignment: each output pixel is a 3 by 3 window multiplied element-wise with a kernel and summed, 18 multiply-adds and a square root per pixel. Each stage tests a different parallel pattern: grayscale is pointwise and memory-bound, Sobel needs neighbour rows, so MPI needs a halo exchange, and the threshold needs the global maximum, so it needs a reduction.

## 6 · Data dependencies

> Before parallelising I looked at the dependencies. Stages one and three are pointwise. Stage two is a stencil: it needs the row above and below, so each block needs one extra halo row on each side. And there are two global values: the maximum gradient and the edge count. Following Foster's method, I grouped pixels into contiguous row blocks, one block per worker, so only block borders and two numbers must be communicated.

## 7 · Part 2: How the work is split

> Next, the two parallel versions. Same row functions, same output, different memory models.

## 8 · OpenMP version

> The OpenMP version uses three techniques. First, parallel for on the row loop of every stage; each thread writes only its own rows, so there is no race condition. Second, the schedule: static splits the rows into equal blocks in advance, dynamic with chunk size 16 hands out chunks from a queue. I choose the schedule on the command line, so I compare both with the same binary. Third, reductions: max for the gradient maximum and plus for the edge count. The implicit barrier after each loop makes stage three wait until the maximum is final.

## 9 · MPI version

> In MPI each process owns a block of rows; with four processes on 4K that is 540 rows each. One iteration has six steps. The root sends the RGB rows with **Scatterv**. Each process does grayscale. Neighbours swap one border row with **Send and Recv**; to avoid deadlock the lower rank sends first. Then Sobel runs locally, **Reduce plus Bcast** gives everyone the global maximum, and finally **Reduce** sums the edge count and **Gatherv** collects the result on the root.

## 10 · Part 3: What we measured

> Now the measurements: time, speedup and efficiency for one, two, four and eight workers.

## 11 · Environment

> Everything ran on an Apple M2. This matters: it has **four fast performance cores and four slower efficiency cores**. I compiled with Clang at O3, libomp and Open MPI. The code is standard C++, OpenMP and MPI, so it builds the same way on Windows with MS-MPI. OpenCV is only used to load and save images. Each configuration ran ten times and I report the median; loading and saving are not timed.

## 12 · Results tables

> These are the tables in the assignment format. Speedup here is relative to the same program with one worker. Up to four workers both OpenMP schedules scale almost the same, about 3.5. At eight threads static stays at 3.53 while dynamic reaches **3.87**. MPI reaches **2.86** at four processes and then drops to **1.37** at eight.

## 13 · Serial vs OpenMP vs MPI

> This chart compares the three versions; the dashed line is serial. With one worker MPI is about three percent slower than serial because scatter and gather still copy the image. At four workers the gap between OpenMP and MPI is about two milliseconds, which is MPI's communication time. At eight workers OpenMP dynamic is the fastest run, while MPI gets slower.

## 14 · Speedup and efficiency

> Up to four workers OpenMP stays close to ideal, efficiency 0.99 and 0.90. From four to eight workers, OpenMP efficiency halves and MPI falls to about a quarter. The reason is the hardware: workers five to eight run on the efficiency cores, which are slower. So eight workers on this machine are not worth eight fast cores.

## 15 · Part 4: Why it scales this way

> Now the evaluation: stages, scheduling, communication and scalability.

## 16 · Which stage scales best

> Sobel scales best: **3.84** with four threads and **4.56** with eight. Grayscale gets only **2.56** with four. The reason is arithmetic intensity: Sobel does a lot of computation per byte, so it is compute-bound and scales with cores. Grayscale moves seven bytes for three multiplications, so it is memory-bound, and four cores already use all the memory bandwidth. Thresholding is in between.

## 17 · Schedule types

> With up to four threads static and dynamic are equal. At eight threads dynamic is **9 % faster** on 4K and **10 %** on the photo. Static gives each thread exactly one eighth of the rows, so the fast threads finish early and wait at the barrier for the slow ones. Dynamic lets fast cores take more chunks. Lesson: static is fine on identical cores, but on mixed cores dynamic is needed.

## 18 · MPI communication cost

> I timed each MPI communication step separately. Communication grows from **0.94 ms** with one process to **2.07** with four and almost **12 ms** with eight. Three reasons: scatter and gather always move the whole image through the root; blocking calls also count the waiting for slow ranks on efficiency cores; and MPI blocks are fixed, so it cannot rebalance like dynamic scheduling. The halo exchange itself is tiny, 15 kilobytes.

## 19 · Scalability analysis

> To find what limits the speedup I used the Karp–Flatt metric, the experimentally determined serial fraction. For OpenMP it is about one percent at two threads; with that, Amdahl's law would allow about seven times on eight identical cores, but we measured four. And the value grows with p. A real serial part would stay constant, so the limit is **overhead that grows with workers**: memory bandwidth, slow cores and, for MPI, communication.

## 20 · Conclusion

> To conclude: data parallelism suits images, and OpenMP keeps 90 % efficiency up to four workers. Compute-bound Sobel scales, memory-bound grayscale does not. On mixed cores dynamic scheduling is needed. On one machine MPI is behind OpenMP because it pays for copies OpenMP never makes. Next steps would be a non-blocking halo exchange, fusing stages one and two, and a hybrid MPI plus OpenMP version for real clusters.

## 21 · Thank you

> Thank you for listening. I am happy to take questions.

---

## Canlı çalıştırma istenirse (Mac Terminal)

```
cd ~/Desktop/CSE464_Project/group_XX
./build/serial_pipeline images/input_4k.jpg
./build/openmp_pipeline images/input_4k.jpg 8 dynamic
mpirun --oversubscribe -n 4 build/mpi_pipeline images/input_4k.jpg
```

Söylenecek: *"Each program prints the time of every stage and the total, averaged over five runs."* Sayılar slayttakinden biraz farklı çıkabilir (tek çalıştırma; slaytlar 10 çalıştırmanın medyanı).
