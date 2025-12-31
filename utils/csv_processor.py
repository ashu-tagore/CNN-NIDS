import pandas as pd
import os

class CSVProcessor:
    def __init__(self):
        pass
    
    def read_csv(self, filepath):
        """
        Read and validate CSV file
        
        Args:
            filepath: path to CSV file
            
        Returns:
            pandas DataFrame
        """
        try:
            df = pd.read_csv(filepath)
            return df
        except Exception as e:
            raise Exception(f"Error reading CSV file: {str(e)}")
    
    def validate_csv(self, df):
        """
        Validate CSV has minimum required structure
        
        Returns:
            (is_valid, message)
        """
        if df.empty:
            return False, "CSV file is empty"
        
        if len(df.columns) < 10:
            return False, f"CSV has too few columns ({len(df.columns)}). Expected network flow features."
        
        # Check for some expected column names (flexible)
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        if len(numeric_cols) < 5:
            return False, "CSV has too few numeric columns. Expected network traffic features."
        
        return True, f"CSV validated: {len(df)} rows, {len(df.columns)} columns"
    
    def get_summary(self, df):
        """Get summary statistics of the CSV data"""
        return {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'numeric_columns': len(df.select_dtypes(include=['int64', 'float64']).columns),
            'missing_values': int(df.isnull().sum().sum()),
            'memory_usage': f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB"
        }
