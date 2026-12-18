// =====================================================================
// CSE464 Parallel Programming - Assignment 4
// Barrier implementation with Pthreads
// Approach 2: CONDITION VARIABLE barrier (mutex + pthread_cond_t)
//
// Ümmügülsün Türkmen
//
// Build : g++ -O2 -std=c++17 -pthread Ummugulsun_Turkmen_Pthreads_2.cpp -o pthreads_2
// Run   : ./pthreads_2 [threads] [array_size] [barrier|nobarrier] [own|shift]
//         ./pthreads_2 8                    -> 8 threads, 10^8 elements, with barrier
//
// Two-phase computation:
//   Phase 1: every thread squares the elements of its own block: A[i] = A[i] * A[i]
//   --------- barrier: nobody starts Phase 2 before all threads finish Phase 1 ---------
//   Phase 2: every thread sums its block; the partial sums are added to a global sum
//
// Optional experiment (only for the report, question 3):
//   "nobarrier" skips the barrier, "shift" makes thread k sum the block of thread k+1
//   in Phase 2. With "nobarrier shift" a thread can read elements that are not squared
//   yet, so the result becomes wrong. The default run is "barrier own".
// =====================================================================

#include <pthread.h>

// CPU time is read from the operating system: getrusage on macOS/Linux,
// GetProcessTimes on Windows (MinGW has no sys/resource.h).
#ifdef _WIN32
#include <windows.h>
#else
#include <sys/resource.h>
#endif

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

// ------------------------- shared (global) data -------------------------
static int*      A            = nullptr;       // global integer array
static long long n            = 100000000LL;   // array size (default 10^8)
static int       thread_count = 8;             // number of threads (default 8, or from command line)
static bool      use_barrier  = true;          // experiment switch
static bool      shift_phase2 = false;         // experiment switch

static long long       global_sum = 0;                          // total sum of squares
static pthread_mutex_t sum_mutex  = PTHREAD_MUTEX_INITIALIZER;  // protects global_sum

// ------------------------- barrier state (approach 2) -------------------------
static int             counter       = 0;                          // threads that reached the barrier
static int             generation    = 0;                          // barrier round number
static pthread_mutex_t barrier_mutex = PTHREAD_MUTEX_INITIALIZER;  // protects counter and generation
static pthread_cond_t  barrier_cond  = PTHREAD_COND_INITIALIZER;   // waiting threads sleep here

// ------------------------- measurement helpers -------------------------
struct ThreadStat {
    double    phase1;   // time spent in Phase 1 (s)
    double    wait;     // time spent waiting at the barrier (s)
    double    phase2;   // time spent in Phase 2 (s)
    long long partial;  // partial sum of this thread
};
static std::vector<ThreadStat>               stats;
static std::chrono::steady_clock::time_point t_start;

// seconds since t_start
static double now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - t_start).count();
}

// user + system CPU time of the whole process (all threads), in seconds
static double cpu_time() {
#ifdef _WIN32
    FILETIME created, ended, kernel, user;   // kernel and user are in units of 100 ns
    GetProcessTimes(GetCurrentProcess(), &created, &ended, &kernel, &user);
    double k = kernel.dwHighDateTime * 4294967296.0 + kernel.dwLowDateTime;
    double u = user.dwHighDateTime * 4294967296.0 + user.dwLowDateTime;
    return (k + u) * 1e-7;
#else
    rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    return ru.ru_utime.tv_sec + ru.ru_utime.tv_usec * 1e-6 +
           ru.ru_stime.tv_sec + ru.ru_stime.tv_usec * 1e-6;
#endif
}

// Block partition: thread "rank" gets [first, last). If n is not divisible by
// thread_count, the first (n % thread_count) threads get one extra element.
static void block_range(long rank, long long* first, long long* last) {
    long long q = n / thread_count;
    long long r = n % thread_count;
    *first = rank * q + (rank < r ? rank : r);
    *last  = *first + q + (rank < r ? 1 : 0);
}

// ------------------------- BARRIER: condition variable -------------------------
// The counter is protected by barrier_mutex. A thread that is not the last one
// calls pthread_cond_wait: it ATOMICALLY releases the mutex and goes to sleep
// (the OS blocks it, it uses no CPU). The last thread resets the counter, starts
// a new generation and wakes all sleeping threads with pthread_cond_broadcast.
// A woken thread re-acquires the mutex before pthread_cond_wait returns.
// The wait is inside a while loop: a thread may wake up spuriously, so it goes
// back to sleep until the generation has really changed. Because of the counter
// reset and the generation number, this barrier is also reusable.
static void barrier_cond_var() {
    pthread_mutex_lock(&barrier_mutex);
    int my_generation = generation;          // round I am waiting in
    counter++;
    if (counter == thread_count) {           // I am the last thread
        counter = 0;                         // reset for the next use
        generation++;                        // open the barrier
        pthread_cond_broadcast(&barrier_cond);   // wake up everybody
    } else {
        while (my_generation == generation)      // protects against spurious wakeups
            pthread_cond_wait(&barrier_cond, &barrier_mutex);  // sleep, mutex released
    }
    pthread_mutex_unlock(&barrier_mutex);
}

