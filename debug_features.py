import pickle
import pandas as pd

# Load feature columns
with open('models/feature_columns.pkl', 'rb') as f:
    feature_columns = pickle.load(f)

print(f"Total feature columns: {len(feature_columns)}")
print(f"\nFirst 10 columns:")
for i, col in enumerate(feature_columns[:10]):
    print(f"  {i}: {col}")

print(f"\nLast 10 columns:")
for i, col in enumerate(feature_columns[-10:], start=len(feature_columns)-10):
    print(f"  {i}: {col}")

# Check if BinaryLabel is in the list
if 'BinaryLabel' in feature_columns:
    idx = feature_columns.index('BinaryLabel')
    print(f"\n✓ BinaryLabel found at index: {idx}")
else:
    print("\n✗ BinaryLabel NOT in feature_columns")

# Load test CSV
df = pd.read_csv('test_sample.csv')
print(f"\n\nTest CSV columns: {len(df.columns)}")
print(f"First 10: {list(df.columns[:10])}")

# Check which columns from feature_columns are missing in CSV
missing_cols = [col for col in feature_columns if col not in df.columns and col not in ['Flow ID', 'Src IP', 'Dst IP', 'Timestamp', 'Label', 'BinaryLabel']]
print(f"\n\nMissing columns (excluding dropped ones): {len(missing_cols)}")
if missing_cols:
    print(missing_cols[:5])