#include <iostream>
#include <vector>
#include <cmath>

int main() {
    // Data for Task 1
    std::vector<double> rr = {0.8, 1.1, 0.9, 1.3, 0.7, 1.0};
    int irregular_count = 0;

    // The logic loop
    for (int i = 1; i < rr.size(); i++) {
        double diff = std::abs(rr[i] - rr[i - 1]);
        if (diff > 0.2) {
            irregular_count++;
        }
    }

    // Printing the output
    std::cout << "Irregularity count: " << irregular_count << std::endl;

    if (irregular_count > 2) {
        std::cout << "Arrhythmia detected" << std::endl;
    } else {
        std::cout << "Normal rhythm" << std::endl;
    }

    return 0;
}