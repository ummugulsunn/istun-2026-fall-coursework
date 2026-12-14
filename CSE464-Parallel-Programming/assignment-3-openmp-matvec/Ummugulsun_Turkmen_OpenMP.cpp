// CSE464 Parallel Programming - Assignment 3
// Parallel Matrix-Vector Multiplication with OpenMP:  y = A * x
// Ummugulsun Turkmen - 230611056
//
// Build (MinGW64):  g++ -O2 -fopenmp Ummugulsun_Turkmen_OpenMP.cpp -o openmp_multiplication.exe
// Run:              .\openmp_multiplication.exe N        (N = number of threads)
// The program asks for the matrix dimensions M and N (rows and columns, at least 3000 each).

#include <omp.h>        // OpenMP functions: omp_set_num_threads, omp_get_wtime, ...
#include <algorithm>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

// Number of timed repetitions per version; the median is reported to reduce noise.
const int REPEATS = 7;

// Serial reference: y[i] = sum over j of A[i][j] * x[j]
void matvec_serial(const std::vector<double>& A, const std::vector<double>& x,
                   std::vector<double>& y, int M, int N) {
    for (int i = 0; i < M; i++) {
        double sum = 0.0;                        // dot product of row i with x
        const double* row = &A[(size_t)i * N];   // A is stored row by row in one array
        for (int j = 0; j < N; j++) sum += row[j] * x[j];
        y[i] = sum;
    }
}

// 1) Basic parallelization: only "#pragma omp parallel for" on the outer loop.
// Every row is independent, so each thread computes whole rows; no race condition.
void matvec_basic(const std::vector<double>& A, const std::vector<double>& x,
                  std::vector<double>& y, int M, int N) {
    #pragma omp parallel for
    for (int i = 0; i < M; i++) {
        double sum = 0.0;                        // private: declared inside the loop
        const double* row = &A[(size_t)i * N];
        for (int j = 0; j < N; j++) sum += row[j] * x[j];
        y[i] = sum;                              // each i is written by one thread only
    }
}

// 2a) schedule(static): rows are split into equal contiguous blocks before the loop starts.
void matvec_static(const std::vector<double>& A, const std::vector<double>& x,
                   std::vector<double>& y, int M, int N) {
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < M; i++) {
        double sum = 0.0;
        const double* row = &A[(size_t)i * N];
        for (int j = 0; j < N; j++) sum += row[j] * x[j];
        y[i] = sum;
    }
}

// 2b) schedule(dynamic, 4): threads take chunks of 4 rows from a shared queue at run time.
void matvec_dynamic(const std::vector<double>& A, const std::vector<double>& x,
                    std::vector<double>& y, int M, int N) {
    #pragma omp parallel for schedule(dynamic, 4)
    for (int i = 0; i < M; i++) {
        double sum = 0.0;
        const double* row = &A[(size_t)i * N];
        for (int j = 0; j < N; j++) sum += row[j] * x[j];
        y[i] = sum;
    }
}

// 2c) schedule(guided): like dynamic, but chunks start large and shrink as work runs out.
void matvec_guided(const std::vector<double>& A, const std::vector<double>& x,
                   std::vector<double>& y, int M, int N) {
    #pragma omp parallel for schedule(guided)
    for (int i = 0; i < M; i++) {
        double sum = 0.0;
        const double* row = &A[(size_t)i * N];
        for (int j = 0; j < N; j++) sum += row[j] * x[j];
        y[i] = sum;
    }
}

typedef void (*MatVecFn)(const std::vector<double>&, const std::vector<double>&,
                         std::vector<double>&, int, int);

// Runs one version REPEATS times (after one warm-up run) and returns the median time in ms.
double time_ms(MatVecFn f, const std::vector<double>& A, const std::vector<double>& x,
               std::vector<double>& y, int M, int N) {
    f(A, x, y, M, N);                            // warm-up: page faults, thread pool start
    std::vector<double> t(REPEATS);
    for (int r = 0; r < REPEATS; r++) {
        double start = omp_get_wtime();          // wall-clock time in seconds
        f(A, x, y, M, N);
        t[r] = (omp_get_wtime() - start) * 1000.0;
    }
    std::sort(t.begin(), t.end());
    return t[REPEATS / 2];
}

