#let D = json("../results/summary.json")
#let S = D.summary
#let T = D.T.map(str)
#let ms(x) = { let s = str(calc.round(x * 1000, digits: 1)); if not s.contains(".") { s + ".0" } else { s } }
#let r1(x) = { let s = str(calc.round(x, digits: 1)); if not s.contains(".") { s + ".0" } else { s } }

#set document(title: "Barrier Implementation with Pthreads", author: "Ümmügülsün Türkmen")
#set page(paper: "a4", margin: (x: 2.3cm, y: 2.2cm), numbering: "1",
  header: context { if counter(page).get().first() > 1 [#set text(8.5pt, fill: rgb("#586378")); CSE464 Parallel Programming · Assignment 4 #h(1fr) Ümmügülsün Türkmen] })
#set text(font: ("Helvetica Neue", "Arial"), size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.62em)
#set heading(numbering: "1.1")
#show list: set par(justify: false)
#show table: set par(justify: false)
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.8em, text(13pt, fill: rgb("#13233F"), it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.6em, text(11pt, fill: rgb("#13233F"), it))
#show raw: set text(font: ("Menlo", "Courier New"), size: 8.6pt)
#show raw.where(block: true): it => block(fill: rgb("#F4F6F9"), inset: 8pt, radius: 3pt, width: 100%, it)
#show figure.caption: set text(9pt)
#set table(stroke: (x, y) => (top: if y <= 1 { 0.8pt } else { 0.3pt + rgb("#D2D9E3") }), inset: (x: 7pt, y: 5pt))

#align(center)[
  #v(0.3cm)
  #text(9pt, fill: rgb("#B5521A"), tracking: 1.5pt)[CSE464 PARALLEL PROGRAMMING · ASSIGNMENT 4]
  #v(0.15cm)
  #text(19pt, weight: "bold", fill: rgb("#13233F"))[Barrier Implementation with Pthreads]
  #v(0.1cm)
  #text(10.5pt)[Ümmügülsün Türkmen · 230611056 · Istanbul Health and Technology University]
  #v(0.1cm)
  #text(9.5pt, fill: rgb("#586378"))[Instructor: Asst. Prof. Dr. Mustafa Kemal Pektürk · Fall 2026]
]
#v(0.3cm)

= Problem and implementation

$N$ threads work on a global integer array `A` of $n = 10^8$ elements in two phases:

- *Phase 1:* every thread squares the elements of its own block, `A[i] = A[i] * A[i]`.
- *Barrier:* no thread may start Phase 2 before every thread has finished Phase 1.
- *Phase 2:* every thread sums its block into a local variable, and the partial sums are added to a global sum. The program prints the total sum of squares.

The two submitted programs are identical except for the barrier function:

- `Ummugulsun_Turkmen_Pthreads_1.cpp`: *busy-wait + mutex* barrier.
- `Ummugulsun_Turkmen_Pthreads_2.cpp`: *condition variable* barrier (mutex + `pthread_cond_t`).

*Common parts.*
- The thread count is the first command-line argument (`./pthreads_1 8`). The rank is passed to the thread function as `(void*) long`, as in the lectures.
- *Block partition:* thread `rank` gets the elements from `rank·n/N` to `(rank+1)·n/N`. If $n$ is not divisible by $N$, the first `n % N` threads get one extra element.
- *Data:* `A` is filled with pseudo-random values 0–99 using a fixed seed. The largest square, 9801, fits in `int`, but the total is about $3.3 dot 10^11$, so all sums are `long long`.
- *Correctness check:* while the array is filled, the expected result is computed serially from the original values. The program prints whether the parallel result matches it.
- *Phase 2 sum:* each thread first adds into its private `my_sum`. It then locks `sum_mutex` once to add `my_sum` to `global_sum`. This gives one short critical section per thread instead of $10^8$ (the "local sum" idea from the π example in the lectures).
- *Measurement:* wall time covers thread creation to the last `join`. CPU time is the user + system time of the whole process (`getrusage`) over the same interval, so it adds up every thread. Each thread also records its Phase 1 time, its barrier waiting time and its Phase 2 time.

== Approach 1: busy-wait + mutex

```c
static void barrier_busy_wait() {
    pthread_mutex_lock(&barrier_mutex);                        // critical section
    __atomic_store_n(&counter, counter + 1, __ATOMIC_RELEASE); // counter++
    pthread_mutex_unlock(&barrier_mutex);
    while (__atomic_load_n(&counter, __ATOMIC_ACQUIRE) < thread_count) {
        // busy-wait: spin until every thread has incremented the counter
    }
}
```

The increment of the shared counter is a read–modify–write, so it is protected by a mutex. Without it, two threads could read the same old value and one increment would be lost; the counter would then never reach $N$ and every thread would spin forever.

After unlocking, the thread spins in the `while` loop. The spin uses no condition variable.

The counter is read with an *atomic* load. With a plain `int` read and `-O2`, the compiler may load the value once, keep it in a register and never see the change, so the loop would never end. The acquire/release ordering also guarantees that after the loop, the thread sees the squares the other threads wrote in Phase 1.

== Approach 2: condition variable

```c
static void barrier_cond_var() {
    pthread_mutex_lock(&barrier_mutex);
    int my_generation = generation;
    counter++;
    if (counter == thread_count) {             // last thread
        counter = 0;  generation++;            // reset, open the barrier
        pthread_cond_broadcast(&barrier_cond); // wake up everybody
    } else {
        while (my_generation == generation)    // spurious-wakeup protection
            pthread_cond_wait(&barrier_cond, &barrier_mutex);
    }
    pthread_mutex_unlock(&barrier_mutex);
}
```

A thread that is not the last one calls `pthread_cond_wait`. The call *atomically* releases the mutex and blocks the thread: the operating system takes it off the CPU until it is woken. The last thread resets the counter, increments `generation` and wakes all waiting threads with `pthread_cond_broadcast`. `pthread_cond_signal` would wake only one thread, so it is not enough here.

A woken thread re-acquires the mutex before `pthread_cond_wait` returns. The wait is inside a `while` loop because POSIX allows spurious wake-ups; the thread goes back to sleep unless the generation has really changed. Thanks to the reset and the generation number, this barrier can also be reused, which the one-shot busy-wait version cannot.

= Experimental environment

#table(columns: (3.2cm, 1fr), stroke: none, inset: (x: 0pt, y: 3pt),
  [*CPU*], [Apple M2: 4 performance + 4 efficiency cores, 8 hardware threads (no SMT)],
  [*Memory*], [16 GB LPDDR5 (about 100 GB/s), macOS 27],
  [*Compiler*], [Apple clang 21: `g++ -O2 -std=c++17 -pthread`],
  [*Problem size*], [$n = 10^8$ `int` values (400 MB)],
  [*Runs*], [thread counts 1, 2, 4, 8, 16, 32, 64; each version 7 times per thread count. The two versions were run alternately, so both saw the same machine conditions; the tables show the median.],
)

