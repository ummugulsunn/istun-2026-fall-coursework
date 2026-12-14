#let D = json("../results/summary.json")
#let ser = D.serial
#let T = ("1", "2", "4", "8", "16")
#let f3(x) = str(calc.round(x, digits: 3))
#let f2(x) = { let s = str(calc.round(x, digits: 2)); if not s.contains(".") { s + ".00" } else if s.split(".").at(1).len() == 1 { s + "0" } else { s } }
#let ms(x) = { let s = str(calc.round(x, digits: 3)); let p = s.split("."); if p.len() == 1 { s + ".000" } else { s + "0" * (3 - p.at(1).len()) } }

#set document(title: "Parallel Matrix-Vector Multiplication with OpenMP", author: "Ümmügülsün Türkmen")
#set page(paper: "a4", margin: (x: 2.3cm, y: 2.2cm), numbering: "1",
  header: context { if counter(page).get().first() > 1 [#set text(8.5pt, fill: rgb("#586378")); CSE464 Parallel Programming · Assignment 3 #h(1fr) Ümmügülsün Türkmen] })
#set text(font: ("Helvetica Neue", "Arial"), size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.62em)
#set heading(numbering: "1.1")
#show list: set par(justify: false)
#show table: set par(justify: false)
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.8em, text(13pt, fill: rgb("#13233F"), it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.6em, text(11pt, fill: rgb("#13233F"), it))
#show raw: set text(font: ("Menlo", "Courier New"), size: 9pt)
#show figure.caption: set text(9pt)
#set table(stroke: (x, y) => (top: if y <= 1 { 0.8pt } else { 0.3pt + rgb("#D2D9E3") }, bottom: 0.8pt * if y == 0 { 0 } else { 0 }), inset: (x: 7pt, y: 5pt))

#align(center)[
  #v(0.3cm)
  #text(9pt, fill: rgb("#B5521A"), tracking: 1.5pt)[CSE464 PARALLEL PROGRAMMING · ASSIGNMENT 3]
  #v(0.15cm)
  #text(19pt, weight: "bold", fill: rgb("#13233F"))[Parallel Matrix–Vector Multiplication with OpenMP]
  #v(0.1cm)
  #text(10.5pt)[Ümmügülsün Türkmen · 230611056 · Istanbul Health and Technology University]
  #v(0.1cm)
  #text(9.5pt, fill: rgb("#586378"))[Instructor: Asst. Prof. Dr. Mustafa Kemal Pektürk · Fall 2026]
]
#v(0.3cm)

= Problem and implementation

The program computes $y = A x$, where $A$ is an $M times N$ matrix, $x$ an $N$-vector and $y$ an $M$-vector:
$ y_i = sum_(j=0)^(N-1) A_(i j) x_j, quad i = 0, dots, M-1. $
The source file `Ummugulsun_Turkmen_OpenMP.cpp` follows the steps of the assignment:

- *Input.* The number of threads is the first command-line argument (`openmp_multiplication.exe N`). The program then asks for $M$ and $N$ and rejects values below 3000. All measurements in this report use $M = N = 3000$.
- *Data.* $A$ and $x$ are filled with random integers between 0 and 9 (`std::mt19937`, `uniform_int_distribution(0, 9)`). A fixed seed gives every run the same data, so the timings are comparable. $A$ is stored row by row in one contiguous array, so the inner loop reads memory sequentially.
- *Serial version.* Two nested loops: for every row $i$, the dot product of row $i$ with $x$.
- *Parallel versions.* The same loop with `#pragma omp parallel for` on the outer loop, in four variants: no schedule clause (basic parallelization), `schedule(static)`, `schedule(dynamic, 4)` and `schedule(guided)`. Each row $y_i$ is computed by exactly one thread and the accumulator `sum` is declared inside the loop, so it is private. Threads never write the same element, so no critical section or reduction is needed.
- *Timing.* `omp_get_wtime()` around the multiplication only (not the data generation). Each version runs once as a warm-up and then 7 times; the program prints the median. The whole program was run 5 times for every thread count, and the tables use the median of those 5 runs.
- *Correctness.* Every parallel result is compared element by element with the serial result. Because the values are small integers, all sums are exact in `double`, so the results must be identical, and they were in every run ("Correct: yes" in the outputs in the appendix).

= Experimental environment

#table(columns: (3.2cm, 1fr), stroke: none, inset: (x: 0pt, y: 3pt),
  [*CPU*], [Apple M2: 4 performance cores (3.5 GHz) + 4 efficiency cores (2.4 GHz), 8 hardware threads, no SMT],
  [*Memory*], [16 GB LPDDR5 (about 100 GB/s), macOS 27.0.1],
  [*Compiler*], [Apple clang 21, `-O2 -fopenmp` (LLVM OpenMP runtime libomp 23)],
  [*Problem size*], [$M = N = 3000$: $9 dot 10^6$ multiply–adds, matrix 72 MB in `double`],
)

The assignment asks for a Windows executable (`.\openmp_multiplication.exe N`). The code uses only standard C++ and OpenMP, so on Windows/MinGW64 it builds with `g++ -O2 -fopenmp Ummugulsun_Turkmen_OpenMP.cpp -o openmp_multiplication.exe`. The measurements were made on the macOS machine above.

The machine has 8 cores, so 16 threads means two threads per core. This run is included because the assignment lists it, but it cannot be faster than the hardware allows (Section 4.3).

= Results

== Execution time

