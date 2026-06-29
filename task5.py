resp = [8, 9, 11, 12, 7, 13, 14, 6, 5, 12]

apnea_events = 0
severe_apnea = 0

for i in range(len(resp)):
    if resp[i] > 10:
        apnea_events += 1

    if i > 0 and resp[i] > 10 and resp[i - 1] > 10:
        severe_apnea += 1

print("Apnea events:", apnea_events)
print("Severe apnea:", severe_apnea)