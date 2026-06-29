emg = [5.2, 5.0, 4.8, 4.9, 4.5, 4.3, 4.1]

consecutive_decreases = 0
total_decreases = 0

for i in range(1, len(emg)):
    if emg[i] < emg[i - 1]:
        total_decreases += 1
        consecutive_decreases += 1
    else:
        consecutive_decreases = 0

print("Total decreases:", total_decreases)
print("Last consecutive decrease streak:", consecutive_decreases)