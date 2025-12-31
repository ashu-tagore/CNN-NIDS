# NIDS - Network Intrusion Detection System

AI-powered network intrusion detection using deep learning to identify and classify malicious traffic.

## Features

- 🛡️ **9 Attack Types Detection**: Backdoor, DoS, Exploits, Fuzzers, Generic, Reconnaissance, Shellcode, Worms, and Benign
- 🧠 **CNN Deep Learning**: 3-layer convolutional neural network with 94%+ accuracy
- ⚡ **Fast Analysis**: Analyze thousands of network flows in seconds
- 📊 **Real-time Dashboard**: Visualize detection statistics and trends
- 🎨 **Modern UI**: Clean, dark-themed interface built with Tailwind CSS

## Tech Stack

- **Backend**: Flask (Python)
- **ML Model**: PyTorch CNN
- **Frontend**: HTML, Tailwind CSS, JavaScript
- **Database**: SQLite
- **Visualization**: Chart.js

## Setup Instructions

### 1. Clone the Repository

```bash
cd NIDS
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Add Model Files

Place the following files in the `models/` directory:

- `complete_model.pt` - Your trained CNN model
- `scaler.pkl` - StandardScaler for feature normalization
- `protocol_encoder.pkl` - LabelEncoder for Protocol column
- `label_encoder.pkl` - LabelEncoder for attack classes
- `feature_columns.pkl` - List of 79 feature names

### 4. Run the Application

```bash
python app.py
```

The application will be available at: `http://127.0.0.1:5000`

## Usage

### Analyzing Traffic

1. Navigate to the **Analyze** page
2. Upload a CSV file containing network traffic features
3. View detection results and statistics

### Supported File Formats

- **CSV** (Recommended): Network flow features extracted using CICFlowMeter
- **PCAP**: Raw packet captures (requires CICFlowMeter conversion)

### Input Data Format

Your CSV file should contain 79 network flow features from the CIC-UNSW-NB15 dataset:

- Flow Duration, Total Fwd/Bwd Packets, Packet Lengths
- Flow IAT (Inter-Arrival Time) statistics
- TCP Flags (FIN, SYN, RST, PSH, ACK, URG, CWR, ECE)
- Header Lengths, Packet Rates
- Active/Idle time statistics
- And more...

## Project Structure

```
NIDS/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── models/                   # ML model files
├── utils/                    # Utility modules
│   ├── database.py          # Database operations
│   ├── preprocessor.py      # Data preprocessing
│   ├── model_predictor.py   # Model inference
│   ├── csv_processor.py     # CSV file handling
│   └── pcap_parser.py       # PCAP file parsing
├── static/                   # Static assets
│   ├── css/
│   └── js/
├── templates/                # HTML templates
└── uploads/                  # Temporary file storage
```

## Attack Classes

The model can detect the following types of network traffic:

- **Benign**: Normal, legitimate traffic
- **Backdoor**: Unauthorized remote access
- **DoS**: Denial of Service attacks
- **Exploits**: Exploitation of vulnerabilities
- **Fuzzers**: Fuzzing attacks for vulnerability discovery
- **Generic**: Generic attack patterns
- **Reconnaissance**: Network scanning and probing
- **Shellcode**: Malicious code injection
- **Worms**: Self-replicating malware

## Dataset

Model trained on **CIC-UNSW-NB15** dataset:
- 65,582 network flow samples
- 79 features per flow
- 9 attack categories
- 94%+ classification accuracy

## Requirements

- Python 3.8+
- PyTorch 2.1.0+
- Flask 3.0.0+
- Pandas, Scikit-learn
- Modern web browser

## Notes

### Using PCAP Files

For best results with PCAP files:

1. Download CICFlowMeter from https://www.unb.ca/cic/research/applications.html
2. Convert PCAP to CSV using CICFlowMeter
3. Upload the resulting CSV file to NIDS

This ensures all 79 features match the model's training data format.

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Authors

NIDS - Network Intrusion Detection System  
Built as a major project for Bachelor's in Computer Engineering

## Acknowledgments

- CIC-UNSW-NB15 Dataset by University of New South Wales
- PyTorch Team
- Flask Team
