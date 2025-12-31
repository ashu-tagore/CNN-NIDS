import os

class Config:
    # Base paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    MODEL_DIR = os.path.join(BASE_DIR, 'models')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'nids.db')
    LOG_PATH = os.path.join(BASE_DIR, 'logs', 'app.log')
    
    # Model files
    MODEL_PATH = os.path.join(MODEL_DIR, 'complete_model.pt')
    SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')
    PROTOCOL_ENCODER_PATH = os.path.join(MODEL_DIR, 'protocol_encoder.pkl')
    LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, 'label_encoder.pkl')
    FEATURE_COLUMNS_PATH = os.path.join(MODEL_DIR, 'feature_columns.pkl')
    
    # Upload settings
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS = {'pcap', 'pcapng', 'csv'}
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Attack class mapping
    ATTACK_CLASSES = {
        0: 'Backdoor',
        1: 'Benign',
        2: 'DoS',
        3: 'Exploits',
        4: 'Fuzzers',
        5: 'Generic',
        6: 'Reconnaissance',
        7: 'Shellcode',
        8: 'Worms'
    }
    
    # Attack severity levels (for UI color coding)
    SEVERITY = {
        'Benign': 'safe',
        'Reconnaissance': 'low',
        'Analysis': 'low',
        'Fuzzers': 'medium',
        'Generic': 'medium',
        'Exploits': 'high',
        'DoS': 'high',
        'Shellcode': 'critical',
        'Backdoor': 'critical',
        'Worms': 'critical'
    }
    
    @staticmethod
    def init_app(app):
        """Initialize application directories"""
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
        os.makedirs(os.path.dirname(Config.LOG_PATH), exist_ok=True)
