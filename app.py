from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from config import Config
from utils import Database, Preprocessor, ModelPredictor, CSVProcessor, PCAPParser

app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)

# Initialize components
db = Database()
preprocessor = None
model = None
csv_processor = CSVProcessor()
pcap_parser = PCAPParser()

def init_model():
    """Initialize model and preprocessor"""
    global preprocessor, model
    try:
        preprocessor = Preprocessor()
        model = ModelPredictor()
        print("✓ Application initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Error initializing application: {e}")
        return False

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/analyze')
def analyze():
    """Upload and analyze page"""
    return render_template('analyze.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload PCAP or CSV'}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Determine file type
        file_ext = filename.rsplit('.', 1)[1].lower()
        
        # Process file
        if file_ext == 'csv':
            # Process CSV
            df = csv_processor.read_csv(filepath)
            is_valid, message = csv_processor.validate_csv(df)
            
            if not is_valid:
                os.remove(filepath)
                return jsonify({'error': message}), 400
            
            # Validate data structure
            is_valid, error_msg = preprocessor.validate_data(df)
            if not is_valid:
                os.remove(filepath)
                return jsonify({'error': error_msg}), 400
            
            # Preprocess data
            data_preprocessed = preprocessor.preprocess(df)
            
            # Make predictions
            results = model.predict_batch(data_preprocessed)
            
            # Store results in database
            for result in results:
                db.insert_detection(
                    filename=filename,
                    file_type='csv',
                    prediction=result['prediction'],
                    confidence=result['confidence'],
                    is_malicious=result['is_malicious']
                )
            
            # Clean up uploaded file
            os.remove(filepath)
            
            # Return results
            return jsonify({
                'success': True,
                'filename': filename,
                'total_samples': len(results),
                'results': results[:10],  # Return first 10 for preview
                'summary': {
                    'total': len(results),
                    'malicious': sum(1 for r in results if r['is_malicious']),
                    'benign': sum(1 for r in results if not r['is_malicious'])
                }
            })
        
        elif file_ext in ['pcap', 'pcapng']:
            # PCAP not fully implemented
            os.remove(filepath)
            return jsonify({
                'error': 'PCAP processing requires CICFlowMeter. Please convert your PCAP to CSV using CICFlowMeter and upload the CSV instead.'
            }), 400
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    stats = db.get_statistics()
    recent = db.get_all_detections(limit=20)
    return render_template('dashboard.html', stats=stats, recent=recent)

@app.route('/history')
def history():
    """Detection history page"""
    detections = db.get_all_detections(limit=100)
    return render_template('history.html', detections=detections)

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    stats = db.get_statistics()
    return jsonify(stats)

@app.route('/api/detections')
def api_detections():
    """API endpoint for recent detections"""
    limit = request.args.get('limit', 20, type=int)
    detections = db.get_all_detections(limit=limit)
    return jsonify(detections)

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html'), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("="*60)
    print("NIDS - Network Intrusion Detection System")
    print("="*60)
    
    # Initialize model
    if init_model():
        print("\nStarting Flask server...")
        print("Access the application at: http://127.0.0.1:5000")
        print("="*60)
        app.run(debug=True, host='127.0.0.1', port=5000)
    else:
        print("\n✗ Failed to initialize application")
        print("Please ensure all model files are present in the 'models' directory:")
        print("  - complete_model.pt")
        print("  - scaler.pkl")
        print("  - protocol_encoder.pkl")
        print("  - label_encoder.pkl")
        print("  - feature_columns.pkl")
