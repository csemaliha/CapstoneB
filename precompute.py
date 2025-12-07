# precompute.py
import pandas as pd
import os
import pickle

# Path to the default dataset
default_path = r"C:\Users\User\Downloads\archive (13)\diabetes_dataset.csv"

# Check if the file exists
if not os.path.exists(default_path):
    raise FileNotFoundError(f"Dataset not found at {default_path}. Please update the path or download the file.")

# Load the dataset
data = pd.read_csv(default_path)

# Optional: Basic preprocessing (e.g., handle missing values if needed, but keeping original for now)
# You can add more precomputations here, like computing stats or categoricals
categorical_columns = data.select_dtypes(include=['object', 'category']).columns.tolist()
numerical_columns = data.select_dtypes(include=['number']).columns.tolist()

# Prepare a dictionary to save (data + metadata)
result = {
    'data': data,
    'categorical_columns': categorical_columns,
    'numerical_columns': numerical_columns
}

# Save to pkl
output_path = 'result.pkl'
with open(output_path, 'wb') as f:
    pickle.dump(result, f)

print(f"Precomputation complete! Saved to {output_path}")
print(f"Dataset shape: {data.shape}")
print(f"Categorical columns: {categorical_columns}")
print(f"Numerical columns: {numerical_columns}")