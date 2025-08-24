import pandas as pd
import numpy as np

# Set a seed for reproducibility
np.random.seed(42)

# Adjusted number of patients to 100
n_patients = 100

# Generate PatientID
patient_ids = [f'P{i:03d}' for i in range(1, n_patients + 1)]

# Generate Age
age = np.random.randint(20, 75, n_patients)

# Generate Sex (0=Female, 1=Male)
sex = np.random.choice([0, 1], n_patients, p=[0.55, 0.45])

# Generate AgeGroup based on Age
def get_age_group(age):
    if age < 35:
        return 'Young'
    elif 35 <= age < 55:
        return 'Middle'
    else:
        return 'Senior'
age_group = np.array([get_age_group(a) for a in age])
# For consistency with sleep analysis question, even if it's the same logic for now
age_group_sleep = np.array([get_age_group(a) for a in age])

# Generate EnergyIntake (kcal/day)
energy_intake = np.random.normal(2300, 400, n_patients).round(0)
energy_intake = np.clip(energy_intake, 1500, 3500) # Clip to a reasonable range

# Generate BMI
# BMI depends on EnergyIntake and AgeGroup, with some noise
bmi = 18 + (energy_intake / 1000) * 2 + \
      np.where(age_group == 'Middle', 2, 0) + \
      np.where(age_group == 'Senior', 4, 0) + \
      np.random.normal(0, 2, n_patients)
bmi = np.clip(bmi, 15, 40).round(1) # Clip to a reasonable BMI range

# Generate Lifestyle Factors for PCA
vegetables = np.random.uniform(0, 5, n_patients).round(1)
fruit = np.random.uniform(0, 4, n_patients).round(1)
protein = np.random.normal(90, 25, n_patients).round(0)
protein = np.clip(protein, 40, 180) # Clip to a reasonable range

# Introduce some correlation for PCA (e.g., higher veg/fruit -> slightly lower BMI, higher protein -> slightly higher energy)
# Note: Re-calculating BMI and EnergyIntake slightly after initial generation to incorporate these correlations
# This is a simplified way to induce correlation without complex multivariate normal generation.
bmi -= (vegetables * 0.5 + fruit * 0.3) * 0.5 # Reduced effect for less drastic change
energy_intake += protein * 1.5 # Reduced effect

# Generate Last_visit (days since last doctor's visit)
# For the exponential distribution question (2 from 3.jpg), this column could be regenerated using strict exponential
# For general purposes, let's make it varied, potentially centered around 300 days
last_visit = np.random.normal(300, 150, n_patients).round(0)
last_visit = np.clip(last_visit, 0, 1000) # Ensure non-negative and reasonable max

# Generate SleepDuration (hours per night)
# Sleep duration might vary by age group
sleep_duration_base = np.random.normal(7.0, 0.8, n_patients)
sleep_duration = sleep_duration_base + \
                 np.where(age_group_sleep == 'Young', 0.5, 0) + \
                 np.where(age_group_sleep == 'Middle', -0.3, 0) + \
                 np.where(age_group_sleep == 'Senior', -0.8, 0) + \
                 np.random.normal(0, 0.5, n_patients)
sleep_duration = np.clip(sleep_duration, 4.0, 10.0).round(1) # Clip to realistic range

# Create DataFrame
data = {
    'PatientID': patient_ids,
    'Sex': sex,
    'Age': age,
    'AgeGroup': age_group,
    'Vegetables_Portions_Day': vegetables,
    'Fruit_Portions_Day': fruit,
    'Protein_g_Day': protein,
    'EnergyIntake_kcal_Day': energy_intake,
    'BMI': bmi,
    'Last_visit_Days': last_visit,
    'SleepDuration_Hours_Night': sleep_duration
}

df = pd.DataFrame(data)

# Save to CSV
csv_file_path = 'patient_data_100_entries.csv'
df.to_csv(csv_file_path, index=False)

print(f"Dummy patient dataset with {n_patients} entries generated and saved to {csv_file_path}")
print("\nFirst 5 rows of the generated dataset:")
print(df.head())
print("\nDataset Info (should show 100 entries):")
print(df.info())