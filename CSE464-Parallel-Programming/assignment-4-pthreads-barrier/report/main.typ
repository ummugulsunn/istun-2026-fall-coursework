// Compile from the assignment folder:
//   typst compile --root . report/main.typ Ummugulsun_Turkmen_Pthreads.pdf
#let D = json("../results/summary.json")
#let S = D.summary
#let T = D.T.map(str)
#let fix1(x) = { let s = str(calc.round(x, digits: 1)); if not s.contains(".") { s + ".0" } else { s } }
#let fix2(x) = { let n = int(calc.round(x * 100)); str(calc.quo(n, 100)) + "." + if calc.rem(n, 100) < 10 { "0" } + str(calc.rem(n, 100)) }
#let ms(x) = fix1(x * 1000)
#let B(t, k) = ms(S.busy.at(t).at(k))
#let C(t, k) = ms(S.cond.at(t).at(k))

#set document(title: "Barrier Implementation with Pthreads", author: "Ümmügülsün Türkmen")
#set page(paper: "a4", margin: (x: 2.3cm, top: 2.2cm, bottom: 2cm), numbering: "1")
#set text(font: "New Computer Modern", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.6em, spacing: 0.6em, first-line-indent: 1.2em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.75em, text(12.5pt, it))
#show heading.where(level: 2): it => block(above: 1.15em, below: 0.65em, text(11pt, it))
#show raw: set text(font: "DejaVu Sans Mono", size: 8.5pt)
#show raw.where(block: true): set par(justify: false, leading: 0.5em)
#show figure: set block(above: 1.2em, below: 1.2em)
#show figure.caption: set text(9.3pt)
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: raw): it => block(above: 1.1em, below: 1.1em, breakable: false, width: 100%, {
  align(center, it.caption); v(0.35em, weak: true)
  block(width: 100%, stroke: (y: 0.5pt), inset: (x: 4pt, y: 6pt), align(left, it.body)) })
#show table: set par(justify: false, first-line-indent: 0pt)
#let shot(n) = box(stroke: 0.5pt + luma(150), inset: 2pt, image("real/" + n + "_crop.png", width: 78%))
#let top = table.hline(stroke: 0.8pt)
#let mid = table.hline(stroke: 0.4pt)

#align(center)[
  #text(16pt, weight: "bold")[Barrier Implementation with Pthreads]
  #v(0.3em)
  Ümmügülsün Türkmen, 230611056 \
  CSE464 Parallel Programming, Assignment 4 \
  Istanbul Health and Technology University, December 2026 \
  Instructor: Asst. Prof. Dr. Mustafa Kemal Pektürk
]
#v(0.5em)
#pad(x: 1cm, text(9.8pt)[
  #set par(first-line-indent: 0pt)
  *Summary.* A two-phase parallel computation on $10^8$ integers was synchronised with two barriers: one based on busy-waiting with a mutex, and one based on a condition variable. Both gave the correct result in every run. Up to 8 threads, which is the number of cores, they were equally fast. With 64 threads the busy-wait version was #fix1(S.busy.at("64").wall / S.cond.at("64").wall) times slower and used #fix1(S.busy.at("64").cpu / S.cond.at("64").cpu) times more CPU time.
])

= Introduction
A barrier is a point in a parallel program that no thread may pass until all threads have reached it. In this assignment, $N$ threads work on a global integer array `A` with $n = 10^8$ elements. In Phase 1, each thread replaces the elements of its own block with their squares. In Phase 2, each thread sums its block, and the partial sums are added to a global total. A barrier between the two phases makes sure that Phase 2 starts only after Phase 1 has finished in all threads.

The barrier was implemented in two ways. `Ummugulsun_Turkmen_Pthreads_1.cpp` uses busy-waiting with a mutex, and `Ummugulsun_Turkmen_Pthreads_2.cpp` uses a condition variable. Everything else that affects the computation is the same in both programs, so a difference in performance comes from the barrier.

= Implementation
== Common structure
*Work distribution.* Each thread receives one contiguous block of about $n\/N$ elements. If $n$ is not divisible by $N$, the first $n mod N$ threads take one extra element.

*Data.* The array is filled with pseudo-random values from 0 to 99 with a fixed seed, so every run uses the same data. The largest square, 9801, fits in an `int`. The total is about $3.3 dot 10^11$, so the sums are stored as `long long`.

*Global sum.* Each thread first adds its elements to a local variable and then locks a mutex once to add this value to the global sum. This needs only one short critical section per thread.

*Verification.* The expected total is computed serially while the array is filled. The program compares it with the parallel result and prints whether they match.

== Busy-wait and mutex
#figure(caption: [Busy-wait barrier.], kind: raw, supplement: [Listing],
```c
static void barrier_busy_wait() {
    pthread_mutex_lock(&barrier_mutex);
    __atomic_store_n(&counter, counter + 1, __ATOMIC_RELEASE);  // counter++
    pthread_mutex_unlock(&barrier_mutex);

    while (__atomic_load_n(&counter, __ATOMIC_ACQUIRE) < thread_count) {
        // spin until every thread has incremented the counter
    }
}
```) <lst:busy>

