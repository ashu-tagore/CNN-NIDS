import torch
import torch.nn as nn
import numpy as np
from config import Config

class CNNModel(nn.Module):
    """
    3-layer CNN model for intrusion detection
    Architecture: 3 Conv layers (32→64→128), 2 MaxPool layers
    """
    def __init__(self, input_features=79, num_classes=9):
        super(CNNModel, self).__init__()

        self.conv1 = nn.Conv1d(in_channels=1, out_channels=32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm1d(32)
        self.relu1 = nn.ReLU()
        self.pool1 = nn.MaxPool1d(kernel_size=2)

        self.conv2 = nn.Conv1d(in_channels=32, out_channels=64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm1d(64)
        self.relu2 = nn.ReLU()
        self.pool2 = nn.MaxPool1d(kernel_size=2)

        self.conv3 = nn.Conv1d(in_channels=64, out_channels=128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm1d(128)
        self.relu3 = nn.ReLU()
        self.dropout2 = nn.Dropout(0.5)

        fc_input_size = 128 * (input_features // 4)

        self.flatten = nn.Flatten()
        self.fc1 = nn.Linear(fc_input_size, 64)
        self.dropout1 = nn.Dropout(0.6)
        self.relu4 = nn.ReLU()
        self.fc2 = nn.Linear(64, num_classes)

    def forward(self, x):
        x = x.unsqueeze(1)

        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu1(x)
        x = self.pool1(x)

        x = self.conv2(x)
        x = self.bn2(x)
        x = self.relu2(x)
        x = self.pool2(x)

        x = self.conv3(x)
        x = self.bn3(x)
        x = self.relu3(x)
        x = self.dropout2(x)

        x = self.flatten(x)
        x = self.fc1(x)
        x = self.dropout1(x)
        x = self.relu4(x)
        x = self.fc2(x)

        return x

class ModelPredictor:
    def __init__(self):
        """Load the trained model"""
        # Force CPU for local deployment to avoid CUDA issues
        self.device = torch.device('cpu')
        self.model = self._load_model()

        # Ensure model is on the correct device
        self.model = self.model.to(self.device)
        self.model.eval()

        print(f"✓ Model loaded successfully on {self.device}")

    def _load_model(self):
        """Load the complete model"""
        try:
            # Load the file
            loaded = torch.load(Config.MODEL_PATH, map_location=self.device)

            # Check if it's a state dict or complete model
            if isinstance(loaded, dict) and not hasattr(loaded, 'eval'):
                # It's a state dict
                print("Loading model from state dictionary...")
                model = CNNModel(input_features=79, num_classes=9)
                model.load_state_dict(loaded)
                return model
            else:
                # It's a complete model
                print("Loading complete model...")
                return loaded
        except Exception as e:
            print(f"Error loading model: {e}")
            raise

    def predict(self, data):
        """
        Make predictions on preprocessed data

        Args:
            data: numpy array of shape (n_samples, 79)

        Returns:
            predictions: list of predicted class indices
            probabilities: list of confidence scores for each prediction
        """
        # Convert to tensor
        X_tensor = torch.tensor(data, dtype=torch.float32).to(self.device)

        # Make predictions
        with torch.no_grad():
            outputs = self.model(X_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            confidences, predictions = torch.max(probabilities, 1)

        # Convert to numpy and lists
        predictions = predictions.cpu().numpy().tolist()
        confidences = confidences.cpu().numpy().tolist()

        return predictions, confidences

    def predict_single(self, data):
        """
        Predict for a single sample

        Args:
            data: numpy array of shape (79,) or (1, 79)

        Returns:
            prediction: int (class index)
            confidence: float (confidence score)
        """
        if len(data.shape) == 1:
            data = data.reshape(1, -1)

        predictions, confidences = self.predict(data)
        return predictions[0], confidences[0]

    def predict_batch(self, data):
        """
        Predict for multiple samples with detailed output

        Args:
            data: numpy array of shape (n_samples, 79)

        Returns:
            list of dicts with prediction details
        """
        predictions, confidences = self.predict(data)

        results = []
        for pred, conf in zip(predictions, confidences):
            attack_class = Config.ATTACK_CLASSES[pred]
            is_malicious = attack_class != 'Benign'
            severity = Config.SEVERITY.get(attack_class, 'unknown')

            results.append({
                'prediction_idx': pred,
                'prediction': attack_class,
                'confidence': float(conf),
                'is_malicious': is_malicious,
                'severity': severity
            })

        return results