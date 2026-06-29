spo2 = [95, 92, 88, 91, 89, 93, 87, 90]

below_90_count = 0
drop_count = 0

for i in range(len(spo2)):
    if spo2[i] < 90:
        below_90_count += 1
    if i > 0 and spo2[i] < spo2[i - 1]:
        drop_count += 1

print("SpO2 < 90 count:", below_90_count)
print("Drop events:", drop_count)