The barrier in @lst:busy counts the threads that have arrived. Incrementing the counter is a read-modify-write operation, so it is protected by a mutex. Without the mutex, two threads could read the same old value and one increment would be lost. The counter would then never reach $N$, and the threads would wait forever.

After the increment, the thread checks the counter in a loop until all threads have arrived. The counter is read with an atomic load. With an ordinary read, the compiler could keep the value in a register at `-O2`, and the loop might never end. The acquire and release ordering also guarantees that a thread leaving the loop sees the squares written by the other threads.

== Condition variable
#figure(caption: [Condition variable barrier.], kind: raw, supplement: [Listing],
```c
static void barrier_cond_var() {
    pthread_mutex_lock(&barrier_mutex);
    int my_generation = generation;
    counter++;
    if (counter == thread_count) {               // last thread
        counter = 0;
        generation++;
        pthread_cond_broadcast(&barrier_cond);   // wake up all threads
    } else {
        while (my_generation == generation)      // spurious wake-ups
            pthread_cond_wait(&barrier_cond, &barrier_mutex);
    }
    pthread_mutex_unlock(&barrier_mutex);
}
```) <lst:cond>

In @lst:cond, a thread that is not the last one calls `pthread_cond_wait`. This call releases the mutex and puts the thread to sleep in one atomic step. The last thread resets the counter, increases the generation number and wakes all waiting threads with `pthread_cond_broadcast`. `pthread_cond_signal` is not sufficient here, because it is only guaranteed to wake one thread.

POSIX allows a thread to wake up without a signal. For this reason the wait is inside a `while` loop, and the thread continues only if the generation number has changed. The generation number also makes this barrier reusable. The busy-wait barrier does not reset its counter and can be used only once, which is enough for this program.

= Experimental setup
#figure(
  table(columns: (auto, auto), stroke: none, align: left, inset: (x: 6pt, y: 3pt),
    top,
    [Processor], [Apple M2, 4 performance and 4 efficiency cores (8 hardware threads)],
    [Memory], [16 GB LPDDR5, about 100 GB/s peak bandwidth],
    [System and compiler], [macOS 27, Apple clang 21, `g++ -O2 -std=c++17 -pthread`],
    [Problem size], [$n = 10^8$ integers (400 MB)],
    [Thread counts], [1, 2, 4, 8, 16, 32 and 64],
    [Repetitions], [7 runs per program and thread count; the median is reported],
    top),
  caption: [Test environment.]
) <tab:env>

@tab:env lists the test environment. The two programs were run alternately, so that both were measured under similar conditions. Wall time is measured from the creation of the first thread to the last `pthread_join`. CPU time is the user and system time of all threads over the same interval. Filling the array is not included. The programs also contain a Windows version of the CPU time measurement, but all tests were done on macOS.

= Results
== Correctness
Both programs printed the total #D.expected in all #(D.R * 2 * T.len()) measured runs, which is equal to the serial result. The program outputs for 8 and 64 threads are shown in @fig:busy and @fig:cond in the appendix.

== Performance
#figure(
  text(9.5pt, table(columns: (auto,) + (1.72cm,) * 8, stroke: none, inset: (x: 4pt, y: 3.2pt),
    align: center,
    top,
    table.header(
      table.cell(rowspan: 2, align: center + horizon)[*Threads*],
      table.cell(colspan: 2, align: center)[*Wall time (ms)*], table.cell(colspan: 2, align: center)[*Speedup*],
      table.cell(colspan: 2, align: center)[*CPU time (ms)*], table.cell(colspan: 2, align: center)[*Barrier wait (ms)*],
      [Busy], [Cond.], [Busy], [Cond.], [Busy], [Cond.], [Busy], [Cond.]),
    mid,
    ..T.map(t => (t, B(t, "wall"), C(t, "wall"),
      fix2(S.busy.at("1").wall / S.busy.at(t).wall), fix2(S.cond.at("1").wall / S.cond.at(t).wall),
      B(t, "cpu"), C(t, "cpu"), B(t, "wait_avg"), C(t, "wait_avg"))).flatten(),
    top)),
  caption: [Median results of 7 runs. Busy: busy-wait and mutex. Cond.: condition variable. Speedup is relative to the same program with one thread. Barrier wait is the average per thread.]
) <tab:res>

#figure(image("fig_performance.png", width: 100%), caption: [Wall time and CPU time for different numbers of threads. The dotted line marks the number of cores.]) <fig:perf>

*Up to 8 threads.* In @fig:perf (a), the two curves lie on top of each other. With 8 threads both programs need #B("8", "wall") ms. Every thread can have its own core, so a spinning thread does not delay the others. The speedup is low, at most #fix2(S.cond.at("1").wall / S.cond.at("4").wall). The computation per element is very small, and the 400 MB array has to be moved through memory in both phases. Counting reads and writes, one thread already transfers about 50 GB/s, so memory bandwidth, not the number of cores, is the likely limit.

