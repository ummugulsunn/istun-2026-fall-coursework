// =============================================================
// CSE464 Parallel Programming - Parallel Histogram with MPI
// Student : Ummugulsun Turkmen
// Method  : MPI_Reduce
//
// Problem : An array of 100 random integers (values 0-9) is
//           created. Every process computes a local histogram
//           for its own part of the array, and all local
//           histograms are combined into one global histogram
//           with MPI_Reduce (MPI_SUM).
//
// Compile : mpic++ Ummugulsun_Turkmen_MPI.cpp -o histogram
// Run     : mpiexec -n N ./histogram
// =============================================================

#include <mpi.h>
#include <iostream>
#include <cstdlib>   // rand, srand
#include <ctime>     // time

const int DATA_COUNT = 100;  // number of elements in the array
const int BIN_COUNT  = 10;   // values are 0..9, so we need 10 bins
const int ROOT       = 0;    // rank of the root (master) process

int main(int argc, char* argv[]) {
    // Start the MPI environment
    MPI_Init(&argc, &argv);

    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);  // my process ID (0 .. size-1)
    MPI_Comm_size(MPI_COMM_WORLD, &size);  // total number of processes

    int data[DATA_COUNT];  // the full input array

    // ---------------------------------------------------------
    // Step 1: Only the root creates the random input array
    // ---------------------------------------------------------
    if (rank == ROOT) {
        srand(static_cast<unsigned>(time(nullptr)));  // different numbers on each run
        for (int i = 0; i < DATA_COUNT; i++) {
            data[i] = rand() % BIN_COUNT;  // random value between 0 and 9
        }

        std::cout << "Number of processes: " << size << "\n";
        std::cout << "Input array:\n";
        for (int i = 0; i < DATA_COUNT; i++) {
            std::cout << data[i] << ((i + 1) % 20 == 0 ? "\n" : " ");
        }
        std::cout << "\n";
    }

    // ---------------------------------------------------------
    // Step 2: Send the array from the root to every process.
    // The array is small (100 ints), so a single broadcast is
    // simple and works for any number of processes N.
    // ---------------------------------------------------------
    MPI_Bcast(data, DATA_COUNT, MPI_INT, ROOT, MPI_COMM_WORLD);

    // ---------------------------------------------------------
    // Step 3: Each process works only on its own block.
    // Block of process k: k*n/p ... (k+1)*n/p - 1
    // Integer division spreads the elements evenly, even when
    // 100 is not divisible by N (e.g. N = 3 -> 33, 33, 34).
    // ---------------------------------------------------------
    int start = rank * DATA_COUNT / size;        // first index (inclusive)
    int end   = (rank + 1) * DATA_COUNT / size;  // last index (exclusive)

    // ---------------------------------------------------------
    // Step 4: Compute the local histogram.
    // Every process has its own private counters, so there is
    // no race condition on a shared bin array.
    // ---------------------------------------------------------
    int local_hist[BIN_COUNT] = {0};
    for (int i = start; i < end; i++) {
        local_hist[data[i]]++;  // count this value in its bin
    }

    // ---------------------------------------------------------
    // Step 5: Combine all local histograms into the global one.
    // MPI_Reduce adds the arrays element by element (MPI_SUM)
    // and the result is stored only on the root process.
    // ---------------------------------------------------------
    int global_hist[BIN_COUNT] = {0};
    MPI_Reduce(local_hist, global_hist, BIN_COUNT, MPI_INT,
               MPI_SUM, ROOT, MPI_COMM_WORLD);

    // ---------------------------------------------------------
    // Step 6: The root prints the global histogram and checks
    // it against a simple serial count of the same array.
    // ---------------------------------------------------------
    if (rank == ROOT) {
        int serial_hist[BIN_COUNT] = {0};
        for (int i = 0; i < DATA_COUNT; i++) {
            serial_hist[data[i]]++;
        }

        int total = 0;
        bool correct = true;

        std::cout << "Global histogram:\n";
        for (int b = 0; b < BIN_COUNT; b++) {
            std::cout << "  " << b << ": " << global_hist[b] << "\n";
            total += global_hist[b];
            if (global_hist[b] != serial_hist[b]) correct = false;
        }

        std::cout << "Total count: " << total << " (expected " << DATA_COUNT << ")\n";
        std::cout << "Check against serial result: "
                  << (correct && total == DATA_COUNT ? "CORRECT" : "WRONG") << "\n";
    }

    // Shut down the MPI environment
    MPI_Finalize();
    return 0;
}
