

import pandas as pd

# Load the legal training dataset
data = pd.read_csv("legal_connect_cleaned_training_dataset.csv")

# Display the first five records
print("FIRST FIVE LEGAL CONCERNS:")
print(data.head())

# Display dataset information
print("\nDATASET INFORMATION:")
print(data.info())

# Count concerns in each legal category
print("\nCATEGORY DISTRIBUTION:")
print(data["category"].value_counts())

# Check for missing values
print("\nMISSING VALUES:")
print(data.isnull().sum())

# Check dataset size
print("\nTOTAL NUMBER OF RECORDS:")
print(data.shape[0])
