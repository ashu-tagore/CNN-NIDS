import pickle
import pandas as pd
import numpy as np
from config import Config

class Preprocessor:
    def __init__(self):
        """Load all preprocessing artifacts"""
        self.scaler = self._load_pickle(Config.SCALER_PATH)
        self.protocol_encoder = self._load_pickle(Config.PROTOCOL_ENCODER_PATH)
        self.label_encoder = self._load_pickle(Config.LABEL_ENCODER_PATH)
        self.feature_columns = self._load_pickle(Config.FEATURE_COLUMNS_PATH)

        print(f"✓ Loaded scaler: {type(self.scaler)}")
        print(f"✓ Loaded protocol encoder: {type(self.protocol_encoder)}")
        print(f"✓ Loaded label encoder: {type(self.label_encoder)}")
        print(f"✓ Loaded {len(self.feature_columns)} feature columns")

    def _load_pickle(self, path):
        """Load a pickle file"""
        try:
            with open(path, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            raise Exception(f"Error loading {path}: {str(e)}")

    def preprocess(self, df):
        """
        Preprocess raw data for model inference

        Args:
            df: pandas DataFrame with raw network traffic features

        Returns:
            numpy array ready for model prediction (79 features)
        """
        # Make a copy to avoid modifying original
        data = df.copy()

        # Step 1: Drop non-numeric columns that shouldn't be in the model
        columns_to_drop = ['Flow ID', 'Src IP', 'Dst IP', 'Timestamp', 'Label']
        data = data.drop(columns=[col for col in columns_to_drop if col in data.columns], errors='ignore')

        # Step 2: Encode Protocol column if it's categorical
        if 'Protocol' in data.columns and data['Protocol'].dtype == 'object':
            try:
                data['Protocol'] = self.protocol_encoder.transform(data['Protocol'])
            except Exception as e:
                print(f"Warning: Could not encode Protocol column: {e}")
                data['Protocol'] = pd.to_numeric(data['Protocol'], errors='coerce')

        # Step 3: Handle missing values
        for col in data.columns:
            if data[col].isnull().any():
                data[col].fillna(data[col].median(), inplace=True)

        # Step 4: Ensure we have all 79 feature columns
        for col in self.feature_columns:
            if col not in data.columns:
                data[col] = 0

        # Step 5: Reorder to match the 79 feature columns
        data = data[self.feature_columns]

        # Step 6: Add BinaryLabel column for scaler (scaler expects 80 columns)
        # The scaler was fitted with BinaryLabel, but the model doesn't use it
        data['BinaryLabel'] = 0

        # Step 7: Scale features (now has 80 columns as scaler expects)
        data_scaled = self.scaler.transform(data)

        # Step 8: Remove the BinaryLabel column (last column)
        # Model expects 79 features, not 80
        data_scaled = data_scaled[:, :-1]  # Remove last column

        return data_scaled

    def decode_prediction(self, prediction_idx):
        """
        Convert prediction index to attack class name

        Args:
            prediction_idx: Integer index (0-8)

        Returns:
            Attack class name string
        """
        return Config.ATTACK_CLASSES.get(prediction_idx, 'Unknown')

    def get_feature_names(self):
        """Get list of feature names"""
        return self.feature_columns

    def validate_data(self, df):
        """
        Validate input data has required structure

        Returns:
            (is_valid, error_message)
        """
        # Check if dataframe is empty
        if df.empty:
            return False, "Dataset is empty"

        # Check for minimum required columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 10:
            return False, f"Too few numeric columns ({len(numeric_cols)}). Expected at least 10 flow features."

        return True, None