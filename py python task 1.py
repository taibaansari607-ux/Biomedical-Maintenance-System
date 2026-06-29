rr = [0.8, 1.1, 0.9, 1.3, 0.7, 1.0]

irregular_count = 0

for i in range(1, len(rr)):
    diff = abs(rr[i] - rr[i - 1])
    if diff > 0.2:
        irregular_count += 1

print("Irregularity count:", irregular_count)

if irregular_count > 2:
    print("Arrhythmia detected")
else:
    print("Normal rhythm")