// Values are whole numbers 0-9, so every sum is exact and results must match exactly.
bool same_result(const std::vector<double>& a, const std::vector<double>& b) {
    return a == b;
}

int main(int argc, char* argv[]) {
    // Number of threads from the command line: openmp_multiplication.exe N
    if (argc < 2) {
        std::cerr << "Usage: " << argv[0] << " <number_of_threads>\n";
        return 1;
    }
    int threads = std::atoi(argv[1]);
    if (threads < 1) {
        std::cerr << "Number of threads must be at least 1\n";
        return 1;
    }

    // Matrix dimensions from the user
    int M = 0, N = 0;
    std::cout << "Enter number of rows M (>= 3000): ";
    std::cin >> M;
    std::cout << "Enter number of columns N (>= 3000): ";
    std::cin >> N;
    if (!std::cin || M < 3000 || N < 3000) {
        std::cerr << "M and N must be integers and at least 3000\n";
        return 1;
    }

    // Fill A (M x N) and x (N) with random integers between 0 and 9.
    // A fixed seed makes every run use the same data, so timings are comparable.
    std::vector<double> A((size_t)M * N), x(N);
    std::mt19937 gen(464);
    std::uniform_int_distribution<int> dist(0, 9);
    for (size_t k = 0; k < A.size(); k++) A[k] = dist(gen);
    for (int j = 0; j < N; j++) x[j] = dist(gen);

    std::vector<double> y_serial(M), y_par(M);

    // A) Serial version (always one thread, no OpenMP directive)
    double t_serial = time_ms(matvec_serial, A, x, y_serial, M, N);

    // B) Parallel versions with the requested number of threads
    omp_set_num_threads(threads);

    struct Version { const char* name; MatVecFn fn; };
    Version versions[] = {
        {"parallel for (default)", matvec_basic},
        {"schedule(static)",       matvec_static},
        {"schedule(dynamic, 4)",   matvec_dynamic},
        {"schedule(guided)",       matvec_guided},
    };

    std::cout << "\nMatrix-vector multiplication y = A * x\n";
    std::cout << "A: " << M << " x " << N << ", x: " << N << ", y: " << M
              << ", values 0-9, median of " << REPEATS << " runs\n";
    std::cout << "Threads: " << threads << " (logical processors available: "
              << omp_get_num_procs() << ")\n\n";

    std::cout << std::left << std::setw(26) << "Version" << std::right
              << std::setw(12) << "Time (ms)" << std::setw(10) << "Speedup"
              << std::setw(10) << "Correct" << "\n";
    std::cout << std::string(58, '-') << "\n";
    std::cout << std::fixed << std::setprecision(3);
    std::cout << std::left << std::setw(26) << "serial" << std::right
              << std::setw(12) << t_serial << std::setw(10) << 1.0
              << std::setw(10) << "-" << "\n";

    bool all_ok = true;
    for (const Version& v : versions) {
        std::fill(y_par.begin(), y_par.end(), -1.0);   // clear old result
        double t = time_ms(v.fn, A, x, y_par, M, N);
        bool ok = same_result(y_serial, y_par);         // compare with serial output
        all_ok = all_ok && ok;
        // Speedup S = T_serial / T_parallel
        std::cout << std::left << std::setw(26) << v.name << std::right
                  << std::setw(12) << t << std::setw(10) << t_serial / t
                  << std::setw(10) << (ok ? "yes" : "NO") << "\n";
    }

    // Small check that can be verified by hand: y[0] and the sum of all y
    double total = 0.0;
    for (int i = 0; i < M; i++) total += y_serial[i];
    std::cout << std::setprecision(0) << "\ny[0] = " << y_serial[0]
              << ", sum of y = " << total << "\n";
    std::cout << (all_ok ? "All parallel results are identical to the serial result.\n"
                         : "ERROR: a parallel result differs from the serial result!\n");
    return all_ok ? 0 : 2;
}
