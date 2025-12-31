import pickle

with open('models/feature_columns.pkl', 'rb') as f:
    cols = pickle.load(f)

print(f"Total columns: {len(cols)}")
print(f"Has BinaryLabel: {'BinaryLabel' in cols}")

if 'BinaryLabel' in cols:
    print(f"BinaryLabel at position: {cols.index('BinaryLabel')}")