The code uses only standard C++ and POSIX threads, so it also builds on Linux or on Windows/MinGW with the same command.

= Results

== Correctness

Both versions printed `Total sum of squares = 328394855077` in all #(D.R * 2 * T.len()) measured runs. This equals the serial result, so `Correct = yes` for every thread count. Outputs for 8 and 64 threads are shown in @fig:busy and @fig:cond.

#figure(image("real/busy.png", width: 100%), caption: [Approach 1 (busy-wait + mutex): compilation and runs with 8 and 64 threads.]) <fig:busy>

#figure(image("real/cond.png", width: 100%), caption: [Approach 2 (condition variable): compilation and runs with 8 and 64 threads.]) <fig:cond>

== Execution time and CPU time

#figure(
  table(columns: 7, align: (center, right, right, right, right, right, right),
    table.header([], table.cell(colspan: 2)[*Wall time (ms)*], table.cell(colspan: 2)[*CPU time (ms)*], table.cell(colspan: 2)[*Avg. barrier wait (ms)*]),
    [*Threads*], [busy], [cond], [busy], [cond], [busy], [cond],
    ..T.map(t => { let b = S.busy.at(t); let c = S.cond.at(t);
      (t, ms(b.wall), ms(c.wall), ms(b.cpu), ms(c.cpu), ms(b.wait_avg), ms(c.wait_avg)) }).flatten()
  ),
  caption: [Median of 7 runs, $n = 10^8$. "busy" = busy-wait + mutex, "cond" = condition variable. CPU time is the user + system time of all threads together.]
) <tab:res>