#figure(
  table(columns: 5, align: (center, right, right, right, right),
    table.header([*Threads*], [*basic*], [*static*], [*dynamic, 4*], [*guided*]),
    ..T.map(t => { let r = D.rows.at(t); (t, ms(r.basic), ms(r.static), ms(r.dynamic), ms(r.guided)) }).flatten()
  ),
  caption: [Execution time in milliseconds, $M = N = 3000$, median of 5 program runs (each the median of 7 repetitions). "basic" is `#pragma omp parallel for` without a schedule clause. Serial time: #ms(ser) ms.]
) <tab:time>

#figure(image("fig_time.png", width: 92%), caption: [Execution time for every schedule and thread count. The dashed line is the serial program.]) <fig:time>

== Speedup

The speedup is $S = T_"serial" slash T_"parallel"$ with $T_"serial" = #ms(ser)$ ms. The efficiency $E = S slash p$ shows how much of each thread's capacity is used.

#figure(
  table(columns: 9, align: (center, right, right, right, right, right, right, right, right),
    table.header([], table.cell(colspan: 4)[*Speedup $S$*], table.cell(colspan: 4)[*Efficiency $E = S slash p$*]),
    [*Threads*], [*basic*], [*static*], [*dyn., 4*], [*guided*], [*basic*], [*static*], [*dyn., 4*], [*guided*],
    ..T.map(t => { let r = D.rows.at(t); let p = int(t);
      (t, ..("basic", "static", "dynamic", "guided").map(k => f2(ser / r.at(k))),
          ..("basic", "static", "dynamic", "guided").map(k => f2(ser / r.at(k) / p))) }).flatten()
  ),
  caption: [Speedup against the serial program and efficiency for every schedule and thread count.]
) <tab:speedup>

#figure(image("fig_speedup.png", width: 92%), caption: [Speedup against the serial program. Orange area: threads 5–8 run on the slower efficiency cores. Grey area: more threads than cores.]) <fig:speedup>

= Discussion

== Up to 4 threads: almost linear
With 2 threads all versions reach a speedup of 1.89 and with 4 threads about 3.6 (efficiency 0.90–0.95). The schedules make no difference here, because every row has the same cost ($N$ multiply–adds) and the four threads run on four identical performance cores. A static split into equal blocks is then already perfectly balanced, and dynamic and guided only add the small cost of taking chunks from a queue, which is not measurable at this size. The remaining 10 % loss comes from starting and joining the threads (about a few microseconds per parallel region) and from the memory system (Section 4.4).

== 8 threads: dynamic and guided win
At 8 threads the schedules separate clearly: dynamic (5.94) and guided (5.85) are about 30 % faster than static (4.47) and the basic version (4.82). The reason is the hardware. The M2 has 4 fast and 4 slow cores, so with 8 threads half of them run on efficiency cores. `schedule(static)` gives every thread the same number of rows (375), so the fast threads finish early and wait at the implicit barrier at the end of the loop until the slow threads are done. The total time is set by the slowest thread. With `dynamic, 4` and `guided`, a thread that finishes takes the next chunk from the queue, so the fast cores simply compute more rows and nobody waits. Guided uses fewer, larger chunks at the start and small ones at the end, which gives the same balance with fewer queue accesses; here both are equally good.

The basic version without a schedule clause behaves like `static`: in the LLVM OpenMP runtime the default schedule is static, and the two lines in @fig:speedup lie close together. The small difference between them is measurement noise, since a whole run takes only about 1.5 ms (single runs, such as the screenshots in the appendix, differ from the median by a few tenths of a millisecond).

== 16 threads: no further gain
With 16 threads there are two threads per core. The speedup stays at the 8-thread level (5.7–5.8 for dynamic and guided) or changes only slightly. More threads cannot add computing power; they only add scheduling and switching cost. Static improves a little (4.47 → 5.12) because with 16 smaller blocks the operating system can move threads between cores and partly hide the speed difference between the core types.

== Memory bandwidth
Matrix–vector multiplication does very little work per byte: each element of $A$ is loaded once from memory (8 bytes) and used for only one multiply–add. The 72 MB matrix does not fit in any cache, so every run streams it from main memory. The serial version reads $72 "MB" slash 7.45 "ms" approx 9.7$ GB/s, while dynamic with 8 threads reaches $72 "MB" slash 1.26 "ms" approx 57$ GB/s, more than half of the theoretical 100 GB/s of the M2. With more threads the program would soon be limited by memory bandwidth rather than by the number of cores, which is another reason why the speedup grows more slowly after 4 threads. Storing the values as `float` or `int8` instead of `double` would reduce the data to move and would make every version faster.

= Conclusion

The outer loop of matrix–vector multiplication can be parallelized with a single `#pragma omp parallel for`, because every row is independent. On the 4 identical performance cores all schedules scale almost linearly (3.6× with 4 threads). With 8 threads on a processor with two kinds of cores, the dynamic schedules matter: `dynamic, 4` and `guided` reach about 5.9×, while static stays at 4.5× because the fast threads wait for the slow ones. 16 threads bring no further improvement on an 8-core machine. For uniform loops on identical cores static is the best default; on heterogeneous cores dynamic or guided scheduling is the better choice.

#pagebreak()
= Appendix: program outputs

Terminal screenshots of the program run with 1, 2, 4, 8 and 16 threads ($M = N = 3000$). Every output is a single run; the tables above use the median of 5 such runs.

#grid(columns: 2, gutter: 10pt,
  figure(image("real/out_t1.png", width: 100%), caption: [1 thread]),
  figure(image("real/out_t2.png", width: 100%), caption: [2 threads]),
  figure(image("real/out_t4.png", width: 100%), caption: [4 threads]),
  figure(image("real/out_t8.png", width: 100%), caption: [8 threads]),
  figure(image("real/out_t16.png", width: 100%), caption: [16 threads]),
)