*More than 8 threads.* Here the curves separate. The wall time of the busy-wait version rises from #B("8", "wall") ms with 8 threads to #B("64", "wall") ms with 64 threads. Threads that finish Phase 1 early keep spinning and occupy cores that the remaining threads need. With 64 threads, the longest Phase 1 time of a thread is #B("64", "p1") ms, compared with #C("64", "p1") ms in the condition variable version. The wall time of the condition variable version stays at about 17 ms, because its waiting threads sleep.

*CPU time.* @fig:perf (b) shows the cost of spinning more directly. With 64 threads, the busy-wait version uses #B("64", "cpu") ms of CPU time and the condition variable version #C("64", "cpu") ms for the same result.

== Removing the barrier <sec:nobar>
In the program as specified, each thread sums the same block that it squared. Its own Phase 1 is always finished before its Phase 2, so the result stays correct even without a barrier. This was confirmed by running the program with the barrier disabled.

The barrier becomes necessary when a thread reads data written by another thread. To show this, the programs have an optional mode in which thread $k$ sums the block of thread $k + 1$ in Phase 2. @tab:nobar gives the results of this experiment, and @fig:nobar in the appendix shows example outputs.

#figure(
  table(columns: 4, stroke: none, inset: (x: 10pt, y: 3.2pt), align: (center, center, right, center),
    top,
    table.header([*Threads*], [*Wrong results without barrier*], [*Smallest total*], [*With barrier*]),
    mid,
    ..("8", "16", "32", "64").map(t => { let r = D.nobarrier.at(t)
      (t, str(r.wrong) + " of " + str(r.runs), str(r.sums.at(0)), if r.ctrl_ok [all correct] else [error]) }).flatten(),
    top),
  caption: [Each thread sums the block of the next thread. The correct total is #D.expected.]
) <tab:nobar>

Without the barrier, some elements are read before they are squared, so the total is too small. With 8 threads, some runs were still correct, because all threads finished Phase 1 at almost the same time. With 16 or more threads, every run was wrong. ThreadSanitizer also reported a data race in this mode without the barrier, and no race with either of the two barriers.

= Discussion
#let q(n, body) = block(above: 1em, below: 0.55em, sticky: true, strong[#n. #body])
#set par(first-line-indent: 0pt)
#q(1)[How did the approaches perform with different numbers of threads?]
Up to 8 threads they performed the same, between about 17 and 24 ms. With more threads than cores, the busy-wait version became slower with every step, from #B("16", "wall") ms with 16 threads to #B("64", "wall") ms with 64. The condition variable version stayed at about 17 ms (@tab:res).

#q(2)[Did they find the same result, and which one is shorter in terms of execution time?]
Both always found the same, correct total. Up to 8 threads there is no meaningful difference in execution time. With more threads the condition variable version is shorter, by a factor of #fix1(S.busy.at("64").wall / S.cond.at("64").wall) with 64 threads.

#q(3)[What errors occur in Phase 2 if a barrier is not used?]
A thread can read elements that have not been squared yet. This is a race condition between the writes of Phase 1 and the reads of Phase 2. The total is then too small and can change from run to run. If each thread reads only its own block, as in this assignment, the error does not appear, but it does as soon as threads use each other's data (@sec:nobar).

#q(4)[Why is the busy-wait and mutex solution inefficient?]
A waiting thread keeps running and checks the counter again and again without doing useful work. This wastes CPU time and energy. If there are more threads than cores, it also takes processor time from threads that have not finished Phase 1, so all threads wait longer at the barrier.

#q(5)[How does the condition variable solution affect CPU usage?]
A thread in `pthread_cond_wait` is blocked by the operating system and uses no CPU time until it is woken. The total CPU time therefore changes little when threads are added: #C("8", "cpu") ms with 8 threads and #C("64", "cpu") ms with 64. Sleeping and waking up have a small cost, but it is not visible in these measurements.

#q(6)[Which approach should be preferred in real systems, and why?]
The condition variable should be preferred. Real systems often run more threads than cores and share the processor with other programs, and a sleeping thread leaves its core free for them. Busy-waiting is reasonable only when the wait is very short and every thread has its own core. In practice, the ready-made `pthread_barrier_t` can also be used where it is available.

= Conclusion
Both barriers are correct, but they behave differently when there are more threads than cores. Busy-waiting is simple and performs well only while every thread has its own core. The condition variable barrier kept its execution time and CPU usage almost constant from 8 to 64 threads, which makes it the better general choice.

#pagebreak()
#heading(numbering: none)[Appendix: Program outputs]
#figure(shot("busy"), caption: [Busy-wait and mutex: compilation and runs with 8 and 64 threads.]) <fig:busy>
#figure(shot("cond"), caption: [Condition variable: compilation and runs with 8 and 64 threads.]) <fig:cond>
#figure(shot("nobar"), caption: [Each thread sums the block of the next thread, 32 threads. The first three runs have no barrier and give wrong totals. The last two use the condition variable and the busy-wait barrier and are correct.]) <fig:nobar>
