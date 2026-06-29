#include <iostream>
using namespace std;

int main() {
    double emg[] = {5.2, 5.0, 4.8, 4.9, 4.5, 4.3, 4.1};
    int size = 7;

    int consecutive_decreases = 0;
    int total_decreases = 0;

    for (int i = 1; i < size; i++) {
        if (emg[i] < emg[i - 1]) {
            total_decreases++;
            consecutive_decreases++;
        } else {
            consecutive_decreases = 0;
        }
    }

    cout << "Total decreases: " << total_decreases << endl;
    cout << "Consecutive decrease streak: " << consecutive_decreases << endl;

    return 0;
}