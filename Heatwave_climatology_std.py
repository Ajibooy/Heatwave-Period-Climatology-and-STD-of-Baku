import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
# --- Config ---
file_path = Path("C:/Users/Aina Ajibola/Desktop/New folder/hot5_temperature_baku_1940_2025.csv")  # Path to the dataset
# --- Load the CSV data ---
df = pd.read_csv(file_path)
# Convert 'Date' column to datetime
df['Date'] = pd.to_datetime(df['Date'])
# Filter for summer months (June, July, August) and create DayOfYear column
summer_data = df[df['Date'].dt.month.isin([6, 7, 8])].copy()
summer_data['DayOfYear'] = summer_data['Date'].dt.dayofyear
# ---------------- Part 1: Calculate Fixed P90 for Climatology (1981–2010) ----------------
# Filter the climatology period (1981–2010) and compute the fixed P90
summer_1981_2010 = summer_data[(summer_data['Date'].dt.year >= 1981) & (summer_data['Date'].dt.year <= 2010)]
climatology_mean = summer_1981_2010.groupby('DayOfYear')['Temperature (°C)'].mean()
# Calculate the standard deviation of climatology (1981–2010)
climatology_std = summer_1981_2010.groupby('DayOfYear')['Temperature (°C)'].std()
# **Updated fixed P90 value**
fixed_p90_value = 28.75  # New fixed P90 value for summer (JJA) 1981–2010
# ---------------- Step 2: Extract Heatwave Days ----------------
# Initialize a list to store heatwave events
heatwave_days = []
# Loop through each year from 1940 to 2024
for year in range(1940, 2025):
    # Filter for the specific year
    summer_data_year = summer_data[summer_data['Date'].dt.year == year].copy()
    
    # Mark days exceeding P90
    summer_data_year['Exceeds_P90'] = summer_data_year['Temperature (°C)'] > fixed_p90_value
    
    # Identify heatwave events (3+ consecutive days above P90)
    exceed_flags = summer_data_year['Exceeds_P90'].values
    heatwave_periods = []
    i = 0
    while i < len(exceed_flags):
        if exceed_flags[i]:
            count = 1
            for j in range(i+1, len(exceed_flags)):
                if exceed_flags[j]:
                    count += 1
                else:
                    break
            if count >= 3:
                heatwave_periods.append((i, i+count-1))  # Store the range (start, end) of heatwave event
            i += count  # Skip the checked days
        else:
            i += 1
    
    # Append the heatwave days for the year if found
    for start, end in heatwave_periods:
        heatwave_days.append(summer_data_year.iloc[start:end+1])
# ---------------- Plotting the Trend ----------------
# ---------------- Heatwave Days Plot ----------------
plt.figure(figsize=(14, 7))
# Plot daily temperature for summer data
plt.plot(summer_data['Date'], summer_data['Temperature (°C)'], color='blue', alpha=0.7, label='Temperature')
# Plot heatwave days as red dots
for idx, heatwave in enumerate(heatwave_days):
    # Only set the label for the first heatwave event
    label = "Heatwave Days" if idx == 0 else ""
    plt.scatter(heatwave['Date'], heatwave['Temperature (°C)'], color='red', zorder=5, label=label)
# Plot the fixed P90 line (green dashed)
plt.axhline(fixed_p90_value, color='green', linestyle='--', label=f'Fixed P90: {fixed_p90_value:.2f} °C')
# Add labels and title
plt.title('Heatwave Period for Baku Data (≥3 Consecutive Days Exceeding Fixed P90)', fontsize=16)
plt.xlabel('Year')
plt.ylabel('Temperature (°C)')
# Format x-axis to display specific years: 1940, 1950, 1960, ..., 2020
year_ticks = np.arange(1940, 2025, 10)  # Generate years from 1940 to 2024 in steps of 10
plt.xticks(ticks=pd.to_datetime([f'{year}-06-01' for year in year_ticks]), labels=year_ticks, rotation=45)
# Add a legend at the lower right
plt.legend(loc='lower right')
# Show plot
plt.tight_layout()
plt.show()

# ---------------- Climatology and Standard Deviation Plot ----------------
plt.figure(figsize=(14, 7))
# Plot the climatology (1981–2010) mean
plt.plot(climatology_mean.index, climatology_mean.values, color='blue', label='Climatology Mean (1981–2010)')
# Plot the fixed P90 line (green dashed)
plt.axhline(fixed_p90_value, color='green', linestyle='--', label=f'Fixed P90: {fixed_p90_value:.2f} °C')
# Plot the standard deviation of climatology
plt.fill_between(climatology_mean.index, climatology_mean.values - climatology_std, climatology_mean.values + climatology_std,
                 color='orange', alpha=0.3, label='Standard Deviation of Climatology')
# Add labels and title
plt.title('Climatology and Standard Deviation (1981–2010) for Summer Months', fontsize=16)
plt.xlabel('Day of Year')
plt.ylabel('Temperature (°C)')
# Add grid and legend at the lower right
plt.grid(True)
plt.legend(loc='lower right')
# Show plot
plt.tight_layout()
plt.show()