// ------------------------- thread function -------------------------
static void* worker(void* rank_arg) {
    // rank passed as intptr_t -> void* -> intptr_t (long is only 32 bits on 64-bit Windows)
    long rank = (long) (intptr_t) rank_arg;
    long long first, last;
    block_range(rank, &first, &last);

    // ---------- Phase 1: square the elements of my block ----------
    double t0 = now();
    for (long long i = first; i < last; i++)
        A[i] = A[i] * A[i];
    double t1 = now();

    // ---------- barrier ----------
    if (use_barrier) barrier_cond_var();
    double t2 = now();

    // ---------- Phase 2: sum of my block (or of the next block in the experiment) ----------
    long long f2 = first, l2 = last;
    if (shift_phase2) block_range((rank + 1) % thread_count, &f2, &l2);

    long long my_sum = 0;             // local partial sum: no shared write in the loop
    for (long long i = f2; i < l2; i++)
        my_sum += A[i];

    pthread_mutex_lock(&sum_mutex);   // one short critical section per thread
    global_sum += my_sum;
    pthread_mutex_unlock(&sum_mutex);
    double t3 = now();

    stats[rank] = {t1 - t0, t2 - t1, t3 - t2, my_sum};
    return nullptr;
}

// ------------------------- main -------------------------
int main(int argc, char* argv[]) {
    // every argument is optional: without arguments, 8 threads and 10^8 elements
    if (argc >= 2) thread_count = std::atoi(argv[1]);
    if (argc >= 3) n = std::atoll(argv[2]);
    if (argc >= 4) use_barrier  = std::strcmp(argv[3], "nobarrier") != 0;
    if (argc >= 5) shift_phase2 = std::strcmp(argv[4], "shift") == 0;
    if (thread_count < 1 || n < thread_count) {
        std::fprintf(stderr, "usage: %s [threads] [array_size] [barrier|nobarrier] [own|shift]\n", argv[0]);
        return 1;
    }

    // Fill A with random values 0..99 (fixed seed: every run gets the same data).
    // 99^2 = 9801 fits in int; the total needs long long (up to ~10^12).
    // The expected result is computed serially here, from the original values.
    A = new int[n];
    unsigned long long x = 2026;      // xorshift64 random number generator
    long long expected = 0;
    for (long long i = 0; i < n; i++) {
        x ^= x << 13; x ^= x >> 7; x ^= x << 17;
        int v = (int) (x % 100);
        A[i] = v;
        expected += (long long) v * v;
    }

    stats.assign(thread_count, ThreadStat{});
    std::vector<pthread_t> handles(thread_count);

    // ---------- parallel part (timed) ----------
    double cpu0 = cpu_time();
    t_start = std::chrono::steady_clock::now();
    for (long t = 0; t < thread_count; t++)
        pthread_create(&handles[t], nullptr, worker, (void*) (intptr_t) t);
    for (int t = 0; t < thread_count; t++)
        pthread_join(handles[t], nullptr);
    double wall = now();
    double cpu  = cpu_time() - cpu0;

    // ---------- statistics ----------
    double p1_max = 0, w_max = 0, w_sum = 0, p2_max = 0;
    for (const ThreadStat& s : stats) {
        if (s.phase1 > p1_max) p1_max = s.phase1;
        if (s.wait   > w_max)  w_max  = s.wait;
        if (s.phase2 > p2_max) p2_max = s.phase2;
        w_sum += s.wait;
    }

    std::printf("CSE464 Assignment 4 - Barrier: CONDITION VARIABLE\n");
    std::printf("threads = %d   n = %lld   barrier = %s   phase 2 = %s block\n",
                thread_count, n, use_barrier ? "on" : "OFF", shift_phase2 ? "next" : "own");
    std::printf("Phase 1 (square)        max %.4f s\n", p1_max);
    std::printf("Barrier wait            avg %.4f s   max %.4f s\n", w_sum / thread_count, w_max);
    std::printf("Phase 2 (sum)           max %.4f s\n", p2_max);
    std::printf("Total sum of squares    %lld\n", global_sum);
    std::printf("Expected (serial)       %lld\n", expected);
    std::printf("Correct                 %s\n", global_sum == expected ? "yes" : "NO");
    std::printf("Wall time               %.4f s\n", wall);
    std::printf("CPU time (user+sys)     %.4f s   (CPU / wall = %.2f)\n", cpu, cpu / wall);
    // one machine-readable line for the measurement script
    std::printf("csv,cond,%d,%lld,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%lld,%lld\n",
                thread_count, n, use_barrier, shift_phase2, wall, cpu, p1_max,
                w_sum / thread_count, w_max, p2_max, global_sum, expected);

    delete[] A;
    return 0;
}
