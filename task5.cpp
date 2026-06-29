#include <iostream>
using namespace std;

int main() {
    int resp[] = {8, 9, 11, 12, 7, 13, 14, 6, 5, 12};
    int size = 10;

    int apnea_events = 0;
    int severe_apnea = 0;

    for (int i = 0; i < size; i++) {
        if (resp[i] > 10)
            apnea_events++;

        if (i > 0 && resp[i] > 10 && resp[i - 1] > 10)
            severe_apnea++;
    }

    cout << "Apnea events: " << apnea_events << endl;
    cout << "Severe apnea: " << severe_apnea << endl;

    return 0;
}