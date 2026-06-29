#include <iostream>
using namespace std;

int main() {
    int spo2[] = {95, 92, 88, 91, 89, 93, 87, 90};
    int size = 8;
    int below_90_count = 0;
    int drop_count = 0;

    for (int i = 0; i < size; i++) {
        if (spo2[i] < 90) {
            below_90_count++;
        }
        if (i > 0 && spo2[i] < spo2[i - 1]) {
            drop_count++;
        }
    }

    cout << "SpO2 < 90 count: " << below_90_count << endl;
    cout << "Drop events: " << drop_count << endl;

    return 0;
}
    
