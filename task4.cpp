#include <iostream>
using namespace std;

int main() {
    int flow[] = {45, 55, 60, 48, 52, 58};
    int size = 6;

    int risk_counter = 0;
    int critical_counter = 0;

    for (int i = 0; i < size; i++) {
        if (flow[i] > 50)
            risk_counter++;

        if (i > 0 && flow[i] > 50 && flow[i - 1] > 50)
            critical_counter++;
    }

    cout << "Risk counter: " << risk_counter << endl;
    cout << "Critical events: " << critical_counter << endl;

    return 0;
}