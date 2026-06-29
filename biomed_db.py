import sqlite3

# 1. SETUP: Connect and enable cascading deletes
conn = sqlite3.connect('biomed_study.db')
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON;")

# Wipe old data so the table starts fresh every time you run it
cursor.execute("DROP TABLE IF EXISTS Samples;")
cursor.execute("DROP TABLE IF EXISTS Clinical_Visits;")
cursor.execute("DROP TABLE IF EXISTS Patients;")

# 2. CREATE TABLES
cursor.execute('''CREATE TABLE Patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    age INTEGER CHECK(age >= 18 AND age <= 90),
    gender TEXT CHECK(gender IN ('Male', 'Female', 'Other')),
    enrollment_date TEXT NOT NULL)''')

cursor.execute('''CREATE TABLE Clinical_Visits (
    visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    visit_date TEXT NOT NULL,
    systolic_bp INTEGER,
    diastolic_bp INTEGER,
    blood_glucose_mmol_L REAL,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE)''')

cursor.execute('''CREATE TABLE Samples (
    sample_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    sample_date TEXT NOT NULL,
    sample_type TEXT CHECK(sample_type IN ('Blood', 'Serum', 'Plasma', 'Urine')),
    storage_location TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE)''')

# 3. INSERT DATA
cursor.execute("INSERT INTO Patients (full_name, age, gender, enrollment_date) VALUES ('John Doe', 45, 'Male', '2026-01-01')")
cursor.execute("INSERT INTO Patients (full_name, age, gender, enrollment_date) VALUES ('Jane Smith', 52, 'Female', '2026-01-15')")
cursor.execute("INSERT INTO Patients (full_name, age, gender, enrollment_date) VALUES ('Alex Johnson', 38, 'Other', '2026-02-01')")

cursor.execute("INSERT INTO Clinical_Visits (patient_id, visit_date, systolic_bp, diastolic_bp, blood_glucose_mmol_L, notes) VALUES (1, '2026-01-10', 130, 85, 5.5, 'Stable')")
cursor.execute("INSERT INTO Clinical_Visits (patient_id, visit_date, systolic_bp, diastolic_bp, blood_glucose_mmol_L, notes) VALUES (1, '2026-02-10', 145, 90, 6.0, 'High BP noted')")

cursor.execute("INSERT INTO Samples (patient_id, sample_date, sample_type, storage_location) VALUES (1, '2026-01-10', 'Blood', 'Shelf 1')")

# 4. PRINT FORMATTED TABLES (The part that makes it look like a real table)
print(f"\n{'Patients List:':<30}")
print(f"{'Name':<15} {'Age':<5} {'Enrollment Date':<15}")
print("-" * 40)
cursor.execute("SELECT full_name, age, enrollment_date FROM Patients")
for row in cursor.fetchall():
    print(f"{row[0]:<15} {row[1]:<5} {row[2]:<15}")

print(f"\n{'Visits for Patient ID 1 (JOIN):':<30}")
print(f"{'Name':<12} {'Date':<12} {'Sys':<5} {'Dia':<5} {'Gluc':<6} {'Notes'}")
print("-" * 55)
cursor.execute('''
    SELECT P.full_name, V.visit_date, V.systolic_bp, V.diastolic_bp, V.blood_glucose_mmol_L, V.notes 
    FROM Patients P 
    JOIN Clinical_Visits V ON P.patient_id = V.patient_id 
    WHERE P.patient_id = 1''')
for row in cursor.fetchall():
    print(f"{row[0]:<12} {row[1]:<12} {row[2]:<5} {row[3]:<5} {row[4]:<6} {row[5]}")

# 5. PERFORM UPDATE & DELETE
cursor.execute("UPDATE Samples SET storage_location = 'Lab Shelf 2' WHERE sample_id = 1")
print(f"\n[Update] Changed Sample 1 location to 'Lab Shelf 2'.")

cursor.execute("DELETE FROM Patients WHERE patient_id = 3")
print(f"[Delete] Removed Patient ID 3 (Alex Johnson). Cascade deleted their records.")

conn.commit()
conn.close()
print("\n--- ALL VIVA TASKS COMPLETED SUCCESSFULLY ---")