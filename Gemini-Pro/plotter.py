import pandas as pd
import matplotlib.pyplot as plt

# Load the dataset
df = pd.read_csv('datasets/190b5e5d-920c-4af6-bce6-ccd8f1c1462a.csv')

# Ensure 'ID NO' is numeric for filtering
df['ID NO'] = pd.to_numeric(df['ID NO'], errors='coerce')

# Filter the DataFrame for IDs between 2100031000 and 2100032000
filtered_df = df[(df['ID NO'] >= 2100031000) & (df['ID NO'] <= 2100032000)]

# Count gender occurrences in the filtered data
gender_counts = filtered_df['Gender'].value_counts()

# Create the pie chart
plt.figure(figsize=(8, 8))
plt.pie(gender_counts, labels=gender_counts.index, autopct='%1.1f%%', startangle=90, colors=['skyblue', 'lightcoral'])
plt.title('Gender Distribution for IDs between 2300031000 and 2300032000')
plt.axis('equal') # Equal aspect ratio ensures that pie is drawn as a circle.

# Save the plot
plt.savefig('generated_plots/190b5e5d-920c-4af6-bce6-ccd8f1c1462a.png')

# Display the plot
plt.show()