#figure(image("fig_time.png", width: 88%), caption: [Wall time of the parallel part.]) <fig:time>

#figure(image("fig_cpu.png", width: 88%), caption: [CPU time used by all threads together. Above 8 threads the busy-wait curve keeps growing, the condition-variable curve stays flat.]) <fig:cpu>

#pagebreak(weak: true)
== Interpretation

*Up to 8 threads (at most one thread per core).*
- The two barriers perform the same: #ms(S.busy.at("8").wall) ms vs #ms(S.cond.at("8").wall) ms at 8 threads.
- The speedup over 1 thread is small, only about #r1(S.busy.at("1").wall / S.busy.at("4").wall)× at 4 threads. The work is two passes over 400 MB with one multiplication or addition per element. One thread already moves about 40 GB/s, so the program is limited by *memory bandwidth*, not by computation. More threads cannot make memory faster.
- A spinning thread only uses a core that would otherwise be idle, so busy-waiting costs very little time here. It still uses more CPU: #ms(S.busy.at("8").cpu) ms vs #ms(S.cond.at("8").cpu) ms.

*More threads than cores (16–64).* Here the two approaches separate clearly.
- *Busy-wait:* the wall time grows from #ms(S.busy.at("8").wall) ms to #ms(S.busy.at("64").wall) ms, and the CPU time from #ms(S.busy.at("8").cpu) to #ms(S.busy.at("64").cpu) ms. Threads that finish Phase 1 early keep spinning, and the OS scheduler gives them time slices. Those slices are taken from threads still in Phase 1, which are the threads everybody is waiting for. Phase 1 itself gets slower (max #ms(S.busy.at("64").p1) ms at 64 threads vs #ms(S.cond.at("64").p1) ms with the condition variable), and the average barrier wait reaches #ms(S.busy.at("64").wait_avg) ms.
- *Condition variable:* the wall time stays at about #ms(S.cond.at("64").wall) ms and the CPU time at about #ms(S.cond.at("64").cpu) ms from 8 to 64 threads. Waiting threads sleep, so the cores go to the threads that still have work.
- At 64 threads the busy-wait version is #r1(S.busy.at("64").wall / S.cond.at("64").wall)× slower and uses #r1(S.busy.at("64").cpu / S.cond.at("64").cpu)× more CPU time for exactly the same result.

= What happens without a barrier

In the program as specified, each thread sums in Phase 2 the *same* block it squared in Phase 1. A thread's own Phase 1 always finishes before its own Phase 2, so removing the barrier does not change the result there (I checked this: `nobarrier own` was correct in every run). The barrier matters as soon as a thread reads data written by *another* thread. This is the normal situation when the second phase uses neighbours or a different partition (stencils, matrix transposes, odd–even sort).

To show the error, both programs accept two optional switches: `nobarrier` disables the barrier, and `shift` makes thread $k$ sum the block of thread $k+1$ in Phase 2. With the barrier, the `shift` runs still give the correct total. Without it, a thread can read elements its neighbour has not squared yet: it adds $a$ instead of $a^2$ (the value is too small), or it reads a mix of squared and unsquared values. This is a *data race*, and the result is wrong and different in every run (@fig:nobar, @tab:nobar).

#figure(image("real/nobar.png", width: 82%), caption: [32 threads, Phase 2 reading the neighbour's block. Without the barrier: three different wrong totals. With either barrier: the correct total.]) <fig:nobar>

#figure(
  table(columns: 4, align: (center, center, right, center),
    table.header([*Threads*], [*Wrong results (no barrier)*], [*Smallest wrong total*], [*With barrier*]),
    ..("8", "16", "32", "64").map(t => { let r = D.nobarrier.at(t);
      (t, str(r.wrong) + " / " + str(r.runs), str(r.sums.at(0)), if r.ctrl_ok [all correct] else [error]) }).flatten()
  ),
  caption: [10 runs per thread count without a barrier (approach 2 program, `nobarrier shift`). Correct total: #D.expected.]
) <tab:nobar>

With 8 threads, some runs were still correct by luck: when every thread has its own core, all threads finish Phase 1 at almost the same time. With 16 or more threads, some threads are not running at all while others are already in Phase 2, so every run was wrong. A race that sometimes gives the right answer is the most dangerous kind, because it can pass a test and fail later.

= Answers to the questions

*1. How do the solutions perform with different thread counts?* Up to 8 threads (the number of cores) both take about 17–24 ms and scale only slightly, because the computation is memory-bound (@tab:res). From 16 threads on, the busy-wait version slows down with every extra thread (#ms(S.busy.at("16").wall) → #ms(S.busy.at("64").wall) ms). The condition-variable version stays at about 17 ms.

*2. Do they give the same result, and which is faster?* Yes. Both always print 328394855077, which is the serial result. With at most one thread per core their speed is the same within noise. With more threads than cores the condition variable is clearly faster, #r1(S.busy.at("64").wall / S.cond.at("64").wall)× at 64 threads.

*3. What errors could occur in Phase 2 without a barrier?* A thread could read array elements before they are squared (it would sum $a$ instead of $a^2$), or read some elements before and some after the update. The total becomes too small and differs from run to run, because it depends on how the threads happen to be scheduled (Section 5). This is a race condition between the Phase 1 writes and the Phase 2 reads. In this assignment's exact setup, where each thread reads only its own block, it does not appear. It appears as soon as Phase 2 reads data written by other threads.

*4. Why is busy-waiting inefficient?* A waiting thread stays in the running state and executes the loop millions of times without doing useful work.
- It burns CPU time and energy: #ms(S.busy.at("64").cpu) ms vs #ms(S.cond.at("64").cpu) ms at 64 threads.
- It keeps reading a shared cache line, which creates coherence traffic.
- When there are more threads than cores, it takes time slices from the threads that still have to finish Phase 1, so the barrier itself becomes slower. The scheduler cannot tell that a spinning thread is only waiting.

*5. What is the effect of the condition variable on CPU usage?* A thread in `pthread_cond_wait` is blocked by the OS and uses no CPU until the broadcast. The CPU time therefore stays almost constant when threads are added (#ms(S.cond.at("8").cpu) ms at 8 threads, #ms(S.cond.at("64").cpu) ms at 64), and the idle cores are free for the working threads or for other programs. The cost is a system call and a context switch for sleeping and waking up, a few microseconds per thread, which is negligible compared with the work of each phase.

*6. Which approach is more suitable for real systems, and why?* The condition variable (or the library's `pthread_barrier_t`, which works the same way). Real systems usually run more threads than cores and share the CPU with other programs. Busy-waiting would waste CPU time and energy and slow down the very threads it waits for. The condition-variable barrier is also reusable and handles spurious wake-ups.

Busy-waiting is only reasonable when the wait is known to be very short, there are never more threads than cores and the cores are dedicated (for example inside an OS kernel or an HPC runtime). Even there it is usually combined with blocking: spin for a short time, then sleep.
